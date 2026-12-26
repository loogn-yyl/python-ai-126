# stream_demo.py · 流式输出（Qwen 为例）
import json, os, requests

key = os.environ["DASHSCOPE_API_KEY"]
r = requests.post(
    "https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1/chat/completions",
    headers={"Authorization": "Bearer" + key, "Content-Type": "application/json"},
    json={
        "model": "qwen-plus",
        "messages": [{"role": "user", "content": "用三句话介绍 Python。"}],
        "stream": True,
    },
    stream=True,
    timeout=60,
)
for line in r.iter_lines(decode_unicode=True):
    if not line or not line.startswith("data: "):
        continue
    data = line[6:]
    if data == "[DONE]":
        break
    delta = json.loads(data)["choices"][0]["delta"].get("content") or ""
    print(delta, end="", flush=True)
