from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model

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

def samplenode(state: State):
    print('\n\nInside Samplenode node: ', state)
    return {'messages': ['Sample Message Append']}

graph_builder = StateGraph(State)

graph_builder.add_node('chatbot', chatbot)
graph_builder.add_node('samplenode', samplenode)

graph_builder.add_edge(START, 'chatbot')
graph_builder.add_edge('chatbot', 'samplenode')
graph_builder.add_edge('samplenode', END)

graph = graph_builder.compile()

updated_state = graph.invoke(State({'messages': ['Hi my name is Aaron P']}))

print('\n\nupdated_state: ', updated_state)