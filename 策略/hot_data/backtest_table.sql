-- 纪要回测结果表
-- 用于存储基于潮汐定律的量化回测结果

CREATE TABLE IF NOT EXISTS `stock_backtest_results` (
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

-- 使用说明：
-- 1. 如果是新建数据库，直接执行本脚本即可
-- 2. 如果表已存在且需要更新结构，请根据实际情况修改
-- 3. 回测数据会自动保存到此表中，可用于历史回测对比分析

SELECT '纪要回测结果表创建完成！' AS message;

