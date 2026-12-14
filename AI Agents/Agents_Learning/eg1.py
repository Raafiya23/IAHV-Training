# Tool 1
def calculator():
    return 25 * 8


# Tool 2
def knowledge_base():
    return "Python is a programming language."


# Agent
def ai_agent(question):
    question = question.lower()
    # Decide which tool to use
    if "multiply" in question:
        result = calculator()
    elif "python" in question:
        result = knowledge_base()
    else:
        result = "I don't know which tool to use."
    return result

#USER QUERY
# print(ai_agent("Multiply 25 by 8"))
# print(ai_agent("What is Python?"))

print(ai_agent(input("User Query: ")))