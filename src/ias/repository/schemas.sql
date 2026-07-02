-- IAS SQLite schema

-- 长期记忆（习惯/规范/Bug，namespace + key 索引）
CREATE TABLE IF NOT EXISTS long_term_memory (
    namespace   TEXT NOT NULL,
    key         TEXT NOT NULL,
    value       TEXT,
    updated_at  TEXT,
    PRIMARY KEY (namespace, key)
);

-- 项目产物索引
CREATE TABLE IF NOT EXISTS project_artifacts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL,
    path         TEXT NOT NULL,
    kind         TEXT,
    created_at   TEXT
);

-- 项目历史快照（支持 rollback）
CREATE TABLE IF NOT EXISTS project_snapshots (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL,
    revision     INTEGER NOT NULL,
    manifest     TEXT,
    created_at   TEXT
);

-- Executor 断点恢复（S11 用，提前建表）
CREATE TABLE IF NOT EXISTS checkpoints (
    node_id     TEXT PRIMARY KEY,
    status      TEXT,
    result      TEXT,
    updated_at  TEXT
);
