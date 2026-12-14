from google import genai

# api_key = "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"
#
# client = Client(api_key=api_key)
# chat_model = "gpt-4o-mini"
#
# query = "What is the weather forecast for chennai "
#
# response = client.chat.completions.create(
#     model=chat_model,
#     messages=query
# )
#
# print(response)

api_key = "AQ.Ab8RN6ICUWighJCyuAkeJmEd2cVvZUS-NwGJ6pEwtj-p2SUE-A"

client = genai.Client(api_key=api_key)

query = "give a short story"

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
   contents=query
)

print(response.text)