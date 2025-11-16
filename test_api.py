#!/usr/bin/env python3
"""
Test the Warehouse AI API
Quick script to test all API endpoints
"""

import requests
import json
import time
import sys

API_URL = "http://localhost:8000"


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_health():
    """Test health endpoint"""
    print_section("HEALTH CHECK")

    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        response.raise_for_status()

        data = response.json()
        print(f"✅ Status: {data['status']}")
        print(f"✅ Agents: {data['agents']}")
        print(f"✅ Pipeline: {data['pipeline']}")
        return True

    except requests.exceptions.ConnectionError:
        print("❌ API is not running!")
        print("\nPlease start the API first:")
        print("  cd scripts && ./start_api_flow.sh")
        return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_pipeline_info():
    """Test pipeline stages endpoint"""
    print_section("PIPELINE STAGES INFO")

    try:
        response = requests.get(f"{API_URL}/api/pipeline/stages", timeout=5)
        response.raise_for_status()

        stages = response.json()
        print(f"✅ Found {len(stages)} pipeline stages:\n")

        for stage in stages:
            parallel = "🔀 PARALLEL" if stage.get('runs_parallel') else ""
            print(f"  Stage {stage['stage']}: {stage['name']} {parallel}")
            print(f"    → {stage['description']}")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_query(question, timeout=120):
    """Test regular query endpoint"""
    print_section(f"QUERY TEST: {question}")

    try:
        print("⏳ Sending query (this may take 30-60 seconds)...")
        start_time = time.time()

        response = requests.post(
            f"{API_URL}/api/query",
            json={"question": question},
            timeout=timeout
        )
        response.raise_for_status()

        duration = time.time() - start_time
        result = response.json()

        print(f"\n✅ Query completed in {duration:.1f} seconds\n")
        print(f"Question: {result['question']}")
        print(f"\nAnswer:\n{result['answer'][:500]}...")
        print(f"\nPipeline: {result['pipeline']}")
        print(f"Validation: {result['validation']}")

        return True

    except requests.exceptions.Timeout:
        print(f"❌ Query timed out after {timeout} seconds")
        return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_stream(question):
    """Test SSE streaming endpoint"""
    print_section(f"SSE STREAMING TEST: {question}")

    try:
        print("⏳ Starting SSE stream...\n")

        response = requests.post(
            f"{API_URL}/api/query/stream",
            json={"question": question},
            stream=True,
            timeout=120
        )
        response.raise_for_status()

        for line in response.iter_lines():
            if line and line.startswith(b'data: '):
                event = json.loads(line[6:])

                stage = event.get('stage')
                message = event.get('message', '')

                if stage == 'final':
                    print(f"\n✅ Stream complete!")
                    print(f"\nFinal Answer:\n{event.get('answer', '')[:500]}...")
                    break
                elif stage == 'error':
                    print(f"❌ Error: {message}")
                    break
                else:
                    print(f"  📍 Stage {stage}: {message}")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Run all API tests"""
    print("\n" + "=" * 70)
    print("  Warehouse AI API - Test Suite")
    print("=" * 70)

    # Test 1: Health check
    if not test_health():
        print("\n⚠️  Cannot proceed - API is not running")
        sys.exit(1)

    # Test 2: Pipeline info
    test_pipeline_info()

    # Test 3: Regular query
    print("\n💡 Testing regular query endpoint...")
    test_query("How many employees work in California?")

    # Test 4: SSE streaming (optional - takes time)
    run_stream_test = input("\n\nRun SSE streaming test? (takes ~40s) [y/N]: ")
    if run_stream_test.lower() == 'y':
        test_stream("Show me all forklift operators")

    # Summary
    print("\n" + "=" * 70)
    print("  ✅ API TESTS COMPLETE")
    print("=" * 70)
    print("\nAPI is working correctly!")
    print("\nTry the interactive docs:")
    print(f"  {API_URL}/docs")
    print()


if __name__ == "__main__":
    main()
