from typing import Literal
from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph

from .schemas import AgentState
from .agents import researcher_node, analyst_node, writer_node


def route_analyst_decision(state: AgentState) -> Literal["researcher", "writer"]:
    """
    Decides whether to re-route back to researcher for more data
    or proceed to the writer agent.
    """
    status = state.get("status_flag")
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 3)

    if status == "DATA_INCOMPLETE" and retry_count < max_retries:
        return "researcher"
    return "writer"


def build_agent_graph() -> CompiledStateGraph:
    """
    Constructs and compiles the anti-hallucination LangGraph pipeline.
    """
    workflow = StateGraph(AgentState)

    # 1. Add Nodes
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("writer", writer_node)

    # 2. Add Flow Edges
    workflow.set_entry_point("researcher")
    workflow.add_edge("researcher", "analyst")

    workflow.add_conditional_edges(
        "analyst",
        route_analyst_decision,
        {
            "researcher": "researcher",
            "writer": "writer"
        }
    )

    workflow.add_edge("writer", END)

    return workflow.compile()
