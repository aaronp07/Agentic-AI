# TypeDict lets define a dictionary with a fixed structure (like a schema)
from typing_extensions import TypedDict

# Annotated allows to attach metadata to a type (used by LangGraph internally)
from typing import Annotated

# add_messages is a helper that tells LangGraph how to merge message lists
from langgraph.graph.message import add_messages

# StateGraph is used to build a node-based workflow (graph)
# START and END are special built-in nodes that define where the graph begins and finishes
from langgraph.graph import StateGraph, START, END

# -------------------------------
# Define the structure of the graph's shared state
# -------------------------------
class State(TypedDict):
    # "messages" will always be a list
    # Annotated tells LangGraph to use add_messages to merge new messages
    # instead of replacing the whole list
    messages: Annotated[list, add_messages]
    
# -------------------------------
# First node function
# -------------------------------
def chatbot(state: State):
    print('\n\nInside Chatbot node: ', state)
    return {'messages': ['Hi, This is a message from Chatbot Node']}

# -------------------------------
# Second node function
# -------------------------------
def samplenode(state: State):
    print('\n\nInside Samplenode node: ', state)
    return {'messages': ['Sample Message Append']}

# -------------------------------
# Build the graph
# -------------------------------

# Create a graph that uses the State schema
graph_builder = StateGraph(State)

# Register nodes in the graph - 'chatbot' and 'samplenode' are node names
graph_builder.add_node('chatbot', chatbot)
graph_builder.add_node('samplenode', samplenode)

# Define execution flow (edges)
graph_builder.add_edge(START, 'chatbot')            # Start → chatbot
graph_builder.add_edge('chatbot', 'samplenode')     # chatbot → samplenode
graph_builder.add_edge('samplenode', END)           # samplenode → End

# Compile the graph into an executable object
graph = graph_builder.compile()

# -------------------------------
# Run the graph
# -------------------------------

# Initial state passed into the graph
updated_state = graph.invoke(State({'messages': ['Hi my name is Aaron Periaysamy']}))

# Print the final state after all nodes run
print('\n\nupdated_state: ', updated_state)