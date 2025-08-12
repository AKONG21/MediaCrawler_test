# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：
# 1. 不得用于任何商业用途。
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。
# 3. 不得进行大规模爬取或对平台造成运营干扰。
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。
# 5. 不得用于任何非法或不当的用途。
#
# 详细许可条款请参阅项目根目录下的LICENSE文件。
# 使用本代码即表示您同意遵守上述原则和LICENSE中的所有条款。


import asyncio
import os
import random
from asyncio import Task
from typing import Any, Dict, List, Optional, Tuple

from playwright.async_api import (
    BrowserContext,
    BrowserType,
    Page,
    Playwright,
    async_playwright,
)

import config
from base.base_crawler import AbstractCrawler
from proxy.proxy_ip_pool import IpInfoModel, create_ip_pool
from store import douyin as douyin_store
from tools import utils
from tools.cdp_browser import CDPBrowserManager
from var import crawler_type_var, source_keyword_var

from .client import DOUYINClient
from .exception import DataFetchError
from .field import PublishTimeType
from .login import DouYinLogin


class DouYinCrawler(AbstractCrawler):
    context_page: Page
    dy_client: DOUYINClient
    browser_context: BrowserContext
    cdp_manager: Optional[CDPBrowserManager]

    def __init__(self) -> None:
        self.index_url = "https://www.douyin.com"
        self.cdp_manager = None

    async def start(self) -> None:
        playwright_proxy_format, httpx_proxy_format = None, None
        if config.ENABLE_IP_PROXY:
            ip_proxy_pool = await create_ip_pool(
                config.IP_PROXY_POOL_COUNT, enable_validate_ip=True
            )
            ip_proxy_info: IpInfoModel = await ip_proxy_pool.get_proxy()
            playwright_proxy_format, httpx_proxy_format = self.format_proxy_info(
                ip_proxy_info
            )

        async with async_playwright() as playwright:
            # 根据配置选择启动模式
            if config.ENABLE_CDP_MODE:
                utils.logger.info("[DouYinCrawler] 使用CDP模式启动浏览器")
                self.browser_context = await self.launch_browser_with_cdp(
                    playwright,
                    playwright_proxy_format,
                    None,
                    headless=config.CDP_HEADLESS,
                )
            else:
                utils.logger.info("[DouYinCrawler] 使用标准模式启动浏览器")
                # Launch a browser context.
                chromium = playwright.chromium
                self.browser_context = await self.launch_browser(
                    chromium,
                    playwright_proxy_format,
                    user_agent=None,
                    headless=config.HEADLESS,
                )
            # stealth.min.js is a js script to prevent the website from detecting the crawler.
            await self.browser_context.add_init_script(path="libs/stealth.min.js")
            self.context_page = await self.browser_context.new_page()
            await self.context_page.goto(self.index_url)

            self.dy_client = await self.create_douyin_client(httpx_proxy_format)
            if not await self.dy_client.pong(browser_context=self.browser_context):
                login_obj = DouYinLogin(
                    login_type=config.LOGIN_TYPE,
                    login_phone="",  # you phone number
                    browser_context=self.browser_context,
                    context_page=self.context_page,
                    cookie_str=config.COOKIES,
                )
                await login_obj.begin()
                await self.dy_client.update_cookies(
                    browser_context=self.browser_context
                )
            crawler_type_var.set(config.CRAWLER_TYPE)
            if config.CRAWLER_TYPE == "search":
                # Search for notes and retrieve their comment information.
                await self.search()
            elif config.CRAWLER_TYPE == "detail":
                # Get the information and comments of the specified post
                await self.get_specified_awemes()
            elif config.CRAWLER_TYPE == "creator":
                # Get the information and comments of the specified creator
                await self.get_creators_and_videos()

            utils.logger.info("[DouYinCrawler.start] Douyin Crawler finished ...")

    async def search(self) -> None:
        utils.logger.info("[DouYinCrawler.search] Begin search douyin keywords")
        dy_limit_count = 10  # douyin limit page fixed value
        if config.CRAWLER_MAX_NOTES_COUNT < dy_limit_count:
            config.CRAWLER_MAX_NOTES_COUNT = dy_limit_count
        start_page = config.START_PAGE  # start page number
        for keyword in config.KEYWORDS.split(","):
            source_keyword_var.set(keyword)
            utils.logger.info(f"[DouYinCrawler.search] Current keyword: {keyword}")
            aweme_list: List[str] = []
            page = 0
            dy_search_id = ""
            while (
                page - start_page + 1
            ) * dy_limit_count <= config.CRAWLER_MAX_NOTES_COUNT:
                if page < start_page:
                    utils.logger.info(f"[DouYinCrawler.search] Skip {page}")
                    page += 1
                    continue
                try:
                    utils.logger.info(
                        f"[DouYinCrawler.search] search douyin keyword: {keyword}, page: {page}"
                    )
                    posts_res = await self.dy_client.search_info_by_keyword(
                        keyword=keyword,
                        offset=page * dy_limit_count - dy_limit_count,
                        publish_time=PublishTimeType(config.PUBLISH_TIME_TYPE),
                        search_id=dy_search_id,
                    )
                    if posts_res.get("data") is None or posts_res.get("data") == []:
                        utils.logger.info(
                            f"[DouYinCrawler.search] search douyin keyword: {keyword}, page: {page} is empty,{posts_res.get('data')}`"
                        )
                        break
                except DataFetchError:
                    utils.logger.error(
                        f"[DouYinCrawler.search] search douyin keyword: {keyword} failed"
                    )
                    break

                page += 1
                if "data" not in posts_res:
                    utils.logger.error(
                        f"[DouYinCrawler.search] search douyin keyword: {keyword} failed，账号也许被风控了。"
                    )
                    break
                dy_search_id = posts_res.get("extra", {}).get("logid", "")
                for post_item in posts_res.get("data"):
                    try:
                        aweme_info: Dict = (
                            post_item.get("aweme_info")
                            or post_item.get("aweme_mix_info", {}).get("mix_items")[0]
                        )
                    except TypeError:
                        continue
                    aweme_list.append(aweme_info.get("aweme_id", ""))
                    await douyin_store.update_douyin_aweme(aweme_item=aweme_info)
            utils.logger.info(
                f"[DouYinCrawler.search] keyword:{keyword}, aweme_list:{aweme_list}"
            )
            await self.batch_get_note_comments(aweme_list)

    async def get_specified_awemes(self):
        """Get the information and comments of the specified post"""
        semaphore = asyncio.Semaphore(config.MAX_CONCURRENCY_NUM)
        task_list = [
            self.get_aweme_detail(aweme_id=aweme_id, semaphore=semaphore)
            for aweme_id in config.DY_SPECIFIED_ID_LIST
        ]
        aweme_details = await asyncio.gather(*task_list)
        for aweme_detail in aweme_details:
            if aweme_detail is not None:
                await douyin_store.update_douyin_aweme(aweme_detail)
        await self.batch_get_note_comments(config.DY_SPECIFIED_ID_LIST)

    async def get_aweme_detail(
        self, aweme_id: str, semaphore: asyncio.Semaphore
    ) -> Any:
        """Get note detail"""
        async with semaphore:
            try:
                return await self.dy_client.get_video_by_id(aweme_id)
            except DataFetchError as ex:
                utils.logger.error(
                    f"[DouYinCrawler.get_aweme_detail] Get aweme detail error: {ex}"
                )
                return None
            except KeyError as ex:
                utils.logger.error(
                    f"[DouYinCrawler.get_aweme_detail] have not fund note detail aweme_id:{aweme_id}, err: {ex}"
                )
                return None

    async def batch_get_note_comments(self, aweme_list: List[str]) -> None:
        """
        Batch get note comments
        """
        if not config.ENABLE_GET_COMMENTS:
            utils.logger.info(
                f"[DouYinCrawler.batch_get_note_comments] Crawling comment mode is not enabled"
            )
            return

        task_list: List[Task] = []
        semaphore = asyncio.Semaphore(config.MAX_CONCURRENCY_NUM)
        for aweme_id in aweme_list:
            task = asyncio.create_task(
                self.get_comments(aweme_id, semaphore), name=aweme_id
            )
            task_list.append(task)
        if len(task_list) > 0:
            await asyncio.wait(task_list)

    async def get_comments(self, aweme_id: str, semaphore: asyncio.Semaphore) -> None:
        async with semaphore:
            try:
                # 将关键词列表传递给 get_aweme_all_comments 方法
                await self.dy_client.get_aweme_all_comments(
                    aweme_id=aweme_id,
                    crawl_interval=random.random(),
                    is_fetch_sub_comments=config.ENABLE_GET_SUB_COMMENTS,
                    callback=douyin_store.batch_update_dy_aweme_comments,
                    max_count=config.CRAWLER_MAX_COMMENTS_COUNT_SINGLENOTES,
                )
                utils.logger.info(
                    f"[DouYinCrawler.get_comments] aweme_id: {aweme_id} comments have all been obtained and filtered ..."
                )
            except DataFetchError as e:
                utils.logger.error(
                    f"[DouYinCrawler.get_comments] aweme_id: {aweme_id} get comments failed, error: {e}"
                )

    async def get_creators_and_videos(self) -> None:
        """
        Get the information and videos of the specified creator
        """
        utils.logger.info(
            "[DouYinCrawler.get_creators_and_videos] Begin get douyin creators"
        )
        for user_id in config.DY_CREATOR_ID_LIST:
            # 获取创作者信息（用于获取昵称）
            creator_info: Dict = await self.dy_client.get_user_info(user_id)
            creator_nickname = "unknown"
            
            if creator_info:
                utils.logger.info(f"[DouYinCrawler.get_creators_and_videos] 获取到创作者信息: {creator_info}")
                
                # 尝试从不同的字段获取昵称
                user_data = creator_info.get("user", {})
                if user_data:
                    creator_nickname = user_data.get("nickname") or user_data.get("unique_id") or "unknown"
                else:
                    creator_nickname = creator_info.get("nickname") or creator_info.get("unique_id") or "unknown"
                
                # 清理文件名中的非法字符
                creator_nickname = self.clean_filename(creator_nickname)
                utils.logger.info(f"[DouYinCrawler.get_creators_and_videos] 使用昵称: {creator_nickname}")
                
                if not config.ENABLE_GET_VIDEO_IDS_ONLY:
                    # 只有在非仅获取ID模式下才保存创作者信息
                    await douyin_store.save_creator(user_id, creator=creator_info)

            # Get all video information of the creator
            # 根据配置决定是否获取详细信息
            callback = None if config.ENABLE_GET_VIDEO_IDS_ONLY else self.fetch_creator_video_detail
            all_video_list = await self.dy_client.get_all_user_aweme_posts(
                sec_user_id=user_id, callback=callback
            )

            video_ids = [video_item.get("aweme_id") for video_item in all_video_list]
            
            if config.ENABLE_GET_VIDEO_IDS_ONLY:
                # 根据数据库去重
                unique_video_ids = await self.filter_existing_video_ids(video_ids)
                
                # 使用博主昵称命名文件，确保文件名安全
                safe_nickname = self.clean_filename(creator_nickname)
                output_file = f"{safe_nickname}_video_ids.txt"
                
                # 写入去重后的视频ID列表到文件
                with open(output_file, "w", encoding="utf-8") as f:
                    for video_id in unique_video_ids:
                        f.write(f"{video_id}\n")
                
                # 直接更新配置文件中的DY_SPECIFIED_ID_LIST
                await self.update_dy_config_with_video_ids(unique_video_ids, creator_nickname)
                
                utils.logger.info(
                    f"[DouYinCrawler.get_creators_and_videos] 博主: {creator_nickname}, "
                    f"总视频数: {len(video_ids)}, 去重后: {len(unique_video_ids)}, "
                    f"已保存到文件: {output_file}, 已更新配置文件"
                )
                
                # 返回处理结果，避免继续执行后续流程
                return
            else:
                # 原有的评论获取流程
                await self.batch_get_note_comments(video_ids)

    async def fetch_creator_video_detail(self, video_list: List[Dict]):
        """
        Concurrently obtain the specified post list and save the data
        """
        semaphore = asyncio.Semaphore(config.MAX_CONCURRENCY_NUM)
        task_list = [
            self.get_aweme_detail(post_item.get("aweme_id"), semaphore)
            for post_item in video_list
        ]

        note_details = await asyncio.gather(*task_list)
        for aweme_item in note_details:
            if aweme_item is not None:
                await douyin_store.update_douyin_aweme(aweme_item)

    @staticmethod
    def format_proxy_info(
        ip_proxy_info: IpInfoModel,
    ) -> Tuple[Optional[Dict], Optional[Dict]]:
        """format proxy info for playwright and httpx"""
        playwright_proxy = {
            "server": f"{ip_proxy_info.protocol}{ip_proxy_info.ip}:{ip_proxy_info.port}",
            "username": ip_proxy_info.user,
            "password": ip_proxy_info.password,
        }
        httpx_proxy = {
            f"{ip_proxy_info.protocol}": f"http://{ip_proxy_info.user}:{ip_proxy_info.password}@{ip_proxy_info.ip}:{ip_proxy_info.port}"
        }
        return playwright_proxy, httpx_proxy

    async def create_douyin_client(self, httpx_proxy: Optional[str]) -> DOUYINClient:
        """Create douyin client"""
        cookie_str, cookie_dict = utils.convert_cookies(await self.browser_context.cookies())  # type: ignore
        douyin_client = DOUYINClient(
            proxies=httpx_proxy,
            headers={
                "User-Agent": await self.context_page.evaluate(
                    "() => navigator.userAgent"
                ),
                "Cookie": cookie_str,
                "Host": "www.douyin.com",
                "Origin": "https://www.douyin.com/",
                "Referer": "https://www.douyin.com/",
                "Content-Type": "application/json;charset=UTF-8",
            },
            playwright_page=self.context_page,
            cookie_dict=cookie_dict,
        )
        return douyin_client

    async def launch_browser(
        self,
        chromium: BrowserType,
        playwright_proxy: Optional[Dict],
        user_agent: Optional[str],
        headless: bool = True,
    ) -> BrowserContext:
        """Launch browser and create browser context"""
        if config.SAVE_LOGIN_STATE:
            user_data_dir = os.path.join(
                os.getcwd(), "browser_data", config.USER_DATA_DIR % config.PLATFORM
            )  # type: ignore
            browser_context = await chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                accept_downloads=True,
                headless=headless,
                proxy=playwright_proxy,  # type: ignore
                viewport={"width": 1920, "height": 1080},
                user_agent=user_agent,
            )  # type: ignore
            return browser_context
        else:
            browser = await chromium.launch(headless=headless, proxy=playwright_proxy)  # type: ignore
            browser_context = await browser.new_context(
                viewport={"width": 1920, "height": 1080}, user_agent=user_agent
            )
            return browser_context

    async def launch_browser_with_cdp(
        self,
        playwright: Playwright,
        playwright_proxy: Optional[Dict],
        user_agent: Optional[str],
        headless: bool = True,
    ) -> BrowserContext:
        """
        使用CDP模式启动浏览器
        """
        try:
            self.cdp_manager = CDPBrowserManager()
            browser_context = await self.cdp_manager.launch_and_connect(
                playwright=playwright,
                playwright_proxy=playwright_proxy,
                user_agent=user_agent,
                headless=headless,
            )

            # 添加反检测脚本
            await self.cdp_manager.add_stealth_script()

            # 显示浏览器信息
            browser_info = await self.cdp_manager.get_browser_info()
            utils.logger.info(f"[DouYinCrawler] CDP浏览器信息: {browser_info}")

            return browser_context

        except Exception as e:
            utils.logger.error(f"[DouYinCrawler] CDP模式启动失败，回退到标准模式: {e}")
            # 回退到标准模式
            chromium = playwright.chromium
            return await self.launch_browser(
                chromium, playwright_proxy, user_agent, headless
            )

    def clean_filename(self, filename: str) -> str:
        """
        清理文件名中的非法字符
        Args:
            filename: 原始文件名
        Returns:
            清理后的文件名
        """
        import re
        # 移除或替换文件名中的非法字符
        illegal_chars = r'[<>:"/\\|?*]'
        cleaned = re.sub(illegal_chars, '_', filename)
        # 移除首尾空格和点号
        cleaned = cleaned.strip('. ')
        # 限制文件名长度
        if len(cleaned) > 50:
            cleaned = cleaned[:50]
        return cleaned if cleaned else "unknown"

    async def filter_existing_video_ids(self, video_ids: List[str]) -> List[str]:
        """
        根据数据库过滤已存在的视频ID
        Args:
            video_ids: 视频ID列表
        Returns:
            去重后的视频ID列表（不在数据库中的视频ID）
        """
        if not video_ids:
            return []
        
        # 如果不是数据库存储模式，直接返回原始列表
        if config.SAVE_DATA_OPTION not in ["db", "sqlite"]:
            utils.logger.info("[DouYinCrawler.filter_existing_video_ids] 非数据库存储模式，跳过去重")
            return video_ids
        
        try:
            from store.douyin.douyin_store_sql import query_content_by_content_id
            from var import media_crawler_db_var
            
            # 检查数据库连接是否已初始化
            try:
                db_conn = media_crawler_db_var.get()
                if db_conn is None:
                    utils.logger.warning("[DouYinCrawler.filter_existing_video_ids] 数据库连接未初始化，跳过去重")
                    return video_ids
            except LookupError:
                utils.logger.warning("[DouYinCrawler.filter_existing_video_ids] 数据库上下文变量未设置，跳过去重")
                return video_ids
            
            unique_video_ids = []
            existing_count = 0
            
            utils.logger.info(f"[DouYinCrawler.filter_existing_video_ids] 开始检查 {len(video_ids)} 个视频ID")
            
            for video_id in video_ids:
                # 查询数据库中是否已存在该视频ID
                existing_content = await query_content_by_content_id(video_id)
                if not existing_content:
                    unique_video_ids.append(video_id)
                else:
                    existing_count += 1
            
            utils.logger.info(
                f"[DouYinCrawler.filter_existing_video_ids] 去重完成: "
                f"总数 {len(video_ids)}, 已存在 {existing_count}, 新增 {len(unique_video_ids)}"
            )
            
            return unique_video_ids
        except Exception as e:
            utils.logger.warning(f"[DouYinCrawler.filter_existing_video_ids] 数据库查询失败，返回原始列表: {e}")
            return video_ids

    async def update_dy_config_with_video_ids(self, video_ids: List[str], creator_nickname: str) -> None:
        """
        更新dy_config.py文件中的DY_SPECIFIED_ID_LIST
        Args:
            video_ids: 去重后的视频ID列表
            creator_nickname: 创作者昵称（用于注释）
        """
        try:
            import os
            config_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                          "config", "dy_config.py")
            
            if not os.path.exists(config_file_path):
                utils.logger.warning(f"[DouYinCrawler.update_dy_config_with_video_ids] 配置文件不存在: {config_file_path}")
                return
            
            # 读取原始配置文件
            with open(config_file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # 构建新的视频ID列表字符串
            if video_ids:
                video_ids_str = ",\n    ".join([f'"{vid}"' for vid in video_ids])
                from datetime import datetime
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                new_list_content = f'''DY_SPECIFIED_ID_LIST = [
    {video_ids_str},
    # 来自博主: {creator_nickname} (共{len(video_ids)}个视频ID)
    # 最后更新: {current_time}
]'''
            else:
                from datetime import datetime
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                new_list_content = f'''DY_SPECIFIED_ID_LIST = [
    # 来自博主: {creator_nickname} (无新视频ID)
    # 最后更新: {current_time}
]'''
            
            # 使用正则表达式替换DY_SPECIFIED_ID_LIST
            import re
            pattern = r'DY_SPECIFIED_ID_LIST\s*=\s*\[[^\]]*\]'
            
            if re.search(pattern, content, re.DOTALL):
                new_content = re.sub(pattern, new_list_content, content, flags=re.DOTALL)
                
                # 写入更新后的配置文件
                with open(config_file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
                
                utils.logger.info(
                    f"[DouYinCrawler.update_dy_config_with_video_ids] "
                    f"已更新配置文件，添加 {len(video_ids)} 个视频ID"
                )
            else:
                utils.logger.warning(
                    f"[DouYinCrawler.update_dy_config_with_video_ids] "
                    f"未找到DY_SPECIFIED_ID_LIST配置项"
                )
                
        except Exception as e:
            utils.logger.error(
                f"[DouYinCrawler.update_dy_config_with_video_ids] "
                f"更新配置文件失败: {e}"
            )

    async def close(self) -> None:
        """Close browser context"""
        # 如果使用CDP模式，需要特殊处理
        if self.cdp_manager:
            await self.cdp_manager.cleanup()
            self.cdp_manager = None
        else:
            await self.browser_context.close()
        utils.logger.info("[DouYinCrawler.close] Browser context closed ...")
