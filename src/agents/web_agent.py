from langchain_ollama import ChatOllama
from langchain.tools import tool

@tool
def websearch():
    pass

@tool
def download():
    pass

@tool
def check():
    pass

def webagent():
    llm = ChatOllama (
        model="qwen3.5:2b",
        temperature=0.1,
    )
