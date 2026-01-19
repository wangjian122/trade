-- 为威科夫分析结果表添加热门概念趋势字段
-- 执行日期: 2026-01-19

-- 添加近两周前5次数字段
ALTER TABLE stock_analysis_results 
ADD COLUMN IF NOT EXISTS hot_concept_top5_count INT DEFAULT 0 COMMENT '近两周前5次数';

-- 添加当天排名字段
ALTER TABLE stock_analysis_results 
ADD COLUMN IF NOT EXISTS hot_concept_ranks VARCHAR(100) COMMENT '当天排名(逗号分隔)';

-- 添加热门原因字段
ALTER TABLE stock_analysis_results 
ADD COLUMN IF NOT EXISTS hot_concept_reason VARCHAR(200) COMMENT '热门原因';

-- 查看表结构
DESC stock_analysis_results;

SELECT '热门概念判断字段添加完成！' AS message;

