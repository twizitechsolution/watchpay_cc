-- =====================================================================
-- WatchPay Payment Gateway — Standalone MySQL Database Schema (aaPanel)
-- Engine: InnoDB | Charset: utf8mb4_unicode_ci
-- Compatible with MySQL 5.7+, MySQL 8.0+, and MariaDB 10.5+
-- =====================================================================
-- NOTE: After creating the database in aaPanel and importing this file
-- (or directly running `python manage.py migrate` which creates all tables
-- including Django auth/session/admin tables), run:
--   python manage.py migrate --fake-initial
--   python manage.py createsuperuser
-- =====================================================================

CREATE DATABASE IF NOT EXISTS `watchpay_db`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `watchpay_db`;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- 1. Platform Configuration (Singleton — zero hardcoded merchant keys)
CREATE TABLE IF NOT EXISTS `gateway_platformconfig` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `rspay_merchant_id` VARCHAR(64) NULL,
  `rspay_secret_key` VARCHAR(128) NULL,
  `rspay_base_url` VARCHAR(256) NOT NULL DEFAULT 'https://api.rs-pay.cc',
  `watchpay_enabled` TINYINT(1) NOT NULL DEFAULT 1,
  `watchpay_base_url` VARCHAR(256) NOT NULL DEFAULT 'https://api.wataiglobal.com',
  `watchpay_mch_id` VARCHAR(64) NULL,
  `watchpay_payin_key` VARCHAR(128) NULL,
  `watchpay_payout_key` VARCHAR(128) NULL,
  `watchpay_pay_type` VARCHAR(16) NOT NULL DEFAULT '101',
  `watchpay_bank_code` VARCHAR(32) NOT NULL DEFAULT 'IDPT0001',
  `site_base_url` VARCHAR(256) NULL,
  `deposit_expiry_minutes` INT NOT NULL DEFAULT 60,
  `platform_name` VARCHAR(100) NOT NULL DEFAULT 'WatchPay',
  `support_email` VARCHAR(100) NOT NULL DEFAULT 'support@watchpay.com',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Default singleton WatchPay config row (credentials intentionally blank — set via Admin Panel)
INSERT INTO `gateway_platformconfig`
  (`id`, `watchpay_enabled`, `watchpay_base_url`, `watchpay_pay_type`, `watchpay_bank_code`, `site_base_url`, `deposit_expiry_minutes`, `platform_name`, `support_email`)
VALUES
  (1, 1, 'https://api.wataiglobal.com', '101', 'IDPT0001', 'https://watchpay.cc', 60, 'WatchPay', 'support@watchpay.cc')
ON DUPLICATE KEY UPDATE `id` = `id`;

-- 2. Sub-Merchants (Client Accounts)
CREATE TABLE IF NOT EXISTS `gateway_merchant` (
  `id` CHAR(32) NOT NULL,
  `user_id` INT NULL UNIQUE,
  `name` VARCHAR(200) NOT NULL,
  `email` VARCHAR(254) NOT NULL UNIQUE,
  `phone` VARCHAR(20) NULL,
  `merchant_id` VARCHAR(32) NOT NULL UNIQUE,
  `api_key` CHAR(32) NOT NULL UNIQUE,
  `api_secret` VARCHAR(128) NOT NULL,
  `wallet_balance` DECIMAL(18,4) NOT NULL DEFAULT 0.0000,
  `pending_balance` DECIMAL(18,4) NOT NULL DEFAULT 0.0000,
  `is_active` TINYINT(1) NOT NULL DEFAULT 1,
  `notify_url` VARCHAR(500) NULL,
  `redirect_url` VARCHAR(500) NULL,
  `ip_whitelist` LONGTEXT NULL,
  `deposit_fee_percent` DECIMAL(5,2) NOT NULL DEFAULT 7.50,
  `withdrawal_fee_percent` DECIMAL(5,2) NOT NULL DEFAULT 7.50,
  `created_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Deposit Orders (Pay-in)
CREATE TABLE IF NOT EXISTS `gateway_depositorder` (
  `id` CHAR(32) NOT NULL,
  `merchant_id` CHAR(32) NOT NULL,
  `merchant_order_id` VARCHAR(64) NOT NULL,
  `platform_order_id` VARCHAR(64) NOT NULL UNIQUE,
  `gateway` VARCHAR(32) NOT NULL DEFAULT 'watchpay',
  `gateway_order_no` VARCHAR(64) NULL,
  `rspay_order_id` VARCHAR(64) NULL,
  `amount` DECIMAL(18,2) NOT NULL,
  `actual_amount` DECIMAL(18,2) NOT NULL DEFAULT 0.00,
  `currency` VARCHAR(10) NOT NULL DEFAULT 'INR',
  `fee_charged` DECIMAL(18,4) NOT NULL DEFAULT 0.0000,
  `net_amount` DECIMAL(18,4) NOT NULL DEFAULT 0.0000,
  `status` VARCHAR(16) NOT NULL DEFAULT 'PENDING',
  `pay_url` LONGTEXT NULL,
  `utr` VARCHAR(32) NULL,
  `ext` VARCHAR(256) NULL,
  `user_name` VARCHAR(128) NOT NULL,
  `notify_url` VARCHAR(256) NOT NULL,
  `admin_note` LONGTEXT NULL,
  `is_test` TINYINT(1) NOT NULL DEFAULT 0,
  `rspay_callback_raw` JSON NULL,
  `created_at` DATETIME(6) NOT NULL,
  `completed_at` DATETIME(6) NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uniq_merchant_order` (`merchant_id`, `merchant_order_id`),
  KEY `idx_dep_status` (`status`),
  KEY `idx_dep_utr` (`utr`),
  KEY `idx_dep_gateway_order_no` (`gateway_order_no`),
  KEY `idx_dep_created_at` (`created_at`),
  CONSTRAINT `fk_dep_merchant` FOREIGN KEY (`merchant_id`) REFERENCES `gateway_merchant` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Withdrawal Orders (Pay-out)
CREATE TABLE IF NOT EXISTS `gateway_withdrawalorder` (
  `id` CHAR(32) NOT NULL,
  `merchant_id` CHAR(32) NOT NULL,
  `merchant_order_id` VARCHAR(64) NOT NULL,
  `platform_order_id` VARCHAR(64) NOT NULL UNIQUE,
  `gateway` VARCHAR(32) NOT NULL DEFAULT 'watchpay',
  `gateway_order_no` VARCHAR(64) NULL,
  `rspay_order_id` VARCHAR(64) NULL,
  `amount` DECIMAL(18,2) NOT NULL,
  `currency` VARCHAR(10) NOT NULL DEFAULT 'INR',
  `fee_charged` DECIMAL(18,4) NOT NULL DEFAULT 0.0000,
  `net_amount` DECIMAL(18,4) NOT NULL DEFAULT 0.0000,
  `account_name` VARCHAR(128) NOT NULL,
  `account_number` VARCHAR(64) NOT NULL,
  `ifsc_code` VARCHAR(64) NOT NULL,
  `bank_code` VARCHAR(32) NULL,
  `notify_url` VARCHAR(500) NULL,
  `status` VARCHAR(16) NOT NULL DEFAULT 'PENDING',
  `fail_reason` LONGTEXT NULL,
  `admin_note` LONGTEXT NULL,
  `utr` VARCHAR(64) NULL,
  `ext` VARCHAR(256) NULL,
  `rspay_callback_raw` JSON NULL,
  `created_at` DATETIME(6) NOT NULL,
  `completed_at` DATETIME(6) NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uniq_wd_merchant_order` (`merchant_id`, `merchant_order_id`),
  KEY `idx_wd_status` (`status`),
  KEY `idx_wd_utr` (`utr`),
  KEY `idx_wd_gateway_order_no` (`gateway_order_no`),
  KEY `idx_wd_created_at` (`created_at`),
  CONSTRAINT `fk_wd_merchant` FOREIGN KEY (`merchant_id`) REFERENCES `gateway_merchant` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Webhook Audit Logs
CREATE TABLE IF NOT EXISTS `gateway_webhooklog` (
  `id` CHAR(32) NOT NULL,
  `direction` VARCHAR(16) NOT NULL,
  `order_type` VARCHAR(16) NOT NULL,
  `payload` JSON NOT NULL,
  `response_sent` LONGTEXT NULL,
  `created_at` DATETIME(6) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_wh_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. User 2FA Security Table
CREATE TABLE IF NOT EXISTS `gateway_usersecurity` (
  `id` CHAR(32) NOT NULL,
  `user_id` INT NOT NULL UNIQUE,
  `two_factor_secret` VARCHAR(255) NULL,
  `two_factor_enabled` TINYINT(1) NOT NULL DEFAULT 0,
  `two_factor_confirmed_at` DATETIME(6) NULL,
  `force_two_factor_setup` TINYINT(1) NOT NULL DEFAULT 1,
  `must_change_password` TINYINT(1) NOT NULL DEFAULT 0,
  `password_changed_at` DATETIME(6) NULL,
  `last_two_factor_verified_at` DATETIME(6) NULL,
  `created_at` DATETIME(6) NOT NULL,
  `updated_at` DATETIME(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Security Audit Logs
CREATE TABLE IF NOT EXISTS `gateway_securityauditlog` (
  `id` CHAR(32) NOT NULL,
  `user_id` INT NULL,
  `action` VARCHAR(64) NOT NULL,
  `ip_address` VARCHAR(45) NULL,
  `user_agent` LONGTEXT NULL,
  `details` LONGTEXT NULL,
  `created_at` DATETIME(6) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_audit_action` (`action`),
  KEY `idx_audit_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
