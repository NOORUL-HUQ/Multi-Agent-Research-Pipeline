import os
import sys
import argparse
from dotenv import load_dotenv

# Ensure UTF-8 output encoding for Unicode/emojis on Windows consoles
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding and sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Ensure parent directory is in sys.path for direct execution
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

load_dotenv()

try:
    from agent_pipeline.graph import build_agent_graph
except ImportError:
    from graph import build_agent_graph


def run_pipeline(query: str, max_retries: int = 3):
    print("=" * 70)
    print(f"🚀 INITIALIZING ANTI-GRAVITY AGENT PIPELINE")
    print(f"Query: {query}")
    print("=" * 70)

    app = build_agent_graph()

    initial_state = {
        "query": query,
        "research_data": [],
        "analysis_notes": [],
        "missing_data_reasons": None,
        "status_flag": None,
        "retry_count": 0,
        "max_retries": max_retries,
        "final_report": ""
    }

    # Stream graph updates step-by-step
    for event in app.stream(initial_state):
        for node_name, state_update in event.items():
            print(f"\n[NODE COMPLETED: {node_name.upper()}]")
            
            if node_name == "researcher":
                facts_count = len(state_update.get("research_data", []))
                print(f"  • Total Facts Extracted: {facts_count}")
                for idx, item in enumerate(state_update.get("research_data", [])[-3:], 1):
                    print(f"    - Fact: {item.get('fact')[:80]}...")
                    print(f"      Source: {item.get('source_url')}")

            elif node_name == "analyst":
                status = state_update.get("status_flag")
                print(f"  • Analyst Decision: {status}")
                if status == "DATA_INCOMPLETE":
                    print(f"  • Missing Reasons: {state_update.get('missing_data_reasons')}")
                else:
                    print(f"  • Analysis Notes Generated: {len(state_update.get('analysis_notes', []))}")
                    for note in state_update.get("analysis_notes", []):
                        print(f"    - {note}")

            elif node_name == "writer":
                print("\n" + "=" * 70)
                print("📄 FINAL DELIVERABLE REPORT:")
                print("=" * 70)
                print(state_update.get("final_report"))
                print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Anti-Gravity Multi-Agent Research Pipeline")
    parser.add_argument("query", nargs="?", default="What are the primary factors driving the stock market movements today?")

    parser.add_argument("--retries", type=int, default=3, help="Max retry limit for incomplete data")
    args = parser.parse_args()

    run_pipeline(args.query, args.retries)
