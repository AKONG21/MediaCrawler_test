#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import pandas as pd
import os
from datetime import datetime

print("脚本开始执行...")

def export_to_excel():
    """导出数据库到Excel文件"""
    print("进入导出函数...")
    
    db_path = "schema/douyin_sqlite.db"
    print(f"数据库路径: {db_path}")
    
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        return
    
    print("连接数据库...")
    conn = sqlite3.connect(db_path)
    
    try:
        print("创建输出目录...")
        output_dir = "exports"
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_file = f"{output_dir}/douyin_data_{timestamp}.xlsx"
        print(f"输出文件: {excel_file}")
        
        print("查询视频数据...")
        contents_query = """
            SELECT 
                aweme_id,
                title,
                desc,
                datetime(create_time, 'unixepoch') as create_time,
                liked_count,
                comment_count,
                share_count,
                collected_count,
                aweme_url
            FROM douyin_aweme
            ORDER BY create_time DESC
        """
        
        df_contents = pd.read_sql_query(contents_query, conn)
        print(f"查询到视频数据: {len(df_contents)} 条")
        
        print("查询评论数据...")
        comments_query = """
            SELECT 
                comment_id,
                aweme_id,
                content,
                nickname,
                ip_location,
                like_count,
                datetime(create_time, 'unixepoch') as create_time
            FROM douyin_aweme_comment
            ORDER BY create_time DESC
        """
        
        df_comments = pd.read_sql_query(comments_query, conn)
        print(f"查询到评论数据: {len(df_comments)} 条")
        
        print("写入Excel文件...")
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df_contents.to_excel(writer, sheet_name='视频内容', index=False)
            df_comments.to_excel(writer, sheet_name='评论数据', index=False)
        
        print(f"导出完成! 文件保存到: {excel_file}")
        
    except Exception as e:
        print(f"导出过程中出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()
        print("数据库连接已关闭")

if __name__ == "__main__":
    print("主函数开始...")
    export_to_excel()
    print("主函数结束")