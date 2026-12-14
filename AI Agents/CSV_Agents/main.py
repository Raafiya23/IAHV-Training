import os
import json
import pandas as pd

from dotenv import load_dotenv
from typing import Literal

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain.agents import create_agent

from langgraph.checkpoint.memory import InMemorySaver


# --------------------------------------------------
# 1. Load Environment Variables
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError(
        "GOOGLE_API_KEY not found. Please configure it in .env"
    )


# --------------------------------------------------
# 2. Configure CSV File
# --------------------------------------------------

CSV_FILE = os.getenv("CSV_FILE", "sales_data.csv")

if not os.path.exists(CSV_FILE):
    raise FileNotFoundError(
        f"CSV file not found: {CSV_FILE}"
    )

# Read CSV using Pandas
df = pd.read_csv(CSV_FILE)

print("CSV file loaded successfully!")
print("Rows:", len(df))
print("Columns:", list(df.columns))

# --------------------------------------------------
# 3. Initialize Gemini LLM
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
    google_api_key=api_key,
    temperature=0
)

# --------------------------------------------------
# 4. TOOL 1: CSV Summary
# --------------------------------------------------

@tool
def get_csv_summary() -> str:
    """
    Get an overview of the loaded CSV file.
	"""

    summary = {
        "file_name": CSV_FILE,
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "columns": list(df.columns),
        "data_types": {
            col: str(dtype)
            for col, dtype in df.dtypes.items()
        },
        "missing_values": {
            col: int(count)
            for col, count in df.isnull().sum().items()
        },
        "numeric_statistics": df.describe(
            include="number"
        ).to_dict(),
        "sample_records": df.head(5).to_dict(
            orient="records"
        )
    }

    return json.dumps(
        summary,
        indent=4,
        default=str
    )


# --------------------------------------------------
# 5. TOOL 2: CSV Analysis
# --------------------------------------------------

@tool
def analyze_csv(
    operation: Literal[
        "sum",
        "mean",
        "max",
        "min",
        "count",
        "value_counts",
        "top_rows",
        "group_sum"
    ],
    column: str,
    group_by: str = "",
    filter_column: str = "",
    filter_value: str = "",
    top_n: int = 5
) -> str:
    """
    Perform analysis on the loaded CSV data.
    """

    # Validate column names
    if column != "*" and column not in df.columns:
        return f"Error: Column '{column}' does not exist."

    if group_by and group_by not in df.columns:
        return f"Error: Group column '{group_by}' does not exist."

    # Create a working copy
    data = df.copy()

    # Apply optional filter
    if filter_column:

        if filter_column not in data.columns:
            return f"Error: Filter column '{filter_column}' does not exist."

        data = data[
            data[filter_column]
            .astype(str)
            .str.contains(
                str(filter_value),
                case=False,
                na=False,
                regex=False
            )
        ]

    # Perform requested operation
    if operation == "count":

        if column == "*":
            result = len(data)
        else:
            result = int(data[column].count())

    elif operation in ["sum", "mean", "max", "min"]:

        numeric_data = pd.to_numeric(
            data[column],
            errors="coerce"
        )

        if numeric_data.notna().sum() == 0:
            return f"Error: Column '{column}' has no numeric values."

        if operation == "sum":
            result = float(numeric_data.sum())

        elif operation == "mean":
            result = float(numeric_data.mean())

        elif operation == "max":
            result = float(numeric_data.max())

        else:
            result = float(numeric_data.min())

    elif operation == "value_counts":

        result = data[column].value_counts(
            dropna=False
        ).to_dict()

    elif operation == "top_rows":

        numeric_column = pd.to_numeric(
            data[column],
            errors="coerce"
        )

        if numeric_column.notna().any():
            data = data.assign(
                _sort_column=numeric_column
            )
            data = data.sort_values(
                "_sort_column",
                ascending=False
            ).drop(columns="_sort_column")
        else:
            data = data.sort_values(
                column,
                ascending=False
            )

        result = data.head(
            max(1, min(top_n, 100))
        ).to_dict(orient="records")

    elif operation == "group_sum":

        if not group_by:
            return "Error: group_by is required for group_sum."

        numeric_data = pd.to_numeric(
            data[column],
            errors="coerce"
        )

        if numeric_data.notna().sum() == 0:
            return f"Error: Column '{column}' has no numeric values."

        data = data.assign(
            _numeric_value=numeric_data
        )

        result = (
            data.groupby(group_by, dropna=False)["_numeric_value"]
            .sum()
            .sort_values(ascending=False)
            .to_dict()
        )

        result = {
            str(key): float(value)
            for key, value in result.items()
        }

    else:
        return "Unsupported operation."

    output = {
        "operation": operation,
        "column": column,
        "filter": {
            "column": filter_column,
            "value": filter_value
        } if filter_column else None,
        "result": result
    }

    return json.dumps(
        output,
        indent=4,
        default=str
    )

# --------------------------------------------------
# 6. Register the Two Tools
# --------------------------------------------------

tools = [
    get_csv_summary,
    analyze_csv
]


# --------------------------------------------------
# 7. Create AI Agent
# --------------------------------------------------

SYSTEM_PROMPT = """
You are an intelligent CSV Data Analyst Assistant.
Your job is to answer user questions using the loaded CSV data.
You have access to exactly two tools:

1. get_csv_summary
   Use this to understand the CSV structure, columns,
   data types, missing values and general statistics.

2. analyze_csv
   Use this to calculate totals, averages, minimums,
   maximums, counts, group totals and top records.

Instructions:

- Always use the tools when a question requires CSV data.
- Never invent numbers or records.
- Select the appropriate tool based on the question.
- You may call both tools when necessary.
- Use the actual column names from the CSV.
- Explain the results in simple business language.
- Include calculations and relevant figures.
- If the requested information is unavailable,
  clearly explain that.
- Do not assume that a value exists if it is absent
  from the CSV.
- Dont use bold in responses. plain text is good
"""

# Checkpointer maintains conversation history
memory = InMemorySaver()

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=memory
)


# --------------------------------------------------
# 8. Execute Agent
# --------------------------------------------------

def run_agent(question: str):

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config={
            "configurable": {
                "thread_id": "csv_agent_session"
            }
        }
    )

    # Print tool execution information
    print("\n--- Agent Execution ---")

    for message in response["messages"]:

        if getattr(message, "tool_calls", None):
            for tool_call in message.tool_calls:
                print(
                    "Tool selected:",
                    tool_call["name"]
                )
                print(
                    "Tool arguments:",
                    tool_call["args"]
                )

    # # Extract final answer
    # final_message = response["messages"][-1]
    #
    # print("\nAI Agent:")
    # print(final_message.content)

    # Extract final answer
    final_message = response["messages"][-1]

    print("\nAI Agent:")
    if isinstance(final_message.content, list):
        for item in final_message.content:
            if item.get("type") == "text":
                print(item["text"])
    else:
        print(final_message.content)


# --------------------------------------------------
# 9. Main Program
# --------------------------------------------------

if __name__ == "__main__":

    print("\n====================================")
    print("     CSV DATA ANALYST AI AGENT")
    print("     Powered by Gemini 3.8 Flash")
    print("====================================")

    print("\nAvailable tools:")
    print("1. get_csv_summary")
    print("2. analyze_csv")

    print("\nAsk questions about your CSV data.")
    print("Type 'exit' to stop.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Thank you for using the CSV AI Agent!")
            break

        if not question:
            continue

        try:
            run_agent(question)

        except Exception as e:
            print("Error:", str(e))