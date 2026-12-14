import chromadb

client = chromadb.Client()

mydocs = client.create_collection(
    name="company_docs"
)

mydocs.add(
    documents=[
        "Employees can apply for leave through the HR portal.",
        "Password reset requests can be submitted through the identity portal.",
        "IT support is available through the Service Desk.",
        "Customer requests are handled by the support executive"
    ],
    ids=["doc1", "doc2", "doc3", "doc4"],
)

results = mydocs.query(
    query_texts=["How do I reset my password?"],
    n_results=2
)

print(results["documents"])

