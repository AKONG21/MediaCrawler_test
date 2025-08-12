-- 抖音专用SQLite数据库表结构
-- 只保留抖音相关的三张核心表

-- ----------------------------
-- Table structure for douyin_aweme (抖音视频内容表)
-- ----------------------------
DROP TABLE IF EXISTS douyin_aweme;
CREATE TABLE douyin_aweme (
    aweme_id TEXT PRIMARY KEY,
    add_ts INTEGER NOT NULL,
    last_modify_ts INTEGER NOT NULL,
    aweme_type TEXT NOT NULL,
    title TEXT DEFAULT NULL,
    desc TEXT,
    create_time INTEGER NOT NULL,
    liked_count TEXT DEFAULT NULL,
    comment_count TEXT DEFAULT NULL,
    share_count TEXT DEFAULT NULL,
    collected_count TEXT DEFAULT NULL,
    aweme_url TEXT DEFAULT NULL,
    cover_url TEXT DEFAULT NULL,
    video_download_url TEXT DEFAULT NULL,
    source_keyword TEXT DEFAULT '',
    hot_comments JSON DEFAULT NULL
);

CREATE INDEX idx_douyin_aweme_add_ts ON douyin_aweme(add_ts);
CREATE INDEX idx_douyin_aweme_create_time ON douyin_aweme(create_time);

-- ----------------------------
-- Table structure for douyin_aweme_comment (抖音评论表)
-- ----------------------------
DROP TABLE IF EXISTS douyin_aweme_comment;
CREATE TABLE douyin_aweme_comment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT DEFAULT NULL,
    sec_uid TEXT DEFAULT NULL,
    short_user_id TEXT DEFAULT NULL,
    user_unique_id TEXT DEFAULT NULL,
    nickname TEXT DEFAULT NULL,
    avatar TEXT DEFAULT NULL,
    user_signature TEXT DEFAULT NULL,
    ip_location TEXT DEFAULT NULL,
    add_ts INTEGER NOT NULL,
    last_modify_ts INTEGER NOT NULL,
    comment_id TEXT NOT NULL,
    aweme_id TEXT NOT NULL,
    content TEXT,
    create_time INTEGER NOT NULL,
    sub_comment_count TEXT NOT NULL,
    parent_comment_id TEXT DEFAULT NULL,
    like_count TEXT NOT NULL DEFAULT '0',
    pictures TEXT NOT NULL DEFAULT ''
);

CREATE INDEX idx_douyin_comment_comment_id ON douyin_aweme_comment(comment_id);
CREATE INDEX idx_douyin_comment_aweme_id ON douyin_aweme_comment(aweme_id);
CREATE INDEX idx_douyin_comment_create_time ON douyin_aweme_comment(create_time);
CREATE INDEX idx_douyin_comment_user_id ON douyin_aweme_comment(user_id);

-- ----------------------------
-- Table structure for douyin_creator (抖音创作者表)
-- ----------------------------
DROP TABLE IF EXISTS douyin_creator;
CREATE TABLE douyin_creator (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    nickname TEXT DEFAULT NULL,
    avatar TEXT DEFAULT NULL,
    ip_location TEXT DEFAULT NULL,
    add_ts INTEGER NOT NULL,
    last_modify_ts INTEGER NOT NULL,
    desc TEXT,
    gender TEXT DEFAULT NULL,
    follows TEXT DEFAULT NULL,
    fans TEXT DEFAULT NULL,
    interaction TEXT DEFAULT NULL,
    videos_count TEXT DEFAULT NULL
);

CREATE INDEX idx_douyin_creator_user_id ON douyin_creator(user_id);
CREATE INDEX idx_douyin_creator_add_ts ON douyin_creator(add_ts);