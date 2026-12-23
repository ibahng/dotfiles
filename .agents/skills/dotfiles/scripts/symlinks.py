#!/usr/bin/env python3
"""Check, preview, or apply registered symlinks, or generate the standalone installer."""

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
import installer
import link_deployment


def main():
    if sys.argv[1:2] == ["generate"]:
        parser = argparse.ArgumentParser(prog="symlinks.py generate", description=installer.__doc__)
        installer.configure(parser)
        return installer.generate(parser.parse_args(sys.argv[2:]).check)
    return link_deployment.main(extra_operations="generate [--check]: regenerate the standalone installer and README link table")


if __name__ == "__main__":
    sys.exit(main())
