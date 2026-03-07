import os

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from src.ezResume.services.dependencies import CoreDependencies
from src.ezResume.services.llm_builder import LLMChainBuilder
from src.ezResume.services.resume_processor import ResumeProcessor
from src.ezResume.util.resume_selector import ResumeSelector

# 載入環境變數
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
core_deps = CoreDependencies(api_key=API_KEY)

# 實例化 Builder，傳入單例 LLM 和 Prompt
llm_builder = LLMChainBuilder(
    llm=core_deps.get_llm(),
    prompt=core_deps.get_prompt()
)

limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["POST"],
    allow_headers=["*"],
)


@app.post("/api/interview/generate")
@limiter.limit("10/minute")
def generate_interview_script(request: Request):
    processor = ResumeProcessor(
        core_deps.config,
        core_deps.extractor,
        core_deps.splitter,
        core_deps.vector_store_manager
    )
    selector = ResumeSelector()
    full_file_path = selector.get_resume()
    library = processor.process(str(full_file_path))
    query = "Summarize the entire resume and professional background."
    try:
        result = llm_builder.build_and_invoke_chain(library, query)
        return {"status": "success", "result": result["answer"]}
    except Exception as e:
        return {"status": "error", "message": str(e)}


import uvicorn

if __name__ == "__main__":
    uvicorn.run("src.ezResume.main:app", host="0.0.0.0", port=8000, reload=True)