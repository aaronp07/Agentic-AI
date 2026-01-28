import speech_recognition as sr
from ollama import Client

def main():
    r = sr.Recognizer()
    client = Client()

    with sr.Microphone() as source:
        print("Speak Something...")
        audio = r.listen(source)

    print("Processing Audio... (STT)")
    try:
        text = r.recognize_google(audio)
        print("You said:", text)
        
        SYSTEM_PROMPT = """
            You're an expert voice agent. You are given the transcript of what user has said using voice.
            
            You need to output as if you are an voice agent and whatever you speak will be converted back to audio using AI and played back to user.
        """
        
        response = client.chat(
            model='gemma:2b',
            messages=[
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': text}
            ]
        )
        
        print('AI Response: ', response.message.content)
        
    except sr.UnknownValueError:
        print("Sorry, could not understand audio")
    except sr.RequestError as e:
        print("Google STT error:", e)

main()