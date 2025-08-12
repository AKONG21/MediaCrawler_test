#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import asyncio
import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from db import init_db
from store.douyin import douyin_store_sql


class JsonToDbConverter:
    """JSON文件到数据库的转换器"""
    
    def __init__(self, platform: str, data_dir: str = None):
        self.platform = platform.lower()
        self.data_dir = data_dir or f"data/{self.platform}/json"
        self.platform_stores = {
            'douyin': douyin_store_sql
        }
        self.store_sql = self.platform_stores.get(self.platform)
        if not self.store_sql:
            raise ValueError(f"不支持的平台: {platform}")
    
    def find_json_files(self, date_str: str = None) -> Dict[str, List[str]]:
        """查找JSON文件
        
        Args:
            date_str: 日期字符串，格式为YYYY-MM-DD，如果为None则查找最新的文件
            
        Returns:
            包含contents、comments、creator三种类型文件路径的字典
        """
        json_files = {
            'contents': [],
            'comments': [],
            'creator': []
        }
        
        if not os.path.exists(self.data_dir):
            print(f"数据目录不存在: {self.data_dir}")
            return json_files
        
        # 如果指定了日期，查找该日期的文件
        if date_str:
            target_date = date_str
        else:
            # 查找最新日期的文件
            all_files = os.listdir(self.data_dir)
            json_files_with_date = [f for f in all_files if f.endswith('.json') and '_' in f]
            if not json_files_with_date:
                print(f"在目录 {self.data_dir} 中没有找到JSON文件")
                return json_files
            
            dates = set()
            for filename in json_files_with_date:
                parts = filename.split('_')
                if len(parts) >= 3:
                    date_part = parts[-1].replace('.json', '')
                    if len(date_part) == 10 and date_part.count('-') == 2:  # YYYY-MM-DD格式
                        dates.add(date_part)
            
            if not dates:
                print("没有找到有效日期格式的JSON文件")
                return json_files
            
            target_date = max(dates)  # 获取最新日期
            print(f"自动选择最新日期: {target_date}")
        
        # 查找指定日期的三种类型文件
        for filename in os.listdir(self.data_dir):
            if not filename.endswith('.json') or target_date not in filename:
                continue
            
            filepath = os.path.join(self.data_dir, filename)
            
            if 'contents' in filename:
                json_files['contents'].append(filepath)
            elif 'comments' in filename:
                json_files['comments'].append(filepath)
            elif 'creator' in filename:
                json_files['creator'].append(filepath)
        
        return json_files
    
    async def load_json_data(self, filepath: str) -> List[Dict]:
        """加载JSON文件数据"""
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
        except json.JSONDecodeError as e:
            print(f"JSON解析错误 {filepath}: {e}")
            return []
        except Exception as e:
            print(f"加载文件失败 {filepath}: {e}")
            return []
    
    async def convert_contents_to_db(self, json_files: List[str]) -> int:
        """转换内容数据到数据库"""
        total_count = 0
        
        for filepath in json_files:
            print(f"处理内容文件: {filepath}")
            contents = await self.load_json_data(filepath)
            
            for content in contents:
                try:
                    # 检查内容是否已存在
                    content_id_field = self.get_content_id_field()
                    if not content_id_field or content_id_field not in content:
                        print(f"内容缺少ID字段 {content_id_field}")
                        continue
                    
                    content_id = content[content_id_field]
                    
                    # 过滤内容数据，只保留新表结构需要的字段
                    filtered_content = self.filter_content_fields(content)
                    
                    # 添加缺失的时间戳字段
                    import time
                    current_time = int(time.time() * 1000)  # 毫秒时间戳
                    if 'add_ts' not in filtered_content:
                        filtered_content['add_ts'] = current_time
                    if 'last_modify_ts' not in filtered_content:
                        filtered_content['last_modify_ts'] = current_time
                    
                    existing = await self.store_sql.query_content_by_content_id(content_id)
                    
                    if existing:
                        await self.store_sql.update_content_by_content_id(content_id, filtered_content)
                        print(f"更新内容: {content_id}")
                    else:
                        await self.store_sql.add_new_content(filtered_content)
                        print(f"添加内容: {content_id}")
                    
                    total_count += 1
                    
                except Exception as e:
                    print(f"处理内容时出错: {e}")
                    continue
        
        return total_count
    
    async def convert_comments_to_db(self, json_files: List[str]) -> int:
        """转换评论数据到数据库"""
        total_count = 0
        
        for filepath in json_files:
            print(f"处理评论文件: {filepath}")
            comments = await self.load_json_data(filepath)
            
            for comment in comments:
                try:
                    # 检查评论是否已存在
                    comment_id = comment.get('comment_id')
                    if not comment_id:
                        print("评论缺少comment_id")
                        continue
                    
                    # 添加缺失的时间戳字段
                    import time
                    current_time = int(time.time() * 1000)  # 毫秒时间戳
                    if 'add_ts' not in comment:
                        comment['add_ts'] = current_time
                    if 'last_modify_ts' not in comment:
                        comment['last_modify_ts'] = current_time
                    
                    existing = await self.store_sql.query_comment_by_comment_id(comment_id)
                    
                    if existing:
                        await self.store_sql.update_comment_by_comment_id(comment_id, comment)
                        print(f"更新评论: {comment_id}")
                    else:
                        await self.store_sql.add_new_comment(comment)
                        print(f"添加评论: {comment_id}")
                    
                    total_count += 1
                    
                except Exception as e:
                    print(f"处理评论时出错: {e}")
                    continue
        
        # 处理完所有评论后，聚合热门评论到视频表
        await self.aggregate_hot_comments()
        
        return total_count
    
    async def convert_creators_to_db(self, json_files: List[str]) -> int:
        """转换创作者数据到数据库"""
        total_count = 0
        
        for filepath in json_files:
            print(f"处理创作者文件: {filepath}")
            creators = await self.load_json_data(filepath)
            
            for creator in creators:
                try:
                    # 检查创作者是否已存在
                    user_id = creator.get('user_id')
                    if not user_id:
                        print("创作者缺少user_id")
                        continue
                    
                    # 添加缺失的时间戳字段
                    import time
                    current_time = int(time.time() * 1000)  # 毫秒时间戳
                    if 'add_ts' not in creator:
                        creator['add_ts'] = current_time
                    if 'last_modify_ts' not in creator:
                        creator['last_modify_ts'] = current_time
                    
                    existing = await self.store_sql.query_creator_by_user_id(user_id)
                    
                    if existing:
                        await self.store_sql.update_creator_by_user_id(user_id, creator)
                        print(f"更新创作者: {user_id}")
                    else:
                        await self.store_sql.add_new_creator(creator)
                        print(f"添加创作者: {user_id}")
                    
                    total_count += 1
                    
                except Exception as e:
                    print(f"处理创作者时出错: {e}")
                    continue
        
        return total_count
    
    def get_content_id_field(self) -> str:
        """获取不同平台的内容ID字段名"""
        id_fields = {
            'douyin': 'aweme_id',
            'xhs': 'note_id',
            'bilibili': 'video_id',
            'weibo': 'note_id',
            'kuaishou': 'photo_id',
            'tieba': 'note_id',
            'zhihu': 'content_id'
        }
        return id_fields.get(self.platform, 'content_id')
    
    async def convert_all(self, date_str: str = None) -> Dict[str, int]:
        """转换所有JSON文件到数据库
        
        Args:
            date_str: 日期字符串，格式为YYYY-MM-DD，如果为None则处理最新的文件
            
        Returns:
            各种类型数据的处理统计
        """
        print(f"开始转换 {self.platform} 平台的JSON数据到数据库...")
        
        # 查找JSON文件
        json_files = self.find_json_files(date_str)
        
        if not any(json_files.values()):
            print("没有找到任何JSON文件")
            return {'contents': 0, 'comments': 0, 'creators': 0}
        
        print(f"找到文件:")
        for file_type, files in json_files.items():
            print(f"  {file_type}: {len(files)} 个文件")
        
        results = {}
        
        # 转换内容数据
        if json_files['contents']:
            results['contents'] = await self.convert_contents_to_db(json_files['contents'])
        else:
            results['contents'] = 0
        
        # 转换评论数据
        if json_files['comments']:
            results['comments'] = await self.convert_comments_to_db(json_files['comments'])
        else:
            results['comments'] = 0
        
        # 转换创作者数据
        if json_files['creator']:
            results['creators'] = await self.convert_creators_to_db(json_files['creator'])
        else:
            results['creators'] = 0
        
        # 处理完所有数据后，自动聚合热评到内容表
        if results.get('comments', 0) > 0:
            print("\n开始聚合热门评论到内容表...")
            await self.aggregate_hot_comments()
        
        return results
    
    def filter_content_fields(self, content: Dict) -> Dict:
        """过滤内容字段，只保留新表结构需要的字段"""
        # 新表结构的字段列表
        allowed_fields = {
            'aweme_id', 'add_ts', 'last_modify_ts', 'aweme_type', 'title', 'desc', 
            'create_time', 'liked_count', 'comment_count', 'share_count', 
            'collected_count', 'aweme_url', 'cover_url', 'video_download_url', 
            'source_keyword', 'hot_comments'
        }
        
        # 只保留允许的字段
        filtered = {k: v for k, v in content.items() if k in allowed_fields}
        return filtered
    
    async def aggregate_hot_comments(self) -> None:
        """聚合每个视频的热门评论到JSON格式"""
        if self.platform != 'douyin':
            return
            
        print("开始聚合热门评论...")
        
        try:
            import sqlite3
            db_path = "schema/douyin_sqlite.db"
            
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
                
            # 提交事务
            conn.commit()
            conn.close()
            
            print(f"热评聚合完成，处理了 {updated_count} 个视频")
            
        except Exception as e:
            print(f"聚合热评时出错: {e}")
            import traceback
            traceback.print_exc()


async def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='JSON文件转数据库工具')
    parser.add_argument('--platform', '-p', required=True, 
                       choices=['douyin'],
                       help='指定平台')
    parser.add_argument('--date', '-d', 
                       help='指定日期(YYYY-MM-DD格式)，不指定则处理最新日期的文件')
    parser.add_argument('--data-dir', 
                       help='指定JSON文件目录，默认为data/{platform}/json')
    
    args = parser.parse_args()
    
    # 初始化数据库 (强制使用SQLite以避免MySQL连接问题)
    original_save_option = config.SAVE_DATA_OPTION
    config.SAVE_DATA_OPTION = "sqlite"
    await init_db()
    config.SAVE_DATA_OPTION = original_save_option
    
    # 创建转换器
    converter = JsonToDbConverter(
        platform=args.platform,
        data_dir=args.data_dir
    )
    
    # 执行转换
    try:
        results = await converter.convert_all(args.date)
        
        print("\n=== 转换完成 ===")
        print(f"内容数据: {results['contents']} 条")
        print(f"评论数据: {results['comments']} 条")  
        print(f"创作者数据: {results['creators']} 条")
        print(f"总计: {sum(results.values())} 条")
        
    except Exception as e:
        print(f"转换过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())