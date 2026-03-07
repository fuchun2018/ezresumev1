import os
from dataclasses import dataclass
from abc import ABC, abstractmethod
from typing import List

from langchain_community.vectorstores.faiss import FAISS
from langchain_core.documents import Document


@dataclass
class Config:

    api_key: str = os.getenv("GOOGLE_API_KEY", "")
    model_name: str = "models/gemini-embedding-001"
    chunk_size: int = 500
    chunk_overlap: int = 0


class TextExtractor(ABC):

    @abstractmethod
    def extract(self, file_path: str) -> str:
        pass


class PDFExtractor(TextExtractor):

    def extract(self, file_path: str) -> str:
        from PyPDF2 import PdfReader
        reader = PdfReader(file_path)
        return "".join(page.extract_text() for page in reader.pages)


class TextSplitter:

    def __init__(self, config: Config):
        self.config = config

    def split(self, documents: List[Document]) -> List[Document]:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        return splitter.split_documents(documents)


class VectorStore:

    def __init__(self, config: Config):
        self.config = config
        self._init_embeddings()

    def _init_embeddings(self):
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=self.config.model_name
        )

    def create_store(self, documents: List[Document]) -> FAISS:
        return FAISS.from_documents(documents, self.embeddings)