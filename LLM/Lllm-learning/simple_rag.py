# from sentence_transformers import SentenceTransformer
# import faiss
# from openai import OpenAI
#
# print("Phase 1 start")
# # -----------------------------------
# # 1. Load the knowledge base
# # -----------------------------------
#
# with open("docs/company_policy.txt", "r") as file:
#     text = file.read()
#
#
# # -----------------------------------
# # 2. Split document into chunks
# # -----------------------------------
#
# chunks = [
#     line.strip()
#     for line in text.split("\n")
#     if line.strip()
# ]
#
# print("Chunks:")
# for chunk in chunks:
#     print(chunk)
#
#
# # -----------------------------------
# # 3. Create embeddings
# # -----------------------------------
#
# embedding_model = SentenceTransformer(
#     "all-MiniLM-L6-v2"
# )
#
# embeddings = embedding_model.encode(
#     chunks,
#     normalize_embeddings=True
# )
#
#
# # -----------------------------------
# # 4. Store embeddings in FAISS
# # -----------------------------------
#
# dimension = embeddings.shape[1]
#
# index = faiss.IndexFlatIP(dimension)
#
# index.add(embeddings)
#
# print('indexing done')
#
#
# print("Phase 2 start")
# # -----------------------------------
# # 5. User question
# # -----------------------------------
#
# question = "How many days of annual leave can I take?"
#
#
# # -----------------------------------
# # 6. Convert question into embedding
# # -----------------------------------
#
# question_embedding = embedding_model.encode(
#     [question],
#     normalize_embeddings=True
# )
#
#
# # -----------------------------------
# # 7. Retrieve relevant chunk
# # -----------------------------------
#
# distances, indices = index.search(
#     question_embedding,
#     k=2
# )
#
# retrieved_chunks = [
#     chunks[i] for i in indices[0]
# ]
#
# print("\nRetrieved Information:")
#
# for chunk in retrieved_chunks:
#     print(chunk)
#
#
# # -----------------------------------
# # 8. Build context
# # -----------------------------------
#
# context = "\n".join(retrieved_chunks)
#
#
# # -----------------------------------
# # 9. Send context + question to LLM
# # -----------------------------------
#
# client = OpenAI()
#
# prompt = f"""
# Answer the question using only the information provided below.
#
# Context:
# {context}
#
# Question:
# {question}
#
# If the answer is not available in the context, say:
# "I don't know based on the provided information."
# """
#
# response = client.chat.completions.create(
#     model="gpt-4o-mini",
#     messages=[
#         {
#             "role": "system",
#             "content": "You are a helpful company policy assistant."
#         },
#         {
#             "role": "user",
#             "content": prompt
#         }
#     ]
# )
#
#
# # -----------------------------------
# # 10. Display final answer
# # -----------------------------------
#
# answer = response.choices[0].message.content
#
# print("\nFinal Answer:")
# print(answer)

from sentence_transformers import SentenceTransformer
import faiss
from google import genai

print("Phase 1 start")
# -----------------------------------
# 1. Load the knowledge base
# -----------------------------------

with open("docs/company_policy.txt", "r") as file:
    text = file.read()


# -----------------------------------
# 2. Split document into chunks
# -----------------------------------

chunks = [
    line.strip()
    for line in text.split("\n")
    if line.strip()
]

print("Chunks:")
for chunk in chunks:
    print(chunk)


# -----------------------------------
# 3. Create embeddings
# -----------------------------------

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

embeddings = embedding_model.encode(
    chunks,
    normalize_embeddings=True
)


# -----------------------------------
# 4. Store embeddings in FAISS
# -----------------------------------

dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)

index.add(embeddings)

print('indexing done')


print("Phase 2 start")
# -----------------------------------
# 5. User question
# -----------------------------------

question = "How many days of annual leave can I take?"


# -----------------------------------
# 6. Convert question into embedding
# -----------------------------------

question_embedding = embedding_model.encode(
    [question],
    normalize_embeddings=True
)


# -----------------------------------
# 7. Retrieve relevant chunk
# -----------------------------------

distances, indices = index.search(
    question_embedding,
    k=2
)

retrieved_chunks = [
    chunks[i] for i in indices[0]
]

print("\nRetrieved Information:")

for chunk in retrieved_chunks:
    print(chunk)


# -----------------------------------
# 8. Build context
# -----------------------------------

context = "\n".join(retrieved_chunks)


# -----------------------------------
# 9. Send context + question to LLM
# -----------------------------------

client = genai.Client(
    api_key="AQ.Ab8RN6ICUWighJCyuAkeJmEd2cVvZUS-NwGJ6pEwtj-p2SUE-A"
)


prompt = f"""
Answer the question using only the information provided below.

Context:
{context}

Question:
{question}

If the answer is not available in the context, say:
"I don't know based on the provided information."
"""

response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=prompt
)


# -----------------------------------
# 10. Display final answer
# -----------------------------------

answer = answer = response.text

print("\nFinal Answer:")
print(answer)