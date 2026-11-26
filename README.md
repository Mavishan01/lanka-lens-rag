# Sri Lanka Tourism — Multimodal, Multi-Source RAG

A multimodal Retrieval-Augmented Generation system for the Sri Lankan tourism domain.
It answers natural-language questions by retrieving from **PostgreSQL** (structured facts)
and **ChromaDB** (sentence-transformer text embeddings + CLIP image embeddings), merging
the results into a single context block, and generating an answer with a **local Llama
model served by Ollama** through **LangChain**.

---

## What the system supports

| Query type | Route | Example |
|---|---|---|
| **Structured** | PostgreSQL | *"List all waterfalls in Sri Lanka"* |
| **Semantic** | Chroma text collection (MiniLM) | *"What is the cultural significance of the Temple of the Tooth?"* |
| **Image** | Chroma image collection (CLIP) | upload a photo → visually similar attractions |
| **Hybrid** | all three in parallel, then merged | *"Tell me about the tallest waterfall and its entrance fee"* |

A rule-based classifier (`retrieval/query_classifier.py`) picks the route; anything
ambiguous falls through to hybrid.

---

## Knowledge base at a glance

| | |
|---|---|
| Attractions | 38 |
| Categories | 8 — adventure, beach, cultural_village, historical_site, national_park, urban_activity, viewpoint, waterfall |
| Districts covered | 17 |
| Text embeddings | 38 × 384-d (`all-MiniLM-L6-v2`) |
| Image embeddings | 76 × 512-d (`openai/clip-vit-base-patch32`), 2 per attraction |
| Description length | 68–103 words (mean 80) |

---

## Prerequisites

- **Python 3.10+** (the code uses `str | None` union syntax)
- **PostgreSQL 13+** running locally
- **[Ollama](https://ollama.com)** installed and running (`ollama serve`)
- ~2 GB free disk for the downloaded embedding models (cached under `~/.cache/huggingface`)
- Internet access on **first run only**, to download `all-MiniLM-L6-v2` and `clip-vit-base-patch32`

---

## Project structure

```
sl_tourism_rag/
├── config/
│   ├── __init__.py
│   └── settings.py              # reads all DB/model config from environment variables
├── data/
│   ├── raw/                     # filled-in CSV templates, one per category
│   ├── processed/               # JSON converted from CSV, consumed by the loader + indexers
│   ├── images/                  # committed test/seed images, organised by category
│   └── testdata/                # scratch/reference data, not loaded by any script
├── db/
│   ├── schema.sql               # PostgreSQL DDL
│   ├── schema_runner.py         # executes schema.sql against the configured database
│   └── postgres_loader.py       # data/processed/*.json  ->  PostgreSQL
├── vectorstore/
│   ├── text_indexer.py          # descriptions -> MiniLM embeddings -> Chroma "attraction_text"
│   ├── image_indexer.py         # photos -> CLIP embeddings -> Chroma "attraction_images"
│   ├── chroma_text/             # persisted text vector store  (gitignored)
│   └── chroma_images/           # persisted image vector store (gitignored)
├── retrieval/
│   ├── query_classifier.py      # routes a query to structured / semantic / image / hybrid
│   ├── structured_retriever.py  # SQL retrieval + naive filter extraction
│   ├── semantic_retriever.py    # Chroma text similarity search
│   ├── image_retriever.py       # CLIP image->image and text->image search
│   ├── attraction_retriever.py  # fetch attraction rows by a list of IDs
│   ├── hybrid_retriever.py      # runs the three retrievers concurrently
│   └── context_integrator.py    # merges the three result sets into one context block
├── llm/
│   ├── prompts.py               # system prompt
│   └── generation_chain.py      # LangChain prompt | ChatOllama | StrOutputParser
├── app/
│   └── streamlit_app.py         # web UI (entry point)
├── scripts/
│   ├── csv_to_json.py           # one CSV -> one JSON
│   ├── validate_json.py         # pre-load checks on one JSON file
│   ├── csv_to_json_and_validate.py  # runs the two above for all 8 categories
│   ├── data_utils.py            # tolerant JSON record loader (used by db/ and vectorstore/)
│   └── json_utils.py            # same idea, standalone helper
├── tests/
│   ├── test_query_classifier.py # labelled accuracy test for the router
│   └── evaluate_embeddings.py   # offline quality metrics for both vector collections
└── requirements.txt
```

---

## Configuration

`config/settings.py` reads everything from environment variables and falls back to
sensible local defaults, so **nothing needs to be edited to run locally** and no secrets
are committed.

| Variable | Default |
|---|---|
| `PG_HOST` | `localhost` |
| `PG_PORT` | `5432` |
| `PG_DBNAME` | `sl_tourism` |
| `PG_USER` | `postgres` |
| `PG_PASSWORD` | `postgres` |
| `CHROMA_TEXT_DIR` | `vectorstore/chroma_text` |
| `CHROMA_IMAGE_DIR` | `vectorstore/chroma_images` |
| `TEXT_EMBEDDING_MODEL` | `all-MiniLM-L6-v2` |
| `CLIP_MODEL` | `openai/clip-vit-base-patch32` |
| `OLLAMA_MODEL` | `llama3.2` |

To override, export them before running:

```bash
# macOS / Linux
export PG_PASSWORD='your_password'
export OLLAMA_MODEL='llama3.1'

# Windows PowerShell
$env:PG_PASSWORD = 'your_password'
$env:OLLAMA_MODEL = 'llama3.1'
```

---

## Setup

> **Run every command from the project root** (`sl_tourism_rag/`). The scripts resolve
> data paths relatively (`data/processed/*.json`), so running them from inside a
> subfolder will silently index nothing.

**1. Create and activate a virtual environment**

# Option A — with a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

# then continue with the setup commands below, e.g.
```bash
pip install -r requirements.txt
```

# Option B — without a virtual environment
# Skip the two lines above and just run the setup commands directly,
# e.g.
```bash
pip install -r requirements.txt
```

**2. Create the database and schema**

```bash
createdb sl_tourism           # or create it via pgAdmin / psql
python db/schema_runner.py
```

`schema.sql` uses plain `CREATE TABLE`, so re-running it against a populated database
will fail with *"relation already exists"*. To rebuild from scratch, drop and recreate
the database first.

**3. Install Ollama and pull a model**

```bash
ollama pull llama3.2          # or llama3.1
ollama serve                  # leave running in a separate terminal
```

**4. Prepare the data**

Test/seed data is currently committed with the project: the CSV templates under
`data/raw/` are filled in with sample data, the converted JSON is available under
`data/processed/`, and the corresponding image assets are under `data/images/`.
This allows the application, database loader, and vector indexers to be exercised
immediately after setup. Re-run the conversion only if you edit a CSV:

```bash
python scripts/csv_to_json_and_validate.py
```

This converts all 8 categories and runs the validator on each. The validator reports
**blocking issues** (missing `id`/`name`/`category`, duplicate IDs, unknown category,
out-of-range coordinates) and **recommendations** (missing optional detail fields,
short descriptions, no images). Blocking issues must be fixed before loading.

**5. Add the images**

Images are organised by category and referenced by filename in the processed JSON:

```
data/images/<category>/<filename>.jpg
```

where `<category>` is the record's `category` value, e.g.
`data/images/waterfall/diyaluma_1.jpg`, `data/images/adventure/kitulgala_rafting_1.jpg`.
`image_indexer.py` prints a `WARNING: missing image file ...` line for anything it
cannot find and carries on, so check its output for warnings.

### TODO: separate seed data from production data

Replace the currently committed templates, generated JSON, and sample images with a
clear data-management workflow. In particular, document where data and images should live, keep test/seed fixtures separate, and avoid
committing unnecessarily large assets.

**6. Load everything**

```bash
python db/postgres_loader.py       # JSON -> PostgreSQL
python vectorstore/text_indexer.py # descriptions -> Chroma text collection
python vectorstore/image_indexer.py# photos -> Chroma image collection
```

All three are idempotent (`ON CONFLICT DO NOTHING` in SQL, ID-keyed upserts in Chroma),
so they are safe to re-run.

**7. Run the app**

```bash
streamlit run app/streamlit_app.py
```

Opens at `http://localhost:8501`. Type a question, optionally upload a photo, press
**Search**. The detected query type is shown under the search box, and the raw retrieved
context is available under the *"Retrieved context (debug view)"* expander.

---

