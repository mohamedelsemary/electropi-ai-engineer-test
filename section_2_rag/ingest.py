import os
import glob
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_DIR = os.path.join(BASE_DIR, "chroma_db")

def run_ingestion():
    print("Starting RAG Document Ingestion via LangChain...")

    md_files = glob.glob(os.path.join(DATA_DIR, "*.md"))
    if not md_files:
        print(f"No markdown files found in {DATA_DIR}")
        return

    documents = []
    for file_path in md_files:
        loader = TextLoader(file_path, encoding="utf-8")
        loaded_docs = loader.load()
        for doc in loaded_docs:
            doc.metadata["source"] = os.path.basename(file_path)
            documents.append(doc)
        print(f" Loaded: {os.path.basename(file_path)}")

    # 2. تقطيع النصوص باستخدام LangChain Text Splitters
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50
    )
    chunks = text_splitter.split_documents(documents)
    print(f" Split documents into {len(chunks)} chunks using LangChain RecursiveCharacterTextSplitter.")

    # 3. إنشاء الـ Embeddings و حفظها في Chroma VectorStore بـ LangChain
    print(" Generating Embeddings via Ollama (nomic-embed-text)...")
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    print(" Persisting vectors into Chroma DB via langchain-chroma...")
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_DIR,
        collection_name="quickbite_docs"
    )

    print(f" Ingestion Complete! {len(chunks)} chunks stored in Chroma DB at: {DB_DIR}")

if __name__ == "__main__":
    run_ingestion()