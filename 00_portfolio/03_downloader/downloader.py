"""03 多线程批量下载器：限流、收集失败清单、能改成并发抓标题"""
import re
import sys
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

URLS = [f"https://site{i}.com/file{i}.zip" for i in range(1, 6)]
REAL_URLS = ["https://www.baidu.com", "https://www.qq.com", "https://www.163.com"]

BROKEN = "site3"
WORKERS = 3

def download(item):
    """模拟一次下载。耗时随序号递增，方便观察完成顺序。"""
    i, url = item
    time.sleep(0.05 * i)
    if BROKEN in url:
        raise ConnectionError(f"连不上 {BROKEN}")
    return f"{url} -> {100 * i} 字节下载完成"

def fetch_title(item):
    """真抓版：requests 抓页面，正则取标题。"""
    import requests

    _, url = item
    resp = requests.get(url, timeout=5)
    resp.raise_for_status()
    m = re.search(r"<title[^>]*>(.*?)</title>", resp.text, re.S | re.I)
    return f"{url} -> {m.group(1).strip() if m else '(无标题)'}"

def run_serial(urls, job=download):
    """串行基线。同样的 job，一个一个跑，用来和线程池对照。"""
    ok, fail = [], []
    start = time.perf_counter()
    for item in enumerate(urls, 1):
        try:
            ok.append(job(item))
        except Exception:
            fail.append(item[1])
    return ok, fail, time.perf_counter() - start

def batch(urls, workers=WORKERS, job=download, verbose=True):
    """线程池批量执行，返回（成功结果，失败清单，耗时，峰值并发）。"""
    ok, fail = [], []
    running = 0
    peak = 0
    lock = threading.Lock()

    def task(item):
        nonlocal running, peak
        with lock:
            running += 1
            peak = max(peak, running)
        try:
            return job(item)
        finally:
            with lock:
                running -= 1

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(task, it): it[1] for it in enumerate(urls, 1)}
        for f in as_completed(futures):
            url = futures[f]
            try:
                ok.append(f.result())
                if verbose:
                    print(f"完成 {url}")
            except Exception as e:
                fail.append(url)
                if verbose:
                    print(f"失败 {url} ({type(e).__name__})")

    return ok, fail, time.perf_counter() - start, peak

def main():
    real = "--real" in sys.argv[1:]
    urls = REAL_URLS if real else URLS
    job = fetch_title if real else download

    if real:
        try:
            import requests
        except ImportError:
            sys.exit("--real 需要 requests：pip install requests")
        print(f"真抓 {len(urls)} 个网页标题，{WORKERS} 个线程")
    else:
        print(f"模拟下载 {len(urls)} 个任务，{WORKERS} 个线程")

    ok, fail, cost, peak = batch(urls, WORKERS, job)
    print()
    print(f"成功 {len(ok)} 个，失败 {len(fail)} 个")
    if fail:
        print(f"失败清单: {fail}")
    print(f"并发峰值 {peak} 个（上限 {WORKERS}）")

    if not real:
        ok_s, _, cost_s = run_serial(urls, job)
        assert sorted(ok_s) == sorted(ok), "串行和并发的结果不一致"
        print(f"串行对照 {cost_s:.2f} s -> 并发 {cost:.2f} s，快 {cost_s / cost:.1f} 倍")

if __name__ == "__main__":
    main()
