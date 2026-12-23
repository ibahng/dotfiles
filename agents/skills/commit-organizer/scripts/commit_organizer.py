#!/usr/bin/env python3
"""Inspect Git changes, plan commit groups, and create the approved commits."""

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
import create_commits
import inspect_changes
import plan_commits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, module in (("inspect", inspect_changes), ("plan", plan_commits), ("commit", create_commits)):
        module.configure(commands.add_parser(name, help=module.__doc__, description=module.__doc__))
    args = parser.parse_args()
    return args.handler(args)


if __name__ == "__main__":
    sys.exit(main())
