import argparse

TITLE = "Dynamic"
parser = argparse.ArgumentParser()
group = parser.add_argument_group(TITLE)
group.add_argument("--value")
args = parser.parse_args()
