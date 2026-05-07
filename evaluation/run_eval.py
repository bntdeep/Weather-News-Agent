"""
CLI entry point for evaluation: python -m evaluation.run_eval
"""
import asyncio

from evaluation.runner import run_evaluation

if __name__ == "__main__":
    print("Starting evaluation run...")
    asyncio.run(run_evaluation())
    print("Done.")
