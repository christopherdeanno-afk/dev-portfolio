import argparse

def build_parser():
    parser = argparse.ArgumentParser(prog="dynamic")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in load_plugin_names():
        child = commands.add_parser(name)
        child.add_argument("--value")
    return parser

def load_plugin_names():
    return ["one", "two"]

def main():
    build_parser().parse_args()
