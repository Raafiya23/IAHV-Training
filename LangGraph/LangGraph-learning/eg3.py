from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class AgentState(TypedDict):
    question: str
    category: str
    answer: str

def classify_question(state: AgentState):

    question = state["question"].lower()

    if any(word in question for word in [
        "add", "subtract", "multiply", "divide"
    ]):
        category = "math"
    else:
        category = "general"

    print("Question:", state["question"])
    print("Category:", category)

    return {
        "category": category
    }


# Node 2: math handler
def math_handler(state: AgentState):

    # Very simple demo
    if "add" in state["question"].lower():
        answer = "This is a mathematical addition question."

    elif "multiply" in state["question"].lower():
        answer = "This is a mathematical multiplication question."

    else:
        answer = "Mathematical operation detected."

    return {
        "answer": answer
    }


# Node 3: general handler
def general_handler(state: AgentState):

    return {
        "answer": "This is a general knowledge question."
    }


# Decide next node
def route_question(state: AgentState):

    if state["category"] == "math":
        return "M"

    return "G"

builder = StateGraph(AgentState)

builder.add_node("classifier", classify_question)
builder.add_node("math", math_handler)
builder.add_node("general", general_handler)

builder.add_edge(START, "classifier")

builder.add_conditional_edges(
    "classifier",
    route_question,
    {
        "M": "math",
        "G": "general"
    }
)

builder.add_edge("math", END)
builder.add_edge("general", END)

graph = builder.compile()


# Test
questions = [
    "Add two numbers",
    "What is artificial intelligence?"
]

for question in questions:
    print("\n----------------------")
    result = graph.invoke({
        "question": question
    })
    print("Answer:", result["answer"])