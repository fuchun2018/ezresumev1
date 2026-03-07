# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ezResume is a Python/FastAPI service that transforms a PDF resume into a "Tell Me About Yourself" interview script using LangChain, Google Gemini, and FAISS vector search. It extracts text from a resume PDF, chunks it, stores embeddings in FAISS, then uses a retrieval-augmented generation (RAG) chain to produce a structured 3-minute interview narrative.

## Commands

- **Run server:** `python -m src.ezResume.main` (starts FastAPI on port 8000 with auto-reload)
- **Run tests:** `pytest test/` from project root
- **Run a single test:** `pytest test/test_vector_store.py::test_init_embeddings`
- **Activate venv:** `.venv/Scripts/activate` (Windows)

There is no requirements.txt or pyproject.toml — dependencies are installed directly into `.venv`. Key packages: `fastapi`, `uvicorn`, `langchain-core`, `langchain-classic`, `langchain-google-genai`, `langchain-community`, `faiss-cpu`, `PyPDF2`, `python-dotenv`, `slowapi`.

## Architecture

**Entry point:** `src/ezResume/main.py` — FastAPI app with `POST /api/interview/generate` endpoint. Protected by CORS (allowed origins via `ALLOWED_ORIGINS` env var) and rate limiting (10/min per IP via slowapi). Imports use `src.ezResume.*` module paths (run from project root).

**Dependency wiring:** `services/dependencies.py` — `CoreDependencies` class initializes all shared singletons (Config, PDFExtractor, TextSplitter, VectorStore, LLM, PromptTemplate) from a Google API key.

**Core pipeline (the RAG flow):**
1. `services/ResumeToInterviewScript.py` — Domain building blocks: `Config` (dataclass), `PDFExtractor` (extracts text via PyPDF2), `TextSplitter` (LangChain recursive splitter), `VectorStore` (creates FAISS store with Google embeddings).
2. `services/resume_processor.py` — `ResumeProcessor` orchestrates: extract PDF text → wrap as Document → split → create FAISS vector store. Returns the FAISS store.
3. `services/llm_builder.py` — `LLMChainBuilder` takes the FAISS store, creates a retrieval chain (stuff documents + retrieval), and invokes it with a query.

**Prompt:** `constants/prompts.py` — Single prompt template using Present-Past-Future structure for interview scripts. Uses `{context}` placeholder filled by the retrieval chain.

**Utilities:** `util/resume_selector.py` — Resolves the path to `data/resume.pdf` relative to the project root.

## Environment

- Python 3.13, Windows
- Requires `GOOGLE_API_KEY` in `.env` (used for both Gemini LLM and Google embedding model `text-embedding-004`)
- `ALLOWED_ORIGINS` in `.env` — comma-separated list of allowed CORS origins (defaults to `http://localhost:3000`)
- LLM model: `gemini-2.5-flash`
- Resume PDFs go in `data/`

## Future Architecture: Multi-Resume Support

> This section is a design plan. Phase 1 is in progress.

### Design Decisions (2026-03-06 討論記錄)

- **Channel ID 是前端 metadata**，跟後端 API 無關。一個 user 可有多個 channel，但 channel 與後端取資料是不同概念。
- **Resume 檔案由 backoffice 管理**，不透過 API 上傳。
- **API 保持 `POST /api/interview/generate`**，body 加 `resume_id` 指定要用哪份 resume。
- **儲存結構**：`data/{resume_id}/resume.pdf`（Phase 1 本地檔案，Phase 2 可改 GCS）。
- **不用 channel_id 當目錄名或 URL 路由**，避免耦合前端概念與後端儲存。

### API 設計

```
POST /api/interview/generate
Content-Type: application/json

{ "resume_id": "john" }

Response: { "status": "success", "result": "..." }
```

- `resume_id` 不存在 → 404
- `resume_id` 缺少 → 422

### Key Abstraction: `ResumeResolver`

Replace `util/resume_selector.py` (`ResumeSelector`) with a `ResumeResolver` ABC:

```python
class ResumeResolver(ABC):
    @abstractmethod
    def get_resume_path(self, resume_id: str) -> str: ...

class LocalResumeResolver(ResumeResolver):   # Phase 1 — local files
    ...

class GCSResumeResolver(ResumeResolver):     # Phase 2 — cloud storage
    ...
```

### Phased Implementation Plan

| Phase | Scope | Key Changes |
|-------|-------|-------------|
| **Phase 1: Multi-Resume Refactor** | Local-only, no cloud deps | `ResumeResolver` ABC, `resume_id` in request body, `data/{resume_id}/resume.pdf` layout |
| **Phase 2: GCS + Firestore** | Cloud storage & metadata | `GCSResumeResolver`, Firestore for metadata & script cache |
| **Phase 3: Production Hardening** | Auth, quotas, monitoring | User authentication, access tokens for hiring companies, observability |
