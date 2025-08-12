# 断点续爬功能 - 只获取视频ID列表

## 功能概述

为了支持断点续爬功能，我们新增了一个配置选项 `ENABLE_GET_VIDEO_IDS_ONLY`，允许爬虫只获取视频ID列表而不获取详细信息。这是实现断点续爬的第一步。

## 配置说明

### 新增配置项

在 `config/base_config.py` 中新增了以下配置：

```python
# 是否只获取视频ID列表，不获取详细信息（用于断点续爬功能）
ENABLE_GET_VIDEO_IDS_ONLY = False
```

### 相关配置

```python
# 爬取类型设置为创作者模式
CRAWLER_TYPE = "creator"

# 启用只获取视频ID模式
ENABLE_GET_VIDEO_IDS_ONLY = True

# 可选：关闭评论和图片爬取以提高速度
ENABLE_GET_COMMENTS = False
ENABLE_GET_IMAGES = False
```

## 功能特性

### 启用 `ENABLE_GET_VIDEO_IDS_ONLY = True` 时：

1. **获取创作者昵称**：调用 `get_user_info()` 获取博主昵称用于文件命名
2. **跳过创作者信息保存**：不会保存创作者详细信息到数据库
3. **跳过视频详细信息获取**：不会调用 `fetch_creator_video_detail()` 获取视频详情
4. **智能去重**：根据数据库中的 `aweme_id` 字段自动过滤已存在的视频
5. **友好文件命名**：使用博主昵称命名文件，自动清理非法字符
6. **只保存新视频ID**：将去重后的视频ID列表保存到文本文件中
7. **跳过评论爬取**：不会执行 `batch_get_note_comments()`

### 输出文件

- 文件名格式：`{博主昵称}_video_ids.txt`（改进：使用博主昵称替代长ID）
- 文件内容：每行一个视频ID（改进：自动去重，只包含数据库中不存在的ID）
- 文件编码：UTF-8
- 文件名清理：自动移除非法字符，限制长度为50字符

## 使用方法

### 第一步：获取视频ID列表

1. 修改 `config/base_config.py`：
   ```python
   CRAWLER_TYPE = "creator"
   ENABLE_GET_VIDEO_IDS_ONLY = True
   ```

2. 配置要爬取的创作者ID：
   ```python
   DY_CREATOR_ID_LIST = [
       "MS4wLjABAAAA4V7RV4ZnM7bMi-xQRY-BrABWwk7VkAwVHheUkGlgWos",
       # 添加更多创作者ID...
   ]
   ```

3. 运行爬虫：
   ```bash
   python main.py
   ```

4. 检查输出文件：
   ```bash
   ls *_video_ids.txt
   ```

### 第二步：基于ID列表获取详细信息（待实现）

后续可以基于保存的视频ID文件实现增量爬取：

1. 读取已保存的视频ID文件
2. 检查数据库中已存在的视频记录
3. 只爬取尚未获取详细信息的视频
4. 实现真正的断点续爬功能

## 代码修改说明

### 修改的文件

1. **config/base_config.py**
   - 新增 `ENABLE_GET_VIDEO_IDS_ONLY` 配置项

2. **media_platform/douyin/core.py**
   - 修改 `get_creators_and_videos()` 方法
   - 添加条件判断逻辑
   - 实现视频ID文件保存功能

### 核心逻辑

```python
async def get_creators_and_videos(self) -> None:
    for user_id in config.DY_CREATOR_ID_LIST:
        # 获取创作者信息（用于获取昵称）
        creator_info: Dict = await self.dy_client.get_user_info(user_id)
        creator_nickname = "unknown"
        
        if creator_info:
            creator_nickname = creator_info.get("nickname", "unknown")
            # 清理文件名中的非法字符
            creator_nickname = self.clean_filename(creator_nickname)
            
            if not config.ENABLE_GET_VIDEO_IDS_ONLY:
                # 只有在非仅获取ID模式下才保存创作者信息
                await douyin_store.save_creator(user_id, creator=creator_info)

        # 根据配置决定是否获取详细信息
        callback = None if config.ENABLE_GET_VIDEO_IDS_ONLY else self.fetch_creator_video_detail
        all_video_list = await self.dy_client.get_all_user_aweme_posts(
            sec_user_id=user_id, callback=callback
        )

        video_ids = [video_item.get("aweme_id") for video_item in all_video_list]
        
        if config.ENABLE_GET_VIDEO_IDS_ONLY:
            # 根据数据库去重
            unique_video_ids = await self.filter_existing_video_ids(video_ids)
            
            # 使用博主昵称命名文件
            output_file = f"{creator_nickname}_video_ids.txt"
            with open(output_file, "w", encoding="utf-8") as f:
                for video_id in unique_video_ids:
                    f.write(f"{video_id}\n")
            
            utils.logger.info(
                f"博主: {creator_nickname}, "
                f"总视频数: {len(video_ids)}, 去重后: {len(unique_video_ids)}, "
                f"已保存到文件: {output_file}"
            )
        else:
            # 原有的评论获取流程
            await self.batch_get_note_comments(video_ids)
```

### 辅助方法

```python
def clean_filename(self, filename: str) -> str:
    """清理文件名中的非法字符"""
    import re
    illegal_chars = r'[<>:"/\\|?*]'
    cleaned = re.sub(illegal_chars, '_', filename)
    cleaned = cleaned.strip('. ')
    if len(cleaned) > 50:
        cleaned = cleaned[:50]
    return cleaned if cleaned else "unknown"

async def filter_existing_video_ids(self, video_ids: List[str]) -> List[str]:
    """根据数据库过滤已存在的视频ID"""
    if not video_ids:
        return []
    
    try:
        from store.douyin.douyin_store_sql import query_content_by_content_id
        unique_video_ids = []
        
        for video_id in video_ids:
            existing_content = await query_content_by_content_id(video_id)
            if not existing_content:
                unique_video_ids.append(video_id)
        
        return unique_video_ids
    except Exception as e:
        utils.logger.warning(f"数据库查询失败，返回原始列表: {e}")
        return video_ids
```

## 优势

1. **提高效率**：只获取ID列表，速度更快
2. **智能去重**：自动过滤数据库中已存在的视频，避免重复爬取
3. **友好命名**：使用博主昵称命名文件，便于识别和管理
4. **文件名安全**：自动清理非法字符，确保文件名合法
5. **节省资源**：避免重复获取已有数据
6. **支持断点续爬**：为后续增量爬取奠定基础
7. **配置简单**：只需修改一个配置项即可启用
8. **向后兼容**：不影响现有功能，默认关闭

## 测试

运行测试脚本验证配置：

```bash
python test_video_ids_only.py
```

## 最新改进 (v2.0)

### 改进内容

1. **友好文件命名**
   - 原来：`creator_MS4wLjABAAAA4V7RV4ZnM7bMi-xQRY-BrABWwk7VkAwVHheUkGlgWos_video_ids.txt`
   - 现在：`博主昵称_video_ids.txt`

2. **智能去重功能**
   - 自动查询数据库中的 `aweme_id` 字段
   - 只保存数据库中不存在的视频ID
   - 显示去重前后的数量对比

3. **文件名安全处理**
   - 自动移除文件名中的非法字符：`<>:"/\|?*`
   - 限制文件名长度为50字符
   - 处理空白和特殊情况

4. **详细日志输出**
   - 显示博主昵称
   - 显示总视频数和去重后数量
   - 显示保存的文件名

### 使用效果对比

**改进前：**
```
[DouYinCrawler.get_creators_and_videos] 已保存 464 个视频ID到文件: creator_MS4wLjABAAAA4V7RV4ZnM7bMi-xQRY-BrABWwk7VkAwVHheUkGlgWos_video_ids.txt
```

**改进后：**
```
[DouYinCrawler.get_creators_and_videos] 博主: 某某博主, 总视频数: 464, 去重后: 120, 已保存到文件: 某某博主_video_ids.txt
```

## 后续计划

1. 实现基于视频ID文件的增量爬取功能
2. 添加断点续爬的进度管理
3. 支持多种数据源的断点续爬
4. 优化大量视频ID的处理性能
5. 添加批量去重优化（单次查询多个ID）