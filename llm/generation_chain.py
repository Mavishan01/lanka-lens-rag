"""LangChain + Ollama (local Llama) generation chain."""
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config.settings import OLLAMA_MODEL
from llm.prompts import SYSTEM_PROMPT

llm = ChatOllama(model=OLLAMA_MODEL, temperature=0.2)

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "Context:\n{context}\n\nUser question: {query}")
])

generation_chain = prompt | llm | StrOutputParser()


def generate_response(query: str, context: str) -> str:
    return generation_chain.invoke({"context": context, "query": query})
