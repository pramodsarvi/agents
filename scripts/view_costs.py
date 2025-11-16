#!/usr/bin/env python
"""
View Cost Tracking Reports
Display API usage statistics and cost summaries
"""

import sys
import argparse
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.cost_tracker import CostTracker


def print_header(text: str):
    """Print a formatted header"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)


def show_summary(tracker: CostTracker):
    """Show overall summary"""
    tracker.print_summary()


def show_recent(tracker: CostTracker, limit: int = 10):
    """Show recent queries"""
    print_header(f"RECENT QUERIES (Last {limit})")

    queries = tracker.get_recent_queries(limit)

    if not queries:
        print("No queries logged yet.")
        return

    for i, query in enumerate(reversed(queries), 1):
        print(f"\n{i}. {query['timestamp']}")
        print(f"   Question: {query['question'][:60]}...")
        print(f"   Tokens: {query['total_tokens']:,} "
              f"(prompt: {query['prompt_tokens']:,}, "
              f"completion: {query['completion_tokens']:,})")
        print(f"   Cost: ${query['estimated_cost_usd']:.6f}")
        print(f"   Duration: {query['duration_seconds']:.2f}s")
        print(f"   Requests: {query['successful_requests']}")

    print()


def show_daily(tracker: CostTracker):
    """Show daily summary"""
    print_header("DAILY SUMMARY")

    daily = tracker.get_daily_summary()

    if not daily:
        print("No queries logged yet.")
        return

    # Sort by date
    sorted_days = sorted(daily.items())

    print(f"\n{'Date':<15} {'Queries':<10} {'Tokens':<15} {'Cost (USD)':<15}")
    print("-" * 60)

    for date, stats in sorted_days:
        print(f"{date:<15} "
              f"{stats['queries']:<10} "
              f"{stats['total_tokens']:<15,} "
              f"${stats['total_cost_usd']:<14.6f}")

    print()


def show_details(tracker: CostTracker):
    """Show all query details"""
    print_header("ALL QUERIES - DETAILED VIEW")

    queries = tracker.data["queries"]

    if not queries:
        print("No queries logged yet.")
        return

    for i, query in enumerate(queries, 1):
        print(f"\n{i}. {query['timestamp']}")
        print(f"   Question: {query['question']}")
        print(f"   Model: {query['model']}")
        print(f"   Tokens: {query['total_tokens']:,} "
              f"(prompt: {query['prompt_tokens']:,}, "
              f"completion: {query['completion_tokens']:,})")
        print(f"   Cost: ${query['estimated_cost_usd']:.6f}")
        print(f"   Duration: {query['duration_seconds']:.2f}s")
        print(f"   API Requests: {query['successful_requests']}")

    print()


def export_data(tracker: CostTracker, output_file: str):
    """Export data to CSV"""
    tracker.export_csv(output_file)
    print(f"✅ Cost data exported to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="View API cost tracking reports",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Show summary
  python scripts/view_costs.py

  # Show recent 20 queries
  python scripts/view_costs.py --recent 20

  # Show daily breakdown
  python scripts/view_costs.py --daily

  # Show all details
  python scripts/view_costs.py --details

  # Export to CSV
  python scripts/view_costs.py --export costs.csv

  # Use custom log file
  python scripts/view_costs.py --log-file custom_logs/costs.json
        """
    )

    parser.add_argument(
        '--log-file',
        default='logs/cost_tracking.json',
        help='Path to cost tracking JSON file (default: logs/cost_tracking.json)'
    )

    parser.add_argument(
        '--recent',
        type=int,
        metavar='N',
        help='Show N most recent queries'
    )

    parser.add_argument(
        '--daily',
        action='store_true',
        help='Show daily cost summary'
    )

    parser.add_argument(
        '--details',
        action='store_true',
        help='Show detailed view of all queries'
    )

    parser.add_argument(
        '--export',
        metavar='FILE',
        help='Export data to CSV file'
    )

    args = parser.parse_args()

    # Create tracker
    tracker = CostTracker(log_file=args.log_file)

    # Check if log file has data
    if not tracker.data["queries"]:
        print("\n⚠️  No cost data found yet.")
        print(f"   Log file: {args.log_file}")
        print("\nRun queries with cost tracking enabled to see data here.")
        return

    # Show requested view
    if args.recent:
        show_recent(tracker, args.recent)
    elif args.daily:
        show_daily(tracker)
    elif args.details:
        show_details(tracker)
    elif args.export:
        export_data(tracker, args.export)
    else:
        # Default: show summary
        show_summary(tracker)
        print("\nTip: Use --help to see all available options")


if __name__ == "__main__":
    main()
