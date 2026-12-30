# p5 · 写 load_pdf：按页返回，metadata 带 page 页码
from pypdf import PdfReader

def load_pdf(path):
    docs = []
    for i, page in enumerate(PdfReader(str(path)).pages, 1):
        docs.append({'page_content': (page.extract_text() or '').strip(),
                     'metadata': {'source': str(path), 'page': i}})
    return docs

docs = load_pdf('pdfs/青柠书店_退换货与售后政策.pdf')
print(len(docs), docs[0]['metadata'], docs[0]['page_content'][:40])
