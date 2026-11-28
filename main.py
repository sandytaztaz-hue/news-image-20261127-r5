#!/usr/bin/env python3
"""Sum 27 Round 5 entry program.

The grading machine runs only this file. Its only job is to copy the
finished picture, entry.png, from this repository into the output folder,
byte for byte, under the name entry.png. It draws, encodes and re-saves
nothing, so two runs always write identical bytes.

Standard library only. The copy goes through a temporary file in the
output folder and is renamed into place, so entry.png is never left
half-written, and the byte count is checked against the source.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def clear_children(folder):
    """Remove everything inside folder, never folder itself."""
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or ""
    out_dir = out_dir.strip() or os.path.join(HERE, "output")
    if not os.path.isfile(SOURCE):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    clear_children(out_dir)
    dest = os.path.join(out_dir, "entry.png")
    tmp = os.path.join(out_dir, ".entry.png.tmp")
    try:
        shutil.copyfile(SOURCE, tmp)
        if os.path.getsize(tmp) != os.path.getsize(SOURCE):
            print("copy size mismatch", file=sys.stderr)
            os.unlink(tmp)
            return 1
        os.replace(tmp, dest)
    except OSError as exc:
        print("copy failed: %s" % exc, file=sys.stderr)
        if os.path.exists(tmp):
            os.unlink(tmp)
        return 1
    print("wrote %s (%d bytes)" % (dest, os.path.getsize(dest)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
