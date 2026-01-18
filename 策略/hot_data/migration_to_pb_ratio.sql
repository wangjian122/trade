-- ====================================
-- 数据库字段修改脚本
-- 将量比(volume_ratio)和总市值(total_market_cap)改为市净率(pb_ratio)
-- ====================================

USE `stock`;

-- 备份现有数据（可选，建议执行）
-- CREATE TABLE concept_stocks_backup AS SELECT * FROM concept_stocks;

-- 删除旧字段
ALTER TABLE `concept_stocks` DROP COLUMN `volume_ratio`;
ALTER TABLE `concept_stocks` DROP COLUMN `total_market_cap`;

-- 添加新字段
ALTER TABLE `concept_stocks` ADD COLUMN `pb_ratio` FLOAT DEFAULT NULL COMMENT '市净率' AFTER `pe_ratio`;

-- 验证修改结果
DESC `concept_stocks`;

SELECT '字段修改完成！' AS message;

