#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import asyncio
import json
import sqlite3
import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def aggregate_hot_comments():
    """聚合每个视频的热门评论到JSON格式"""
    db_path = "/Users/akon/Desktop/backup/Crawl-test/MediaCrawler_test/schema/douyin_sqlite.db"
    
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        return
    
    print("开始聚合热门评论...")
    
    try:
        # 使用sqlite3直接连接
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有有评论的视频ID
        cursor.execute("""
            SELECT DISTINCT aweme_id 
            FROM douyin_aweme_comment 
            WHERE aweme_id IS NOT NULL AND aweme_id != ''
        """)
        aweme_ids = [row[0] for row in cursor.fetchall()]
        
        print(f"找到 {len(aweme_ids)} 个有评论的视频")
        
        updated_count = 0
        for aweme_id in aweme_ids:
            # 获取该视频的热门评论（按点赞数排序，取前10条）
            cursor.execute("""
                SELECT comment_id, content, like_count, create_time, sub_comment_count, short_user_id
                FROM douyin_aweme_comment 
                WHERE aweme_id = ?
                ORDER BY CAST(COALESCE(NULLIF(like_count, ''), '0') AS INTEGER) DESC, create_time DESC 
                LIMIT 10
            """, (aweme_id,))
            
            comments_data = cursor.fetchall()
            
            if not comments_data:
                continue
            
            # 构建热评JSON数据
            hot_comments = []
            for comment_row in comments_data:
                comment_dict = {
                    'short_user_id': comment_row[5],
                    'comment_id': comment_row[0],
                    'content': comment_row[1],
                    'like_count': comment_row[2] or '0',
                    'create_time': comment_row[3],
                    'sub_comment_count': comment_row[4] or '0'
                }
                hot_comments.append(comment_dict)
            
            # 将热评数据序列化为JSON
            hot_comments_json = json.dumps(hot_comments, ensure_ascii=False)
            
            # 更新视频表
            import time
            current_time = int(time.time() * 1000)
            
            cursor.execute("""
                UPDATE douyin_aweme 
                SET hot_comments = ?, last_modify_ts = ?
                WHERE aweme_id = ?
            """, (hot_comments_json, current_time, aweme_id))
            
            updated_count += 1
            print(f"已更新视频 {aweme_id} 的热评数据，包含 {len(hot_comments)} 条评论")
        
        # 提交事务
        conn.commit()
        conn.close()
        
        print(f"热评聚合完成，处理了 {updated_count} 个视频")
        
        # 验证结果
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM douyin_aweme WHERE hot_comments IS NOT NULL")
        count = cursor.fetchone()[0]
        conn.close()
        
        print(f"验证：共有 {count} 个视频包含热评数据")
        
    except Exception as e:
        print(f"聚合热评时出错: {e}")
        import traceback
        traceback.print_exc()


async def main():
    """主函数"""
    await aggregate_hot_comments()


if __name__ == "__main__":
    asyncio.run(main())