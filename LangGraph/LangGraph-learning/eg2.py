from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class StudentState(TypedDict):
    name: str
    mark: int
    status: str

def check_marks(student: StudentState):
    if student['mark'] < 50:
        return {"status": 'fail'}
    elif student['mark'] >= 50:
        return {"status": 'pass'}

def student_pass(student: StudentState):
    if student['status'] == 'pass':
        print(f'Student {student['name']} passed')

def student_fail(student: StudentState):
    if student['status'] == 'fail':
        print(f'Student {student['name']} failed')

def route_student(state: StudentState):
    if state['status'] == 'pass':
        return "yes"
    return "no"

builder = StateGraph(StudentState)

builder.add_node("check", check_marks)
builder.add_node("pass", student_pass)
builder.add_node("fail", student_fail)

builder.add_edge(START, "check")
builder.add_conditional_edges(
    "check",
    route_student,
    {
        "yes": "pass",
        "no": "fail"
    }
)

builder.add_edge("pass", END)
builder.add_edge("fail", END)

student_graph = builder.compile()

count = int(input("How many students?"))
for i in range(count):
    student_result = student_graph.invoke(
        {
            "name": input('Name: '),
            "mark": int(input('Mark: '))
        }
    )

    print(student_result)