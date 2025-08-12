#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import sqlite3
import os
import glob
from pathlib import Path


def load_json_files(data_dir):
    """加载JSON文件"""
    json_files = {'contents': [], 'comments': [], 'creators': []}
    
    if not os.path.exists(data_dir):
        print(f"数据目录不存在: {data_dir}")
        return json_files
    
    # 查找JSON文件
    for filename in os.listdir(data_dir):
        if not filename.endswith('.json'):
            continue
            
        filepath = os.path.join(data_dir, filename)
        
        if 'contents' in filename:
            json_files['contents'].append(filepath)
        elif 'comments' in filename:
            json_files['comments'].append(filepath)
        elif 'creator' in filename:
            json_files['creators'].append(filepath)
    
    return json_files


def load_json_data(filepath):
    """加载JSON数据"""
    if not os.path.exists(filepath):
        print(f"文件不存在: {filepath}")
        return []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                return [data]
            elif isinstance(data, list):
                return data
            else:
                print(f"不支持的JSON数据格式: {filepath}")
                return []
    except Exception as e:
        print(f"加载文件失败 {filepath}: {e}")
        return []


def filter_content_fields(content):
    """过滤内容字段，只保留新表结构需要的字段"""
    allowed_fields = {
        'aweme_id', 'add_ts', 'last_modify_ts', 'aweme_type', 'title', 'desc', 
        'create_time', 'liked_count', 'comment_count', 'share_count', 
        'collected_count', 'aweme_url', 'cover_url', 'video_download_url', 
        'source_keyword'
    }
    
    filtered = {k: v for k, v in content.items() if k in allowed_fields}
    return filtered


def import_data():
    """导入数据到数据库"""
    db_path = "schema/douyin_sqlite.db"
    data_dir = "data/douyin/json"
    
    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 查找JSON文件
    json_files = load_json_files(data_dir)
    print(f"找到内容文件: {len(json_files['contents'])} 个")
    print(f"找到评论文件: {len(json_files['comments'])} 个")
    print(f"找到创作者文件: {len(json_files['creators'])} 个")
    
    import time
    current_time = int(time.time() * 1000)
    
    # 导入内容数据
    content_count = 0
    for filepath in json_files['contents']:
        print(f"处理内容文件: {filepath}")
        contents = load_json_data(filepath)
        
        for content in contents:
            try:
                aweme_id = content.get('aweme_id')
                if not aweme_id:
                    continue
                
                # 过滤字段
                filtered_content = filter_content_fields(content)
                
                # 添加时间戳
                filtered_content['add_ts'] = current_time
                filtered_content['last_modify_ts'] = current_time
                
                # 插入或更新数据
                cursor.execute("SELECT aweme_id FROM douyin_aweme WHERE aweme_id = ?", (aweme_id,))
                existing = cursor.fetchone()
                
                if existing:
                    # 更新
                    fields = list(filtered_content.keys())
                    placeholders = ', '.join([f"{field} = ?" for field in fields])
                    values = list(filtered_content.values()) + [aweme_id]
                    
                    cursor.execute(f"""
                        UPDATE douyin_aweme 
                        SET {placeholders}
                        WHERE aweme_id = ?
                    """, values)
                else:
                    # 插入
                    fields = list(filtered_content.keys())
                    placeholders = ', '.join(['?' for _ in fields])
                    
                    cursor.execute(f"""
                        INSERT INTO douyin_aweme ({', '.join(fields)})
                        VALUES ({placeholders})
                    """, list(filtered_content.values()))
                
                content_count += 1
                
            except Exception as e:
                print(f"处理内容时出错: {e}")
                continue
    
    print(f"导入内容数据: {content_count} 条")
    
    # 导入评论数据
    comment_count = 0
    for filepath in json_files['comments']:
        print(f"处理评论文件: {filepath}")
        comments = load_json_data(filepath)
        
        for comment in comments:
            try:
                comment_id = comment.get('comment_id')
                if not comment_id:
                    continue
                
                # 添加时间戳
                comment['add_ts'] = current_time
                comment['last_modify_ts'] = current_time
                
                # 插入或更新数据
                cursor.execute("SELECT comment_id FROM douyin_aweme_comment WHERE comment_id = ?", (comment_id,))
                existing = cursor.fetchone()
                
                if existing:
                    # 更新
                    fields = list(comment.keys())
                    placeholders = ', '.join([f"{field} = ?" for field in fields])
                    values = list(comment.values()) + [comment_id]
                    
                    cursor.execute(f"""
                        UPDATE douyin_aweme_comment 
                        SET {placeholders}
                        WHERE comment_id = ?
                    """, values)
                else:
                    # 插入
                    fields = list(comment.keys())
                    placeholders = ', '.join(['?' for _ in fields])
                    
                    cursor.execute(f"""
                        INSERT INTO douyin_aweme_comment ({', '.join(fields)})
                        VALUES ({placeholders})
                    """, list(comment.values()))
                
                comment_count += 1
                
            except Exception as e:
                print(f"处理评论时出错: {e}")
                continue
    
    print(f"导入评论数据: {comment_count} 条")
    
    # 导入创作者数据
    creator_count = 0
    for filepath in json_files['creators']:
        print(f"处理创作者文件: {filepath}")
        creators = load_json_data(filepath)
        
        for creator in creators:
            try:
                user_id = creator.get('user_id')
                if not user_id:
                    continue
                
                # 添加时间戳
                creator['add_ts'] = current_time
                creator['last_modify_ts'] = current_time
                
                # 插入或更新数据
                cursor.execute("SELECT user_id FROM douyin_creator WHERE user_id = ?", (user_id,))
                existing = cursor.fetchone()
                
                if existing:
                    # 更新
                    fields = list(creator.keys())
                    placeholders = ', '.join([f"{field} = ?" for field in fields])
                    values = list(creator.values()) + [user_id]
                    
                    cursor.execute(f"""
                        UPDATE douyin_creator 
                        SET {placeholders}
                        WHERE user_id = ?
                    """, values)
                else:
                    # 插入
                    fields = list(creator.keys())
                    placeholders = ', '.join(['?' for _ in fields])
                    
                    cursor.execute(f"""
                        INSERT INTO douyin_creator ({', '.join(fields)})
                        VALUES ({placeholders})
                    """, list(creator.values()))
                
                creator_count += 1
                
            except Exception as e:
                print(f"处理创作者时出错: {e}")
                continue
    
    print(f"导入创作者数据: {creator_count} 条")
    
    # 聚合热评
    if comment_count > 0:
        print("\\n开始聚合热门评论...")
        aggregate_hot_comments(cursor)
    
    # 提交并关闭
    conn.commit()
    conn.close()
    
    print(f"\\n=== 导入完成 ===")
    print(f"内容数据: {content_count} 条")
    print(f"评论数据: {comment_count} 条") 
    print(f"创作者数据: {creator_count} 条")


def aggregate_hot_comments(cursor):
    """聚合热评"""
    try:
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
            # 获取热门评论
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
            
            # 构建JSON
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
            
            # 更新视频表
            hot_comments_json = json.dumps(hot_comments, ensure_ascii=False)
            import time
            current_time = int(time.time() * 1000)
            
            cursor.execute("""
                UPDATE douyin_aweme 
                SET hot_comments = ?, last_modify_ts = ?
                WHERE aweme_id = ?
            """, (hot_comments_json, current_time, aweme_id))
            
            updated_count += 1
        
        print(f"热评聚合完成，处理了 {updated_count} 个视频")
        
    except Exception as e:
        print(f"聚合热评时出错: {e}")


if __name__ == "__main__":
    import_data()