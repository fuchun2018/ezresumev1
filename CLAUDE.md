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
| **Phase 1.5: Data to DB/S3** | Cloud storage for data | resume.pdf 從本地搬到 DB/S3（配合 backoffice） |
| **Phase 2: Agent Integration** | Hub 呼叫外部 agent | Hub 加入呼叫外部 agent 服務的能力（HTTP call to agent service） |
| **Phase 2.5: Fallback** | Agent 不可用時的備案 | Agent 沒回應時用現有 RAG pipeline 作為 fallback |
| **Phase 3: Production Hardening** | Auth, quotas, monitoring | User authentication, access tokens for hiring companies, observability |

### 架構方向：Agentic API Hub (2026-03-06 討論記錄)

> 經過可行性分析，方向已確認。Agent 是獨立服務，ezResume 專注做 Hub。

**整體架構**：

```
Interviewer 前端 → Hub (ezResume API) → Agent (獨立服務/專案)
                        ↓                      ↓
                   路由 + fallback         讀 skills/markdown
                   serve backoffice data   回答問題
                        ↓                      ↓
                   回傳給前端 ←←←←←←←←←← 回應到 hub
```

**三個分離的關注點**：

| 元件 | 職責 | 專案 |
|------|------|------|
| **Hub (ezResume)** | 路由、fallback、serve backoffice data | 本專案 |
| **Agent** | 讀 skills、理解問題、生成回答（conversational） | **獨立專案** |
| **Backoffice** | 管理 resume/data、上傳到 DB/S3 | 管理工具 |

**Hub (ezResume) 的三個職責**：
1. **路由**：收到 interviewer 的問題 + `resume_id`（= agent ID），找到對應的 agent，轉發 request
2. **Fallback**：如果 agent 沒回應，用現有 RAG pipeline 直接回答
3. **Data serving**：backoffice 管理的資料（resume PDF 等）存在 DB/S3，hub 或 agent 需要時去取

**Agent 是獨立服務**：
- `resume_id` = agent ID，每個 agent 代表一個求職者
- Agent 有 SKILLS（工作經歷 markdown files）作為知識基礎
- Agent 負責理解問題、用 skills 組裝 context、生成回答
- Agent 支援 follow-up 問題（conversational，需要對話狀態）
- Interview script = agent 收到 "Tell me about yourself" 時的回答

**與現有 RAG 架構的關係**：RAG pipeline（FAISS, embeddings, chunking）**保留作為 fallback**，也是學習 vector DB 操作的實作基礎。RAG 的定位從「唯一方案」變成「工具之一」。

**User data = backoffice 管理的資料**：不是對話記錄或用戶偏好，而是從 backoffice 進來的資料（resume.pdf 等），存在 DB 或 S3-like storage。

### Tech Debt: Firebase Auth + JWT (2026-03-04 討論記錄)

> Phase 3 的認證方案。使用 Firebase Authentication，前端取得 JWT，後端驗證。

- 前端透過 Firebase Auth SDK 登入，取得 ID token (JWT)
- 後端用 `firebase-admin` SDK 驗證 JWT
- 每個 API request 帶 `Authorization: Bearer <token>`
- 可搭配 Firestore 儲存 user metadata

### Tech Debt: 輸出格式待決定 (2026-03-04 討論記錄)

> 目前 API 回傳純文字 script。未來可能需要結構化輸出（JSON with sections）以便前端排版。
