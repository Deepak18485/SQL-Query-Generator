-- MySQL schema for the application's SQLAlchemy models
-- Existing models:
--   - QueryHistory (backend/models/history.py)

-- 1) Create database (run first)
-- Replace DB_NAME with your actual database name.
-- You can also omit the CREATE DATABASE/USE if you manage them elsewhere.

CREATE DATABASE IF NOT EXISTS `sql_assistant`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE `sql_assistant`;

-- 2) Tables

CREATE TABLE IF NOT EXISTS `query_history` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `prompt` TEXT NOT NULL,
  `generated_sql` TEXT NOT NULL,
  `execution_time_ms` DOUBLE NULL,
  `status` VARCHAR(50) NOT NULL DEFAULT 'generated',
  `error_message` TEXT NULL,
  `created_at` DATETIME NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `ix_query_history_id` (`id`)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
