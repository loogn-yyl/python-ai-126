# main.py
import argparse
import sys

from service import (StockEmpty, borrow, get_book, give_back, hot_books, seed)
from db import SessionLocal
from models import Book

def cmd_show(args):
    data = get_book(args.book_id)
    if data is None:
        print(f"没有 id={args.book_id} 这本书")
        return 1
    print(f"《{data['title']}》 {data['author']}  "
          f"库存 {data['stock']}  定价 {data['price']}  "
          f"出版社 {data['publisher']}")
    return 0

def cmd_borrow(args):
    try:
        r = borrow(args.reader_id, args.book_id)
    except StockEmpty as e:
        print(f"借阅失败：{e}")
        return 1
    with SessionLocal() as s:
        b = s.get(Book, args.book_id)
        print(f"借阅成功：loan_id={r['loan_id']}  "
              f"《{b.title}》 剩余库存 {b.stock}")
    return 0

def cmd_top(args):
    for i, (title, n) in enumerate(hot_books(args.n), 1):
        print(f"{i}. {title}  借出 {n} 次")
    return 0

def cmd_seed(args):
    seed()
    return 0

def cmd_return(args):
    try:
        r = give_back(args.loan_id)
    except ValueError as e:
        print(f"还书失败：{e}")
        return 1
    print(f"归还成功：loan_id={r['loan_id']}  "
          f"book_id={r['book_id']}  库存 +1")
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("seed").set_defaults(func=cmd_seed)

    p1 = sub.add_parser("show")
    p1.add_argument("book_id", type=int)
    p1.set_defaults(func=cmd_show)

    p2 = sub.add_parser("borrow")
    p2.add_argument("reader_id", type=int)
    p2.add_argument("book_id", type=int)
    p2.set_defaults(func=cmd_borrow)

    p3 = sub.add_parser("return")
    p3.add_argument("loan_id", type=int)
    p3.set_defaults(func=cmd_return)

    p4 = sub.add_parser("top")
    p4.add_argument("-n", type=int, default=5)
    p4.set_defaults(func=cmd_top)

    args = ap.parse_args()
    sys.exit(args.func(args))
