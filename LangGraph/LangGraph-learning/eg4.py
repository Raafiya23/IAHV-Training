from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver


# ==========================================================
# 1. Define the State
# ==========================================================

class ExpenseState(TypedDict):
    employee: str
    amount: int
    status: str
    message: str


# ==========================================================
# 2. Check the expense amount
# ==========================================================

def check_expense(state: ExpenseState):
    print("\n----------------------------------------")
    print("CHECKING EXPENSE")
    print("----------------------------------------")
    print("Employee :", state["employee"])
    print("Amount   :", f"₹{state['amount']}")

    # Amount <= 50,000 --> automatic approval
    if state["amount"] <= 50000:
        print("Amount is within auto-approval limit.")
        return {
            "status": "auto_approved",
            "message": "Expense automatically approved."
        }

    # Amount > 50,000 --> human approval required
    else:

        print("Amount exceeds auto-approval limit.")
        print("Human approval is required.")

        return {
            "status": "human_review",
            "message": "Waiting for human approval."
        }


# ==========================================================
# 3. Automatic approval node
# ==========================================================

def auto_approve(state: ExpenseState):

    print("\n----------------------------------------")
    print("AUTO APPROVAL")
    print("----------------------------------------")

    print(
        f"Expense of ₹{state['amount']} "
        f"for {state['employee']} has been automatically approved."
    )

    return {
        "status": "approved",
        "message": "Expense automatically approved."
    }


# ==========================================================
# 4. Human approval node
# ==========================================================

def human_approval(state: ExpenseState):

    print("\n----------------------------------------")
    print("HUMAN REVIEW REQUIRED")
    print("----------------------------------------")

    # Pause the graph and send approval request
    decision = interrupt(
        {
            "message": "Human approval required",
            "employee": state["employee"],
            "amount": state["amount"],
            "question": "Approve this expense? (yes/no)"
        }
    )

    # The graph resumes here after Command(resume=...)
    if decision.lower() == "yes":
        print("Human approved the expense.")
        return {
            "status": "approved",
            "message": "Expense approved by human."
        }
    else:
        print("Human rejected the expense.")
        return {
            "status": "rejected",
            "message": "Expense rejected by human."
        }


# ==========================================================
# 5. Route to the correct node
# ==========================================================

def route_expense(state: ExpenseState):
    if state["status"] == "human_review":
        return "H"
    return "A"


# ==========================================================
# 6. Final node
# ==========================================================

def complete_expense(state: ExpenseState):
    print("\n----------------------------------------")
    print("PROCESS COMPLETED")
    print("----------------------------------------")

    if state["status"] == "approved":
        print(
            f"Payment can now be processed for "
            f"{state['employee']}."
        )

    elif state["status"] == "rejected":
        print(
            f"Payment will NOT be processed "
            f"for {state['employee']}."
        )

    print("Final Status:", state["status"])
    return {}


# ==========================================================
# 7. Build the LangGraph
# ==========================================================

builder = StateGraph(ExpenseState)

builder.add_node("check", check_expense)
builder.add_node("auto_approve", auto_approve)
builder.add_node("human_approval", human_approval)
builder.add_node("complete", complete_expense)


# START -> Check
builder.add_edge(START, "check")


# Conditional routing
builder.add_conditional_edges(
    "check",
    route_expense,
    {
        "A": "auto_approve",
        "H": "human_approval"
    }
)


# Both paths go to completion
builder.add_edge("auto_approve", "complete")
builder.add_edge("human_approval", "complete")

builder.add_edge("complete", END)


# ==========================================================
# 8. Add Checkpointer
# ==========================================================

checkpointer = InMemorySaver()

graph = builder.compile(
    checkpointer=checkpointer
)


# ==========================================================
# 9. Function to process an expense
# ==========================================================

def process_expense(employee, amount, thread_id):

    print("\n\n========================================")
    print("STARTING EXPENSE PROCESS")
    print("========================================")

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    initial_state = {
        "employee": employee,
        "amount": amount,
        "status": "pending",
        "message": ""
    }

    result = graph.invoke(
        initial_state,
        config=config
    )

    # ------------------------------------------------------
    # Check whether the graph paused for human approval
    # ------------------------------------------------------

    if "__interrupt__" in result:

        interrupt_data = result["__interrupt__"][0]

        print("\n")
        print("******** HUMAN ACTION REQUIRED ********")
        print()

        print("Message :", interrupt_data.value["message"])
        print("Employee:", interrupt_data.value["employee"])
        print("Amount  :", f"₹{interrupt_data.value['amount']}")
        print("Question:", interrupt_data.value["question"])

        return config

    else:

        print("\nFinal Result:")
        print(result)

        return None


# ==========================================================
# 10. TEST CASE 1
#     Automatic approval
# ==========================================================

config1 = process_expense(
    employee="Chandler",
    amount=35000,
    thread_id="expense-001"
)


# ==========================================================
# 11. TEST CASE 2
#     Human approval required
# ==========================================================

config2 = process_expense(
    employee="Monica",
    amount=85000,
    thread_id="expense-002"
)


# ==========================================================
# 12. Human decision for Expense 2
# ==========================================================

if config2:

    print("\n========================================")
    print("HUMAN ENTERS DECISION")
    print("========================================")

    human_decision = input(
        "Approve expense? Enter yes or no: "
    ).strip().lower()

    final_result = graph.invoke(
        Command(resume=human_decision),
        config=config2
    )

    print("\n========================================")
    print("FINAL GRAPH STATE")
    print("========================================")

    print(final_result)