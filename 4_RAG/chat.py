from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from ollama import Client

# Create Ollama client
client = Client()

# Vector Embedding
embedding_model = OllamaEmbeddings(model='llama3')

# Vector Stored
vectore_db = QdrantVectorStore.from_existing_collection(
    url='http://localhost:6333',
    embedding=embedding_model,
    collection_name='learning_rag'
)

# Take user input
user_query = input('Ask something: ')

# Relevant chunks from the vector db
search_results = vectore_db.similarity_search(query=user_query, k=5)

context = "\n\n\n".join([
    f'Page Content: {result.page_content}\n'
    f'Page Number: {result.metadata['page_label']}\n'
    f'File Location: {result.metadata['source']}'
    for result in search_results
])

SYSTEM_PROMPT = """
You are a helpful AI Assistant who answers user query on the available
context retrieved from a PDF file along with page_contents and page number.

You should only answer the user based on the following context and navigate the
user to open the right page number to know more.

Context:
{context}
"""

response = client.chat(
    model='gemma:2b',
    messages=[
            {'role': 'system', 'content': SYSTEM_PROMPT.format(context=context)},
            {'role': 'user', 'content': user_query}
        ]
    )

print(response.message.content)