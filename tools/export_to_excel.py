#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import pandas as pd
import json
import os
from datetime import datetime


def export_to_excel():
    """导出数据库到Excel文件"""
    db_path = "schema/douyin_sqlite.db"
    
    print(f"开始导出数据库: {db_path}")
    
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        return
    
    print("数据库文件存在，开始连接...")
    # 连接数据库
    conn = sqlite3.connect(db_path)
    
    try:
        # 创建输出目录
        output_dir = "exports"
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_file = f"{output_dir}/douyin_data_{timestamp}.xlsx"
        
        # 创建Excel写入器
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            
            # 导出视频内容表
            print("导出视频内容数据...")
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
                    aweme_url,
                    source_keyword,
                    datetime(add_ts/1000, 'unixepoch') as add_time,
                    datetime(last_modify_ts/1000, 'unixepoch') as last_modify_time
                FROM douyin_aweme
                ORDER BY create_time DESC
            """
            
            df_contents = pd.read_sql_query(contents_query, conn)
            df_contents.to_excel(writer, sheet_name='视频内容', index=False)
            print(f"导出视频内容: {len(df_contents)} 条")
            
            # 导出评论表
            print("导出评论数据...")
            comments_query = """
                SELECT 
                    comment_id,
                    aweme_id,
                    content,
                    nickname,
                    ip_location,
                    like_count,
                    sub_comment_count,
                    datetime(create_time, 'unixepoch') as create_time,
                    parent_comment_id,
                    user_id,
                    short_user_id,
                    datetime(add_ts/1000, 'unixepoch') as add_time
                FROM douyin_aweme_comment
                ORDER BY create_time DESC
            """
            
            df_comments = pd.read_sql_query(comments_query, conn)
            df_comments.to_excel(writer, sheet_name='评论数据', index=False)
            print(f"导出评论数据: {len(df_comments)} 条")
            
            # 导出创作者表
            print("导出创作者数据...")
            creators_query = """
                SELECT 
                    user_id,
                    nickname,
                    desc,
                    gender,
                    follows,
                    fans,
                    interaction,
                    videos_count,
                    ip_location,
                    datetime(add_ts/1000, 'unixepoch') as add_time,
                    datetime(last_modify_ts/1000, 'unixepoch') as last_modify_time
                FROM douyin_creator
                ORDER BY add_time DESC
            """
            
            df_creators = pd.read_sql_query(creators_query, conn)
            df_creators.to_excel(writer, sheet_name='创作者数据', index=False)
            print(f"导出创作者数据: {len(df_creators)} 条")
        
        print(f"\n=== 导出完成 ===")
        print(f"Excel文件已保存到: {excel_file}")
        
    except Exception as e:
        print(f"导出过程中出错: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        print("开始执行导出脚本...")
        export_to_excel()
        print("脚本执行完成")
    except Exception as e:
        print(f"脚本执行出错: {e}")
        import traceback
        traceback.print_exc()