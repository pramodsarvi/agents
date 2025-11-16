"""
Cost and Token Usage Tracker
Tracks API usage, tokens, and costs across all queries
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict


@dataclass
class QueryCost:
    """Cost information for a single query"""
    timestamp: str
    question: str
    total_tokens: int
    prompt_tokens: int
    completion_tokens: int
    successful_requests: int
    estimated_cost_usd: float
    model: str = "gpt-4"
    duration_seconds: float = 0.0


class CostTracker:
    """
    Track API costs and token usage across all queries
    Saves to JSON file for easy tracking
    """

    # OpenAI Pricing (as of 2024)
    # Update these if pricing changes
    PRICING = {
        "gpt-4": {
            "prompt": 0.03 / 1000,      # $0.03 per 1K prompt tokens
            "completion": 0.06 / 1000,  # $0.06 per 1K completion tokens
        },
        "gpt-4-turbo": {
            "prompt": 0.01 / 1000,      # $0.01 per 1K prompt tokens
            "completion": 0.03 / 1000,  # $0.03 per 1K completion tokens
        },
        "gpt-3.5-turbo": {
            "prompt": 0.0005 / 1000,    # $0.0005 per 1K prompt tokens
            "completion": 0.0015 / 1000, # $0.0015 per 1K completion tokens
        },
    }

    def __init__(self, log_file: str = "logs/cost_tracking.json"):
        """
        Initialize cost tracker

        Args:
            log_file: Path to JSON file for storing cost data
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

        # Load existing data or create new
        if self.log_file.exists():
            with open(self.log_file, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {
                "queries": [],
                "summary": {
                    "total_queries": 0,
                    "total_tokens": 0,
                    "total_cost_usd": 0.0,
                    "total_requests": 0,
                    "first_query": None,
                    "last_query": None
                }
            }

    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str = "gpt-4"
    ) -> float:
        """
        Calculate cost in USD based on token usage

        Args:
            prompt_tokens: Number of prompt tokens
            completion_tokens: Number of completion tokens
            model: Model name (gpt-4, gpt-4-turbo, gpt-3.5-turbo)

        Returns:
            Cost in USD
        """
        pricing = self.PRICING.get(model, self.PRICING["gpt-4"])

        prompt_cost = prompt_tokens * pricing["prompt"]
        completion_cost = completion_tokens * pricing["completion"]

        return prompt_cost + completion_cost

    def log_query(
        self,
        question: str,
        total_tokens: int,
        prompt_tokens: int,
        completion_tokens: int,
        successful_requests: int,
        model: str = "gpt-4",
        duration_seconds: float = 0.0
    ) -> QueryCost:
        """
        Log a query's cost and token usage

        Args:
            question: The user's question
            total_tokens: Total tokens used
            prompt_tokens: Prompt tokens
            completion_tokens: Completion tokens
            successful_requests: Number of API requests
            model: Model used
            duration_seconds: Query duration

        Returns:
            QueryCost object with logged information
        """
        # Calculate cost
        cost = self.calculate_cost(prompt_tokens, completion_tokens, model)

        # Create query record
        query_cost = QueryCost(
            timestamp=datetime.now().isoformat(),
            question=question,
            total_tokens=total_tokens,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            successful_requests=successful_requests,
            estimated_cost_usd=round(cost, 6),
            model=model,
            duration_seconds=round(duration_seconds, 2)
        )

        # Add to data
        self.data["queries"].append(asdict(query_cost))

        # Update summary
        summary = self.data["summary"]
        summary["total_queries"] += 1
        summary["total_tokens"] += total_tokens
        summary["total_cost_usd"] = round(
            summary["total_cost_usd"] + cost, 6
        )
        summary["total_requests"] += successful_requests

        if summary["first_query"] is None:
            summary["first_query"] = query_cost.timestamp
        summary["last_query"] = query_cost.timestamp

        # Save to file
        self.save()

        return query_cost

    def log_from_crew_metrics(
        self,
        question: str,
        usage_metrics: Any,
        model: str = "gpt-4",
        duration_seconds: float = 0.0
    ) -> QueryCost:
        """
        Log query from CrewAI UsageMetrics object

        Args:
            question: The user's question
            usage_metrics: CrewAI UsageMetrics object
            model: Model used
            duration_seconds: Query duration

        Returns:
            QueryCost object
        """
        return self.log_query(
            question=question,
            total_tokens=usage_metrics.total_tokens,
            prompt_tokens=usage_metrics.prompt_tokens,
            completion_tokens=usage_metrics.completion_tokens,
            successful_requests=usage_metrics.successful_requests,
            model=model,
            duration_seconds=duration_seconds
        )

    def save(self):
        """Save cost data to JSON file"""
        with open(self.log_file, 'w') as f:
            json.dump(self.data, f, indent=2)

    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics"""
        summary = self.data["summary"].copy()

        if summary["total_queries"] > 0:
            summary["avg_tokens_per_query"] = round(
                summary["total_tokens"] / summary["total_queries"], 2
            )
            summary["avg_cost_per_query"] = round(
                summary["total_cost_usd"] / summary["total_queries"], 6
            )
        else:
            summary["avg_tokens_per_query"] = 0
            summary["avg_cost_per_query"] = 0

        return summary

    def get_daily_summary(self) -> Dict[str, Dict[str, Any]]:
        """Get summary grouped by day"""
        daily = {}

        for query in self.data["queries"]:
            # Extract date from timestamp
            date = query["timestamp"].split("T")[0]

            if date not in daily:
                daily[date] = {
                    "queries": 0,
                    "total_tokens": 0,
                    "total_cost_usd": 0.0
                }

            daily[date]["queries"] += 1
            daily[date]["total_tokens"] += query["total_tokens"]
            daily[date]["total_cost_usd"] += query["estimated_cost_usd"]

        # Round costs
        for date in daily:
            daily[date]["total_cost_usd"] = round(
                daily[date]["total_cost_usd"], 6
            )

        return daily

    def get_recent_queries(self, limit: int = 10) -> list:
        """Get most recent queries"""
        queries = self.data["queries"]
        return queries[-limit:] if len(queries) > limit else queries

    def export_csv(self, output_file: str = "logs/cost_tracking.csv"):
        """Export cost data to CSV file"""
        import csv

        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', newline='') as f:
            if not self.data["queries"]:
                return

            fieldnames = list(self.data["queries"][0].keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(self.data["queries"])

    def print_summary(self):
        """Print a formatted summary"""
        summary = self.get_summary()

        print("=" * 70)
        print("API COST TRACKING SUMMARY")
        print("=" * 70)
        print(f"Total Queries:        {summary['total_queries']}")
        print(f"Total Tokens:         {summary['total_tokens']:,}")
        print(f"Total Cost:           ${summary['total_cost_usd']:.6f}")
        print(f"Total API Requests:   {summary['total_requests']}")
        print()
        print(f"Avg Tokens/Query:     {summary['avg_tokens_per_query']:.2f}")
        print(f"Avg Cost/Query:       ${summary['avg_cost_per_query']:.6f}")
        print()
        if summary.get('first_query'):
            print(f"First Query:          {summary['first_query']}")
        if summary.get('last_query'):
            print(f"Last Query:           {summary['last_query']}")
        print("=" * 70)


# Global cost tracker instance
cost_tracker = CostTracker()
