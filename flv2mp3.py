"""
flv2mp3.py
- Double-click the EXE -> file picker opens (choose an .flv)
- Or CLI: flv2mp3.exe "C:\path\video.flv" [-o out.mp3] [--bitrate 192k]

Notes:
- This assumes ffmpeg.exe is either:
  A) in the same folder as the EXE (recommended for distribution), OR
  B) available on PATH.
- Writes a debug log to %TEMP%\flv2mp3-debug.txt so you can diagnose issues even in --noconsole mode.
"""

import argparse
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path


def dbg(msg: str) -> None:
    """Append debug messages to a temp file (works even when running --noconsole)."""
    try:
        p = Path(tempfile.gettempdir()) / "flv2mp3-debug.txt"
        with p.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}\n")
    except Exception:
        # Never let debugging crash the app
        pass


def pick_file() -> str:
    """Open a file picker and return the selected path (or '' if cancelled)."""
    dbg("pick_file() entered")
    try:
        from tkinter import Tk
        from tkinter.filedialog import askopenfilename

        root = Tk()
        root.withdraw()
        root.attributes("-topmost", True)

        path = askopenfilename(
            title="Select an FLV video file",
            filetypes=[("FLV files", "*.flv"), ("All files", "*.*")]
        )

        root.destroy()
        dbg(f"pick_file() returned {path!r}")
        return path
    except Exception as e:
        dbg(f"pick_file() ERROR: {e!r}")
        raise


def get_ffmpeg_path() -> str:
    """
    Prefer a local ffmpeg.exe next to the EXE (when packaged),
    otherwise fall back to 'ffmpeg' on PATH.
    """
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    local_ffmpeg = base_dir / "ffmpeg.exe"
    if local_ffmpeg.exists():
        dbg(f"Using bundled ffmpeg: {local_ffmpeg}")
        return str(local_ffmpeg)

    dbg("Using ffmpeg from PATH")
    return "ffmpeg"


def flv_to_mp3(input_file: Path, output_file: Path, bitrate: str) -> None:
    ffmpeg = get_ffmpeg_path()

    cmd = [
        ffmpeg,
        "-y",                # overwrite output if exists
        "-i", str(input_file),
        "-vn",               # drop video
        "-c:a", "libmp3lame",
        "-b:a", bitrate,
        str(output_file),
    ]

    dbg(f"Running: {' '.join(cmd)}")
    p = subprocess.run(cmd, capture_output=True, text=True)

    if p.returncode != 0:
        # ffmpeg explains failures on stderr
        err = (p.stderr or "").strip()
        dbg(f"ffmpeg ERROR: {err!r}")
        raise RuntimeError(err if err else "ffmpeg failed with no error output.")


def main() -> int:
    dbg("main() started")

    parser = argparse.ArgumentParser(description="Convert an FLV file to MP3 (audio only).")
    parser.add_argument(
        "input",
        nargs="?",
        help="Path to .flv file (if omitted, a file picker opens)"
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output .mp3 path (default: same folder, same name)."
    )
    parser.add_argument("--bitrate", default="192k", help="MP3 bitrate (default: 192k)")
    args = parser.parse_args()

    dbg(f"parsed args.input={args.input!r}, args.output={args.output!r}, args.bitrate={args.bitrate!r}")

    input_path = args.input or ""
    if not input_path:
        dbg("no input provided; opening picker")
        input_path = pick_file()

    if not input_path:
        dbg("no file selected; exiting 2")
        return 2

    in_path = Path(input_path).expanduser().resolve()
    dbg(f"in_path resolved to {str(in_path)!r}")

    if not in_path.exists():
        dbg("ERROR: file not found")
        return 2

    if in_path.suffix.lower() != ".flv":
        dbg(f"ERROR: wrong extension {in_path.suffix!r}")
        return 2

    out_path = Path(args.output).expanduser().resolve() if args.output else in_path.with_suffix(".mp3")
    dbg(f"out_path resolved to {str(out_path)!r}")

    try:
        flv_to_mp3(in_path, out_path, args.bitrate)
        dbg(f"OK: {str(out_path)!r}")
        return 0
    except Exception as e:
        dbg(f"ERROR: {e!r}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())