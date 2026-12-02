1. `mysql -uroot < schema.sql` 创建数据库，无返回   
   `mysql -uroot bookloop -e "SHOW TABLES;"` 确认表，返回    
   ```
   +--------------------+
   | Tables_in_bookloop |
   +--------------------+
   | book               |
   | loan               |
   | publisher          |
   | reader             |
   +--------------------+
   ```

2. `order(order_no, customer_name, customer_phones, product_list, product_price, category_name, category_discount)`   
   1NF：customer_phones 一格多号码；product_list 一格多商品。   
   2NF：若主键是 (order_no, product_id)，customer_name 只依赖 order_no，product_price 只依赖 product_id，都是部分依赖。    
   3NF：category_name 依赖 product_id（传递）；category_discount 依赖 category_name，而 category_name 不是主键。    
   治法：拆成 orders / order_items / products / categories / customer_phones 五张表。

3. 给 book 加一个字段 available（可借册数），要求「不能小于 0，也不能大于 total_copies」。写出 ALTER 语句，然后用三条 UPDATE 分别试 -1、total_copies+1 和正常值，确认前两条被拦下。  
   - **顺序很重要**：字段 → 约束 → 数据 → 三条 UPDATE（适用于空表，表内有数据需要先清洗旧数据）
   ```
   USE bookloop;

   ALTER TABLE book
     ADD COLUMN available SMALLINT UNSIGNED NOT NULL DEFAULT 0 AFTER total_copies;

   ALTER TABLE book
     ADD CONSTRAINT ck_book_available
     CHECK (available >=0 AND available <= total_copies);

   INSERT INTO publisher (name, city) VALUES ('人民文学出版社', '北京');

   INSERT INTO book (isbn, title, author, pub_id, price, total_copies, available)
     VALUES ('9787020002207', '红楼梦', '曹雪芹', 1, 59.70, 5, 0);
   
   UPDATE book SET available = -1               WHERE book_id =1;
   UPDATE book SET available = total_copies + 1 WHERE book_id =1;
   UPDATE book SET available = 3                WHERE book_id =1;

   SELECT book_id, title, total_copies, available FROM book WHERE book_id =1\G
   ```
   - 结果
   ```
   ERROR 1264 (22003): Out of range value for column 'available' at row 1
   ERROR 3819 (HY000): Check constraint 'ck_book_available' is violated.
   Query OK, 1 row affected (0.001 sec)
   Rows matched: 1  Changed: 1  Warnings: 0

   *************************** 1. row ***************************
        book_id: 1
          title: 红楼梦
   total_copies: 5
      available: 3
   1 row in set (0.000 sec)
   ```

4. 把 reader.phone 从 CHAR(11) 改成 VARCHAR(20)，理由是「以后可能存带 +86 的号码」。改完用 DESC reader 确认，并说出：为什么这个改动在表里有数据时可能变慢？
   - 该类型：
   ```
   USE bookloop;

   ALTER TABLE reader MODIFY COLUMN phone VARCHAR(20) NOT NULL;

   DESC reader;
   ```
   - 输出：
   ```
   +-----------+--------------+------+-----+---------+----------------+
   | Field     | Type         | Null | Key | Default | Extra          |
   +-----------+--------------+------+-----+---------+----------------+
   | reader_id | int unsigned | NO   | PRI | NULL    | auto_increment |
   | name      | varchar(40)  | NO   |     | NULL    |                |
   | phone     | varchar(20)  | NO   | UNI | NULL    |                |
   | reg_date  | date         | NO   |     | NULL    |                |
   | status    | tinyint      | NO   |     | 1       |                |
   +-----------+--------------+------+-----+---------+----------------+
   5 rows in set (0.001 sec)
   ```
   - 原因：改类型无法只改定义，必须把整张表逐行重写，因此变慢

5. 一条 SQL 查出 bookloop 库里所有表的表名、引擎、字符集、注释、行数估算。提示：information_schema.TABLES。
   ```
   SELECT TABLE_NAME, ENGINE, TABLE_COLLATION, TABLE_COMMENT, TABLE_ROWS
   FROM information_schema.TABLES
   WHERE TABLE_SCHEMA = 'bookloop'
   ORDER BY TABLE_NAME;
   ```
   结果：
   ```
   +------------+--------+--------------------+---------------+------------+
   | TABLE_NAME | ENGINE | TABLE_COLLATION    | TABLE_COMMENT | TABLE_ROWS |
   +------------+--------+--------------------+---------------+------------+
   | book       | InnoDB | utf8mb4_0900_ai_ci | 图书          |          1 |
   | loan       | InnoDB | utf8mb4_0900_ai_ci | 借阅记录      |          0 |
   | publisher  | InnoDB | utf8mb4_0900_ai_ci | 出版社        |          1 |
   | reader     | InnoDB | utf8mb4_0900_ai_ci | 读者          |          0 |
   +------------+--------+--------------------+---------------+------------+
   4 rows in set (0.003 sec)
   ```

6. 查 bookloop 库里所有字段：表名、字段名、类型、是否可空、默认值。按「表名 + 字段顺序」排好。提示：information_schema.COLUMNS，ORDER BY TABLE_NAME, ORDINAL_POSITION。
   ```
   SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_DEFAULT
   FROM information_schema.COLUMNS
   WHERE TABLE_SCHEMA = 'bookloop'
   ORDER BY TABLE_NAME, ORDINAL_POSITION;
   ```
   结果：
```
+------------+--------------+-------------------+-------------+-------------------+
| TABLE_NAME | COLUMN_NAME  | COLUMN_TYPE       | IS_NULLABLE | COLUMN_DEFAULT    |
+------------+--------------+-------------------+-------------+-------------------+
| book       | book_id      | int unsigned      | NO          | NULL              |
| book       | isbn         | char(13)          | NO          | NULL              |
| book       | title        | varchar(200)      | NO          | NULL              |
| book       | author       | varchar(80)       | NO          | NULL              |
| book       | pub_id       | int unsigned      | NO          | NULL              |
| book       | category     | varchar(20)       | NO          | 未分类            |
| book       | price        | decimal(8,2)      | NO          | 0.00              |
| book       | total_copies | smallint unsigned | NO          | 1                 |
| book       | available    | smallint unsigned | NO          | 0                 |
| book       | created_at   | datetime          | NO          | CURRENT_TIMESTAMP |
| loan       | loan_id      | bigint unsigned   | NO          | NULL              |
| loan       | book_id      | int unsigned      | NO          | NULL              |
| loan       | reader_id    | int unsigned      | NO          | NULL              |
| loan       | borrow_date  | date              | NO          | NULL              |
| loan       | due_date     | date              | NO          | NULL              |
| loan       | return_date  | date              | YES         | NULL              |
| publisher  | pub_id       | int unsigned      | NO          | NULL              |
| publisher  | name         | varchar(80)       | NO          | NULL              |
| publisher  | city         | varchar(40)       | NO          |                   |
| reader     | reader_id    | int unsigned      | NO          | NULL              |
| reader     | name         | varchar(40)       | NO          | NULL              |
| reader     | phone        | varchar(20)       | NO          | NULL              |
| reader     | reg_date     | date              | NO          | NULL              |
| reader     | status       | tinyint           | NO          | 1                 |
+------------+--------------+-------------------+-------------+-------------------+
24 rows in set (0.002 sec)
```

7. 故意制造三种失败：外键、唯一键、非空。把三条报错原文（含错误码）抄进笔记。然后回答：如果只看到 ERROR 1452，第一反应应该查什么？
   - ① 外键：pub_id 不存在
   ```
   INSERT INTO book (isbn, title, author, pub_id)
   VALUES ('9780000000001', '孤儿书', '某人', 9999);
   ```
   结果：`ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`bookloop`.`book`, CONSTRAINT `fk_book_pub` FOREIGN KEY (`pub_id`) REFERENCES `publisher` (`pub_id`))`

   - ② UNIQUE：ISBN 重复
   ```
   INSERT INTO book (isbn, title, author, pub_id)
   VALUES ('9787020002207', '红楼梦（重复）', '曹雪芹', 1);
   ```
   结果：`ERROR 1062 (23000): Duplicate entry '9787020002207' for key 'book.uk_book_isbn'`

   - ③ NOT NULL：title 为空
   ```
   INSERT INTO book (isbn, title, author, pub_id)
   VALUES ('9780000000002', NULL, '某人', 1);
   ```
   结果：`ERROR 1048 (23000): Column 'title' cannot be null`

   - 只看到 ERROR 1452，第一反应查父表 —— `SELECT * FROM publisher WHERE pub_id = 9999`，空的就是原因。三种成因：值写错 / 父行在别的事务里未提交或已回滚 / 两列类型字符集不一致导致比较并不相等。

8. 用 SHOW CREATE TABLE 把四张表的 DDL 全部导出，拼成一个 day29/schema_export.sql。验证方法：删库重建——DROP DATABASE bookloop; 之后用导出的文件恢复，再 SHOW TABLES 应该看到四张表。这是你第一次做「备份与恢复」，D035 的小项目会正式用到。    
   - 已写入脚本，执行命令：`bash no8_schema_export.sh`     
   结果：
```
4
-- day29/schema_export.sql
-- 导出时间：2026-12-02 17:40:20

CREATE DATABASE IF NOT EXISTS bookloop
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE bookloop;

SET FOREIGN_KEY_CHECKS = 0;

-- ---------- publisher ----------
CREATE TABLE `publisher` (
```
   - 继续执行
   ```
   mysql -e "DROP DATABASE bookloop;"
   mysql < schema_export.sql
   mysql -e "SHOW TABLES FROM bookloop;"
   ```
   结果：
   ```
   +--------------------+
   | Tables_in_bookloop |
   +--------------------+
   | book               |
   | loan               |
   | publisher          |
   | reader             |
   +--------------------+
   ```