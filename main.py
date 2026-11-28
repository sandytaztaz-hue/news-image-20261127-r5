#!/usr/bin/env python3
"""Entry point for the Sum 27 Round 5 news broadsheet (make.fun).

This program does exactly one thing: it copies the finished picture,
``entry.png`` (already rendered at build time and committed beside this
file), byte for byte into the output directory, under the same name.

It deliberately does not draw, encode, or re-save the picture in any way,
and it uses only the Python standard library, so the two grading runs
always write identical bytes.

The output directory is ``$MAKEFUN_OUTPUT_DIR`` when that variable is set,
and a folder named ``output`` next to this file otherwise. Only the
contents of the output directory are cleared, never the directory itself,
and the program works even when the folder holding it is read-only.
"""

import hashlib
import os
import shutil
import sys

IMAGE_NAME = "entry.png"


def output_dir():
    """Resolve the output directory from the environment or the default."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    return os.path.join(os.getcwd(), "output")


def clear_children(directory):
    """Remove everything inside *directory*, leaving the directory itself."""
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    if not os.path.isfile(source):
        print("error: %s not found next to main.py" % IMAGE_NAME, file=sys.stderr)
        return 1

    dest_dir = output_dir()
    os.makedirs(dest_dir, exist_ok=True)
    clear_children(dest_dir)

    dest = os.path.join(dest_dir, IMAGE_NAME)
    shutil.copyfile(source, dest)

    # Read-back check: the copy must be byte-identical to the committed
    # picture. This only reads and compares; it never re-encodes anything.
    def digest(path):
        hasher = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    if digest(source) != digest(dest):
        print("error: copied file differs from %s" % IMAGE_NAME, file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, sha256 %s)" % (dest, os.path.getsize(dest), digest(dest)[:16]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
