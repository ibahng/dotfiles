#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
import create_commits
import inspect_changes
import plan_commits

DESCRIPTION = "Inspect Git changes, plan commit groups, and create the approved commits."


def main():
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, module in (("inspect", inspect_changes), ("plan", plan_commits), ("commit", create_commits)):
        module.configure(commands.add_parser(name, help=module.DESCRIPTION, description=module.DESCRIPTION))
    args = parser.parse_args()
    return args.handler(args)


if __name__ == "__main__":
    sys.exit(main())
