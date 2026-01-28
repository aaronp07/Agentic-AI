from ollama import chat
from pydantic import BaseModel, Field, ValidationError
from typing import Optional
import requests
import json
import re

MODEL_NAME = 'mistral'

def get_weather(city: str):
    url = f'https://wttr.in/{city.lower()}?format=%C+%t'
    response = requests.get(url)
    
    if response.status_code == 200:
        return f'The weather in {city} is {response.text}'
    
    return 'Something went wrong'

available_tools = {
    'get_weather': get_weather
}

# SYSTEM_PROMPT = """
# You are a tool-using assistant.

# Always respond with ONE valid JSON object and nothing else.

# Format:
# {
#   "step": "TOOL" | "OUTPUT",
#   "tool": "get_weather",
#   "input": "city name",
#   "content": "final answer"
# }

# Rules:
# - If weather is requested, return step=TOOL
# - Otherwise return step=OUTPUT
# - Never explain
# - Never add extra text
# """

SYSTEM_PROMPT = """
    You're an expert AI Assistant in resolving user queries using chain of thought.
    You work on START, PLAN and OUTPUT steps.
    You need to first PLAN what needs to be done. The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an OUTPUT.
    You can also call a tool if required from the list of avilable tools.
    for every tool call wait for the observe step which is the output from the called tool.
    
    Rules:
    - Strictly follow the given JSON output format
    - Only run one step at a time.
    - The sequence of steps is START (where user gives an input), PLAN (that can be multiple times) and finally OUTPUT (which is going to displayed to the user)
    
    Output JSON Format:
    {'step': 'START' | 'PLAN' | 'OUTPUT' | 'TOOL', 'content': 'string', 'tool': 'string', 'input': 'string'}
    
    Available Tools:
    - get_weather(city: str): Take a city name as an input string and returns the weather information about the city.
    
    Example 1:
    START: Hey, can you solve 2 + 3 * 5 / 10
    PLAN: {'step': 'PLAN': 'content': 'Seems like user is interested in math problems'}
    PLAN: {'step': 'PLAN': 'content': 'looking at the problem, we should solve this using BODMAS method'}
    PLAN: {'step': 'PLAN': 'content': 'Yes, The BODMAS is correct thing to be done here'}
    PLAN: {'step': 'PLAN': 'content': 'first we must multiply 3*5 which is 15'}
    PLAN: {'step': 'PLAN': 'content': 'Now the new equation is 2+15/10'}
    PLAN: {'step': 'PLAN': 'content': 'We must perform divide that is 15/10=1.5'}
    PLAN: {'step': 'PLAN': 'content': 'Now the new equation is 2+1.5'}
    PLAN: {'step': 'PLAN': 'content': 'Now finally lets perform the add 3.5'}
    PLAN: {'step': 'PLAN': 'content': 'Great, we have solved and finally left with 3.5 as answer'}
    OUTPUT: {'step': 'OUTPUT': 'content': '3.5'}
    
    Example 2:
    START: What is the weather in delhi?
    PLAN: {'step': 'PLAN': 'content': 'Seems like user is interested in getting a weather of delhi in India'}
    PLAN: {'step': 'PLAN': 'content': 'Lets see if we have any available tool from the list of available tools'}
    PLAN: {'step': 'PLAN': 'content': 'Great, we have get_weather tool available for this query'}
    PLAN: {'step': 'PLAN': 'content': 'I need to call get_weather tool for delhi as input for city'}
    PLAN: {'step': 'TOOL': 'tool': 'get_weather', 'input': 'delhi'}
    PLAN: {'step': 'OBSERVE': 'tool': 'get_weather', 'output': 'The temperature of delhi is cloudy with 20 C'}
    PLAN: {'step': 'PLAN': 'content': 'Great, I got the weather info about delhi'}
    OUTPUT: {'step': 'OUTPUT': 'content': 'The current weather in delhi is 20 C with some cloudy sky'}

"""

class MyOutputFormat(BaseModel):
    step: str = Field(..., description='The ID of the step. Example: PLAN, OUTPUT, TOOL, etc')
    content: Optional[str] = Field(None, description='The optional string content for the step')
    tool: Optional[str] = Field(None, description='The ID of the tool to call')
    input: Optional[str] = Field(None, description='The input params for the tool')
    
def extract_json(text):
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group())
    except:
        return None
    
print('\n\n\n\n')

message_history = [
    {'role': 'system', 'content': SYSTEM_PROMPT}
]

user_query = input('👉 ')

message_history.append({'role': 'user', 'content': user_query})

while True:
    response = chat(
        model=MODEL_NAME,
        messages=message_history
    )
    
    raw_result = response["message"]["content"]
    print("\n🧾 RAW MODEL OUTPUT:\n", raw_result)
    
    parsed = extract_json(raw_result)
    if not parsed:
        print("⚠️ Could not extract JSON — stopping")
        break

    try:
        result = MyOutputFormat.model_validate(parsed)
    except ValidationError as e:
        print("⚠️ JSON schema invalid:\n", e)
        break

    message_history.append({'role': 'assistant', 'content': json.dumps(parsed)})

    if result.step == "TOOL":
        if result.tool not in available_tools:
            print("⚠️ Unknown tool:", result.tool)
            break

        print(f"🛠️ Calling {result.tool}({result.input})")

        tool_result = available_tools[result.tool](result.input)

        tool_message = {
            "step": "OBSERVE",
            "tool": result.tool,
            "input": result.input,
            "output": tool_result
        }

        message_history.append({
            "role": "user",
            "content": json.dumps(tool_message)
        })
        continue

    if result.step == "OUTPUT":
        print("\n🤖 FINAL ANSWER:\n", result.content)
        break

print("\n\n\n")