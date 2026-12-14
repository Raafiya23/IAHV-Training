from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_ollama import ChatOllama


# Define a tool for the agent
@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers and return the result."""
    result = a * b
    print(f"\nCalculator tool executed: {a} * {b} = {result}")
    return result


# Connect to the local LLM
model = ChatOllama(
    model="qwen3.5:4b",
    temperature=0
)


# Create the AI agent
agent = create_agent(
    model=model,
    tools=[multiply],
    system_prompt=(
        "You are a helpful math assistant. "
        "When the user asks a multiplication question, "
        "use the multiply tool to calculate the answer. "
        "Use the tool result in your final response."
    )
)


# Ask a question
response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "What is 25 multiplied by 8?"
        }
    ]
})


# Display the answer
print("\nAI Agent's final answer:")
print(response["messages"][-1].content)