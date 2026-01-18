-- 为营业部交易记录表添加后续涨跌幅字段

-- 方案1: 如果表不存在或可以重建（推荐）
-- ========================================
DROP TABLE IF EXISTS `dept_trading_records`;

CREATE TABLE `dept_trading_records` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `dept_code` VARCHAR(50) NOT NULL COMMENT '营业部代码',
    `dept_name` VARCHAR(200) DEFAULT NULL COMMENT '营业部名称',
    `stock_code` VARCHAR(20) NOT NULL COMMENT '股票代码',
    `stock_name` VARCHAR(100) NOT NULL COMMENT '股票名称',
    `trade_date` VARCHAR(20) NOT NULL COMMENT '交易日期',
    `direction` VARCHAR(20) DEFAULT NULL COMMENT '买卖方向',
    `rank` INT(11) DEFAULT NULL COMMENT '排名',
    `buy_amount` FLOAT DEFAULT NULL COMMENT '买入金额(万)',
    `sell_amount` FLOAT DEFAULT NULL COMMENT '卖出金额(万)',
    `net_amount` FLOAT DEFAULT NULL COMMENT '净额(万)',
    `reason` VARCHAR(200) DEFAULT NULL COMMENT '上榜原因',
    `change_percent` FLOAT DEFAULT NULL COMMENT '当日涨跌幅',
    `close_price` FLOAT DEFAULT NULL COMMENT '收盘价',
    
    -- 新增：后续涨跌幅字段
    `change_1d` FLOAT DEFAULT NULL COMMENT '1日后涨跌幅',
    `change_2d` FLOAT DEFAULT NULL COMMENT '2日后涨跌幅',
    `change_3d` FLOAT DEFAULT NULL COMMENT '3日后涨跌幅',
    `change_5d` FLOAT DEFAULT NULL COMMENT '5日后涨跌幅',
    `change_10d` FLOAT DEFAULT NULL COMMENT '10日后涨跌幅',
    `change_20d` FLOAT DEFAULT NULL COMMENT '20日后涨跌幅',
    `change_30d` FLOAT DEFAULT NULL COMMENT '30日后涨跌幅',
    
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    PRIMARY KEY (`id`),
    KEY `idx_dept_code` (`dept_code`),
    KEY `idx_stock_code` (`stock_code`),
    KEY `idx_trade_date` (`trade_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='营业部龙虎榜交易记录表';


-- 方案2: 如果表已存在且有数据需要保留
-- ========================================
-- 逐个添加新字段
ALTER TABLE `dept_trading_records` ADD COLUMN `change_1d` FLOAT DEFAULT NULL COMMENT '1日后涨跌幅';
ALTER TABLE `dept_trading_records` ADD COLUMN `change_2d` FLOAT DEFAULT NULL COMMENT '2日后涨跌幅';
ALTER TABLE `dept_trading_records` ADD COLUMN `change_3d` FLOAT DEFAULT NULL COMMENT '3日后涨跌幅';
ALTER TABLE `dept_trading_records` ADD COLUMN `change_5d` FLOAT DEFAULT NULL COMMENT '5日后涨跌幅';
ALTER TABLE `dept_trading_records` ADD COLUMN `change_10d` FLOAT DEFAULT NULL COMMENT '10日后涨跌幅';
ALTER TABLE `dept_trading_records` ADD COLUMN `change_20d` FLOAT DEFAULT NULL COMMENT '20日后涨跌幅';
ALTER TABLE `dept_trading_records` ADD COLUMN `change_30d` FLOAT DEFAULT NULL COMMENT '30日后涨跌幅';

-- 修改当日涨跌幅的注释
ALTER TABLE `dept_trading_records` MODIFY COLUMN `change_percent` FLOAT DEFAULT NULL COMMENT '当日涨跌幅';


-- 验证
-- ========================================
-- 查看表结构
DESC `dept_trading_records`;

-- 查看数据示例
SELECT 
    stock_code,
    stock_name,
    trade_date,
    change_percent AS '当日',
    change_1d AS '1日后',
    change_3d AS '3日后',
    change_5d AS '5日后',
    change_10d AS '10日后'
FROM `dept_trading_records`
LIMIT 10;

