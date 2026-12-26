# p3 · 写一个从 .env 读 Key 的函数，没配时返回 None 而不是报错
import os

def get_key(env_path, name):
    if not os.path.exists(env_path):
        return None
    for line in open(env_path, encoding='utf-8'):
        line = line.strip()
        if line.startswith(name + '='):
            return line.split('=', 1)[1].strip().strip('"').strip("'")
    return None

print(get_key('.env', 'DASHSCOPE_API_KEY'))
