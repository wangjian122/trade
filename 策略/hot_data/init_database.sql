-- ====================================
-- 概念板块数据分析系统 - 完整数据库初始化脚本
-- 版本: 1.0
-- 更新日期: 2026-01-20
-- ====================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS `stock` 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE `stock`;

-- ====================================
-- 1. 概念板块表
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
-- 2. 概念板块成分股表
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
    `turnover_rate` FLOAT DEFAULT NULL COMMENT '换手率',
    `pe_ratio` FLOAT DEFAULT NULL COMMENT '市盈率-动态',
    `pb_ratio` FLOAT DEFAULT NULL COMMENT '市净率',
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
-- 3. 交易日历表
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


-- ====================================
-- 4. 威科夫分析结果表
-- ====================================
DROP TABLE IF EXISTS `stock_analysis_results`;

CREATE TABLE `stock_analysis_results` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(20) NOT NULL COMMENT '股票代码',
    `stock_name` VARCHAR(100) NOT NULL COMMENT '股票名称',
    `analysis_date` VARCHAR(20) NOT NULL COMMENT '分析日期',
    
    -- 热门概念判断
    `is_hot_concept` TINYINT(1) DEFAULT 0 COMMENT '是否热门概念股 0-否 1-是',
    `hot_concepts` TEXT COMMENT '所属热门概念(逗号分隔)',
    `hot_concept_top5_count` INT DEFAULT 0 COMMENT '近两周前5次数',
    `hot_concept_ranks` VARCHAR(100) COMMENT '当天排名(逗号分隔)',
    `hot_concept_reason` VARCHAR(200) COMMENT '热门原因',
    
    -- 板块信息
    `board_name` VARCHAR(100) DEFAULT NULL COMMENT '所属板块',
    `board_rank` INT(11) DEFAULT NULL COMMENT '板块排名',
    
    -- 周线趋势分析
    `week_trend_pass` TINYINT(1) DEFAULT 0 COMMENT '周线趋势是否通过 0-否 1-是',
    `week_trend_reason` TEXT COMMENT '周线趋势分析原因',
    `week_volume_increase` TINYINT(1) DEFAULT NULL COMMENT '周线成交量是否上涨',
    `week_price_increase` TINYINT(1) DEFAULT NULL COMMENT '周线涨幅是否上涨',
    `week_wyckoff_pass` TINYINT(1) DEFAULT NULL COMMENT '周线是否符合威科夫定律',
    
    -- 日线趋势分析
    `day_trend_pass` TINYINT(1) DEFAULT 0 COMMENT '日线趋势是否通过 0-否 1-是',
    `day_trend_reason` TEXT COMMENT '日线趋势分析原因',
    `day_has_benchmark_volume` TINYINT(1) DEFAULT NULL COMMENT '是否有标杆量能',
    `day_benchmark_date` VARCHAR(20) DEFAULT NULL COMMENT '标杆量能日期',
    `day_benchmark_ratio` FLOAT DEFAULT NULL COMMENT '标杆量能倍数',
    `day_volume_increase` TINYINT(1) DEFAULT NULL COMMENT '日线成交量是否上涨',
    `day_price_increase` TINYINT(1) DEFAULT NULL COMMENT '日线涨幅是否上涨',
    `day_wyckoff_pass` TINYINT(1) DEFAULT NULL COMMENT '日线是否符合威科夫定律',
    
    -- 15分钟潮汐分析
    `tide_pass` TINYINT(1) DEFAULT 0 COMMENT '潮汐分析是否通过 0-否 1-是',
    `tide_reason` TEXT COMMENT '潮汐分析原因',
    `tide_max_volume` FLOAT DEFAULT NULL COMMENT '当天15分钟最大成交量',
    `tide_max_time` VARCHAR(20) DEFAULT NULL COMMENT '最大成交量时间',
    `tide_volume_increase` TINYINT(1) DEFAULT NULL COMMENT '潮汐成交量是否上涨',
    `tide_price_increase` TINYINT(1) DEFAULT NULL COMMENT '潮汐涨幅是否上涨',
    `tide_wyckoff_pass` TINYINT(1) DEFAULT NULL COMMENT '潮汐是否符合威科夫定律',
    
    -- 个股分析
    `stock_week_pass` TINYINT(1) DEFAULT 0 COMMENT '个股周线是否通过 0-否 1-是',
    `stock_day_pass` TINYINT(1) DEFAULT 0 COMMENT '个股日线是否通过 0-否 1-是',
    `stock_tide_pass` TINYINT(1) DEFAULT 0 COMMENT '个股潮汐是否通过 0-否 1-是',
    
    -- 综合评分和结论
    `total_score` INT(11) DEFAULT NULL COMMENT '综合评分(0-100)',
    `pass_status` VARCHAR(20) DEFAULT NULL COMMENT '通过状态: passed/failed/warning',
    `summary` TEXT COMMENT '分析总结',
    `advice` TEXT COMMENT '操作建议',
    
    -- 详细数据
    `detail_data` TEXT COMMENT '详细分析数据(JSON)',
    
    -- 时间戳
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    
    PRIMARY KEY (`id`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_analysis_date` (`analysis_date`),
    KEY `idx_pass_status` (`pass_status`),
    KEY `idx_total_score` (`total_score`),
    KEY `idx_stock_date` (`stock_code`, `analysis_date`),
    UNIQUE KEY `uk_stock_date` (`stock_code`, `analysis_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='股票威科夫分析结果表';


-- ====================================
-- 5. 纪要回测结果表
-- ====================================
DROP TABLE IF EXISTS `stock_backtest_results`;

CREATE TABLE `stock_backtest_results` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(20) NOT NULL COMMENT '股票代码',
    `stock_name` VARCHAR(100) NOT NULL COMMENT '股票名称',
    `start_date` VARCHAR(20) NOT NULL COMMENT '回测开始日期',
    `end_date` VARCHAR(20) NOT NULL COMMENT '回测结束日期',
    
    -- 收益指标
    `initial_cash` FLOAT COMMENT '初始资金',
    `final_value` FLOAT COMMENT '期末资产',
    `total_return` FLOAT COMMENT '总收益率(%)',
    
    -- 风险指标
    `sharpe_ratio` FLOAT COMMENT '夏普比率',
    `max_drawdown` FLOAT COMMENT '最大回撤(%)',
    `max_drawdown_period` INT COMMENT '最大回撤持续天数',
    
    -- 交易统计
    `total_trades` INT COMMENT '总交易次数',
    `win_trades` INT COMMENT '盈利次数',
    `lose_trades` INT COMMENT '亏损次数',
    `win_rate` FLOAT COMMENT '胜率(%)',
    
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX `idx_stock_code` (`stock_code`),
    INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='股票回测结果表（纪要回测）';


-- ====================================
-- 6. 营业部表
-- ====================================
DROP TABLE IF EXISTS `trading_departments`;

CREATE TABLE `trading_departments` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    `dept_code` VARCHAR(50) NOT NULL UNIQUE COMMENT '营业部代码',
    `dept_name` VARCHAR(200) NOT NULL COMMENT '营业部名称',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    
    INDEX `idx_dept_code` (`dept_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='营业部基础信息表';


-- ====================================
-- 7. 营业部别名表
-- ====================================
DROP TABLE IF EXISTS `department_aliases`;

CREATE TABLE `department_aliases` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    `dept_code` VARCHAR(50) NOT NULL COMMENT '营业部代码',
    `alias` VARCHAR(100) NOT NULL COMMENT '别名',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX `idx_dept_code` (`dept_code`),
    INDEX `idx_alias` (`alias`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='营业部别名表';


-- ====================================
-- 8. 营业部交易记录表
-- ====================================
DROP TABLE IF EXISTS `dept_trading_records`;

CREATE TABLE `dept_trading_records` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    `dept_code` VARCHAR(50) NOT NULL COMMENT '营业部代码',
    `dept_name` VARCHAR(200) COMMENT '营业部名称',
    `stock_code` VARCHAR(20) COMMENT '股票代码',
    `stock_name` VARCHAR(100) COMMENT '股票名称',
    `trade_date` VARCHAR(20) COMMENT '交易日期',
    `direction` VARCHAR(20) COMMENT '买卖方向',
    `rank` INT COMMENT '排名',
    `buy_amount` FLOAT COMMENT '买入金额',
    `sell_amount` FLOAT COMMENT '卖出金额',
    `net_amount` FLOAT COMMENT '净额',
    `reason` TEXT COMMENT '上榜原因',
    `change_percent` FLOAT COMMENT '涨跌幅',
    `close_price` FLOAT COMMENT '收盘价',
    `change_1d` FLOAT COMMENT '1日后涨跌幅',
    `change_2d` FLOAT COMMENT '2日后涨跌幅',
    `change_3d` FLOAT COMMENT '3日后涨跌幅',
    `change_5d` FLOAT COMMENT '5日后涨跌幅',
    `change_10d` FLOAT COMMENT '10日后涨跌幅',
    `change_20d` FLOAT COMMENT '20日后涨跌幅',
    `change_30d` FLOAT COMMENT '30日后涨跌幅',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    
    INDEX `idx_dept_code` (`dept_code`),
    INDEX `idx_stock_code` (`stock_code`),
    INDEX `idx_trade_date` (`trade_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='营业部交易记录表';


-- ====================================
-- 初始化完成提示
-- ====================================
SELECT '====================================';
SELECT '数据库初始化完成！';
SELECT '已创建 8 张数据表：';
SELECT '  1. concept_boards - 概念板块表';
SELECT '  2. concept_stocks - 概念板块成分股表';
SELECT '  3. trading_calendar - 交易日历表';
SELECT '  4. stock_analysis_results - 威科夫分析结果表';
SELECT '  5. stock_backtest_results - 纪要回测结果表';
SELECT '  6. trading_departments - 营业部基础信息表';
SELECT '  7. department_aliases - 营业部别名表';
SELECT '  8. dept_trading_records - 营业部交易记录表';
SELECT '====================================';

