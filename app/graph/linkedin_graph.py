# from typing import TypedDict, List, Dict, Any
# from langgraph.graph import StateGraph, START, END
# from app.tools.tools import run_agent

# class LinkedInState(TypedDict):
#     section: str
#     text: str
#     required_keywords: List[str]
#     use_tools: bool
#     messages: List[Dict[str, Any]]

# def linkedin_agent_node(state: LinkedInState) -> LinkedInState:
#     section = state["section"]
#     text = state["text"]
#     required_keywords = state.get("required_keywords", [])

#     result = run_agent(section, text, required_keywords)

#     if "messages" not in state:
#         state["messages"] = []
#     state["messages"].append({section: result})

#     return state

# builder = StateGraph(LinkedInState)
# builder.add_node("linkedin_agent", linkedin_agent_node)

# # Graph flow
# builder.add_edge(START, "linkedin_agent")
# builder.add_edge("linkedin_agent", END)

# linkedin_graph = builder.compile()
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from app.tools.tools import run_agent

class LinkedInState(TypedDict):
    section: str
    text: str
    required_keywords: List[str]
    use_tools: bool
    messages: List[Dict[str, Any]]

def linkedin_agent_node(state: LinkedInState) -> LinkedInState:
    section = state["section"]
    text = state["text"]
    required_keywords = state.get("required_keywords", [])

    # Call your agent function
    result = run_agent(section, text, required_keywords)

    # Standardize message format
    state.setdefault("messages", [])
    state["messages"].append({
        "role": "agent",
        "section": section,
        "content": result
    })

    return state

# Build the graph
builder = StateGraph(LinkedInState)
builder.add_node("linkedin_agent", linkedin_agent_node)

# Graph flow
builder.add_edge(START, "linkedin_agent")
builder.add_edge("linkedin_agent", END)

linkedin_graph = builder.compile()
