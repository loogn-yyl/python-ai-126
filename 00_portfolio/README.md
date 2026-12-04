# 作品集

## 项目目录

| 项目 | 一句话 | 技术点 |
| --- | --- | --- |
| [01_contacts_v1](01_contacts_v1/) | 115 行命令行通讯录，数据存 JSON | dict + 文件读写 |
| [02_contacts_v3](02_contacts_v3/) | 拆成 4 个模块，20 个用例全绿 | 类、分层、pytest |
| [03_downloader](03_downloader/) | 限流 + 失败清单 + 串行对照，3 线程比串行快 2.1 倍 | ThreadPoolExecutor、as_completed |
| [04_logtool](04_logtool/) | 解析 nginx 日志，三种输出格式 | 正则、Counter、argparse |

## 怎么跑

Python 3.9+，主路径都只用标准库；`02_contacts_v3` 的测试需要 `pip install pytest`，`03_downloader` 的 `--real` 可选需要 `pip install requests`。

| 项目 | 命令 |
| --- | --- |
| 01_contacts_v1 | `cd 01_contacts_v1 && python3 contacts.py` |
| 02_contacts_v3 | `cd 02_contacts_v3 && python3 -m pytest -q` |
| 03_downloader | `cd 03_downloader && python3 downloader.py` |
| 04_logtool | `cd 04_logtool && python3 logtool.py sample_access.log` |