#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import asyncio
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from async_sqlite_db import AsyncSqliteDB


async def init_douyin_database():
    """初始化抖音专用数据库"""
    # 读取SQL脚本
    schema_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schema")
    sql_file = os.path.join(schema_dir, "douyin_sqlite.sql")
    
    if not os.path.exists(sql_file):
        print(f"SQL文件不存在: {sql_file}")
        return False
    
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_script = f.read()
    
    # 初始化数据库
    db = AsyncSqliteDB(config.SQLITE_DB_PATH)
    
    try:
        await db.executescript(sql_script)
        print(f"抖音数据库初始化成功: {config.SQLITE_DB_PATH}")
        
        # 验证表是否创建成功
        tables = await db.query("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name LIKE 'douyin%'
            ORDER BY name
        """)
        
        print("已创建的表:")
        for table in tables:
            print(f"  - {table['name']}")
            
        return True
        
    except Exception as e:
        print(f"数据库初始化失败: {e}")
        return False


if __name__ == "__main__":
    success = asyncio.run(init_douyin_database())
    if success:
        print("\n✅ 抖音数据库初始化完成")
    else:
        print("\n❌ 抖音数据库初始化失败")
        sys.exit(1)