-- day29/schema_export.sql
-- 导出时间：2026-12-02 18:27:06

CREATE DATABASE IF NOT EXISTS bookloop
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;
USE bookloop;

SET FOREIGN_KEY_CHECKS = 0;

-- ---------- publisher ----------
CREATE TABLE `publisher` (
  `pub_id` int unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(80) NOT NULL,
  `city` varchar(40) NOT NULL DEFAULT '',
  PRIMARY KEY (`pub_id`),
  UNIQUE KEY `uk_publisher_name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='出版社'
;

-- ---------- book ----------
CREATE TABLE `book` (
  `book_id` int unsigned NOT NULL AUTO_INCREMENT,
  `isbn` char(13) NOT NULL,
  `title` varchar(200) NOT NULL,
  `author` varchar(80) NOT NULL,
  `pub_id` int unsigned NOT NULL,
  `category` varchar(20) NOT NULL DEFAULT '未分类',
  `price` decimal(8,2) NOT NULL DEFAULT '0.00',
  `total_copies` smallint unsigned NOT NULL DEFAULT '1',
  `available` smallint unsigned NOT NULL DEFAULT '0',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`book_id`),
  UNIQUE KEY `uk_book_isbn` (`isbn`),
  KEY `idx_book_pub` (`pub_id`),
  KEY `idx_book_category` (`category`),
  CONSTRAINT `fk_book_pub` FOREIGN KEY (`pub_id`) REFERENCES `publisher` (`pub_id`),
  CONSTRAINT `ck_book_available` CHECK (((`available` >= 0) and (`available` <= `total_copies`)))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='图书'
;

-- ---------- reader ----------
CREATE TABLE `reader` (
  `reader_id` int unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(40) NOT NULL,
  `phone` varchar(11) NOT NULL,
  `reg_date` date NOT NULL,
  `status` tinyint NOT NULL DEFAULT '1' COMMENT '1 正常 0 停用',
  PRIMARY KEY (`reader_id`),
  UNIQUE KEY `uk_reader_phone` (`phone`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='读者'
;

-- ---------- loan ----------
CREATE TABLE `loan` (
  `loan_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `book_id` int unsigned NOT NULL,
  `reader_id` int unsigned NOT NULL,
  `borrow_date` date NOT NULL,
  `due_date` date NOT NULL,
  `return_date` date DEFAULT NULL,
  PRIMARY KEY (`loan_id`),
  KEY `idx_loan_book` (`book_id`),
  KEY `idx_loan_reader` (`reader_id`),
  KEY `idx_loan_due` (`due_date`),
  CONSTRAINT `fk_loan_book` FOREIGN KEY (`book_id`) REFERENCES `book` (`book_id`),
  CONSTRAINT `fk_loan_reader` FOREIGN KEY (`reader_id`) REFERENCES `reader` (`reader_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='借阅记录'
;

SET FOREIGN_KEY_CHECKS = 1;
