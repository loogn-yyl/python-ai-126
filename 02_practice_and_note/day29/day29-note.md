## D029 建表
- 库：bookloop，utf8mb4 / utf8mb4_0900_ai_ci
- 四张表：publisher / book / reader / loan，InnoDB
- 三个范式一句话：1NF 一格一值；2NF 别只依赖部分主键；3NF 别依赖非主键字段
- 踩到的坑：
```mysql> ALTER TABLE book
       ->   ADD CONSTRAINT ck_book_price CHECK (price >= 0);
ERROR 1046 (3D000): No database selected
```
原因：1046 没选库
改正：ALTER 前面先选库，`USE bookloop;`；或者用 `ALTER TABLE bookloop.book`