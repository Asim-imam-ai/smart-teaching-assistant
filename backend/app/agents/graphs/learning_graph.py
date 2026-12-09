from langgraph.graph import StateGraph, START, END
from app.agents.state import LearningState
from app.learning.recommendation_engine import recommend

def _plan(state: LearningState) -> dict:
    rec = recommend(state.get("progress", []))
    return {"recommendations": rec,
            "summary": "Prioritize the listed topics for your next revision session." if rec
                       else "Complete more graded questions to obtain useful revision suggestions."}

def build_learning_graph():
    builder = StateGraph(LearningState)
    builder.add_node("plan", _plan)
    builder.add_edge(START, "plan")
    builder.add_edge("plan", END)
    return builder.compile()
