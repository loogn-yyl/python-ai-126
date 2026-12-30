# loaders.py
from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument

def load_pdf(path):
    docs = []
    for i, page in enumerate(PdfReader(str(path)).pages, 1):
        text = (page.extract_text() or '').strip()
        docs.append({'page_content': text, 'metadata': {'source': Path(path).name, 'page': i}})
    return docs

def load_docs(path):
    d = DocxDocument(str(path))
    paras = [p.text.strip() for p in d.paragraphs if p.text.strip()]
    return [{'page_content': '\n'.join(paras), 'metadata': {'source': Path(path).name}}]

def load_md(path):
    text = Path(path).read_text(encoding='utf-8')
    return [{'page_content': text, 'metadata': {'source': Path(path).name}}]
