#!/usr/bin/env python3
"""Entrypoint: draw the 4 December 2026 world-news front page.

Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png when set).
Standard library only; the drawing lives in draw.py beside this file.
"""

import os

from draw import render


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    render(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
