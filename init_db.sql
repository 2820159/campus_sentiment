-- 校园网络舆情监测与分析平台 - 数据库初始化脚本
-- 创建时间: 2026-03-01

-- 创建数据库
CREATE DATABASE IF NOT EXISTS campus_sentiment 
    DEFAULT CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

USE campus_sentiment;

-- =============================================
-- 1. 用户表
-- =============================================
CREATE TABLE IF NOT EXISTS `users` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `username`      VARCHAR(64)  NOT NULL UNIQUE COMMENT '用户名',
    `password_hash` VARCHAR(256) NOT NULL COMMENT '密码哈希',
    `email`         VARCHAR(120) UNIQUE COMMENT '邮箱',
    `real_name`     VARCHAR(64) COMMENT '真实姓名',
    `role`          ENUM('admin','analyst','viewer') NOT NULL DEFAULT 'viewer' COMMENT '角色',
    `is_active`     TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
    `last_login`    DATETIME COMMENT '最后登录时间',
    `created_at`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_username` (`username`),
    INDEX `idx_role` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- =============================================
-- 2. 舆情数据表
-- =============================================
CREATE TABLE IF NOT EXISTS `posts` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `title`         VARCHAR(512) NOT NULL COMMENT '标题',
    `content`       TEXT NOT NULL COMMENT '内容',
    `source`        VARCHAR(64) NOT NULL DEFAULT '未知来源' COMMENT '来源平台',
    `url`           VARCHAR(1024) COMMENT '原文链接',
    `author`        VARCHAR(128) COMMENT '发布者',
    `publish_time`  DATETIME NOT NULL COMMENT '发布时间',
    `likes`         INT NOT NULL DEFAULT 0 COMMENT '点赞数',
    `comments`      INT NOT NULL DEFAULT 0 COMMENT '评论数',
    `shares`        INT NOT NULL DEFAULT 0 COMMENT '转发数',
    `sentiment`     ENUM('positive','negative','neutral') NOT NULL DEFAULT 'neutral' COMMENT '情感倾向',
    `sentiment_score` FLOAT NOT NULL DEFAULT 0.0 COMMENT '情感得分(-1到1)',
    `topic`         VARCHAR(64) COMMENT '主题分类',
    `keywords`      VARCHAR(512) COMMENT '提取的关键词(逗号分隔)',
    `status`        ENUM('normal','warning','danger') NOT NULL DEFAULT 'normal' COMMENT '舆情状态',
    `is_processed`  TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已处理',
    `created_at`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '入库时间',
    INDEX `idx_publish_time` (`publish_time`),
    INDEX `idx_sentiment` (`sentiment`),
    INDEX `idx_source` (`source`),
    INDEX `idx_status` (`status`),
    INDEX `idx_topic` (`topic`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='舆情数据表';

-- =============================================
-- 3. 关键词预警表
-- =============================================
CREATE TABLE IF NOT EXISTS `keywords` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `keyword`       VARCHAR(128) NOT NULL COMMENT '关键词',
    `category`      VARCHAR(64) NOT NULL COMMENT '分类(校园安全/教学管理/学生生活等)',
    `level`         ENUM('danger','warning','notice') NOT NULL DEFAULT 'notice' COMMENT '预警级别',
    `is_active`     TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
    `hit_count`     INT NOT NULL DEFAULT 0 COMMENT '命中次数',
    `created_by`    INT COMMENT '创建者ID',
    `created_at`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_keyword` (`keyword`),
    INDEX `idx_category` (`category`),
    INDEX `idx_level` (`level`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='关键词预警配置表';

-- =============================================
-- 4. 预警记录表
-- =============================================
CREATE TABLE IF NOT EXISTS `alerts` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `keyword_id`    INT NOT NULL COMMENT '触发关键词ID',
    `post_id`       INT NOT NULL COMMENT '触发文章ID',
    `keyword`       VARCHAR(128) NOT NULL COMMENT '关键词(冗余)',
    `level`         ENUM('danger','warning','notice') NOT NULL COMMENT '预警级别',
    `alert_time`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '预警时间',
    `status`        ENUM('pending','handling','resolved') NOT NULL DEFAULT 'pending' COMMENT '处理状态',
    `handler_id`    INT COMMENT '处理人ID',
    `handle_note`   TEXT COMMENT '处理备注',
    `handle_time`   DATETIME COMMENT '处理时间',
    INDEX `idx_alert_time` (`alert_time`),
    INDEX `idx_status` (`status`),
    INDEX `idx_level` (`level`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='预警记录表';

-- =============================================
-- 5. 分析报告表
-- =============================================
CREATE TABLE IF NOT EXISTS `reports` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `title`         VARCHAR(256) NOT NULL COMMENT '报告标题',
    `summary`       TEXT COMMENT '摘要',
    `content`       LONGTEXT COMMENT '报告正文(HTML)',
    `report_type`   ENUM('daily','weekly','monthly','event') NOT NULL DEFAULT 'daily' COMMENT '报告类型',
    `start_date`    DATE COMMENT '统计开始日期',
    `end_date`      DATE COMMENT '统计结束日期',
    `total_posts`   INT NOT NULL DEFAULT 0 COMMENT '统计帖子数',
    `positive_rate` FLOAT NOT NULL DEFAULT 0.0 COMMENT '正面比例',
    `negative_rate` FLOAT NOT NULL DEFAULT 0.0 COMMENT '负面比例',
    `neutral_rate`  FLOAT NOT NULL DEFAULT 0.0 COMMENT '中性比例',
    `created_by`    INT COMMENT '创建者ID',
    `created_at`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_report_type` (`report_type`),
    INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='分析报告表';

-- =============================================
-- 6. 系统日志表
-- =============================================
CREATE TABLE IF NOT EXISTS `sys_logs` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`       INT COMMENT '操作用户ID',
    `username`      VARCHAR(64) COMMENT '操作用户名',
    `action`        VARCHAR(128) NOT NULL COMMENT '操作类型',
    `detail`        TEXT COMMENT '操作详情',
    `ip_addr`       VARCHAR(64) COMMENT 'IP地址',
    `created_at`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX `idx_user_id` (`user_id`),
    INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统操作日志';

-- =============================================
-- 初始化数据
-- =============================================

-- 管理员账号 (密码: admin123)
INSERT INTO `users` (`username`, `password_hash`, `email`, `real_name`, `role`) VALUES
('admin', 'pbkdf2:sha256:260000$tGMtxqPxEgwBzmrP$7a4c91b0a4c474f08b6c3a5e2d9f1b8e3c7d5f2a9b6e4c1d8f5a3b7e2c9d4f1', 'admin@campus.edu.cn', '系统管理员', 'admin'),
('analyst', 'pbkdf2:sha256:260000$tGMtxqPxEgwBzmrP$7a4c91b0a4c474f08b6c3a5e2d9f1b8e3c7d5f2a9b6e4c1d8f5a3b7e2c9d4f1', 'analyst@campus.edu.cn', '舆情分析员', 'analyst');

-- 预设关键词预警
INSERT INTO `keywords` (`keyword`, `category`, `level`) VALUES
('打架', '校园安全', 'danger'),
('斗殴', '校园安全', 'danger'),
('火灾', '校园安全', 'danger'),
('盗窃', '校园安全', 'warning'),
('骚扰', '校园安全', 'warning'),
('挂科', '教学管理', 'notice'),
('期末', '教学管理', 'notice'),
('挂科', '教学管理', 'warning'),
('抄袭', '教学管理', 'warning'),
('食堂', '学生生活', 'notice'),
('宿舍', '学生生活', 'notice'),
('投诉', '学生生活', 'warning'),
('停水', '学生生活', 'warning'),
('停电', '学生生活', 'warning'),
('辅导员', '教学管理', 'notice'),
('奖学金', '教学管理', 'notice'),
('心理', '学生生活', 'warning'),
('抑郁', '学生生活', 'danger'),
('欺凌', '校园安全', 'danger'),
('网贷', '学生生活', 'danger');
