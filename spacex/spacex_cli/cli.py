import argparse

from spacex_cli.config import DEFAULT_CACHE


def parse_args() -> argparse.Namespace:
    """Parse and return command-line arguments for the SpaceX Launch Report Tool."""

    argument_parser = argparse.ArgumentParser(description="SpaceX Launch Report Tool")

    argument_parser.add_argument(
        "--action",
        required=True,
        choices=["report", "payloads", "launchpads"],
        help="Which report to generate"
    )

    argument_parser.add_argument(
        "--cache",
        default=DEFAULT_CACHE,
        help=f"Cache file path (default: {DEFAULT_CACHE})"
    )

    argument_parser.add_argument(
        "--refresh",
        action="store_true",
        help="Ignore cache and fetch new data"
    )

    argument_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )

    parsed_arguments = argument_parser.parse_args()

    return parsed_arguments
