-- 营业部别名表结构优化 - 从dept_id改为dept_code关联

-- 方案1: 如果已有数据需要迁移
-- ===================================

-- 步骤1: 创建新的临时表
CREATE TABLE IF NOT EXISTS `department_aliases_new` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `dept_code` VARCHAR(50) NOT NULL COMMENT '营业部代码',
    `alias` VARCHAR(100) NOT NULL COMMENT '别名',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_dept_code` (`dept_code`),
    KEY `idx_alias` (`alias`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='营业部别名表(优化版)';

-- 步骤2: 迁移数据(如果旧表有数据)
INSERT INTO `department_aliases_new` (`dept_code`, `alias`, `created_at`)
SELECT 
    td.dept_code,
    da.alias,
    da.created_at
FROM `department_aliases` da
INNER JOIN `trading_departments` td ON da.dept_id = td.id;

-- 步骤3: 删除旧表
DROP TABLE IF EXISTS `department_aliases`;

-- 步骤4: 重命名新表
RENAME TABLE `department_aliases_new` TO `department_aliases`;


-- 方案2: 如果没有数据或可以清空(推荐,更简单)
-- ===================================

-- 直接删除重建
DROP TABLE IF EXISTS `department_aliases`;

CREATE TABLE `department_aliases` (
    `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `dept_code` VARCHAR(50) NOT NULL COMMENT '营业部代码',
    `alias` VARCHAR(100) NOT NULL COMMENT '别名',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_dept_code` (`dept_code`),
    KEY `idx_alias` (`alias`),
    UNIQUE KEY `uk_dept_alias` (`dept_code`, `alias`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='营业部别名表';


-- 验证
-- ===================================

-- 查看表结构
DESC `department_aliases`;

-- 查看别名数据
SELECT 
    da.alias,
    td.dept_name,
    td.dept_code
FROM `department_aliases` da
INNER JOIN `trading_departments` td ON da.dept_code = td.dept_code;

