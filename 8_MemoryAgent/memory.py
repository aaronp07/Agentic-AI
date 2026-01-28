from ollama import Client
from langchain_ollama import OllamaEmbeddings
from qdrant_client import QdrantClient
from langchain_neo4j import Neo4jGraph
import uuid, os

# Env Setup
os.environ['NEO4J_URI'] = 'neo4j+s://ddd87a27.databases.neo4j.io'
os.environ['NEO4J_USERNAME'] = 'neo4j'
os.environ['NEO4J_PASSWORD'] = 'y-GKre7G_caiiSboAdRgxpiidWhZYpOYEsCZM__OR6U'

# Clients
ollama_client = Client()
embeddings = OllamaEmbeddings(model="nomic-embed-text")
qdrant = QdrantClient(host="localhost", port=6333)
graph = Neo4jGraph()

COLLECTION_NAME = "local_memory"

# Create collection if it doesn't exist
if COLLECTION_NAME not in [c.name for c in qdrant.get_collections().collections]:
    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config={
            "size": 768,
            "distance": "Cosine"
        }
    )
    
# Memory Functions
def store_memory(user_id, text):
    vector = embeddings.embed_query(text)
    
    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            {
                "id": str(uuid.uuid4()),
                "vector": vector,
                "payload": {
                    "user_id": user_id,
                    "memory": text
                }
            }
        ]
    )
    
    graph.query("""
        MERGE (u:User {id: $user_id})
        CREATE (f:Fact {text: $text, timestamp: datetime()})
        MERGE (u)-[:HAS_FACT]->(f)
        """, {
            'user_id': user_id,
            'text': text
    })

# Vector Search  
def search_memory(user_id, query, limit=3):
    vector = embeddings.embed_query(query)
    
    results = qdrant.query_points(
        collection_name=COLLECTION_NAME,
        query=vector,
        limit=limit
    )
    
    memories = []
    
    for r in results.points:
        payload = r.payload or {}
        if payload.get("user_id") == user_id:
            memories.append(payload.get("memory"))
            
    return memories

#Graph Recall
def recall_memory(user_id, limit=5):
    try:
        results = graph.query("""
                MATCH (u:User {id: $user_id})-[:HAS_FACT]->(f:Fact)
                RETURN f.text AS text
                ORDER BY f.timestamp DESC
                LIMIT $limit
            """, {
            'user_id': user_id,
            'limit': limit
        })
        return [row['text'] for row in results]
    except Exception:
        return []

# Chat loop
user_id = 'aaron'

print("Hybrid Memory Agent Ready 🧠")

while True:
    user_input = input('>')
    
    # Retrieve relevant memories
    vector_memories = search_memory(user_id, user_input)
    graph_memories = recall_memory(user_id)
    
    system_prompt = f"""You are an assistant with long-term memory.
                        Known facts about this user:
                        {chr(10).join(graph_memories)}
                        
                        Relevant past memories:
                        {chr(10).join(vector_memories)}
                        Use this information when helpful.
                    """
            
    # Chat with Ollama
    response = ollama_client.chat(
        model="gemma:2b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )

    ai_response = response.message.content

    print('AI Response: ', ai_response)

    # Store meaningful memory only
    clean = user_input.lower().replace(",", "").replace(".", "")

    if any(k in clean for k in ["my name is", "i am", "i work", "i like", "i live"]):
        store_memory(user_id, user_input)
        
    store_memory(user_id, f"AI: {ai_response}")