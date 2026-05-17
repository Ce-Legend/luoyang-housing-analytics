-- 洛阳市二手房数据分析系统 - 数据库初始化脚本
-- 创建数据库
CREATE DATABASE IF NOT EXISTS luoyang_house DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE luoyang_house;

-- 二手房原始数据表
DROP TABLE IF EXISTS house_raw;
CREATE TABLE house_raw (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500) COMMENT '房源标题',
    community VARCHAR(200) COMMENT '小区名称',
    district VARCHAR(50) COMMENT '行政区',
    area VARCHAR(100) COMMENT '商圈/平台区域',
    address VARCHAR(300) COMMENT '详细地址',
    house_type VARCHAR(50) COMMENT '户型',
    building_area DECIMAL(10,2) COMMENT '建筑面积(平方米)',
    floor VARCHAR(50) COMMENT '楼层信息',
    orientation VARCHAR(50) COMMENT '朝向',
    decoration VARCHAR(50) COMMENT '装修情况',
    building_year VARCHAR(20) COMMENT '建造年份',
    total_price DECIMAL(12,2) COMMENT '总价(万元)',
    unit_price DECIMAL(10,2) COMMENT '单价(元/平方米)',
    tags VARCHAR(500) COMMENT '标签',
    source VARCHAR(50) COMMENT '数据来源',
    source_url VARCHAR(500) COMMENT '来源链接',
    crawl_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '爬取时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_community (community),
    INDEX idx_district (district),
    INDEX idx_area (area),
    INDEX idx_total_price (total_price)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='二手房原始数据';

-- 二手房清洗后数据表
DROP TABLE IF EXISTS house_cleaned;
CREATE TABLE house_cleaned (
    id INT AUTO_INCREMENT PRIMARY KEY,
    raw_id INT COMMENT '原始数据ID',
    community VARCHAR(200) COMMENT '小区名称',
    district VARCHAR(50) COMMENT '行政区',
    area VARCHAR(100) COMMENT '商圈',
    house_type VARCHAR(50) COMMENT '户型描述',
    room_num INT COMMENT '房间数',
    hall_num INT COMMENT '厅数',
    bathroom_num INT COMMENT '卫生间数',
    building_area DECIMAL(10,2) COMMENT '建筑面积(平方米)',
    floor_level VARCHAR(20) COMMENT '楼层高低(高/中/低)',
    total_floor INT COMMENT '总楼层数',
    orientation VARCHAR(50) COMMENT '朝向',
    decoration_level INT COMMENT '装修等级(1-5)',
    building_age INT COMMENT '房龄(年)',
    total_price DECIMAL(12,2) COMMENT '总价(万元)',
    unit_price DECIMAL(10,2) COMMENT '单价(元/平方米)',
    source VARCHAR(50) COMMENT '数据来源',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_district (district),
    INDEX idx_total_price (total_price),
    INDEX idx_unit_price (unit_price)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='二手房清洗后数据';

-- 用户表
DROP TABLE IF EXISTS sys_user;
CREATE TABLE sys_user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password VARCHAR(100) NOT NULL COMMENT '密码',
    nickname VARCHAR(50) COMMENT '昵称',
    role VARCHAR(20) DEFAULT 'USER' COMMENT '角色(ADMIN/USER)',
    status INT DEFAULT 1 COMMENT '状态(1正常 0禁用)',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统用户表';

-- 插入演示用户。公开版仅用于本地 demo，生产环境请改为哈希密码和真实权限体系。
INSERT INTO sys_user (username, password, nickname, role) VALUES 
('demo_admin', 'change-me-admin', '演示管理员', 'ADMIN'),
('demo_user', 'change-me-user', '演示用户', 'USER');

-- 预测记录表
DROP TABLE IF EXISTS prediction_record;
CREATE TABLE prediction_record (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT COMMENT '用户ID',
    room_num INT COMMENT '房间数',
    hall_num INT COMMENT '厅数',
    building_area DECIMAL(10,2) COMMENT '建筑面积',
    floor_level VARCHAR(20) COMMENT '楼层',
    decoration_level INT COMMENT '装修等级',
    building_age INT COMMENT '房龄',
    district VARCHAR(50) COMMENT '区域',
    predicted_price DECIMAL(12,2) COMMENT '预测价格(万元)',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='房价预测记录表';

SELECT '数据库初始化完成!' AS message;

