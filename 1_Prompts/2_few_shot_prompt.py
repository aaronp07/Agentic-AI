from openai import OpenAI

client = OpenAI(
    api_key=os.getenv('GEMINI_API_KEY'),
    base_url='https://generativelanguage.googleapis.com/v1beta'
)

# Few Shot Prompting: Directly giving the instruct to the model and few examples to the model
SYSTEM_PROMPT = """
You should only and only answer the coding related questions. Do not answer anything else. Your name is Alex.
If user asks something other than coding, just say i don't have information sorry.

Example:
Q: Can you explain the a + b  whole square?
A: I don't have information sorry.

Q: Hey, write a code in python for adding two numbers?
A: def add(a, b):
    return a + b
"""

response = client.chat.completions.create(
    model='gemini-2.5-flash',
    messages=[
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': 'Hey, can you write a + b whole square?'}
    ]
)

print(response.choices[0].message.content)
# 1. Few-Shot Prompting: The model is provided with a few examples before asking it to generate a response.