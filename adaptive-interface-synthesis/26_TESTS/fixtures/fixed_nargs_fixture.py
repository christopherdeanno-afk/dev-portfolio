#!/usr/bin/env python3
import argparse


parser = argparse.ArgumentParser(prog="fixed-nargs")
parser.add_argument("point", nargs=2, type=float)
parser.add_argument("--labels", nargs="*", default=[])
args = parser.parse_args()
print(f"POINT:{args.point[0]},{args.point[1]} LABELS:{'|'.join(args.labels)}")
