from typing import List, Dict, Any


def action_report(launches: List[Dict[str, Any]]) -> None:
    """Display launch statistics including total, successes, failures, and success ratio."""

    total_launches = len(launches)
    successful_launches = sum(1 for launch in launches if launch.get("success") is True)
    failed_launches = sum(1 for launch in launches if launch.get("success") is False)
    launches_with_known_outcome = successful_launches + failed_launches

    success_ratio_percentage = 0
    if launches_with_known_outcome > 0:
        success_ratio_percentage = (successful_launches / launches_with_known_outcome) * 100

    print(
        f"Total: {total_launches} | Successful: {successful_launches} | Failed: {failed_launches} | Success ratio: {success_ratio_percentage:.0f}%")


def action_payloads(launches: List[Dict[str, Any]]) -> None:
    """Display average number of payloads per launch."""

    average_payloads = 0.0

    if launches:
        total_payloads = 0

        for launch in launches:
            launch_payloads = launch.get("payloads") or []
            total_payloads += len(launch_payloads)

        average_payloads = total_payloads / len(launches)

    print(f"Average payloads per launch: {average_payloads:.2f}")


def action_launchpads(launches: List[Dict[str, Any]]) -> None:
    """Display launch counts grouped by launchpad, sorted by frequency."""

    launchpad_counts: Dict[str, int] = {}

    for launch in launches:
        launchpad_id = launch.get("launchpad") or "unknown"
        launchpad_counts[launchpad_id] = launchpad_counts.get(launchpad_id, 0) + 1

    sorted_launchpads = sorted(launchpad_counts.items(), key=lambda item: -item[1])

    for launchpad_id, launch_count in sorted_launchpads:
        print(f"{launchpad_id} — {launch_count}")
