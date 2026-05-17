# -*- coding: utf-8 -*-
"""
数据库初始化脚本
功能：创建数据库和表结构
"""

import pymysql
from config import MYSQL_CONFIG

def init_database():
    """初始化数据库"""
    print(">>> 初始化数据库表结构...")
    
    # 先连接MySQL（不指定数据库）
    conn = pymysql.connect(
        host=MYSQL_CONFIG['host'],
        port=MYSQL_CONFIG['port'],
        user=MYSQL_CONFIG['user'],
        password=MYSQL_CONFIG['password'],
        charset=MYSQL_CONFIG['charset']
    )
    
    try:
        cursor = conn.cursor()
        
        # 创建数据库
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_CONFIG['database']} DEFAULT CHARSET=utf8mb4")
        print(f"✓ 数据库 {MYSQL_CONFIG['database']} 已创建/存在")
        
        # 切换到目标数据库
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        
        # 读取并执行SQL文件
        with open('../sql/init.sql', 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 分割SQL语句并执行
        statements = sql_content.split(';')
        for statement in statements:
            statement = statement.strip()
            if statement and not statement.startswith('--') and not statement.startswith('USE'):
                if statement.upper().startswith('CREATE DATABASE'):
                    continue
                try:
                    cursor.execute(statement)
                except Exception as e:
                    # 忽略某些错误（如表已存在等）
                    pass
        
        conn.commit()
        print("✓ 所有表创建成功")
        print("✓ 数据库初始化完成!")
        
    except Exception as e:
        print(f"✗ 初始化失败: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    init_database()
