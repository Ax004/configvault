# -*- coding: utf-8 -*-
from __future__ import print_function
import sqlite3
import os
from datetime import datetime

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS manufacturers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    device_type TEXT NOT NULL DEFAULT 'generic',
    enter_config_command TEXT NOT NULL,
    save_config_command TEXT NOT NULL,
    backup_command TEXT NOT NULL DEFAULT 'show running-config',
    created_at TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT UNIQUE,
    hashed_password TEXT NOT NULL,
    is_active INTEGER DEFAULT 1,
    is_admin INTEGER DEFAULT 0,
    created_at TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    ip TEXT NOT NULL UNIQUE,
    manufacturer_id INTEGER NOT NULL,
    username TEXT NOT NULL,
    password TEXT NOT NULL,
    protocol TEXT NOT NULL DEFAULT 'ssh',
    created_at TEXT,
    updated_at TEXT,
    FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id)
);

CREATE TABLE IF NOT EXISTS config_backups (
    id INTEGER PRIMARY KEY,
    device_id INTEGER NOT NULL,
    backup_name TEXT NOT NULL,
    backup_content TEXT NOT NULL,
    backup_time TEXT,
    created_at TEXT,
    FOREIGN KEY (device_id) REFERENCES devices(id)
);

CREATE TABLE IF NOT EXISTS operation_history (
    id INTEGER PRIMARY KEY,
    device_id INTEGER NOT NULL,
    operation_type TEXT NOT NULL,
    operation_name TEXT NOT NULL,
    execution_time TEXT,
    status TEXT NOT NULL,
    error_message TEXT,
    commands TEXT,
    created_at TEXT,
    FOREIGN KEY (device_id) REFERENCES devices(id)
);

CREATE TABLE IF NOT EXISTS system_settings (
    id INTEGER PRIMARY KEY,
    system_name TEXT NOT NULL DEFAULT 'ConfigVault',
    system_icon TEXT,
    session_timeout_minutes INTEGER NOT NULL DEFAULT 30,
    timezone TEXT NOT NULL DEFAULT 'Asia/Shanghai',
    date_format TEXT NOT NULL DEFAULT 'YYYY-MM-DD',
    time_format TEXT NOT NULL DEFAULT 'HH:mm:ss',
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
"""


def get_columns(cursor, table):
    """返回表的列名列表"""
    cursor.execute("PRAGMA table_info({})".format(table))
    return [row[1] for row in cursor.fetchall()]


def migrate_data(old_db_name="config_backup.db"):
    """
    将指定的旧数据库迁移到 configvault.db
    old_db_name: 旧数据库文件名，如 'config_backup.db' 或 'config_backup_puer.db'
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    old_db = os.path.join(script_dir, old_db_name)
    new_db = os.path.join(script_dir, "configvault.db")

    if not os.path.exists(old_db):
        print("错误：旧数据库文件 {} 不存在".format(old_db))
        return

    old = sqlite3.connect(old_db)
    old.row_factory = sqlite3.Row
    oc = old.cursor()

    new = sqlite3.connect(new_db)
    nc = new.cursor()

    print("=== 开始数据迁移 ({}) ===".format(old_db_name))

    # --- 1. 建新表 ---
    print("创建新数据库表结构...")
    nc.executescript(CREATE_TABLES_SQL)
    new.commit()

    # --- 2. 清空新库已有数据 ---
    nc.execute("DELETE FROM config_backups")
    nc.execute("DELETE FROM devices")
    nc.execute("DELETE FROM manufacturers")
    nc.execute("DELETE FROM users")
    new.commit()

    # --- 3. 确保 system_settings 有默认行 ---
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    nc.execute("SELECT COUNT(*) FROM system_settings")
    if nc.fetchone()[0] == 0:
        nc.execute('''
            INSERT INTO system_settings (system_name, session_timeout_minutes, created_at, updated_at)
            VALUES ('ConfigVault', 30, ?, ?)
        ''', (now, now))
        new.commit()

    # --- 4. 迁移厂商 ---
    # 只取新表需要的8列，忽略旧表多出的列（如 prompt_pattern）
    print("\n--- 迁骙厂商 ---")
    oc.execute("SELECT COUNT(*) FROM manufacturers")
    print("  旧表共 {} 条记录".format(oc.fetchone()[0]))
    oc.execute("SELECT id, name, device_type, enter_config_command, save_config_command, backup_command, created_at, updated_at FROM manufacturers")
    manufacturers = oc.fetchall()
    for m in manufacturers:
        nc.execute('''
            INSERT INTO manufacturers (id, name, device_type, enter_config_command,
                                      save_config_command, backup_command, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (m["id"], m["name"], m["device_type"], m["enter_config_command"],
              m["save_config_command"], m["backup_command"], m["created_at"], m["updated_at"]))
    new.commit()
    print("共迁移 {} 个厂商".format(len(manufacturers)))

    # --- 5. 构建厂商 name -> id 映射 ---
    nc.execute("SELECT id, name FROM manufacturers")
    mfr_name_to_id = {}
    for mid, name in nc.fetchall():
        mfr_name_to_id[name.lower().strip()] = mid

    # --- 6. 迁移设备 ---
    # 旧表 devices 可能存在两种结构：
    #   A: id, name, ip, brand, username, password, created_at, updated_at, manufacturer_id(NULLABLE)
    #   B: id, name, ip, brand, username, password, created_at, updated_at (无 manufacturer_id)
    # 用 brand 字符串匹配厂商ID，不再依赖 manufacturer_id 列
    print("\n--- 迁骙设备 ---")
    oc.execute("SELECT COUNT(*) FROM devices")
    print("  旧表共 {} 条记录".format(oc.fetchone()[0]))
    # 只取两张表都有的公共列
    oc.execute("SELECT id, name, ip, brand, username, password, created_at, updated_at FROM devices")
    devices = oc.fetchall()
    for d in devices:
        brand = (d["brand"] or "").strip()
        # 通过 brand 名称匹配厂商 ID
        mfr_id = mfr_name_to_id.get(brand.lower(), None)
        # 匹配不到用第一个厂商
        if mfr_id is None:
            mfr_id = list(mfr_name_to_id.values())[0] if mfr_name_to_id else 1

        nc.execute('''
            INSERT INTO devices (id, name, ip, manufacturer_id, username, password,
                                protocol, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (d["id"], d["name"], d["ip"], mfr_id,
              d["username"], d["password"], "ssh", d["created_at"], d["updated_at"]))
    new.commit()
    print("共迁移 {} 个设备".format(len(devices)))

    # --- 7. 迁移配置备份 ---
    print("\n--- 迁骙配置备份 ---")
    oc.execute("SELECT COUNT(*) FROM config_backups")
    print("  旧表共 {} 条记录".format(oc.fetchone()[0]))
    oc.execute("SELECT id, device_id, backup_name, backup_content, backup_time, created_at FROM config_backups")
    backups = oc.fetchall()
    for b in backups:
        nc.execute('''
            INSERT INTO config_backups (id, device_id, backup_name,
                                       backup_content, backup_time, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (b["id"], b["device_id"], b["backup_name"],
              b["backup_content"], b["backup_time"], b["created_at"]))
    print("共迁移 {} 条配置备份".format(len(backups)))

    # --- 7. 跳过操作历史 ---
    print("\n--- 跳过操作历史（不迁移） ---")

    # --- 8. 迁移用户 ---
    print("\n--- 迁骙用户 ---")
    oc.execute("SELECT COUNT(*) FROM users")
    print("  旧表共 {} 条记录".format(oc.fetchone()[0]))
    oc.execute("SELECT id, username, email, hashed_password, is_active, is_admin, created_at, updated_at FROM users")
    users = oc.fetchall()
    for u in users:
        nc.execute('''
            INSERT INTO users (id, username, email, hashed_password,
                              is_active, is_admin, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (u["id"], u["username"], u["email"], u["hashed_password"],
              u["is_active"], u["is_admin"], u["created_at"], u["updated_at"]))
    print("共迁移 {} 个用户".format(len(users)))

    new.commit()
    old.close()
    new.close()

    print("\n=== 数据迁移完成 ===")
    print("厂商: {}".format(len(manufacturers)))
    print("用户: {}".format(len(users)))
    print("设备: {}".format(len(devices)))
    print("配置备份: {}".format(len(backups)))
    return True


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        old_db = sys.argv[1]
    else:
        old_db = "config_backup.db"  # 默认
    migrate_data(old_db)
