"""Internal LangGraph router. Caller must pre-authorize all referenced resources.

HTTP routes do not invoke this router directly; business services authorize first.
Each branch executes its real subgraph and returns its output, not a placeholder.
"""
from langgraph.graph import StateGraph, START, END
from app.agents.state import OrchestratorState
from app.agents.routing import intent_route
from app.agents.nodes.classify_intent import classify_intent
from app.agents.graphs.assessment_graph import build_assessment_graph
from app.agents.graphs.tutor_graph import build_tutor_graph
from app.agents.graphs.learning_graph import build_learning_graph


def build_orchestrator():
    builder = StateGraph(OrchestratorState)
    workflows = {
        "assessment": build_assessment_graph(),
        "tutor": build_tutor_graph(),
        "learning": build_learning_graph(),
    }

    async def classify(state: OrchestratorState) -> dict:
        intent = state.get("intent")
        if not intent:
            intent = classify_intent(str(state.get("request", {}).get("message", "")))
        return {"intent": intent}

    def make_handler(name: str):
        async def handler(state: OrchestratorState) -> dict:
            request = state.get("request", {})
            result = await workflows[name].ainvoke(request, config={"recursion_limit": 16})
            return {"response": result}
        return handler

    builder.add_node("classify", classify)
    for name in workflows:
        builder.add_node(name, make_handler(name))
        builder.add_edge(name, END)
    builder.add_edge(START, "classify")
    builder.add_conditional_edges("classify", intent_route, {key: key for key in workflows})
    return builder.compile()
