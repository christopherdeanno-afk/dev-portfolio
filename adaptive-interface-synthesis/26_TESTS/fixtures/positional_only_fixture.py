#!/usr/bin/env python3
import argparse

parser = argparse.ArgumentParser(prog="positional-only")
parser.add_argument("value")
args = parser.parse_args()
print(args.value)
