from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vectorstore = Chroma(
    persist_directory="vectorstore/",
    embedding_function=embeddings,
)

total_chunks = vectorstore._collection.count()
print(f"Chunks persistidos: {total_chunks}")
assert total_chunks > 0