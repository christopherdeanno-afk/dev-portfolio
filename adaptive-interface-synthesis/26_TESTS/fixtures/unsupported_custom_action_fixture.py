import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--value", action="extend", nargs="+")
args = parser.parse_args()
