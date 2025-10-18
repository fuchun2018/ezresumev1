from src.ezResume.services.ResumeToInterviewScript import Config, TextExtractor, TextSplitter, VectorStore
from langchain_core.documents import Document

class ResumeProcessor:
    """Main class orchestrating the resume processing"""

    def __init__(
            self,
            config: Config,
            extractor: TextExtractor,
            splitter: TextSplitter,
            vector_store: VectorStore
    ):
        self.config = config
        self.extractor = extractor
        self.splitter = splitter
        self.vector_store = vector_store

    def process(self, file_path: str):
        # Extract text
        text = self.extractor.extract(file_path)

        # Create document
        document = [Document(
            page_content=text,
            metadata={"source": file_path}
        )]

        # Split text
        split_docs = self.splitter.split(document)

        # Create vector store
        return self.vector_store.create_store(split_docs)