from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

from src.ezResume.services.ResumeToInterviewScript import Config, PDFExtractor, TextSplitter, VectorStore
from src.ezResume.services.resume_processor import ResumeProcessor
from src.ezResume.constants.prompts import CUSTOM_PROMPT_TEMPLATE

class CoreDependencies:
    def __init__(self, api_key: str):
        # 你的配置初始化
        self.config = Config(api_key=api_key)

        # 你的組件初始化
        self.extractor = PDFExtractor()
        self.splitter = TextSplitter(self.config)
        self.vector_store_manager = VectorStore(self.config)

        # 你的處理器初始化
        self.processor = ResumeProcessor(
            self.config,
            self.extractor,
            self.splitter,
            self.vector_store_manager
        )

        # 你的 LLM 初始化
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

        # 你的 Prompt 初始化
        self.prompt = PromptTemplate(
            template=CUSTOM_PROMPT_TEMPLATE,
            input_variables=["context", "question"]
        )

    def get_processor(self) -> ResumeProcessor:
        return self.processor

    def get_llm(self) -> ChatGoogleGenerativeAI:
        return self.llm

    def get_prompt(self) -> PromptTemplate:
        return self.prompt