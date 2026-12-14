import os
import json
import csv
import time
from pathlib import Path
from dotenv import load_dotenv
from html.parser import HTMLParser
from typing import TypedDict, List, Dict, Any

from docx import Document as WordDocument
from pptx import Presentation
from openpyxl import load_workbook
from PIL import Image
import pytesseract

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langchain_community.document_loaders import PyPDFLoader


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
MATERIALS_DIR = BASE_DIR / "Materials"
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)

MODEL_NAME = "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".txt", ".md",
    ".csv", ".xlsx", ".xls", ".pptx",
    ".json", ".html", ".htm",
    ".png", ".jpg", ".jpeg", ".bmp", ".tiff"
}

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVAL_K_PER_DOCUMENT = 4
MAX_SUMMARY_CONTEXT_CHARS = 20000


# ============================================================
# HTML TEXT EXTRACTOR
# ============================================================

class HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        cleaned = data.strip()
        if cleaned:
            self.text.append(cleaned)


# ============================================================
# FILE / DOCUMENT UTILITIES
# ============================================================

def canonical_path(file_path: Path) -> str:
    """Return a stable key for a file, including its absolute path."""
    return str(file_path.expanduser().resolve())


def clean_user_path(raw_path: str) -> Path:
    """Remove optional quotes pasted around a Windows or Unix file path."""
    return Path(raw_path.strip().strip('"').strip("'")).expanduser()


def load_document(file_path: Path) -> List[Document]:
    """Load one supported file and attach its identity to every page/document."""
    file_path = file_path.expanduser().resolve()
    extension = file_path.suffix.lower()
    documents = []

    if not file_path.exists() or not file_path.is_file():
        print(f"File not found: {file_path}")
        return []

    if extension not in SUPPORTED_EXTENSIONS:
        print(f"Unsupported file type: {extension}")
        print("Supported formats:", ", ".join(sorted(SUPPORTED_EXTENSIONS)))
        return []

    try:
        # PDF
        if extension == ".pdf":
            documents = PyPDFLoader(str(file_path)).load()

        # WORD
        elif extension == ".docx":
            word_file = WordDocument(str(file_path))
            parts = [
                paragraph.text
                for paragraph in word_file.paragraphs
                if paragraph.text.strip()
            ]

            for table in word_file.tables:
                for row in table.rows:
                    parts.append(" | ".join(cell.text for cell in row.cells))

            text = "\n".join(parts)
            documents = [Document(page_content=text, metadata={})]

        # TEXT AND MARKDOWN
        elif extension in {".txt", ".md"}:
            try:
                text = file_path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                text = file_path.read_text(encoding="latin-1")
            documents = [Document(page_content=text, metadata={})]

        # CSV
        elif extension == ".csv":
            rows = []
            with file_path.open("r", encoding="utf-8-sig", newline="") as file:
                reader = csv.reader(file)
                for row in reader:
                    rows.append(" | ".join(row))
            documents = [Document(page_content="\n".join(rows), metadata={})]

        # EXCEL XLSX
        elif extension == ".xlsx":
            workbook = load_workbook(
                str(file_path), read_only=True, data_only=True
            )
            text_parts = []

            for sheet in workbook.worksheets:
                text_parts.append(f"Sheet: {sheet.title}")
                for row in sheet.iter_rows(values_only=True):
                    values = [str(value) for value in row if value is not None]
                    if values:
                        text_parts.append(" | ".join(values))

            workbook.close()
            documents = [
                Document(page_content="\n".join(text_parts), metadata={})
            ]

        # LEGACY EXCEL XLS (requires pandas and xlrd)
        elif extension == ".xls":
            import pandas as pd

            excel_file = pd.ExcelFile(str(file_path))
            text_parts = []

            for sheet in excel_file.sheet_names:
                dataframe = pd.read_excel(excel_file, sheet_name=sheet)
                text_parts.append(f"Sheet: {sheet}")
                text_parts.append(dataframe.to_string(index=False))

            documents = [
                Document(page_content="\n".join(text_parts), metadata={})
            ]

        # POWERPOINT
        elif extension == ".pptx":
            presentation = Presentation(str(file_path))
            slides_text = []

            for number, slide in enumerate(presentation.slides, start=1):
                slides_text.append(f"Slide {number}:")
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        slides_text.append(shape.text)
                    if shape.has_table:
                        for row in shape.table.rows:
                            slides_text.append(
                                " | ".join(cell.text for cell in row.cells)
                            )

            documents = [
                Document(page_content="\n".join(slides_text), metadata={})
            ]

        # JSON
        elif extension == ".json":
            with file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            text = json.dumps(data, indent=2, ensure_ascii=False)
            documents = [Document(page_content=text, metadata={})]

        # HTML
        elif extension in {".html", ".htm"}:
            html_content = file_path.read_text(encoding="utf-8")
            parser = HTMLTextExtractor()
            parser.feed(html_content)
            documents = [
                Document(page_content="\n".join(parser.text), metadata={})
            ]

        # IMAGES WITH OCR (requires Tesseract OCR installed separately)
        elif extension in {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}:
            image = Image.open(str(file_path))
            text = pytesseract.image_to_string(image)
            documents = [Document(page_content=text, metadata={})]

        # Remove empty pages/documents and add reliable source metadata.
        cleaned_documents = []
        source_id = canonical_path(file_path)

        for doc in documents:
            if doc.page_content and doc.page_content.strip():
                metadata = dict(doc.metadata or {})
                metadata["source"] = str(file_path)
                metadata["source_id"] = source_id
                metadata["source_name"] = file_path.name
                cleaned_documents.append(
                    Document(
                        page_content=doc.page_content,
                        metadata=metadata
                    )
                )

        if not cleaned_documents:
            print(f"No readable text found in: {file_path.name}")
            return []

        print(f"Loaded successfully: {file_path.name}")
        return cleaned_documents

    except Exception as error:
        print(f"Error loading {file_path.name}: {error}")
        if extension in {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}:
            print(
                "For image OCR, install Tesseract OCR and ensure it is "
                "available on your system PATH."
            )
        elif extension == ".xls":
            print("For .xls files, install the xlrd package: pip install xlrd")
        return []


def create_chunks(documents: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    return splitter.split_documents(documents)


# ============================================================
# EMBEDDINGS AND PER-DOCUMENT FAISS INDEXES
# ============================================================

def create_embeddings():
    print("\nLoading embedding model...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    print("Embedding model loaded successfully!")
    return embeddings


def add_file_to_library(
    file_path: Path,
    document_library: Dict[str, Dict[str, Any]],
    embeddings
) -> bool:
    """Load and index one file. Each file gets its own FAISS index."""
    file_path = file_path.expanduser().resolve()

    if not file_path.exists() or not file_path.is_file():
        print(f"File does not exist: {file_path}")
        return False

    source_id = canonical_path(file_path)

    if source_id in document_library:
        print(f"Already added: {file_path.name}")
        return True

    print(f"\nLoading: {file_path.name}")
    documents = load_document(file_path)
    if not documents:
        return False

    chunks = create_chunks(documents)
    if not chunks:
        print(f"No text chunks could be created for {file_path.name}.")
        return False

    print(f"Creating document index for {file_path.name}...")
    vector_db = FAISS.from_documents(chunks, embeddings)

    document_library[source_id] = {
        "path": file_path,
        "name": file_path.name,
        "documents": documents,
        "chunks": chunks,
        "vector_db": vector_db
    }

    print(
        f"Added: {file_path.name} "
        f"({len(documents)} document page(s), {len(chunks)} chunk(s))"
    )
    return True


def load_materials_folder(
    document_library: Dict[str, Dict[str, Any]],
    embeddings
):
    MATERIALS_DIR.mkdir(parents=True, exist_ok=True)

    print("\nScanning Materials folder...")
    files = sorted(
        file_path
        for file_path in MATERIALS_DIR.rglob("*")
        if file_path.is_file()
        and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    if not files:
        print("No supported files found in Materials folder.")
        return

    for file_path in files:
        add_file_to_library(file_path, document_library, embeddings)

    print(
        f"\nMaterials folder scan complete. "
        f"{len(document_library)} document(s) available."
    )


# ============================================================
# USER FILE INPUT: PATH OR BROWSE
# ============================================================

def add_document_by_path(document_library, embeddings):
    raw_path = input(
        "\nEnter the complete file path "
        "(you can paste a path inside quotes): "
    ).strip()

    if not raw_path:
        print("No file path entered.")
        return

    file_path = clean_user_path(raw_path)
    add_file_to_library(file_path, document_library, embeddings)


def browse_and_add_documents(document_library, embeddings):
    """Open the native Windows/macOS/Linux file picker; no web frontend."""
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        try:
            root.attributes("-topmost", True)
        except Exception:
            pass

        selected_paths = filedialog.askopenfilenames(
            title="Select study materials",
            filetypes=[
                ("Supported study files", "*.pdf *.docx *.txt *.md *.csv "
                 "*.xlsx *.xls *.pptx *.json *.html *.htm *.png *.jpg "
                 "*.jpeg *.bmp *.tiff"),
                ("All files", "*.*")
            ]
        )
        root.destroy()

        if not selected_paths:
            print("No files selected.")
            return

        for selected_path in selected_paths:
            add_file_to_library(
                Path(selected_path), document_library, embeddings
            )

    except Exception as error:
        print(f"Could not open the file browser: {error}")
        print("You can still add a file using option 1 (file path).")


def add_more_documents(document_library, embeddings):
    """Show the add/browse menu at the beginning of every question cycle."""
    while True:
        print("\n" + "-" * 58)
        print("DOCUMENT INPUT")
        print("-" * 58)
        print("Documents already loaded remain available.")
        print("1. Add document by entering its file path")
        print("2. Browse and select document(s)")
        print("3. Continue to document selection")
        print("0. Exit")

        choice = input("\nChoose an option: ").strip().lower()

        if choice == "1":
            add_document_by_path(document_library, embeddings)
        elif choice == "2":
            browse_and_add_documents(document_library, embeddings)
        elif choice == "3":
            if document_library:
                return True
            print("No documents are available. Add at least one document.")
        elif choice == "0" or choice == "exit":
            return False
        else:
            print("Invalid choice. Please select 0, 1, 2, or 3.")


# ============================================================
# DOCUMENT SELECTION
# ============================================================

def display_documents(document_library):
    print("\n" + "=" * 58)
    print("AVAILABLE DOCUMENTS")
    print("=" * 58)

    source_ids = list(document_library.keys())

    for index, source_id in enumerate(source_ids, start=1):
        item = document_library[source_id]
        path = item["path"]
        print(f"{index}. {item['name']}")
        print(f"   Location: {path.parent}")
        print(f"   Chunks: {len(item['chunks'])}")

    print("=" * 58)
    return source_ids


def select_documents(document_library):
    source_ids = display_documents(document_library)

    print("\nSelect the document(s) you want to use.")
    print("Enter one number, multiple numbers separated by commas, or 'all'.")

    while True:
        selection = input("Your selection: ").strip().lower()

        if selection == "all":
            return source_ids

        try:
            numbers = [
                int(value.strip())
                for value in selection.split(",")
                if value.strip()
            ]

            if not numbers:
                raise ValueError

            if any(number < 1 or number > len(source_ids) for number in numbers):
                print(f"Please enter numbers between 1 and {len(source_ids)}.")
                continue

            unique_numbers = list(dict.fromkeys(numbers))
            return [source_ids[number - 1] for number in unique_numbers]

        except ValueError:
            print("Invalid selection. Example: 1 or 1,3 or all.")


# ============================================================
# GEMINI
# ============================================================

def initialize_gemini():
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError(
            "GOOGLE_API_KEY is missing. Add it to the .env file "
            "in the project folder."
        )

    llm = ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        temperature=0.3
    )

    print("Gemini model initialized successfully!")
    return llm


def invoke_with_retry(llm, prompt, max_retries=3):
    """Retry temporary Gemini errors a limited number of times."""
    for attempt in range(max_retries + 1):
        try:
            return llm.invoke(prompt)
        except Exception as error:
            message = str(error)
            temporary_error = (
                "503" in message
                or "UNAVAILABLE" in message
                or "429" in message
                or "RESOURCE_EXHAUSTED" in message
            )

            if not temporary_error or attempt >= max_retries:
                raise

            # A 429 quota error may specify a much longer retry delay.
            # Do not repeatedly retry a daily quota-exceeded error.
            if "GenerateRequestsPerDayPerModel" in message or (
                "per day" in message.lower()
                and "quota" in message.lower()
            ):
                raise

            wait_seconds = 2 ** (attempt + 1)
            print(
                f"Gemini is temporarily busy. "
                f"Retrying in {wait_seconds} seconds..."
            )
            time.sleep(wait_seconds)


def response_to_text(response) -> str:
    """Convert Gemini response content into readable terminal text."""
    content = getattr(response, "content", response)

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []
        for item in content:
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict):
                if item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
        return "\n".join(part for part in text_parts if part)

    return str(content)


# ============================================================
# LANGGRAPH STATE AND WORKFLOW
# ============================================================

class StudyState(TypedDict):
    question: str
    task: str
    selected_source_ids: List[str]
    context: str
    answer: str


def create_workflow(llm, document_library):
    """
    Retrieve only from the document IDs selected for the current request.
    """

    def process_request(state: StudyState):
        question = state["question"]
        task = state["task"]
        selected_source_ids = state["selected_source_ids"]

        if not selected_source_ids:
            raise ValueError("No document was selected.")

        selected_items = [
            document_library[source_id]
            for source_id in selected_source_ids
        ]

        selected_names = [item["name"] for item in selected_items]

        print("\nSearching only the selected document(s)...")
        print("Selected:", ", ".join(selected_names))

        context_parts = []

        if task == "summary":
            for item in selected_items:
                document_text = "\n\n".join(
                    chunk.page_content for chunk in item["chunks"]
                )
                context_parts.append(
                    f"DOCUMENT: {item['name']}\n{document_text}"
                )

            context = "\n\n".join(context_parts)
            context = context[:MAX_SUMMARY_CONTEXT_CHARS]

        else:
            for item in selected_items:
                results = item["vector_db"].similarity_search(
                    question,
                    k=RETRIEVAL_K_PER_DOCUMENT
                )

                if results:
                    retrieved_text = "\n\n".join(
                        result.page_content for result in results
                    )
                    context_parts.append(
                        f"DOCUMENT: {item['name']}\n{retrieved_text}"
                    )

            context = "\n\n".join(context_parts)

        if not context.strip():
            raise ValueError(
                "No readable content was retrieved from the selected "
                "document(s). Please check the file content."
            )

        print("Relevant content retrieved from selected document(s)!")

        if task == "qa":
            prompt = f"""
You are an AI Study Assistant.

Answer the student's question using ONLY the content provided below.
Do not use information from other documents or outside knowledge.
If the answer is not present in the selected document(s), clearly say
that the information was not found in the selected material.

Selected study material:
{context}

Student question:
{question}

Give a clear and simple explanation.
"""

        elif task == "summary":
            prompt = f"""
You are an academic summarization assistant.

Summarize ONLY the selected document(s) provided below.
Do not add topics from other documents or outside knowledge.

Include the parts requested by the student. If the student asks for
topics covered, list the topics actually present in the selected file.
Use simple language and concise bullet points.

Selected study material:
{context}

Student request:
{question}
"""

        elif task == "mcq":
            prompt = f"""
You are an examination question generator.

Generate multiple-choice questions using ONLY the selected study
material below. Do not generate questions from other documents or
outside knowledge.

Student request:
{question}

Selected study material:
{context}

Follow the student's requested number of questions and format.
Unless the student requests otherwise, provide four options (A, B, C, D)
for every question, identify the correct answer, and give a short
explanation. If the student asks for multiple-answer questions, clearly
state "Select all that apply" and identify every correct option.
"""

        elif task == "practice":
            prompt = f"""
You are an academic practice test generator.

Generate practice questions using ONLY the selected study material
below. Do not use other documents or outside knowledge.

Student request:
{question}

Selected study material:
{context}

Include a mixture of:
1. Short-answer questions
2. Conceptual questions
3. Application-based questions

Provide answers separately at the end.
"""

        else:
            raise ValueError("Unknown task selected.")

        print("\nGenerating response...")
        response = invoke_with_retry(llm, prompt)
        answer_text = response_to_text(response)

        return {
            "question": question,
            "task": task,
            "selected_source_ids": selected_source_ids,
            "context": context,
            "answer": answer_text
        }

    workflow = StateGraph(StudyState)
    workflow.add_node("process_request", process_request)
    workflow.set_entry_point("process_request")
    workflow.add_edge("process_request", END)

    graph = workflow.compile()
    print("LangGraph workflow created successfully!")
    return graph


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    print("\n" + "=" * 58)
    print("                 AI STUDY ASSISTANT")
    print("=" * 58)

    print("ENV file exists:", ENV_FILE.exists())
    print("Gemini API key loaded:", bool(os.getenv("GOOGLE_API_KEY")))

    if not os.getenv("GOOGLE_API_KEY"):
        print("\nERROR: GOOGLE_API_KEY is missing.")
        print(f"Please check this file: {ENV_FILE}")
        return

    try:
        # Load embeddings once and reuse them for every added document.
        embeddings = create_embeddings()

        # Automatically scan the Materials folder at startup.
        document_library = {}
        load_materials_folder(document_library, embeddings)

        # Initialize Gemini and LangGraph once.
        llm = initialize_gemini()
        graph = create_workflow(llm, document_library)

        print("\n" + "=" * 58)
        print("Available Features:")
        print("1. Question Answering")
        print("2. Topic Summarization")
        print("3. MCQ Generation")
        print("4. Practice Questions")
        print("=" * 58)

        print("\nSupported formats:")
        print(", ".join(sorted(SUPPORTED_EXTENSIONS)))
        print("\nType 'exit' at a prompt to stop the application.")

        # Each new question cycle starts with the document input menu.
        # Therefore, Browse and Add by Path appear again after the user
        # chooses Y at the end of the previous cycle.
        while True:

            should_continue = add_more_documents(
                document_library, embeddings
            )

            if not should_continue:
                break

            selected_source_ids = select_documents(document_library)

            if not selected_source_ids:
                print("No documents selected.")
                continue

            print("\n" + "=" * 58)
            print("SELECT OPERATION")
            print("=" * 58)
            print("1. Question Answering")
            print("2. Topic Summarization")
            print("3. MCQ Generation")
            print("4. Practice Questions")

            choice = input("\nSelect feature (1-4): ").strip()

            if choice.lower() == "exit":
                break

            task_mapping = {
                "1": "qa",
                "2": "summary",
                "3": "mcq",
                "4": "practice"
            }

            if choice not in task_mapping:
                print("Invalid choice. Please select 1-4.")
                continue

            question = input("\nEnter your request: ").strip()

            if question.lower() == "exit":
                break

            if not question:
                print("Please enter a valid request.")
                continue

            try:
                print("\nAI is processing your request...")

                result = graph.invoke({
                    "question": question,
                    "task": task_mapping[choice],
                    "selected_source_ids": selected_source_ids,
                    "context": "",
                    "answer": ""
                })

                print("\n" + "=" * 58)
                print("                    AI RESPONSE")
                print("=" * 58)
                print(result["answer"])
                print("\n" + "=" * 58)

            except Exception as error:
                print(f"\nError processing request: {error}")

            again = input(
                "\nWould you like to ask another question? (y/n): "
            ).strip().lower()

            if again not in {"y", "yes"}:
                break

        print("\nThank you for using AI Study Assistant!")

    except KeyboardInterrupt:
        print("\n\nApplication stopped by user.")
    except Exception as error:
        print(f"\nApplication error: {error}")


if __name__ == "__main__":
    main()