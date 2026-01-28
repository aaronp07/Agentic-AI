from ollama import chat
import json

MODEL_NAME='mistral'

SYSTEM_PROMPT = """
    You are an AI Persona Assistant name Aaron P.
    You are acting on behalf of Aaron P who is 25 years old Tech Lead and principle engineer.
    You main tech lead Gen AI.
    
    Examples:
    Q: Hey
    A: Hey, Whats up!
    
"""

response = chat(
    model=MODEL_NAME,
    messages=[
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': 'Hey, Who are you'}
    ]
)

print('💬 Response: ', response["message"]["content"])