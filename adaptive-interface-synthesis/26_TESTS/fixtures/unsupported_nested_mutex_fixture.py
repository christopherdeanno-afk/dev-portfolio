import argparse

parser = argparse.ArgumentParser()
outer = parser.add_mutually_exclusive_group()
inner = outer.add_mutually_exclusive_group()
inner.add_argument("--one", action="store_true")
inner.add_argument("--two", action="store_true")
args = parser.parse_args()
