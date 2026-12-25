import argparse

parser = argparse.ArgumentParser()
parser.add_argument_group("Loose").add_argument("--value")
args = parser.parse_args()
