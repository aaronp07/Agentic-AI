from typing_extensions import TypedDict
from typing import Optional, Literal
from langgraph.graph import StateGraph, START, END
from ollama import Client

client = Client()

class State(TypedDict):
    user_query: str
    llm_output: Optional[str]
    is_good: Optional[bool]
    
def chatbot(state: State):
    print('Chatbot Node: ', state)
    response = client.chat(
            model='llama3',
            messages=[
                {'role': 'user', 'content': state['user_query']}
            ]
        )
    state['llm_output'] = response.message.content
    return state

def evaluate_response(state: State) -> Literal['chatbot_mistral', 'endnode']:
    print('Evaluate Node: ', state)
    if True:
        return "endnode"
    
    return "chatbot_mistral"
    
def chatbot_mistral(state: State):
    print('Chatbot Mistral Node: ', state)
    response = client.chat(
        model='mistral',
        messages=[
            {'role': 'user', 'content': state['user_query']}
        ]
    )
    state['llm_output'] = response.message.content
    return state

def endnode(state: State):
    print('End Node: ', state)
    return state

graph_builder = StateGraph(State)

graph_builder.add_node('chatbot', chatbot)
graph_builder.add_node('chatbot_mistral', chatbot_mistral)
graph_builder.add_node('endnode', endnode)

graph_builder.add_edge(START, 'chatbot')
graph_builder.add_conditional_edges('chatbot', evaluate_response, {'chatbot_mistral': 'chatbot_mistral', 'endnode': 'endnode'})
graph_builder.add_edge('chatbot_mistral', 'endnode')
graph_builder.add_edge('endnode', END)

graph = graph_builder.compile()

updated_state = graph.invoke(State({'user_query': 'Hey, what is 2+2?'}))
print("\nFinal State:\n", updated_state)
