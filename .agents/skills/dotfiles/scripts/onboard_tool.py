#!/usr/bin/env python3
"""Regenerate deployment outputs after registering a new tool."""

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
import installer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    installer.configure(commands.add_parser("generate", help=installer.__doc__, description=installer.__doc__))
    return installer.generate(parser.parse_args().check)


if __name__ == "__main__":
    sys.exit(main())
