-- day29/schema.sql
CREATE DATABASE IF NOT EXISTS bookloop
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE bookloop;

DROP TABLE IF EXISTS loan;
DROP TABLE IF EXISTS book;
DROP TABLE IF EXISTS reader;
DROP TABLE IF EXISTS publisher;

CREATE TABLE publisher (
  pub_id  INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name    VARCHAR(80) NOT NULL,
  city    VARCHAR(40) NOT NULL DEFAULT '',
  UNIQUE KEY uk_publisher_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='出版社';

CREATE TABLE book (
  book_id      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  isbn         CHAR(13)     NOT NULL,
  title        VARCHAR(200) NOT NULL,
  author       VARCHAR(80)  NOT NULL,
  pub_id       INT UNSIGNED NOT NULL,
  category     VARCHAR(20)  NOT NULL DEFAULT '未分类',
  price        DECIMAL(8,2) NOT NULL DEFAULT 0.00,
  total_copies SMALLINT UNSIGNED NOT NULL DEFAULT 1,
  available    SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_book_isbn (isbn),
  KEY idx_book_pub (pub_id),
  KEY idx_book_category (category),
  CONSTRAINT fk_book_pub FOREIGN KEY (pub_id) REFERENCES publisher(pub_id),
  CONSTRAINT ck_book_available CHECK (available >=0 AND available <= total_copies)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='图书';

CREATE TABLE reader (
  reader_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name      VARCHAR(40) NOT NULL,
  phone     VARCHAR(11)    NOT NULL,
  reg_date  DATE        NOT NULL,
  status    TINYINT     NOT NULL DEFAULT 1 COMMENT '1 正常 0 停用',
  UNIQUE KEY uk_reader_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='读者';

CREATE TABLE loan (
  loan_id     BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  book_id     INT UNSIGNED NOT NULL,
  reader_id   INT UNSIGNED NOT NULL,
  borrow_date DATE NOT NULL,
  due_date    DATE NOT NULL,
  return_date DATE NULL DEFAULT NULL,
  KEY idx_loan_book (book_id),
  KEY idx_loan_reader (reader_id),
  KEY idx_loan_due (due_date),
  CONSTRAINT fk_loan_book   FOREIGN KEY (book_id)   REFERENCES book(book_id),
  CONSTRAINT fk_loan_reader FOREIGN KEY (reader_id) REFERENCES reader(reader_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='借阅记录';