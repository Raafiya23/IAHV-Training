from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class MathState(TypedDict):
    number1: int
    number2: int
    sum: int
    result: int

def add_numbers(ms:MathState):
    ans = ms['number1'] + ms['number2']
    return {
        "sum": ans
    }

def multiply_by_two(ms:MathState):
    print("multiplying by two")
    ans = ms['sum'] * 2
    return {
        "result": ans
    }

builder = StateGraph(MathState)

builder.add_node("add", add_numbers)
builder.add_node("multiply", multiply_by_two)

builder.add_edge(START, "add")
builder.add_edge("add", "multiply")
builder.add_edge("multiply", END)

mathgraph = builder.compile()

final_result = mathgraph.invoke(
    {
        "number1": 10,
        "number2": 20
    }
)

print(f'Result: {final_result}')
