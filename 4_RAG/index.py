from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore

# Define a path
pdf_path = Path(__file__).parent / 'data/genai-interview-questions.pdf'

# PDF file loading
loader = PyPDFLoader(pdf_path)
docs = loader.load()

# Splitting the text
text_split = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=400)
chunks = text_split.split_documents(documents=docs)

# Vector Embedding
embedding_model = OllamaEmbeddings(model='llama3')

# Storing vector db
vector_store = QdrantVectorStore.from_documents(
    documents=chunks,
    embedding=embedding_model,
    url='http://localhost:6333',
    collection_name='learning_rag'
)

print('Indexing of documents done...')