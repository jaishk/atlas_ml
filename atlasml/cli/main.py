"""
Command-line interface (CLI) for AtlasML.
"""

import argparse
import sys
from typing import List, Optional
from atlasml.core.pipeline import Pipeline
from atlasml.core.exceptions import AtlasMLError


def create_parser() -> argparse.ArgumentParser:
    """Construct command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="atlasml",
        description="AtlasML: Modular, Recipe-Driven Machine Learning Pipeline Framework.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command: run
    run_parser = subparsers.add_parser("run", help="Execute an AtlasML pipeline.")
    run_parser.add_argument(
        "-r", "--recipe",
        required=True,
        help="Path to recipe JSON specification file."
    )
    run_parser.add_argument(
        "-c", "--config",
        required=False,
        default=None,
        help="Path to configuration JSON file."
    )
    run_parser.add_argument(
        "-w", "--workers",
        type=int,
        default=None,
        help="Maximum concurrent worker threads for parallel tasks (default: reads from config file, or 4)."
    )

    # Command: validate
    validate_parser = subparsers.add_parser("validate", help="Validate recipe, config, and DAG.")
    validate_parser.add_argument(
        "-r", "--recipe",
        required=True,
        help="Path to recipe JSON specification file."
    )
    validate_parser.add_argument(
        "-c", "--config",
        required=False,
        default=None,
        help="Path to configuration JSON file."
    )

    # Command: visualize
    viz_parser = subparsers.add_parser("visualize", help="Display the pipeline DAG flowchart.")
    viz_parser.add_argument(
        "-r", "--recipe",
        required=True,
        help="Path to recipe JSON specification file."
    )
    viz_parser.add_argument(
        "-m", "--mode",
        choices=["terminal", "mermaid"],
        default="terminal",
        help="Visualization format: 'terminal' (default) or 'mermaid'."
    )

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """CLI execution entrypoint."""
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    try:
        if args.command == "run":
            pipeline = Pipeline.from_files(recipe_path=args.recipe, config_path=args.config)
            result = pipeline.run(max_workers=args.workers)
            print("\n" + result.summary())
            return 0 if result.success else 1

        elif args.command == "validate":
            pipeline = Pipeline.from_files(recipe_path=args.recipe, config_path=args.config)
            valid = pipeline.validate()
            if valid:
                print("\n[OK] Pipeline recipe, configuration, and DAG are valid.")
                return 0
            return 1

        elif args.command == "visualize":
            pipeline = Pipeline(recipe=args.recipe)
            chart = pipeline.visualize(mode=args.mode)
            print(chart)
            return 0

    except AtlasMLError as e:
        print(f"\n[ATLASML ERROR] {str(e)}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\n[UNEXPECTED ERROR] {type(e).__name__}: {str(e)}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
