"""
Evaluation runner: runs all dataset cases through the agent and scores them.
"""
import asyncio
import json
from datetime import datetime
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from src.llm import get_eval_llm, llm
from src.memory.session import Session
from src.mcp.client import create_mcp_client
from src.mcp.news_tools import get_news_tools
from src.mcp.weather_tools import get_weather_tools
from src.graph.orchestrator import build_graph
from evaluation.metrics import score_response

DATASET_PATH = Path(__file__).parent / "dataset.json"
REPORT_PATH = Path(__file__).parent.parent / "results" / "evaluation_report.md"
PASS_THRESHOLD = 3


async def run_evaluation() -> None:
    dataset = json.loads(DATASET_PATH.read_text())
    eval_llm = get_eval_llm()
    results = []

    mcp_client = create_mcp_client()
    all_tools = await mcp_client.get_tools()
    weather_tools = get_weather_tools(all_tools)
    news_tools = get_news_tools(all_tools)

    for case in dataset:
        print(f"  [{case['id']}] {case['query'][:60]}...")
        session = Session()
        checkpointer = MemorySaver()
        graph = build_graph(
            llm=llm,
            weather_tools=weather_tools,
            news_tools=news_tools,
            checkpointer=checkpointer,
        )
        try:
            result = await graph.ainvoke(
                {"messages": [HumanMessage(content=case["query"])]},
                config=session.get_config(),
            )
            response = result.get("final_response", "")
        except Exception as exc:
            response = f"ERROR: {exc}"

        score = await score_response(
            eval_llm=eval_llm,
            category=case["category"],
            query=case["query"],
            expected_behavior=case["expected_behavior"],
            actual_response=response,
        )

        results.append({
            "id": case["id"],
            "category": case["category"],
            "query": case["query"],
            "response": response,
            "score": score,
            "pass": score >= PASS_THRESHOLD,
        })
        print(f"    score={score}/5 {'PASS' if score >= PASS_THRESHOLD else 'FAIL'}")

    _write_report(results)
    print(f"\nReport saved to {REPORT_PATH}")


def _write_report(results: list[dict]) -> None:
    total = len(results)
    passed = sum(1 for r in results if r["pass"])
    avg_score = sum(r["score"] for r in results) / total if total else 0
    run_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "# Evaluation Report",
        "",
        f"**Run date:** {run_time}",
        f"**Total cases:** {total}",
        f"**Pass rate:** {passed}/{total} ({100 * passed // total}%)",
        f"**Average score:** {avg_score:.2f}/5",
        f"**Pass threshold:** {PASS_THRESHOLD}/5",
        "",
        "## Results",
        "",
        "| ID | Category | Score | Pass | Query |",
        "|----|----------|-------|------|-------|",
    ]

    for r in results:
        passed_str = "✓" if r["pass"] else "✗"
        query_short = r["query"][:60] + ("..." if len(r["query"]) > 60 else "")
        lines.append(f"| {r['id']} | {r['category']} | {r['score']}/5 | {passed_str} | {query_short} |")

    lines += [
        "",
        "## Detailed Responses",
        "",
    ]
    for r in results:
        lines += [
            f"### {r['id']} — {r['category']} (score {r['score']}/5)",
            f"**Query:** {r['query']}",
            "",
            f"**Response:**",
            r["response"],
            "",
        ]

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines))
