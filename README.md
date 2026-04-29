# Local Document Search With Embeddings

This is a beginner-friendly local semantic search project.

It reads documents from `documents/`, splits their text into chunks, creates
local embeddings with `sentence-transformers/all-MiniLM-L6-v2`, and returns the
most similar chunks for your question.

No OpenAI API, Pinecone, Weaviate, ChromaDB, LangChain, or paid service is used.

## Folder Structure

```text
embedding-learning/
├── documents/                 # Put your .pdf, .docx, and .xlsx files here
├── src/
│   ├── document_reader.py      # Reads PDF, Word, and Excel files
│   ├── chunking.py             # Splits extracted text into chunks
│   └── search_engine.py        # Builds embeddings and searches with cosine similarity
├── scripts/
│   └── create_example_documents.py
├── main.py                     # Main app
├── requirements.txt            # Python dependencies
└── README.md
```

## Install

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

For OCR support, install the local Tesseract engine too:

```bash
brew install tesseract
```

The Python packages are in `requirements.txt`, but OCR also needs the system
`tesseract` executable.

## Add Documents

Put documents in this folder:

```text
documents/
```

Supported file types:

- `.pdf`
- `.docx`
- `.xlsx`

You can also create sample files:

```bash
python scripts/create_example_documents.py
```

## Run

```bash
python main.py
```

Then ask questions such as:

- `What funding options are mentioned?`
- `Which students qualify for financial aid?`
- `What deadlines should I know about?`
- `What text appears inside document images?`

Type `quit` to stop.

## How It Works

1. `document_reader.py` extracts readable text from supported files.
2. `chunking.py` splits long text into smaller overlapping chunks.
3. `search_engine.py` turns chunks into embeddings.
4. Your question is also turned into an embedding.
5. The app uses cosine similarity to find chunks with similar meaning.

## OCR And Images

The project can detect embedded images in PDF, DOCX, and XLSX files. When
Tesseract is installed, it tries to OCR those images and adds the extracted
image text to the search index.

Examples of OCR locations:

```text
page 1, image 1 OCR
image 1 OCR
sheet 'Funding', image 1 OCR
```

OCR text is embedded just like normal document text, so image text can appear in
search results.

## Limitations

- OCR reads text inside images, but it does not truly understand what a
  non-text picture shows.
- For general image meaning, charts, diagrams, and photos, you would need a
  local vision model later.
- Scanned PDFs need OCR, and OCR quality depends on image clarity.
- Complicated tables may need special handling.
- Embedding search finds similar meaning, not guaranteed perfect answers.
- The current version keeps embeddings in memory, so very large document sets
  may need a saved index later.
# Embedding-tester
