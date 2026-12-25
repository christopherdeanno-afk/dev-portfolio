import argparse

FLAGS = ["--alpha"]
parser = argparse.ArgumentParser()
parser.add_argument(*FLAGS)
args = parser.parse_args()
