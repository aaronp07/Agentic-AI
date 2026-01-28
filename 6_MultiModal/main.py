from ollama import Client

client = Client()

response = client.chat(
        model='llava',
        messages=[
            {
                'role': 'user',
                'content': 'Generate a caption for this image in about 50 words',
                'images': ['image.jpeg']
            }
        ]
    )

print(response.message.content)