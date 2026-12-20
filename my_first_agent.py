import json
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>My first Agent</title>
  <style>
    body { 
        font-family: system-ui, sans-serif; 
        max-width: 720px; 
        margin: 40px auto; 
        padding: 0 16px; 
        background: #f5f5f5;
    }
    #chat { 
        background: #000; 
        border: 1px solid #ddd; 
        border-radius: 8px; 
        padding: 16px; 
        height: 420px; 
        overflow-y: auto; 
        margin-bottom: 12px;
    }
    .msg { 
        margin-bottom: 12px; 
        white-space: pre-wrap;
    }
    .user { 
        font-weight: bold; 
        color: #1a73e8;
    }
    .ai { 
        font-weight: bold; 
        color: #188038;
    }
    form { 
        display: flex;
        gap: 8px;
    }
    input { 
        flex: 1; 
        padding: 10px; 
        font-size: 16px; 
        border: 1px solid #ccc; 
        border-radius: 6px;
    }
    button { 
        padding: 10px 18px;
        font-size: 16px;
        background: #1a73e8; 
        color: #fff; 
        border: none; 
        border-radius: 6px; 
        cursor: pointer; 
    }
    button:disabled { 
        background: #9aa0a6; 
    }
  </style>
</head>
<body>
  <h2>Programming Mentor (qwen2.5:3b)</h2>
  <div id="chat"></div>
  <form id="form">
    <input id="input" type="text" placeholder="Ask a programming question..." autocomplete="off" required />
    <button id="send" type="submit">Send</button>
  </form>

  <script>
    const chat = document.getElementById("chat");
    const form = document.getElementById("form");
    const input = document.getElementById("input");
    const sendBtn = document.getElementById("send");

    const messages = [
      { role: "system", content: "You are a helpful programming mentor." }
    ];

    function addMessage(sender, text, cssClass) {
      const div = document.createElement("div");
      div.className = "msg";
      const label = document.createElement("span");
      label.className = cssClass;
      label.textContent = sender + ": ";
      div.appendChild(label);
      div.appendChild(document.createTextNode(text));
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const question = input.value.trim();
      if (!question) return;

      input.value = "";
      addMessage("You", question, "user");
      messages.push({ role: "user", content: question });

      sendBtn.disabled = true;
      sendBtn.textContent = "...";

      try {
        const res = await fetch("/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ messages })
        });
        const data = await res.json();
        const answer = data.answer || ("Error: " + data.error);
        addMessage("AI", answer, "ai");
        if (data.answer) {
          messages.push({ role: "assistant", content: data.answer });
        }
      } catch (err) {
        addMessage("AI", "Failed to reach local server: " + err, "ai");
      } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "Send";
        input.focus();
      }
    });
  </script>
</body>
</html>
"""
def ask_ai(messages):
    data = {
        "model": "qwen2.5:3b",
        "messages": messages,
        "stream": False
    }
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read())
    return result["message"]["content"]

class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode())

    def do_POST(self):
        if self.path != "/chat":
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))

        try:
            answer = ask_ai(body["messages"])
            payload = {"answer": answer}
            self.send_response(200)
        except Exception as e:
            payload = {"error": str(e)}
            self.send_response(500)

        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode())

if __name__ == "__main__":
    print("Open http://127.0.0.1:8000 in your browser")
    HTTPServer(("127.0.0.1", 8000), ChatHandler).serve_forever()
    