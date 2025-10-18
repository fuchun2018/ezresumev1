from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.vectorstores import VectorStore  # 這裡需要從你的 Library 獲取 VectorStore 的類型
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain


class LLMChainBuilder:

    def __init__(self, llm: ChatGoogleGenerativeAI, prompt: PromptTemplate):
        self.llm = llm
        self.prompt = prompt

    def build_and_invoke_chain(self, library: VectorStore, query: str) -> dict:

        retriever = library.as_retriever()

        document_chain = create_stuff_documents_chain(self.llm, self.prompt)

        retrieval_chain = create_retrieval_chain(retriever, document_chain)

        result = retrieval_chain.invoke({"input": query})

        return result