"""Async LangGraph wrapper reusing Phase 2 validated question generation."""
from langgraph.graph import StateGraph, START, END
from app.agents.state import AssessmentState
from app.agents.nodes.normalize_topics import normalize_topics
from app.agents.nodes.plan_assessment import plan_assessment
from app.agents.nodes.retrieve_context import retrieve_context
from app.agents.nodes.generate_questions import generate_questions
from app.agents.nodes.verify_questions import verify_questions
from app.agents.nodes.repair_questions import repair_questions
from app.agents.nodes.finalize import finalize, failed
from app.agents.routing import assessment_after_verify

def build_assessment_graph():
    builder = StateGraph(AssessmentState)
    for name, node in (("normalize", normalize_topics), ("plan", plan_assessment),
                       ("retrieve", retrieve_context), ("generate", generate_questions),
                       ("verify", verify_questions), ("repair", repair_questions),
                       ("finalize", finalize), ("failed", failed)):
        builder.add_node(name, node)
    builder.add_edge(START, "normalize")
    builder.add_edge("normalize", "plan")
    builder.add_edge("plan", "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", "verify")
    builder.add_conditional_edges("verify", assessment_after_verify,
                                  {"finalize": "finalize", "repair": "repair", "failed": "failed"})
    builder.add_edge("repair", "verify")
    builder.add_edge("finalize", END)
    builder.add_edge("failed", END)
    return builder.compile()
