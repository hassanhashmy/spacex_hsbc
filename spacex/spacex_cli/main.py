import logging
import sys

from spacex_cli.actions import action_report, action_payloads, action_launchpads
from spacex_cli.cli import parse_args
from spacex_cli.data_loader import get_launch_data
from spacex_cli.errors import ApiError
from spacex_cli.filters import filter_launches_for_year
from spacex_cli.logging_utils import setup_logging


def main() -> int:
    try:
        args = parse_args()
        setup_logging(args.verbose)

        data = get_launch_data(args.cache, args.refresh)
        filtered = filter_launches_for_year(data)

        if args.action == "report":
            action_report(filtered)
        elif args.action == "payloads":
            action_payloads(filtered)
        elif args.action == "launchpads":
            action_launchpads(filtered)

        return 0

    except ApiError as exc:
        logging.error(str(exc))
        return 1
    except Exception as exc:
        logging.error(f"Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
