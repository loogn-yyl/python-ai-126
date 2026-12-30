# chunk_stats.py · 把文档切成 chunks 并统计长度分布
import csv
import statistics
from pathlib import Path

from pypdf import PdfReader

SEPS = ['\n\n', '\n', '。', '；', '，', ' ', '']
SIZE = 300
BASE = Path(__file__).resolve().parent

def split_text(text, separators, size):
    if len(text) <= size:
        return [text] if text.strip() else []
    sep = separators[0]
    if sep and sep in text:
        parts = text.split(sep)
        chunks, cur = [], ''
        for p in parts:
            add = p + sep if cur else p
            if len(cur) + len(add) <= size:
                cur += add
            else:
                if cur:
                    chunks.append(cur)
                cur = p + sep if len(p) <= size else p
        if cur:
            chunks.append(cur)
        out = []
        for c in chunks:
            if len(c) <= size:
                out.append(c)
            else:
                out.extend(split_text(c, separators[1:], size))
        return out
    return [text[i:i + size] for i in range(0, len(text), size)]

def load_any(path):
    """返回 [(source, text), ...]；PDF 按页返回，md/txt 整份返回。"""
    if path.suffix.lower() == '.pdf':
        out = []
        for i, page in enumerate(PdfReader(str(path)).pages, 1):
            t = (page.extract_text() or '').strip()
            if t:
                out.append(('%s#p%d' % (path.name, i), t))
        return out
    return [(path.name, path.read_text(encoding='utf-8'))]

def main():
    files = sorted((BASE / 'pdfs').glob('*.pdf'))
    if not files:
        files = sorted((BASE / 'data').glob('*.md'))
    rows = []
    for f in files:
        for source, text in load_any(f):
            for i, chunk in enumerate(split_text(text, SEPS, SIZE), 1):
                rows.append({
                    'source': source,
                    'index': i,
                    'length': len(chunk),
                    'preview': chunk[:40].replace('\n', ' '),
                    'text': chunk,
                })
    out_dir = BASE / 'output'
    out_dir.mkdir(exist_ok=True)
    with open(out_dir / 'chunks.csv', 'w', encoding='utf-8', newline='') as fp:
        cols = ['source', 'index', 'length', 'preview', 'text']
        w = csv.DictWriter(fp, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in cols})

    lens = [r['length'] for r in rows]
    lines = ['文件数: %d  总块数: %d  平均长度: %.1f' % (len(files), len(rows), statistics.mean(lens)),
             'min: %d  max: %d  中位数: %s' % (min(lens), max(lens), statistics.median(lens)),
             '超长块(> %d): %d' % (SIZE, sum(1 for x in lens if x > SIZE)),
             '长度直方图（每 %d 字一档）:' % (SIZE // 3)]
    step = max(1, SIZE // 3)
    for lo in range(0, SIZE, step):
        hi = SIZE + 1 if lo + step >= SIZE else lo + step
        n = sum(1 for x in lens if lo <= x < hi)
        lines.append('  %3d-%3d: %s %d' % (lo, lo + step, '#' * n, n))
    (out_dir / 'stats.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))

if __name__ == '__main__':
    main()
