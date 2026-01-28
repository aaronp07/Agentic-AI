## 1. Ollama - Docker Container
    CPU: `docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama`

## 2. Qdrant Vector DB - Docker Container
    i. Create Docker Container - Docker-compose.yaml
        services:
            vector-db:
                image: qdrant/qdrant
                ports:
                - 6333:6333

    ii. Run the Docker-compose.yaml
        `docker compose up -d`

    iii. To see the `http://localhost:6333/dashboard#`

## 3. Async - Queue in System Design
    i. Python Library for Queue Jobs and Processing -  https://python-rq.org/
        `pip install rq`

    ii. Docker Container - Docker-compose.yaml
        `image: valkey/valkey`
        Run - `docker compose up -d`

    iii. Create a structure
        5_RAG_Queue/
        │
        ├── client/
        │   ├── __init__.py
        │   └── rq_client.py
        ├── queues/
        │   ├── __init__.py
        │   └── worker.py
        │
        ├── Docker-compose.yaml
        ├── main.py
        └── server.py

    iv. Execute to worker
        Note: Before execute should start below containers
            1. redis-server
            2. qdrant
            3. Ollama

        `(venv) PS C:\Users\LENOVO\OneDrive\Desktop\Project\Agentic AI\5_RAG_Queue> rq worker --worker-class rq.worker.SimpleWorker`

## 4. LangGraph
    i. Define the structure of the graph's shared state
    ii. First node function
    iii. Second node function
    iv. Build the graph
    v. Run the graph
