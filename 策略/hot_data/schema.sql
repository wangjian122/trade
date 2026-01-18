-- ====================================
-- 概念板块数据分析系统 - 数据库脚本
-- ====================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS `stock` 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE `stock`;

-- ====================================
-- 概念板块表
-- ====================================
DROP TABLE IF EXISTS `concept_boards`;

CREATE TABLE `concept_boards` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `date` VARCHAR(20) NOT NULL COMMENT '日期',
    `board_name` VARCHAR(100) NOT NULL COMMENT '板块名称',
    `board_code` VARCHAR(50) NOT NULL COMMENT '板块代码',
    `rank` INT(11) DEFAULT NULL COMMENT '排名',
    `change_percent` FLOAT DEFAULT NULL COMMENT '涨跌幅',
    `total_market_cap` FLOAT DEFAULT NULL COMMENT '总市值',
    `turnover_rate` FLOAT DEFAULT NULL COMMENT '换手率',
    `rise_count` INT(11) DEFAULT NULL COMMENT '上涨家数',
    `fall_count` INT(11) DEFAULT NULL COMMENT '下跌家数',
    `leading_stock` VARCHAR(100) DEFAULT NULL COMMENT '领涨股票',
    `leading_stock_change` FLOAT DEFAULT NULL COMMENT '领涨股票涨跌幅',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    `is_deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否删除 0-否 1-是',
    PRIMARY KEY (`id`),
    KEY `idx_date` (`date`),
    KEY `idx_board_name` (`board_name`),
    KEY `idx_date_board` (`date`, `board_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='概念板块表';


-- ====================================
-- 概念板块成分股表
-- ====================================
DROP TABLE IF EXISTS `concept_stocks`;

CREATE TABLE `concept_stocks` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `date` VARCHAR(20) NOT NULL COMMENT '日期',
    `board_name` VARCHAR(100) NOT NULL COMMENT '板块名称',
    `stock_code` VARCHAR(20) NOT NULL COMMENT '股票代码',
    `stock_name` VARCHAR(100) NOT NULL COMMENT '股票名称',
    `rank` INT(11) DEFAULT NULL COMMENT '排名',
    `latest_price` FLOAT DEFAULT NULL COMMENT '最新价',
    `change_percent` FLOAT DEFAULT NULL COMMENT '涨跌幅',
    `change_amount` FLOAT DEFAULT NULL COMMENT '涨跌额',
    `volume` FLOAT DEFAULT NULL COMMENT '成交量',
    `turnover` FLOAT DEFAULT NULL COMMENT '成交额',
    `amplitude` FLOAT DEFAULT NULL COMMENT '振幅',
    `high` FLOAT DEFAULT NULL COMMENT '最高',
    `low` FLOAT DEFAULT NULL COMMENT '最低',
    `open` FLOAT DEFAULT NULL COMMENT '今开',
    `close_yesterday` FLOAT DEFAULT NULL COMMENT '昨收',
    `volume_ratio` FLOAT DEFAULT NULL COMMENT '量比',
    `turnover_rate` FLOAT DEFAULT NULL COMMENT '换手率',
    `pe_ratio` FLOAT DEFAULT NULL COMMENT '市盈率-动态',
    `total_market_cap` FLOAT DEFAULT NULL COMMENT '总市值',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    `is_deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否删除 0-否 1-是',
    PRIMARY KEY (`id`),
    KEY `idx_date` (`date`),
    KEY `idx_board_name` (`board_name`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_date_board` (`date`, `board_name`),
    KEY `idx_date_stock` (`date`, `stock_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='概念板块成分股表';


-- ====================================
-- 初始化完成
-- ====================================

-- ====================================
-- 交易日历表
-- ====================================
DROP TABLE IF EXISTS `trading_calendar`;

CREATE TABLE `trading_calendar` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `trade_date` VARCHAR(20) NOT NULL COMMENT '交易日期',
    `is_trading_day` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否交易日 0-否 1-是',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_trade_date` (`trade_date`),
    KEY `idx_trade_date` (`trade_date`),
    KEY `idx_is_trading_day` (`is_trading_day`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='交易日历表';

SELECT '数据库初始化完成！' AS message;

