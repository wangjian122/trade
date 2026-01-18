-- 威科夫分析结果表
CREATE TABLE IF NOT EXISTS `stock_analysis_results` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `stock_code` VARCHAR(20) NOT NULL COMMENT '股票代码',
    `stock_name` VARCHAR(100) NOT NULL COMMENT '股票名称',
    `analysis_date` VARCHAR(20) NOT NULL COMMENT '分析日期',
    
    -- 热门概念判断
    `is_hot_concept` TINYINT(1) DEFAULT 0 COMMENT '是否热门概念股 0-否 1-是',
    `hot_concepts` TEXT COMMENT '所属热门概念(逗号分隔)',
    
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

