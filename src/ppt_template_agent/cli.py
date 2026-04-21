from __future__ import annotations

import argparse
import sys

from .config import load_config
from .llm import OllamaClientError
from .parser import PPTParseError
from .pipeline import run_analysis


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ppt-template-agent")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="Analyze PPTX files and generate template markdown")
    analyze_parser.add_argument("input_dir", help="Directory containing sample PPTX files")
    analyze_parser.add_argument("--output-dir", required=True, help="Directory for generated markdown files")
    analyze_parser.add_argument("--config", help="Optional TOML config path")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command != "analyze":
        parser.error(f"Unsupported command: {args.command}")

    try:
        config = load_config(args.config)
        output_paths = run_analysis(args.input_dir, args.output_dir, config)
    except (FileNotFoundError, NotADirectoryError, PPTParseError, OllamaClientError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("Generated:")
    for path in output_paths:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

