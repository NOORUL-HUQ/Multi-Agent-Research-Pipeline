import json
from typing import Dict, Any, List
from langchain_core.messages import SystemMessage, HumanMessage

from .schemas import AgentState, ResearcherOutput, AnalystOutput, ResearchItem
from .prompts import RESEARCHER_PROMPT, ANALYST_PROMPT, WRITER_PROMPT
from .tools import execute_search, scrape_url
from .config import get_llm


def researcher_node(state: AgentState) -> Dict[str, Any]:
    """
    Researcher Agent Node:
    Extracts raw factual data and URLs into the research_data state array.
    """
    llm = get_llm(temperature=0.0)
    query = state["query"]
    existing_data = state.get("research_data", [])
    missing_reasons = state.get("missing_data_reasons")
    retry_count = state.get("retry_count", 0)

    # 1. Gather raw context from search tools
    search_prompt = query
    if missing_reasons and retry_count > 0:
        search_prompt = f"{query} {missing_reasons}"

    search_results = execute_search(search_prompt, max_results=5)
    
    # 2. Extract facts via structured LLM invocation
    raw_context = "\n\n".join([
        f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['snippet']}"
        for r in search_results
    ])

    user_message_content = f"""Target User Query: {query}
Missing Context Needed (if any): {missing_reasons or 'None'}

Tool Retrieved Web Results:
{raw_context if raw_context.strip() else 'No web results returned by tool.'}

Existing Facts Collected:
{json.dumps(existing_data, indent=2)}

Extract all new verifiable facts, figures, and direct source URLs."""

    messages = [
        SystemMessage(content=RESEARCHER_PROMPT),
        HumanMessage(content=user_message_content)
    ]

    structured_llm = llm.with_structured_output(ResearcherOutput)
    extracted: ResearcherOutput = structured_llm.invoke(messages)

    # Combine extracted facts avoiding duplicates
    updated_data = list(existing_data)
    seen_facts = {item.get("fact") for item in updated_data}

    for new_item in extracted.items:
        if new_item.fact not in seen_facts:
            updated_data.append(new_item.model_dump())
            seen_facts.add(new_item.fact)

    return {
        "research_data": updated_data,
        "retry_count": retry_count + 1,
        "missing_data_reasons": None  # Reset after re-researching
    }


def analyst_node(state: AgentState) -> Dict[str, Any]:
    """
    Analyst Agent Node:
    Synthesizes facts, cross-references sources, and flags DATA_INCOMPLETE if needed.
    """
    llm = get_llm(temperature=0.0)
    query = state["query"]
    research_data = state.get("research_data", [])

    user_message_content = f"""User Query: {query}

Raw Facts in research_data:
{json.dumps(research_data, indent=2)}

Cross-reference these facts, identify conflicting information, and synthesize key trends.
If the data is insufficient to answer the query accurately, set status_flag to 'DATA_INCOMPLETE' and specify missing_data_reasons.
Otherwise, set status_flag to 'DATA_COMPLETE' and populate analysis_notes."""

    messages = [
        SystemMessage(content=ANALYST_PROMPT),
        HumanMessage(content=user_message_content)
    ]

    structured_llm = llm.with_structured_output(AnalystOutput)
    analyst_result: AnalystOutput = structured_llm.invoke(messages)

    return {
        "status_flag": analyst_result.status_flag,
        "analysis_notes": analyst_result.analysis_notes,
        "missing_data_reasons": analyst_result.missing_data_reasons
    }


def writer_node(state: AgentState) -> Dict[str, Any]:
    """
    Writer Agent Node:
    Formulates a comprehensive markdown report strictly grounded in analysis_notes.
    """
    llm = get_llm(temperature=0.2)
    query = state["query"]
    analysis_notes = state.get("analysis_notes", [])
    research_data = state.get("research_data", [])

    notes_formatted = "\n".join([f"- {note}" for note in analysis_notes])
    sources_formatted = "\n".join([
        f"- [{item.get('fact')}]({item.get('source_url')})" 
        for item in research_data if item.get("source_url")
    ])

    user_message_content = f"""Original Query: {query}

Synthesized Analysis Notes:
{notes_formatted}

Source References:
{sources_formatted}

Write the authoritative technical report now."""

    messages = [
        SystemMessage(content=WRITER_PROMPT),
        HumanMessage(content=user_message_content)
    ]

    response = llm.invoke(messages)
    return {
        "final_report": response.content
    }
