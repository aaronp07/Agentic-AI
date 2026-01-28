from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.mongodb import MongoDBSaver

llm = init_chat_model(
    model='llama3',
    model_provider='ollama'
)

class State(TypedDict):
    messages: Annotated[list[str], add_messages]
    
def chatbot(state: State):
    last_msg = state['messages'][-1]
    
    if hasattr(last_msg, 'content'):
        last_msg = last_msg.content
        
    response = llm.invoke(last_msg)
    return {'messages': [response.content]}

graph_builder = StateGraph(State)

graph_builder.add_node('chatbot', chatbot)

graph_builder.add_edge(START, 'chatbot')
graph_builder.add_edge('chatbot', END)

graph = graph_builder.compile()

def compile_graph_with_checkpointer(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)

DB_URI = 'mongodb://admin:admin@localhost:27017'
with MongoDBSaver.from_conn_string(DB_URI) as checkpointer:
    graph_with_checkpointer = compile_graph_with_checkpointer(checkpointer=checkpointer)
    
    config = {
        'configurable': {
            'thread_id': 'aaron'
        }
    }
    
    for chunk in graph_with_checkpointer.stream(
        State({'messages': ['can you tell me my name?']}),
        config,
        stream_mode='values'):
        chunk['messages'][-1].pretty_print()