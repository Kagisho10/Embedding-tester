from pathlib import Path

from src.chunking import chunk_documents
from src.document_reader import load_documents_from_folder
from src.search_engine import LocalEmbeddingSearch


DOCUMENTS_FOLDER = Path("documents")


EXAMPLE_QUESTIONS = [
    "What funding options are mentioned?",
    "Which students qualify for financial aid?",
    "What deadlines should I know about?",
    "What text appears inside document images?",
]


def print_results(results):
    """Show search results in a readable format."""
    if not results:
        print("No matching chunks were found.")
        return

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print(f"Score: {result.score:.3f}")
        print(f"Source: {result.chunk.source}")
        print(f"Location: {result.chunk.location}")
        print("-" * 60)
        print(result.chunk.text)


def main():
    print("Local Document Search")
    print("=" * 60)

    if not DOCUMENTS_FOLDER.exists():
        DOCUMENTS_FOLDER.mkdir()
        print(f"Created {DOCUMENTS_FOLDER}/")
        print("Add PDF, DOCX, or XLSX files to this folder, then run again.")
        return

    documents = load_documents_from_folder(DOCUMENTS_FOLDER)
    if not documents:
        print(f"No supported documents found in {DOCUMENTS_FOLDER}/")
        print("Add files ending in .pdf, .docx, or .xlsx.")
        return

    chunks = chunk_documents(documents)
    if not chunks:
        print("Documents were found, but no readable text was extracted.")
        return

    loaded_files = sorted({section.source for section in documents})
    print(f"Loaded {len(documents)} document sections.")
    print("Loaded files:")
    for file_name in loaded_files:
        print(f"- {file_name}")
    print(f"Created {len(chunks)} searchable chunks.")

    search = LocalEmbeddingSearch()
    search.build_index(chunks)

    print("\nExample questions:")
    for question in EXAMPLE_QUESTIONS:
        print(f"- {question}")

    print("\nType a question and press Enter. Type 'quit' to stop.")
    while True:
        question = input("\nQuestion: ").strip()
        if question.lower() in {"quit", "exit", "q"}:
            break
        if not question:
            continue

        results = search.search(question, top_k=3)
        print_results(results)


if __name__ == "__main__":
    main()
