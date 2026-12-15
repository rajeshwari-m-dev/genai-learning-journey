
from langchain_community.document_loaders import TextLoader,DirectoryLoader
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()
knowledge_folder =  Path(__file__).parent/"knowledge"

loader = DirectoryLoader(
    str(knowledge_folder),
    glob = "*.txt",
    loader_cls=TextLoader,
    loader_kwargs={"encoding":"utf-8"}
)

docs = loader.load()

splitter = RecursiveCharacterTextSplitter(chunk_size = 300,chunk_overlap = 50)
chunks = splitter.split_documents(docs)
if not chunks:
    raise ValueError("No documents found in the knowledge folder")
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
index = FAISS.from_documents(chunks,embeddings)

def search(question,k=3):
    results = index.similarity_search(question,k=k)
    parts =[]
    for r in results:
        source = Path(r.metadata["source"]).name
        parts.append(f"[Source: {source}]\n{r.page_content}")
    return "\n\n".join(parts)

    
if __name__=="__main__":
    print(search("How do I reset my VPN password"))
    print("=====")
    print(search("My printer is jammed"))


