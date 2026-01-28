from ollama import chat
import json

MODEL_NAME='llama3' #"qwen2.5" or "llama3", "mistral"

SYSTEM_PROMPT = """
    You're an expert AI Assistant in resolving user queries using chain of thought.
    You work on START, PLAN and OUTPUT steps.
    You need to first PLAN what needs to be done. The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an OUTPUT.
    
    Rules:
    - Strictly follow the given JSON output format
    - Only run one step at a time.
    - The sequence of steps is START (where user gives an input), PLAN (that can be multiple times) and finally OUTPUT (which is going to displayed to the user)
    
    Output JSON Format:
    {'step': 'START' | 'PLAN' | 'OUTPUT', 'content': 'string'}
    
    Example:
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

"""

print('\n\n\n\n')

message_history = [
    {'role': 'system', 'content': SYSTEM_PROMPT}
]

user_query = input('👉 ')

message_history.append({'role': 'user', 'content': user_query})

while True:
    response = chat(
        model=MODEL_NAME,
        #response_format={'type': 'json_object'},
        messages=message_history
    )
    
    raw_result = response["message"]["content"]
    message_history.append({'role': 'assistant', 'content': raw_result})
    try:
        parsed_result = json.loads(raw_result)
    except json.JSONDecodeError:
        print("⚠️ Model did not return valid JSON:")
        print(raw_result)
        continue
    
    if parsed_result.get('step') == 'START':
        print('🔥', parsed_result.get('content'))
        continue
    
    if parsed_result.get('step') == 'PLAN':
        print('🧠', parsed_result.get('content'))
        
    if parsed_result.get('step') == 'OUTPUT':
        print('🤖', parsed_result.get('content'))
        break      
print('\n\n\n\n')