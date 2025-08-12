# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：
# 1. 不得用于任何商业用途。
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。
# 3. 不得进行大规模爬取或对平台造成运营干扰。
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。
# 5. 不得用于任何非法或不当的用途。
#
# 详细许可条款请参阅项目根目录下的LICENSE文件。
# 使用本代码即表示您同意遵守上述原则和LICENSE中的所有条款。


# 基础配置
PLATFORM = "dy"  # 平台，dy
KEYWORDS = ""  # 关键词搜索配置，以英文逗号分隔
LOGIN_TYPE = "qrcode"  # qrcode or phone or cookie
COOKIES = "gd_random=eyJwZXJjZW50IjowLjMyMTM1MjY0NzYzNTQyNzgsIm1hdGNoIjp0cnVlfQ==.f8I2+ZJ+MSSWSKwMFL0TZpUeVWgMG68tOYUcbh+jcNI=;__ac_nonce=06896eee4000538607f4e;__ac_signature=_02B4Z6wo00f016oGOzAAAIDA-PkbK.c3xH-qJj-AAIIfb8;enter_pc_once=1;UIFID_TEMP=04334f064e21198b2492613256b037a8641b36104347f0fcdf493d9e3675e3982665faad5abd72510803e87f386f8a20c62f779b4f3c4382d03a4fd3175d4608fcd2a123b08659cbcda448602ca68d95;x-web-secsdk-uid=51252110-c498-4295-bff9-377af04f9a17;=douyin.com;s_v_web_id=verify_me3w6pv8_lVorw2gF_e1Lp_4hmz_A3pr_fNY55NplmtsQ;device_web_cpu_core=4;device_web_memory_size=8;dy_swidth=1920;dy_sheight=1080;stream_recommend_feed_params=%22%7B%5C%22cookie_enabled%5C%22%3Atrue%2C%5C%22screen_width%5C%22%3A1920%2C%5C%22screen_height%5C%22%3A1080%2C%5C%22browser_online%5C%22%3Atrue%2C%5C%22cpu_core_num%5C%22%3A4%2C%5C%22device_memory%5C%22%3A8%2C%5C%22downlink%5C%22%3A10%2C%5C%22effective_type%5C%22%3A%5C%224g%5C%22%2C%5C%22round_trip_time%5C%22%3A50%7D%22;volume_info=%7B%22isUserMute%22%3Afalse%2C%22isMute%22%3Atrue%2C%22volume%22%3A0.5%7D;fpk1=U2FsdGVkX19ww4aCZkcGRKHUoEw1YX9SCmKpDw7xm2c/96gjVCVFiTGpQH7uabX/8oFrPjJhjntel5dffi2DSw==;fpk2=6a23775729fd6c068d20d383cbe27f9b;ttwid=1%7CFGXA48yu8RLCNlRx0UwmHhwpicKrGjkVE3y2cW2CNcM%7C1754722036%7Ceeb26fedccdef91bc70e17bb7dee8055fb350ba4c68be9a7ac1e75f157aff1a9;__security_mc_1_s_sdk_crypt_sdk=55004b5a-4344-a593;bd_ticket_guard_client_data=eyJiZC10aWNrZXQtZ3VhcmQtdmVyc2lvbiI6MiwiYmQtdGlja2V0LWd1YXJkLWl0ZXJhdGlvbi12ZXJzaW9uIjoxLCJiZC10aWNrZXQtZ3VhcmQtcmVlLXB1YmxpYy1rZXkiOiJCTCs1T1RDVFpIU1pVSUc0T2VVODNkc1ZWcEowaThKVjRySGJ1MUtaUmhzWVEyZVNsN2w3ZG14a21oT2UraWZzNThreFBNQUVtS2NzRXlZSDUrYmd5MEU9IiwiYmQtdGlja2V0LWd1YXJkLXdlYi12ZXJzaW9uIjoyfQ%3D%3D;bd_ticket_guard_client_web_domain=2;passport_csrf_token=f3a3c221dfdf7d4e9cde64fe681b7865;passport_csrf_token_default=f3a3c221dfdf7d4e9cde64fe681b7865;sdk_source_info=7e276470716a68645a606960273f276364697660272927676c715a6d6069756077273f276364697660272927666d776a68605a607d71606b766c6a6b5a7666776c7571273f275e58272927666a6b766a69605a696c6061273f27636469766027292762696a6764695a7364776c6467696076273f275e582729277672715a646971273f2763646976602729277f6b5a666475273f2763646976602729276d6a6e5a6b6a716c273f2763646976602729276c6b6f5a7f6367273f27636469766027292771273f2731343332363537373231303234272927676c715a75776a716a666a69273f2763646976602778;bit_env=B9ymYVvOzg9OQW0eu-pdzVYjbTdQU3FL_2im2tt4IxPw0rN2Iq-K4bF7u2JbevpQhkCXT7jzo1ieErUyxVR7CrkG4nuAoL0E3qWiYc3JO8348Osoxb74OMclbl9jJkijEgfgrKAKZwsq73grEDeiquoquo4ujo9WrsaD2EucGugZgjnuiC5fYTHuGyvvaSwtuYFXVpeViJkb8I1L9huFJCeU0altCfL2y0U7dEnBf3sLY51KFUb99ltE0aLNvRPhZQjxsfNSawwVu6JhVr-AYj5-zN8wXus6a_gudjY6U52nx_9OCj8NGuAmN7vpe7H01UilZDaJnS9_SCdsGfCKz5g7AAhWklYb9XfBmkPQG1jCLWAPKmrZ-7Q-xfPGWXgfheXBQKoeK9TzV2GYoNxXh6jbre3cVFQaEHKLevwKe5hHQ6bBLlZSClbgsJnFnERdw69qCxTGE3Dmi94-wj1uaVjnLIjKcjQZeSN12WjqHr68-ehBG7qGRxL-nnYNSDpk40yDCUJaoYG_2DxDqHDFRkKH32xUqPv_DhPHGvOL-Zw%3D;gulu_source_res=eyJwX2luIjoiZjhlNGMwOGZlMDdkMjE0ZTBkYWE0ZjFhMGZiMGFkMjkxOWIyMmQ3MGMxODUwMTRiZDU3NTgwZjZiMTMyMjFjYiJ9;passport_auth_mix_state=kgidfp1elwaopq2u0kgwr97an5eemsv1;odin_tt=7965c4d15294f1e359d0b8a926d14e46678a483195fb4fa423736ae90d4b5473184f06e4ebfbef9e0805f19ddd3d7661;passport_assist_user=CjyEzHBraYRHA12huc8QD8s4vabVUtuX2ltfElvFztG2qiPXlNYS0G77bGlGW7oDBRlz4hWCdVfRD-G5DRQaSgo8AAAAAAAAAAAAAE9Vot0HD2fnRZfdfozEIdC9PwsXqHnsm_-FHm82_qzRepUp22HSW1mVvLG16833K4uzEK7--A0Yia_WVCABIgEDBynTLA%3D%3D;n_mh=ZGkDUDq87_ReJpNDNjXJAcIlxSe3cA3dXF3pz7Vo1So;sid_guard=39e1e3571670903a6d9f290a5e6be30a%7C1754722046%7C5184000%7CWed%2C+08-Oct-2025+06%3A47%3A26+GMT;uid_tt=861507c37575497075a0fc2fa9544d7f;uid_tt_ss=861507c37575497075a0fc2fa9544d7f;sid_tt=39e1e3571670903a6d9f290a5e6be30a;sessionid=39e1e3571670903a6d9f290a5e6be30a;sessionid_ss=39e1e3571670903a6d9f290a5e6be30a;session_tlb_tag=sttt%7C20%7COeHjVxZwkDptnykKXmvjCv________-itczaCgUMfMhD0vCZ7BYRKcdi4kYAO1y3GddcXYi8q7I%3D;is_staff_user=false;sid_ucp_v1=1.0.0-KDEwZDFmNDIzOThmOTNkOWE4MGQzMGRiOWIxZDRkYjVjNzI3MmZmMGQKHwjS9Yui7gIQ_t3bxAYY7zEgDDCWldHXBTgHQPQHSAQaAmhsIiAzOWUxZTM1NzE2NzA5MDNhNmQ5ZjI5MGE1ZTZiZTMwYQ;ssid_ucp_v1=1.0.0-KDEwZDFmNDIzOThmOTNkOWE4MGQzMGRiOWIxZDRkYjVjNzI3MmZmMGQKHwjS9Yui7gIQ_t3bxAYY7zEgDDCWldHXBTgHQPQHSAQaAmhsIiAzOWUxZTM1NzE2NzA5MDNhNmQ5ZjI5MGE1ZTZiZTMwYQ;bd_ticket_guard_web_domain=2;login_time=1754722045897;biz_trace_id=7265b3b3;_bd_ticket_crypt_cookie=a178e58be315383cf7e57a6f9e16448c;__security_mc_1_s_sdk_sign_data_key_web_protect=e277d8e3-4b28-b855;__security_mc_1_s_sdk_cert_key=26e52045-4464-9243;__security_server_data_status=1;IsDouyinActive=false;UIFID=04334f064e21198b2492613256b037a8641b36104347f0fcdf493d9e3675e3988c4f8c53d4df399efb489e6b8bdd1abb630b6bbf2a953f22125c5083bd4e8702d36e65bde0c9ed5c312f621c0ce00ae5fa925d454a24191abb624426ed120035d412331a68735c39b72b26a3fe928edab304b9a3262441616899d45a5ad078fc13164439d91cdd79e8efa6f26800fcb95d7ddbb5fedb8534f17795e783385551;stream_player_status_params=%22%7B%5C%22is_auto_play%5C%22%3A0%2C%5C%22is_full_screen%5C%22%3A0%2C%5C%22is_full_webscreen%5C%22%3A0%2C%5C%22is_mute%5C%22%3A1%2C%5C%22is_speed%5C%22%3A1%2C%5C%22is_visible%5C%22%3A0%7D%22;home_can_add_dy_2_desktop=%220%22;SelfTabRedDotControl=%5B%7B%22id%22%3A%227018559365099554823%22%2C%22u%22%3A13%2C%22c%22%3A0%7D%5D"
CRAWLER_TYPE = "detail"  # 爬取类型，search(关键词搜索) | detail(帖子详情)| creator(创作者主页数据)
# 是否开启 IP 代理
ENABLE_IP_PROXY = False

# 代理IP池数量
IP_PROXY_POOL_COUNT = 2

# 代理IP提供商名称
IP_PROXY_PROVIDER_NAME = "kuaidaili"

# 设置为True不会打开浏览器（无头浏览器）
# 设置False会打开一个浏览器
# 小红书如果一直扫码登录不通过，打开浏览器手动过一下滑动验证码
# 抖音如果一直提示失败，打开浏览器看下是否扫码登录之后出现了手机号验证，如果出现了手动过一下再试。
HEADLESS = False

# 是否保存登录状态
SAVE_LOGIN_STATE = True

# ==================== CDP (Chrome DevTools Protocol) 配置 ====================
# 是否启用CDP模式 - 使用用户现有的Chrome/Edge浏览器进行爬取，提供更好的反检测能力
# 启用后将自动检测并启动用户的Chrome/Edge浏览器，通过CDP协议进行控制
# 这种方式使用真实的浏览器环境，包括用户的扩展、Cookie和设置，大大降低被检测的风险
ENABLE_CDP_MODE = False

# CDP调试端口，用于与浏览器通信
# 如果端口被占用，系统会自动尝试下一个可用端口
CDP_DEBUG_PORT = 9222

# 自定义浏览器路径（可选）
# 如果为空，系统会自动检测Chrome/Edge的安装路径
# Windows示例: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
# macOS示例: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CUSTOM_BROWSER_PATH = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"

# CDP模式下是否启用无头模式
# 注意：即使设置为True，某些反检测功能在无头模式下可能效果不佳
CDP_HEADLESS = False

# 浏览器启动超时时间（秒）
BROWSER_LAUNCH_TIMEOUT = 30

# 是否在程序结束时自动关闭浏览器
# 设置为False可以保持浏览器运行，便于调试
AUTO_CLOSE_BROWSER = True

# 数据保存类型选项配置,支持四种类型：csv、db、json、sqlite, 最好保存到DB，有排重的功能。
SAVE_DATA_OPTION = "json"  # csv or db or json or sqlite

# 用户浏览器缓存的浏览器文件配置
USER_DATA_DIR = "%s_user_data_dir"  # %s will be replaced by platform name

# 爬取开始页数 默认从第一页开始
START_PAGE = 1

# 爬取视频/帖子的数量控制
CRAWLER_MAX_NOTES_COUNT = 500

# 并发爬虫数量控制
MAX_CONCURRENCY_NUM = 1

# 是否开启爬图片模式, 默认不开启爬图片
ENABLE_GET_IMAGES = False

# 是否开启爬评论模式, 默认开启爬评论
ENABLE_GET_COMMENTS = True

# 是否只获取视频ID列表，不获取详细信息（用于断点续爬功能）
ENABLE_GET_VIDEO_IDS_ONLY = False

# 爬取一级评论的数量控制(单视频/帖子)
CRAWLER_MAX_COMMENTS_COUNT_SINGLENOTES = 10

# 是否开启爬二级评论模式, 默认不开启爬二级评论
# 老版本项目使用了 db, 则需参考 schema/tables.sql line 287 增加表字段
ENABLE_GET_SUB_COMMENTS = False

# 词云相关
# 是否开启生成评论词云图
ENABLE_GET_WORDCLOUD = False
# 自定义词语及其分组
# 添加规则：xx:yy 其中xx为自定义添加的词组，yy为将xx该词组分到的组名。
CUSTOM_WORDS = {
    "零几": "年份",  # 将“零几”识别为一个整体
    "高频词": "专业术语",  # 示例自定义词
}

# 停用(禁用)词文件路径
STOP_WORDS_FILE = "./docs/hit_stopwords.txt"

# 中文字体文件路径
FONT_PATH = "./docs/STZHONGS.TTF"

# 爬取间隔时间
CRAWLER_MAX_SLEEP_SEC = 2

from .dy_config import *
from .db_config import *
