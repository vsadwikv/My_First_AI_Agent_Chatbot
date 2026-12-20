# 1st python program to get response using ollama

import json
import urllib.request # this line is always madatory.
data = {
    "model":"qwen2.5:3b",
    "messages": [
        {
            "role":"user",
            "content":"""
            As an Agentic Engineer Explain about ollama and how it is used in the current generation, how ollama can be connected with vs code manually,
            using hte python file how ollama can be connected and utilized properly.
            """
        }
    ],
    "stream":False
}
## requests are always required to access the ollama.
request = urllib.request.Request(
    "http://127.0.0.1:11434/api/chat",
    data = json.dumps(data).encode(),
    headers={"Content-Type":"application/json"}
)
with urllib.request.urlopen(request,timeout=120) as response:
    result = json.loads(response.read())
print(result["message"]["content"])
