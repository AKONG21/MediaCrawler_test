#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import pandas as pd
import json
import os
from datetime import datetime
import pytz

def export_full_data():
    """导出完整数据到Excel"""
    print("开始导出完整数据...")
    
    db_path = "schema/douyin_sqlite.db"
    if not os.path.exists(db_path):
        print(f"数据库文件不存在: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    
    try:
        output_dir = "exports"
        os.makedirs(output_dir, exist_ok=True)
        
        # 使用北京时间
        beijing_tz = pytz.timezone('Asia/Shanghai')
        beijing_time = datetime.now(beijing_tz)
        timestamp = beijing_time.strftime("%Y%m%d_%H%M%S")
        excel_file = f"{output_dir}/douyin_full_data_{timestamp}.xlsx"
        
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            
            # 1. 视频内容数据
            print("导出视频内容...")
            contents_query = """
                SELECT 
                    aweme_id,
                    datetime(add_ts/1000, 'unixepoch', '+8 hours') as add_ts,
                    datetime(last_modify_ts/1000, 'unixepoch', '+8 hours') as last_modify_ts,
                    aweme_type,
                    title,
                    desc,
                    datetime(create_time, 'unixepoch', '+8 hours') as create_time,
                    liked_count,
                    comment_count,
                    share_count,
                    collected_count,
                    aweme_url,
                    cover_url,
                    video_download_url,
                    source_keyword,
                    hot_comments
                FROM douyin_aweme
                ORDER BY create_time DESC
            """
            df_contents = pd.read_sql_query(contents_query, conn)
            df_contents.to_excel(writer, sheet_name='视频内容', index=False)
            print(f"视频内容: {len(df_contents)} 条")
            
            # 2. 评论数据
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
                    datetime(create_time, 'unixepoch', '+8 hours') as create_time,
                    parent_comment_id,
                    user_id,
                    short_user_id
                FROM douyin_aweme_comment
                ORDER BY create_time DESC
            """
            df_comments = pd.read_sql_query(comments_query, conn)
            df_comments.to_excel(writer, sheet_name='评论数据', index=False)
            print(f"评论数据: {len(df_comments)} 条")
            
            # 3. 创作者数据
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
                    ip_location
                FROM douyin_creator
            """
            df_creators = pd.read_sql_query(creators_query, conn)
            df_creators.to_excel(writer, sheet_name='创作者数据', index=False)
            print(f"创作者数据: {len(df_creators)} 条")
            
            # 4. 热门视频Top20
            print("生成热门视频排行...")
            top_videos_query = """
                SELECT 
                    aweme_id,
                    title,
                    liked_count,
                    comment_count,
                    share_count,
                    datetime(create_time, 'unixepoch', '+8 hours') as create_time
                FROM douyin_aweme
                WHERE liked_count != '' AND liked_count IS NOT NULL
                ORDER BY CAST(liked_count AS INTEGER) DESC
                LIMIT 20
            """
            df_top_videos = pd.read_sql_query(top_videos_query, conn)
            df_top_videos.to_excel(writer, sheet_name='热门视频Top20', index=False)
            
            # 5. 国内地区统计
            print("生成国内地区统计...")
            domestic_location_query = """
                SELECT 
                    ip_location,
                    COUNT(*) as comment_count,
                    COUNT(DISTINCT aweme_id) as videos_commented,
                    COUNT(DISTINCT user_id) as unique_users
                FROM douyin_aweme_comment
                WHERE ip_location IS NOT NULL AND ip_location != ''
                AND ip_location NOT IN ('加拿大', '美国', '英国', '澳大利亚', '新西兰', '日本', '韩国', '新加坡', '马来西亚', '泰国', '印度尼西亚', '菲律宾', '越南', '印度', '巴基斯坦', '孟加拉国', '斯里兰卡', '缅甸', '柬埔寨', '老挝', '尼泊尔', '不丹', '马尔代夫', '阿富汗', '伊朗', '伊拉克', '叙利亚', '黎巴嫩', '约旦', '以色列', '巴勒斯坦', '沙特阿拉伯', '阿联酋', '科威特', '卡塔尔', '巴林', '阿曼', '也门', '土耳其', '塞浦路斯', '格鲁吉亚', '亚美尼亚', '阿塞拜疆', '哈萨克斯坦', '乌兹别克斯坦', '土库曼斯坦', '吉尔吉斯斯坦', '塔吉克斯坦', '俄罗斯', '乌克兰', '白俄罗斯', '摩尔多瓦', '立陶宛', '拉脱维亚', '爱沙尼亚', '波兰', '捷克', '斯洛伐克', '匈牙利', '罗马尼亚', '保加利亚', '塞尔维亚', '克罗地亚', '斯洛文尼亚', '波黑', '黑山', '马其顿', '阿尔巴尼亚', '希腊', '意大利', '梵蒂冈', '圣马力诺', '马耳他', '西班牙', '葡萄牙', '安道尔', '法国', '摩纳哥', '比利时', '荷兰', '卢森堡', '德国', '瑞士', '列支敦士登', '奥地利', '丹麦', '瑞典', '挪威', '芬兰', '冰岛', '爱尔兰', '摩洛哥', '阿尔及利亚', '突尼斯', '利比亚', '埃及', '苏丹', '南苏丹', '埃塞俄比亚', '厄立特里亚', '吉布提', '索马里', '肯尼亚', '乌干达', '坦桑尼亚', '卢旺达', '布隆迪', '刚果民主共和国', '刚果共和国', '中非共和国', '喀麦隆', '赤道几内亚', '加蓬', '圣多美和普林西比', '尼日利亚', '贝宁', '多哥', '加纳', '科特迪瓦', '利比里亚', '塞拉利昂', '几内亚', '几内亚比绍', '佛得角', '塞内加尔', '冈比亚', '马里', '布基纳法索', '尼日尔', '乍得', '毛里塔尼亚', '西撒哈拉', '南非', '纳米比亚', '博茨瓦纳', '津巴布韦', '赞比亚', '安哥拉', '莫桑比克', '马拉维', '斯威士兰', '莱索托', '马达加斯加', '毛里求斯', '塞舌尔', '科摩罗', '巴西', '阿根廷', '智利', '秘鲁', '哥伦比亚', '委内瑞拉', '厄瓜多尔', '玻利维亚', '巴拉圭', '乌拉圭', '圭亚那', '苏里南', '法属圭亚那', '墨西哥', '危地马拉', '伯利兹', '萨尔瓦多', '洪都拉斯', '尼加拉瓜', '哥斯达黎加', '巴拿马', '古巴', '牙买加', '海地', '多米尼加', '巴哈马', '巴巴多斯', '特立尼达和多巴哥', '格林纳达', '圣文森特和格林纳丁斯', '圣卢西亚', '多米尼克', '安提瓜和巴布达', '圣基茨和尼维斯', '澳大利亚', '新西兰', '巴布亚新几内亚', '斐济', '所罗门群岛', '瓦努阿图', '萨摩亚', '基里巴斯', '汤加', '密克罗尼西亚', '马绍尔群岛', '帕劳', '瑙鲁', '图瓦卢')
                GROUP BY ip_location
                ORDER BY comment_count DESC
                LIMIT 30
            """
            df_domestic_location = pd.read_sql_query(domestic_location_query, conn)
            df_domestic_location.to_excel(writer, sheet_name='国内地区统计Top30', index=False)
            
            # 6. 国外IP统计
            print("生成国外IP统计...")
            foreign_location_query = """
                SELECT 
                    ip_location,
                    COUNT(*) as comment_count,
                    COUNT(DISTINCT aweme_id) as videos_commented,
                    COUNT(DISTINCT user_id) as unique_users
                FROM douyin_aweme_comment
                WHERE ip_location IS NOT NULL AND ip_location != ''
                AND ip_location IN ('加拿大', '美国', '英国', '澳大利亚', '新西兰', '日本', '韩国', '新加坡', '马来西亚', '泰国', '印度尼西亚', '菲律宾', '越南', '印度', '巴基斯坦', '孟加拉国', '斯里兰卡', '缅甸', '柬埔寨', '老挝', '尼泊尔', '不丹', '马尔代夫', '阿富汗', '伊朗', '伊拉克', '叙利亚', '黎巴嫩', '约旦', '以色列', '巴勒斯坦', '沙特阿拉伯', '阿联酋', '科威特', '卡塔尔', '巴林', '阿曼', '也门', '土耳其', '塞浦路斯', '格鲁吉亚', '亚美尼亚', '阿塞拜疆', '哈萨克斯坦', '乌兹别克斯坦', '土库曼斯坦', '吉尔吉斯斯坦', '塔吉克斯坦', '俄罗斯', '乌克兰', '白俄罗斯', '摩尔多瓦', '立陶宛', '拉脱维亚', '爱沙尼亚', '波兰', '捷克', '斯洛伐克', '匈牙利', '罗马尼亚', '保加利亚', '塞尔维亚', '克罗地亚', '斯洛文尼亚', '波黑', '黑山', '马其顿', '阿尔巴尼亚', '希腊', '意大利', '梵蒂冈', '圣马力诺', '马耳他', '西班牙', '葡萄牙', '安道尔', '法国', '摩纳哥', '比利时', '荷兰', '卢森堡', '德国', '瑞士', '列支敦士登', '奥地利', '丹麦', '瑞典', '挪威', '芬兰', '冰岛', '爱尔兰', '摩洛哥', '阿尔及利亚', '突尼斯', '利比亚', '埃及', '苏丹', '南苏丹', '埃塞俄比亚', '厄立特里亚', '吉布提', '索马里', '肯尼亚', '乌干达', '坦桑尼亚', '卢旺达', '布隆迪', '刚果民主共和国', '刚果共和国', '中非共和国', '喀麦隆', '赤道几内亚', '加蓬', '圣多美和普林西比', '尼日利亚', '贝宁', '多哥', '加纳', '科特迪瓦', '利比里亚', '塞拉利昂', '几内亚', '几内亚比绍', '佛得角', '塞内加尔', '冈比亚', '马里', '布基纳法索', '尼日尔', '乍得', '毛里塔尼亚', '西撒哈拉', '南非', '纳米比亚', '博茨瓦纳', '津巴布韦', '赞比亚', '安哥拉', '莫桑比克', '马拉维', '斯威士兰', '莱索托', '马达加斯加', '毛里求斯', '塞舌尔', '科摩罗', '巴西', '阿根廷', '智利', '秘鲁', '哥伦比亚', '委内瑞拉', '厄瓜多尔', '玻利维亚', '巴拉圭', '乌拉圭', '圭亚那', '苏里南', '法属圭亚那', '墨西哥', '危地马拉', '伯利兹', '萨尔瓦多', '洪都拉斯', '尼加拉瓜', '哥斯达黎加', '巴拿马', '古巴', '牙买加', '海地', '多米尼加', '巴哈马', '巴巴多斯', '特立尼达和多巴哥', '格林纳达', '圣文森特和格林纳丁斯', '圣卢西亚', '多米尼克', '安提瓜和巴布达', '圣基茨和尼维斯', '澳大利亚', '新西兰', '巴布亚新几内亚', '斐济', '所罗门群岛', '瓦努阿图', '萨摩亚', '基里巴斯', '汤加', '密克罗尼西亚', '马绍尔群岛', '帕劳', '瑙鲁', '图瓦卢')
                GROUP BY ip_location
                ORDER BY comment_count DESC
            """
            df_foreign_location = pd.read_sql_query(foreign_location_query, conn)
            df_foreign_location.to_excel(writer, sheet_name='国外IP统计', index=False)
            
            # 7. 评论活跃用户Top20
            print("生成活跃用户统计...")
            active_users_query = """
                SELECT 
                    nickname,
                    user_id,
                    short_user_id,
                    COUNT(*) as comment_count,
                    SUM(CAST(COALESCE(NULLIF(like_count, ''), '0') AS INTEGER)) as total_likes_received,
                    COUNT(DISTINCT aweme_id) as videos_commented,
                    ip_location
                FROM douyin_aweme_comment
                WHERE nickname IS NOT NULL AND nickname != ''
                GROUP BY user_id
                ORDER BY comment_count DESC
                LIMIT 20
            """
            df_active_users = pd.read_sql_query(active_users_query, conn)
            df_active_users.to_excel(writer, sheet_name='活跃用户Top20', index=False)
        
        print(f"\n=== 导出完成 ===")
        print(f"Excel文件: {excel_file}")
        print(f"包含工作表:")
        print(f"  - 视频内容: {len(df_contents)} 条")
        print(f"  - 评论数据: {len(df_comments)} 条")
        print(f"  - 创作者数据: {len(df_creators)} 条")
        print(f"  - 热门视频Top20")
        print(f"  - 国内地区统计Top30: {len(df_domestic_location)} 条")
        print(f"  - 国外IP统计: {len(df_foreign_location)} 条")
        print(f"  - 活跃用户Top20")
        
    except Exception as e:
        print(f"导出出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

def export_hot_comments():
    """导出热门评论详情"""
    print("\n开始导出热门评论...")
    
    db_path = "schema/douyin_sqlite.db"
    conn = sqlite3.connect(db_path)
    
    try:
        output_dir = "exports"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_file = f"{output_dir}/douyin_hot_comments_{timestamp}.xlsx"
        
        # 查询有热评的视频
        query = """
            SELECT 
                aweme_id,
                title,
                hot_comments,
                liked_count,
                comment_count,
                datetime(create_time, 'unixepoch') as create_time
            FROM douyin_aweme
            WHERE hot_comments IS NOT NULL AND hot_comments != ''
            ORDER BY CAST(liked_count AS INTEGER) DESC
        """
        
        df = pd.read_sql_query(query, conn)
        print(f"找到有热评的视频: {len(df)} 个")
        
        # 解析热评JSON
        hot_comments_data = []
        for _, row in df.iterrows():
            try:
                hot_comments = json.loads(row['hot_comments'])
                for i, comment in enumerate(hot_comments):
                    hot_comments_data.append({
                        'aweme_id': row['aweme_id'],
                        'video_title': row['title'][:100] + '...' if len(row['title']) > 100 else row['title'],
                        'video_likes': row['liked_count'],
                        'video_comments': row['comment_count'],
                        'video_create_time': row['create_time'],
                        'comment_rank': i + 1,
                        'comment_id': comment.get('comment_id', ''),
                        'comment_content': comment.get('content', ''),
                        'comment_likes': comment.get('like_count', '0'),
                        'comment_replies': comment.get('sub_comment_count', '0'),
                        'commenter_id': comment.get('short_user_id', ''),
                        'comment_create_time': datetime.fromtimestamp(comment.get('create_time', 0)).strftime('%Y-%m-%d %H:%M:%S') if comment.get('create_time') else ''
                    })
            except json.JSONDecodeError:
                continue
        
        df_hot_comments = pd.DataFrame(hot_comments_data)
        
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df_hot_comments.to_excel(writer, sheet_name='热门评论详情', index=False)
        
        print(f"热门评论导出完成: {excel_file}")
        print(f"热门评论: {len(df_hot_comments)} 条")
        
    except Exception as e:
        print(f"导出热门评论出错: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    export_full_data()
    print("\n导出任务完成！")