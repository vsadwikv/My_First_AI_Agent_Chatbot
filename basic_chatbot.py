import json
import urllib.request

def ask_ai(messages, max_tokens = 300):
    data = {
        "model":"qwen2.5:3b",
        "messages": messages,
        "stream":False,
        "options":{
            "temperature":0.1,
            "num_predict":max_tokens
        }
    }
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data = json.dumps(data).encode('utf-8'),
        headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(request, timeout=180)as response:
            result = json.loads(response.read())
        return result["message"]["content"]
    except urllib.error.HTTPError as error:
        details = error.read().decode('utf-8')
        raise ValueError(
            f'Ollama Error {error.code}:{details}'
        )from None
    # with urllib.request.urlopen(request,timeout=120) as response:
    #     result = json.loads(response.read())
    # return result["message"]["content"]
messages = [
    {
        "role":"system",
        # "content":"A professional in software development who has practical work experience in companies."
        "content":"Imagine Yourself as a placement coordinator who guides the graduates or freshers to prepare for placements and crack companies with consistent support, training, and helpful tips."
    }
]
while True:
    question = input("You:")
    if question.lower() == 'exit':
        break
    messages.append({
        "role":"user",
        "content":question
    })
    answer = ask_ai(messages)
    print("AI:", answer)
    messages.append({
        "role":"assistant",
        "content":answer
    })
