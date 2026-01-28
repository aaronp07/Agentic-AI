import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv('GEMINI_API_KEY'),
    base_url='https://generativelanguage.googleapis.com/v1beta'
)

# Zero Shot Prompting: Directly giving the instruct to the model
SYSTEM_PROMPT = 'You should only and only answer the coding related questions. Do not answer anything else. Your name is Alexa. If user asks something other than coding, just say I do not have information sorry.'

response = client.chat.completions.create(
    model='gemini-2.5-flash',
    messages=[
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': 'Hey, can you write a python code to translate hello to hindi'}
    ]
)

print(response.choices[0].message.content)
#1. Zero-Shot Prompting: The model is given a direct question or task without prior examples.