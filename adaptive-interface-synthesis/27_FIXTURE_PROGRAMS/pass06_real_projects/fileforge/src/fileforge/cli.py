from .commands import build_parser

def main():
    args = build_parser().parse_args()
    return args.func(args)
