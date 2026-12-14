from typing import TypedDict


class State(TypedDict):
    number1: int
    number2: int
    result: int


# Step 2 — Create a node

def add_numbers(state: State):
    print("Before Adding numbers")
    print(f'State: {state}')

    ans = state["number1"] + state["number2"]

    return {
        "result": ans
    }


# Step 3 — Create the graph

from langgraph.graph import StateGraph, START, END

graph_builder = StateGraph(State)

graph_builder.add_node("add", add_numbers)

graph_builder.add_edge(START, "add")
graph_builder.add_edge("add", END)

graph = graph_builder.compile()

# Step 4 — Run it

res = graph.invoke({
    "number1": 10,
    "number2": 20
})
print("After Adding numbers")
print(f'Response: {res}')

print(f'Answer: {res["result"]}')