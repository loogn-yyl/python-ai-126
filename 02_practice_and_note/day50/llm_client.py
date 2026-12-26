# llm_client.py · 三家 OpenAI 兼容接口的统一封装（requests 版）
import os
import time
import requests

PROVIDERS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-v4-flash",
        "key_env": "DEEPSEEK_API_KEY",
        "price": (1.0, 2.0),      # 元 / 百万 token（输入, 输出）
    },
    "qwen": {
        "base_url": "https://cn-beijing.maas.qianwenaiapi.com/compatible-mode/v1",
        "model": "qwen-plus",
        "key_env": "DASHSCOPE_API_KEY",
        "price": (0.96, 2.4),     # 千问AI平台 qwen-plus 非思考模式
    },
    "zhipu": {
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "model": "glm-4-flash-250414",
        "key_env": "ZHIPU_API_KEY",
        "price": (0.0, 0.0),      # 免费模型
    },
}


def load_env(path=".env"):
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def chat(provider, prompt, system="你是一个简洁的中文助手。",
         temperature=0.3, max_tokens=512, timeout=60, max_retries=3):
    """调用一家模型，返回 (回答文本, usage 字典, 估算费用元)。"""
    load_env()
    cfg = PROVIDERS[provider]
    key = os.environ.get(cfg["key_env"])
    if not key:
        raise RuntimeError("缺少环境变量 %s，请检查 .env" % cfg["key_env"])
    url = cfg["base_url"].rstrip("/") + "/chat/completions"
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    payload = {
        "model": cfg["model"],
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    for attempt in range(max_retries):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=timeout)
            if r.status_code == 429 or r.status_code >= 500:
                wait = 2 ** attempt
                print("  %s 返回 %d，%d 秒后重试…" % (provider, r.status_code, wait))
                time.sleep(wait)
                continue
            if r.status_code != 200:
                raise RuntimeError("%s HTTP %d: %s" % (provider, r.status_code, r.text[:200]))
            data = r.json()
            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            pin, pout = cfg["price"]
            cost = (usage.get("prompt_tokens", 0) * pin
                    + usage.get("completion_tokens", 0) * pout) / 1_000_000
            return text, usage, cost
        except requests.RequestException as e:
            if attempt == max_retries - 1:
                raise
            wait = 2 ** attempt
            print("  网络异常（%s），%d 秒后重试…" % (type(e).__name__, wait))
            time.sleep(wait)
    raise RuntimeError("%s 重试 %d 次仍失败" % (provider, max_retries))


if __name__ == "__main__":
    for name in ["qwen"]:    # 先只测试 qwen
    # for name in PROVIDERS:
        text, usage, cost = chat(name, "在 AI 大模型和 API 计费的语境下，用一句话解释什么是 Token。")
        print("[%s] %s" % (name, text))
        print("  tokens:", usage.get("total_tokens"), " 估算费用: %.6f 元" % cost)