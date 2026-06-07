import sqlite3
import random
import time

DB_NAME = "game.db"



# =========================
# v0.23 — КАРТА МИРА И ПУТЕШЕСТВИЯ
# =========================

START_LOCATION_KEY = "miledon"
TRAVEL_SECONDS_PER_VERST = 15
TRAVEL_MAX_SECONDS_FOOT = 180
TRAVEL_MIN_SECONDS = 15

WORLD_LOCATIONS = {
    "miledon": {
        "icon": "🏰", "name": "Миледон", "level_range": "1–25", "safe_zone": True,
        "capturable": False, "description": "Столица Элариона, безопасная гавань путников, торговцев и молодых героев."
    },
    "wind_valley": {
        "icon": "🌾", "name": "Долина Ветров", "level_range": "1–5", "safe_zone": False,
        "capturable": False, "description": "Широкие поля и старые тракты, где начинаются первые приключения."
    },
    "elm_forest": {
        "icon": "🌲", "name": "Лес Эльмов", "level_range": "3–7", "safe_zone": False,
        "capturable": False, "description": "Древний лес, где ветви шепчут имена тех, кто заблудился."
    },
    "hunting_grounds": {
        "icon": "🏹", "name": "Охотничьи Угодья", "level_range": "5–8", "safe_zone": False,
        "capturable": False, "description": "Земли следопытов, звериных троп и богатой добычи."
    },
    "north_port": {
        "icon": "⚓", "name": "Северный Порт", "level_range": "6–12", "safe_zone": False,
        "capturable": True, "description": "Крупный торговый узел, за который будущие кланы будут бороться особенно яростно."
    },
    "storm_coast": {
        "icon": "🐟", "name": "Берег Штормов", "level_range": "6–10", "safe_zone": False,
        "capturable": False, "description": "Суровое побережье с рыбацкими стоянками и ревущим морем."
    },
    "mist_swamps": {
        "icon": "🌫", "name": "Туманные Болота", "level_range": "8–12", "safe_zone": False,
        "capturable": False, "description": "Топи, где редкие травы растут рядом с ядовитыми испарениями."
    },
    "iron_pass": {
        "icon": "⛏", "name": "Железный Перевал", "level_range": "10–14", "safe_zone": False,
        "capturable": True, "description": "Горный проход с богатыми залежами камня и железа."
    },
    "thunder_ridge": {
        "icon": "🏔", "name": "Хребет Грома", "level_range": "12–16", "safe_zone": False,
        "capturable": False, "description": "Высокие скалы, где грозы рождаются прямо над головой путника."
    },
    "ash_wastes": {
        "icon": "🔥", "name": "Пепельная Пустошь", "level_range": "14–18", "safe_zone": False,
        "capturable": True, "description": "Выжженная земля, где будущие войны кланов оставят первые шрамы истории."
    },
    "white_land": {
        "icon": "❄", "name": "Белоземье", "level_range": "15–20", "safe_zone": False,
        "capturable": False, "description": "Северная область вечного снега, холодных ветров и хищных стай."
    },
    "ice_rift": {
        "icon": "🧊", "name": "Ледяной Разлом", "level_range": "18–22", "safe_zone": False,
        "capturable": False, "description": "Треснувшие ледники, под которыми спят древние силы."
    },
    "dragon_edge": {
        "icon": "🐉", "name": "Драконий Предел", "level_range": "20–25", "safe_zone": False,
        "capturable": False, "description": "Край мира, где впервые появятся мировые боссы Элариона."
    },
    "cursed_lands": {
        "icon": "☠", "name": "Проклятые Земли", "level_range": "13–16", "safe_zone": False,
        "capturable": True, "description": "Место древней магической битвы, где мёртвые не всегда остаются мёртвыми."
    },
    "forgotten_palace": {
        "icon": "🏚", "name": "Забытый Дворец", "level_range": "18–22", "safe_zone": False,
        "capturable": False, "description": "Пустой дворец павшей династии, будущий вход в подземелья."
    },
    "thousand_bones": {
        "icon": "⚔", "name": "Поле Тысячи Костей", "level_range": "22–25", "safe_zone": False,
        "capturable": True, "description": "Старая равнина войны, где земля помнит каждый клинок."
    },
}

WORLD_ROUTES = [
    ("miledon", "wind_valley", 3),
    ("miledon", "north_port", 7),
    ("miledon", "mist_swamps", 6),
    ("miledon", "cursed_lands", 10),
    ("wind_valley", "elm_forest", 4),
    ("wind_valley", "storm_coast", 5),
    ("elm_forest", "hunting_grounds", 3),
    ("hunting_grounds", "forgotten_palace", 6),
    ("forgotten_palace", "thousand_bones", 7),
    ("mist_swamps", "storm_coast", 4),
    ("mist_swamps", "iron_pass", 5),
    ("iron_pass", "cursed_lands", 6),
    ("cursed_lands", "ash_wastes", 5),
    ("north_port", "ash_wastes", 8),
    ("cursed_lands", "thunder_ridge", 6),
    ("thunder_ridge", "white_land", 5),
    ("white_land", "ice_rift", 5),
    ("ice_rift", "dragon_edge", 6),
]

WORLD_LOCATION_BUTTONS = [f"{data['icon']} {data['name']}" for data in WORLD_LOCATIONS.values()]

LOCATION_MONSTERS = {
    "miledon": [],
    "wind_valley": [
        {"name": "🐺 Молодой волк", "hp": 35, "attack": 6, "defense": 1, "xp": 18, "gold": 7, "resource": "wood"},
        {"name": "🐗 Дикий кабан", "hp": 42, "attack": 7, "defense": 2, "xp": 22, "gold": 9, "resource": "leather"},
    ],
    "elm_forest": [
        {"name": "🕷 Лесной паук", "hp": 40, "attack": 8, "defense": 1, "xp": 25, "gold": 10, "resource": "herbs"},
        {"name": "🐺 Теневой волк", "hp": 55, "attack": 10, "defense": 3, "xp": 32, "gold": 13, "resource": "leather"},
    ],
    "hunting_grounds": [
        {"name": "🦌 Рогатый олень", "hp": 50, "attack": 8, "defense": 2, "xp": 30, "gold": 12, "resource": "leather"},
        {"name": "🐻 Лесной медведь", "hp": 75, "attack": 13, "defense": 4, "xp": 45, "gold": 18, "resource": "leather"},
    ],
    "north_port": [
        {"name": "🏴‍☠️ Портовый грабитель", "hp": 70, "attack": 12, "defense": 4, "xp": 42, "gold": 20, "resource": "wood"},
    ],
    "storm_coast": [
        {"name": "🦀 Панцирный краб", "hp": 65, "attack": 10, "defense": 6, "xp": 38, "gold": 15, "resource": "stone"},
    ],
    "mist_swamps": [
        {"name": "🟢 Болотный слизень", "hp": 70, "attack": 12, "defense": 3, "xp": 44, "gold": 18, "resource": "herbs"},
    ],
    "iron_pass": [
        {"name": "🧌 Горный гоблин", "hp": 80, "attack": 14, "defense": 5, "xp": 55, "gold": 24, "resource": "iron"},
        {"name": "🐗 Каменный кабан", "hp": 85, "attack": 13, "defense": 7, "xp": 52, "gold": 22, "resource": "stone"},
    ],
    "thunder_ridge": [
        {"name": "🪨 Каменный тролль", "hp": 105, "attack": 17, "defense": 8, "xp": 70, "gold": 30, "resource": "stone"},
    ],
    "ash_wastes": [
        {"name": "🔥 Пепельный бес", "hp": 95, "attack": 18, "defense": 5, "xp": 75, "gold": 32, "resource": "iron"},
    ],
    "white_land": [
        {"name": "❄ Снежный волк", "hp": 100, "attack": 18, "defense": 6, "xp": 78, "gold": 34, "resource": "leather"},
    ],
    "ice_rift": [
        {"name": "🧊 Ледяной страж", "hp": 125, "attack": 21, "defense": 9, "xp": 95, "gold": 42, "resource": "stone"},
    ],
    "dragon_edge": [
        {"name": "🐉 Драконий культист", "hp": 140, "attack": 24, "defense": 10, "xp": 115, "gold": 55, "resource": "iron"},
    ],
    "cursed_lands": [
        {"name": "💀 Проклятый скелет", "hp": 90, "attack": 16, "defense": 6, "xp": 65, "gold": 28, "resource": "stone"},
        {"name": "🧙 Тёмный послушник", "hp": 75, "attack": 19, "defense": 3, "xp": 68, "gold": 31, "resource": "herbs"},
    ],
    "forgotten_palace": [
        {"name": "👻 Дворцовый призрак", "hp": 115, "attack": 22, "defense": 7, "xp": 100, "gold": 45, "resource": "herbs"},
    ],
    "thousand_bones": [
        {"name": "⚔ Костяной рыцарь", "hp": 150, "attack": 26, "defense": 12, "xp": 130, "gold": 60, "resource": "iron"},
    ],
}


def connect():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS characters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        name TEXT,
        race TEXT,
        combat_school TEXT DEFAULT 'Отсутствует',
        level INTEGER DEFAULT 1,
        experience INTEGER DEFAULT 0,
        gold INTEGER DEFAULT 100,
        strength INTEGER DEFAULT 5,
        stamina INTEGER DEFAULT 5,
        agility INTEGER DEFAULT 5,
        mastery INTEGER DEFAULT 5,
        current_health INTEGER DEFAULT 150,
        wood INTEGER DEFAULT 0,
        stone INTEGER DEFAULT 0,
        iron INTEGER DEFAULT 0,
        herbs INTEGER DEFAULT 0,
        leather INTEGER DEFAULT 0,
        dominance_runes INTEGER DEFAULT 0
    )
    """)

    character_columns = {
        "wood": "INTEGER DEFAULT 0",
        "stone": "INTEGER DEFAULT 0",
        "iron": "INTEGER DEFAULT 0",
        "herbs": "INTEGER DEFAULT 0",
        "leather": "INTEGER DEFAULT 0",
        "dominance_runes": "INTEGER DEFAULT 0",
        "planks": "INTEGER DEFAULT 0",
        "stone_blocks": "INTEGER DEFAULT 0",
        "iron_ingots": "INTEGER DEFAULT 0",
        "health_potions": "INTEGER DEFAULT 0",
        "pvp_wins": "INTEGER DEFAULT 0",
        "monsters_killed": "INTEGER DEFAULT 0",
        "gold_earned": "INTEGER DEFAULT 0",
        "created_ts": "INTEGER DEFAULT 0",
        "last_online_ts": "INTEGER DEFAULT 0",
        "current_location": "TEXT DEFAULT 'miledon'",
        "travel_from": "TEXT DEFAULT ''",
        "travel_to": "TEXT DEFAULT ''",
        "travel_started_ts": "INTEGER DEFAULT 0",
        "travel_arrival_ts": "INTEGER DEFAULT 0",
        "mount_speed_bonus": "INTEGER DEFAULT 0",
    }

    for column, column_type in character_columns.items():
        try:
            cursor.execute(f"ALTER TABLE characters ADD COLUMN {column} {column_type}")
        except sqlite3.OperationalError:
            pass

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventory_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER,
        item_name TEXT,
        item_type TEXT,
        rarity TEXT,
        item_level INTEGER DEFAULT 1,
        slot TEXT DEFAULT 'none',
        attack INTEGER DEFAULT 0,
        defense INTEGER DEFAULT 0,
        health INTEGER DEFAULT 0,
        sell_price INTEGER DEFAULT 0,
        obtained_date TEXT DEFAULT '',
        equipped INTEGER DEFAULT 0,
        enhance_level INTEGER DEFAULT 0
    )
    """)

    item_columns = {
        "enhance_level": "INTEGER DEFAULT 0",
        "slot": "TEXT DEFAULT 'none'",
        "attack": "INTEGER DEFAULT 0",
        "defense": "INTEGER DEFAULT 0",
        "health": "INTEGER DEFAULT 0",
        "sell_price": "INTEGER DEFAULT 0",
        "obtained_date": "TEXT DEFAULT ''",
        "equipped": "INTEGER DEFAULT 0",
    }

    for column, column_type in item_columns.items():
        try:
            cursor.execute(f"ALTER TABLE inventory_items ADD COLUMN {column} {column_type}")
        except sqlite3.OperationalError:
            pass

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS houses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        house_type TEXT DEFAULT 'Хижина',
        house_level INTEGER DEFAULT 1,
        storage_slots INTEGER DEFAULT 20,
        health_bonus INTEGER DEFAULT 50,
        created_date TEXT DEFAULT ''
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS house_storage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER,
        item_id INTEGER UNIQUE,
        stored_date TEXT DEFAULT ''
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS land_plots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        land_type TEXT DEFAULT '',
        land_level INTEGER DEFAULT 1,
        resource_type TEXT DEFAULT '',
        resource_amount INTEGER DEFAULT 5,
        collect_interval INTEGER DEFAULT 28800,
        last_collected_ts INTEGER DEFAULT 0,
        created_date TEXT DEFAULT ''
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS market_lots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        seller_id INTEGER,
        lot_type TEXT DEFAULT '',
        resource_key TEXT DEFAULT '',
        item_id INTEGER DEFAULT 0,
        item_name TEXT DEFAULT '',
        item_rarity TEXT DEFAULT '',
        item_level INTEGER DEFAULT 1,
        item_enhance_level INTEGER DEFAULT 0,
        quantity INTEGER DEFAULT 1,
        price_per_unit INTEGER DEFAULT 0,
        total_price INTEGER DEFAULT 0,
        created_ts INTEGER DEFAULT 0,
        sold INTEGER DEFAULT 0
    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        leader_id INTEGER,
        clan_level INTEGER DEFAULT 1,
        clan_exp INTEGER DEFAULT 0,
        clan_gold INTEGER DEFAULT 0,
        announcement TEXT DEFAULT '',
        created_ts INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER,
        telegram_id INTEGER UNIQUE,
        role TEXT DEFAULT 'member',
        joined_ts INTEGER DEFAULT 0,
        donated_gold INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER,
        telegram_id INTEGER,
        created_ts INTEGER DEFAULT 0,
        UNIQUE(clan_id, telegram_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER,
        log_text TEXT,
        created_ts INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_castles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER UNIQUE,
        castle_level INTEGER DEFAULT 1,
        stored_gold INTEGER DEFAULT 0,
        stored_planks INTEGER DEFAULT 0,
        stored_stone_blocks INTEGER DEFAULT 0,
        stored_iron_ingots INTEGER DEFAULT 0,
        created_ts INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_castle_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER,
        log_text TEXT,
        created_ts INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_storage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER UNIQUE,
        wood INTEGER DEFAULT 0,
        stone INTEGER DEFAULT 0,
        iron INTEGER DEFAULT 0,
        herbs INTEGER DEFAULT 0,
        planks INTEGER DEFAULT 0,
        stone_blocks INTEGER DEFAULT 0,
        iron_ingots INTEGER DEFAULT 0,
        health_potions INTEGER DEFAULT 0,
        created_ts INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_storage_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER,
        telegram_id INTEGER,
        player_name TEXT DEFAULT '',
        action TEXT DEFAULT '',
        resource_key TEXT DEFAULT '',
        amount INTEGER DEFAULT 0,
        log_text TEXT DEFAULT '',
        created_ts INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clan_storage_contributors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER,
        telegram_id INTEGER,
        player_name TEXT DEFAULT '',
        total_contributed INTEGER DEFAULT 0,
        UNIQUE(clan_id, telegram_id)
    )
    """)

    cursor.execute("""
    INSERT OR IGNORE INTO clan_storage (
        clan_id, wood, stone, iron, herbs, planks, stone_blocks, iron_ingots, health_potions, created_ts
    )
    SELECT id, 0, 0, 0, 0, 0, 0, 0, 0, strftime('%s','now') FROM clans
    """)

    cursor.execute("""
    INSERT OR IGNORE INTO clan_castles (clan_id, castle_level, stored_gold, stored_planks, stored_stone_blocks, stored_iron_ingots, created_ts)
    SELECT id, 1, 0, 0, 0, 0, strftime('%s','now') FROM clans
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS player_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER,
        note_text TEXT,
        author_id INTEGER DEFAULT 0,
        created_ts INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS world_locations (
        location_key TEXT PRIMARY KEY,
        name TEXT,
        icon TEXT,
        level_range TEXT DEFAULT '',
        safe_zone INTEGER DEFAULT 0,
        capturable INTEGER DEFAULT 0,
        description TEXT DEFAULT ''
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS world_routes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_key TEXT,
        to_key TEXT,
        distance_versts INTEGER DEFAULT 1,
        UNIQUE(from_key, to_key)
    )
    """)

    for key, data in WORLD_LOCATIONS.items():
        cursor.execute("""
        INSERT OR REPLACE INTO world_locations (
            location_key, name, icon, level_range, safe_zone, capturable, description
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            key, data["name"], data["icon"], data["level_range"],
            1 if data.get("safe_zone") else 0,
            1 if data.get("capturable") else 0,
            data.get("description", "")
        ))

    for from_key, to_key, distance in WORLD_ROUTES:
        cursor.execute("""
        INSERT OR IGNORE INTO world_routes (from_key, to_key, distance_versts)
        VALUES (?, ?, ?)
        """, (from_key, to_key, distance))
        cursor.execute("""
        INSERT OR IGNORE INTO world_routes (from_key, to_key, distance_versts)
        VALUES (?, ?, ?)
        """, (to_key, from_key, distance))

    conn.commit()
    conn.close()


ITEM_SELECT = """
SELECT
    inventory_items.id,
    inventory_items.telegram_id,
    inventory_items.item_name,
    inventory_items.item_type,
    inventory_items.rarity,
    inventory_items.item_level,
    COALESCE(inventory_items.enhance_level, 0) AS enhance_level,
    inventory_items.slot,
    inventory_items.attack,
    inventory_items.defense,
    inventory_items.health,
    inventory_items.sell_price,
    inventory_items.obtained_date,
    inventory_items.equipped
FROM inventory_items
"""


ENHANCE_CHANCES = {
    1: 95, 2: 90, 3: 85,
    4: 75, 5: 65, 6: 55,
    7: 45, 8: 35, 9: 28,
    10: 22, 11: 17, 12: 12,
    13: 8, 14: 5, 15: 3
}


def get_enhance_chance(next_level, use_dominance_rune=False):
    base_chance = ENHANCE_CHANCES.get(next_level, 0)
    if use_dominance_rune:
        return min(95, base_chance + 10)
    return base_chance


def get_enhance_cost(next_level):
    return {
        "iron": next_level,
        "stone": next_level,
        "gold": next_level * 100,
    }


def get_character(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM characters WHERE telegram_id = ?", (telegram_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def create_character(telegram_id, name, race):
    conn = connect()
    cursor = conn.cursor()
    now_ts = int(time.time())
    cursor.execute("""
    INSERT INTO characters (
        telegram_id, name, race, combat_school, level, experience, gold,
        strength, stamina, agility, mastery, current_health,
        created_ts, last_online_ts, current_location
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        telegram_id, name, race, "Отсутствует", 1, 0, 100,
        5, 5, 5, 5, 150, now_ts, now_ts, START_LOCATION_KEY
    ))
    conn.commit()
    conn.close()


def update_health(telegram_id, health):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE characters SET current_health = ? WHERE telegram_id = ?", (health, telegram_id))
    conn.commit()
    conn.close()


def get_inventory(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(ITEM_SELECT + """
    WHERE telegram_id = ?
      AND id NOT IN (SELECT item_id FROM house_storage WHERE telegram_id = ?)
      AND id NOT IN (SELECT item_id FROM market_lots WHERE seller_id = ? AND lot_type = 'item' AND sold = 0)
    ORDER BY id DESC
    """, (telegram_id, telegram_id, telegram_id))
    items = cursor.fetchall()
    conn.close()
    return items


def add_item(telegram_id, item_name, item_type, rarity, item_level, slot, attack, defense, health, sell_price, obtained_date):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO inventory_items (
        telegram_id, item_name, item_type, rarity, item_level,
        slot, attack, defense, health, sell_price, obtained_date, equipped, enhance_level
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0)
    """, (
        telegram_id, item_name, item_type, rarity, item_level,
        slot, attack, defense, health, sell_price, obtained_date
    ))
    conn.commit()
    conn.close()


def get_item(telegram_id, item_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(ITEM_SELECT + " WHERE telegram_id = ? AND id = ?", (telegram_id, item_id))
    item = cursor.fetchone()
    conn.close()
    return item


def equip_item(telegram_id, item_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT slot FROM inventory_items
    WHERE id = ? AND telegram_id = ?
      AND id NOT IN (SELECT item_id FROM house_storage WHERE telegram_id = ?)
      AND id NOT IN (SELECT item_id FROM market_lots WHERE seller_id = ? AND lot_type = 'item' AND sold = 0)
    """, (item_id, telegram_id, telegram_id, telegram_id))
    result = cursor.fetchone()
    if not result:
        conn.close()
        return False
    slot = result[0]
    cursor.execute("UPDATE inventory_items SET equipped = 0 WHERE telegram_id = ? AND slot = ?", (telegram_id, slot))
    cursor.execute("UPDATE inventory_items SET equipped = 1 WHERE telegram_id = ? AND id = ?", (telegram_id, item_id))
    conn.commit()
    conn.close()
    return True


def unequip_item(telegram_id, item_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE inventory_items SET equipped = 0 WHERE telegram_id = ? AND id = ?", (telegram_id, item_id))
    conn.commit()
    conn.close()


def get_equipped_items(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(ITEM_SELECT + " WHERE telegram_id = ? AND equipped = 1", (telegram_id,))
    items = cursor.fetchall()
    conn.close()
    return items


def sell_item(telegram_id, item_id):
    item = get_item(telegram_id, item_id)
    if not item:
        return False, "❌ Предмет не найден."
    item_name = item[2]
    sell_price = int(item[11])
    equipped = int(item[13])
    if equipped == 1:
        return False, "❌ Сначала сними предмет, потом продавай."
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM market_lots WHERE seller_id = ? AND item_id = ? AND lot_type = 'item' AND sold = 0", (telegram_id, item_id))
    if cursor.fetchone():
        conn.close()
        return False, "❌ Этот предмет уже выставлен на рынке."
    cursor.execute("UPDATE characters SET gold = gold + ? WHERE telegram_id = ?", (sell_price, telegram_id))
    cursor.execute("DELETE FROM inventory_items WHERE telegram_id = ? AND id = ?", (telegram_id, item_id))
    conn.commit()
    conn.close()
    return True, f"💰 Предмет продан:\n\n{item_name}\n\nПолучено золота: {sell_price}"


def spend_resources(telegram_id, wood=0, stone=0, iron=0, herbs=0, leather=0):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET wood = wood - ?, stone = stone - ?, iron = iron - ?, herbs = herbs - ?, leather = leather - ?
    WHERE telegram_id = ?
    """, (wood, stone, iron, herbs, leather, telegram_id))
    conn.commit()
    conn.close()


def get_dominance_runes(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return 0
    try:
        return int(char[18])
    except (IndexError, TypeError, ValueError):
        return 0


def add_dominance_runes(telegram_id, amount):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET dominance_runes = dominance_runes + ?
    WHERE telegram_id = ?
    """, (amount, telegram_id))
    conn.commit()
    conn.close()


def get_enhance_preview(telegram_id, item_id, use_dominance_rune=False):
    item = get_item(telegram_id, item_id)
    char = get_character(telegram_id)
    if not item:
        return False, "❌ Предмет не найден."
    if not char:
        return False, "❌ Сначала создай персонажа."
    enhance_level = int(item[6])
    if enhance_level >= 15:
        return False, "🔨 Предмет уже заточен до максимума +15."
    next_level = enhance_level + 1
    chance = get_enhance_chance(next_level, use_dominance_rune)
    cost = get_enhance_cost(next_level)
    rune_text = ""
    if use_dominance_rune:
        rune_text = (
            "\n\n👑 Используется Руна господства:"
            "\n✨ +10% к шансу заточки"
            "\n🛡 При провале ресурсы не тратятся"
        )
    return True, (
        f"🔨 Кузница\n\n"
        f"Предмет: {item[2]} +{enhance_level}\n"
        f"Следующая заточка: +{next_level}\n\n"
        f"🎲 Шанс успеха: {chance}%\n\n"
        f"Стоимость попытки:\n"
        f"⛓ Железо: {cost['iron']}\n"
        f"🪨 Камень: {cost['stone']}\n"
        f"💰 Золото: {cost['gold']}"
        f"{rune_text}\n\n"
        f"Команды:\n"
        f"заточить {item_id}\n"
        f"заточить {item_id} руна"
    )


def enhance_item(telegram_id, item_id, use_dominance_rune=False):
    item = get_item(telegram_id, item_id)
    char = get_character(telegram_id)
    if not item:
        return False, "❌ Предмет не найден."
    if not char:
        return False, "❌ Сначала создай персонажа."
    enhance_level = int(item[6])
    if enhance_level >= 15:
        return False, "🔨 Предмет уже заточен до максимума +15."
    next_level = enhance_level + 1
    chance = get_enhance_chance(next_level, use_dominance_rune)
    cost = get_enhance_cost(next_level)
    current_gold = int(char[7])
    current_stone = int(char[14])
    current_iron = int(char[15])
    current_runes = get_dominance_runes(telegram_id)
    if use_dominance_rune and current_runes <= 0:
        return False, (
            "❌ У тебя нет Руны господства.\n\n"
            "👑 Руна господства — донат-предмет.\n"
            "Она даёт +10% к шансу заточки и сохраняет ресурсы при провале."
        )
    if current_iron < cost["iron"] or current_stone < cost["stone"] or current_gold < cost["gold"]:
        return False, (
            "❌ Не хватает ресурсов для заточки.\n\n"
            f"Нужно:\n"
            f"⛓ Железо: {cost['iron']}\n"
            f"🪨 Камень: {cost['stone']}\n"
            f"💰 Золото: {cost['gold']}"
        )
    success_roll = random.randint(1, 100)
    success = success_roll <= chance
    conn = connect()
    cursor = conn.cursor()
    if use_dominance_rune:
        cursor.execute("UPDATE characters SET dominance_runes = dominance_runes - 1 WHERE telegram_id = ?", (telegram_id,))
    if success or not use_dominance_rune:
        cursor.execute("""
        UPDATE characters
        SET iron = iron - ?, stone = stone - ?, gold = gold - ?
        WHERE telegram_id = ?
        """, (cost["iron"], cost["stone"], cost["gold"], telegram_id))
    if success:
        cursor.execute("""
        UPDATE inventory_items
        SET enhance_level = COALESCE(enhance_level, 0) + 1
        WHERE telegram_id = ? AND id = ?
        """, (telegram_id, item_id))
        conn.commit()
        conn.close()
        rune_text = "\n👑 Руна господства использована." if use_dominance_rune else ""
        return True, (
            f"✅ Заточка успешна!\n\n"
            f"{item[2]} теперь +{next_level}\n\n"
            f"🎲 Шанс был: {chance}%"
            f"{rune_text}"
        )
    conn.commit()
    conn.close()
    if use_dominance_rune:
        return False, (
            f"💥 Заточка не удалась.\n\n"
            f"Предмет остался +{enhance_level}\n"
            f"👑 Руна господства сработала: ресурсы сохранены.\n\n"
            f"🎲 Шанс был: {chance}%"
        )
    return False, (
        f"💥 Заточка не удалась.\n\n"
        f"Предмет остался +{enhance_level}\n"
        f"Ресурсы потрачены.\n\n"
        f"🎲 Шанс был: {chance}%"
    )



def get_house(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, telegram_id, house_type, house_level, storage_slots, health_bonus, created_date
    FROM houses
    WHERE telegram_id = ?
    """, (telegram_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def buy_house(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."

    if get_house(telegram_id):
        return False, "❌ У тебя уже есть дом."

    gold = int(char[7])
    wood = int(char[13])
    stone = int(char[14])

    need_gold = 500
    need_wood = 20
    need_stone = 10

    if gold < need_gold or wood < need_wood or stone < need_stone:
        return False, (
            "❌ Не хватает ресурсов для покупки дома.\n\n"
            "Нужно:\n"
            f"💰 Золото: {need_gold}\n"
            f"🪵 Древесина: {need_wood}\n"
            f"🪨 Камень: {need_stone}\n\n"
            "Добывай ресурсы в ⚔ Битва."
        )

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET gold = gold - ?, wood = wood - ?, stone = stone - ?
    WHERE telegram_id = ?
    """, (need_gold, need_wood, need_stone, telegram_id))
    cursor.execute("""
    INSERT INTO houses (telegram_id, house_type, house_level, storage_slots, health_bonus, created_date)
    VALUES (?, 'Хижина', 1, 20, 50, date('now'))
    """, (telegram_id,))
    conn.commit()
    conn.close()

    return True, (
        "🏠 Дом куплен!\n\n"
        "Теперь у тебя есть Хижина.\n\n"
        "Бонусы:\n"
        "❤️ +50 к максимальному здоровью\n"
        "📦 Склад: 20 предметов\n\n"
        "Открой 🏠 Дом, чтобы посмотреть владение."
    )


def upgrade_house(telegram_id):
    char = get_character(telegram_id)
    house = get_house(telegram_id)

    if not char:
        return False, "❌ Сначала создай персонажа."
    if not house:
        return False, "❌ У тебя ещё нет дома. Напиши: купить дом"

    level = int(house[3])

    if level >= 2:
        return False, "🏠 Твой дом уже улучшен до максимума для версии v0.15."

    need_gold = 1000
    need_wood = 50
    need_stone = 30

    gold = int(char[7])
    wood = int(char[13])
    stone = int(char[14])

    if gold < need_gold or wood < need_wood or stone < need_stone:
        return False, (
            "❌ Не хватает ресурсов для улучшения дома.\n\n"
            "Нужно:\n"
            f"💰 Золото: {need_gold}\n"
            f"🪵 Древесина: {need_wood}\n"
            f"🪨 Камень: {need_stone}"
        )

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET gold = gold - ?, wood = wood - ?, stone = stone - ?
    WHERE telegram_id = ?
    """, (need_gold, need_wood, need_stone, telegram_id))
    cursor.execute("""
    UPDATE houses
    SET house_type = 'Дом', house_level = 2, storage_slots = 50, health_bonus = 100
    WHERE telegram_id = ?
    """, (telegram_id,))
    conn.commit()
    conn.close()

    return True, (
        "✅ Дом улучшен!\n\n"
        "Хижина стала полноценным Домом.\n\n"
        "Новые бонусы:\n"
        "❤️ +100 к максимальному здоровью\n"
        "📦 Склад: 50 предметов"
    )


def get_house_health_bonus(telegram_id):
    house = get_house(telegram_id)
    if not house:
        return 0
    return int(house[5])


def get_house_storage_items(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(ITEM_SELECT + """
    INNER JOIN house_storage ON inventory_items.id = house_storage.item_id
    WHERE house_storage.telegram_id = ?
    ORDER BY inventory_items.id DESC
    """, (telegram_id,))
    items = cursor.fetchall()
    conn.close()
    return items


def get_house_storage_count(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM house_storage WHERE telegram_id = ?", (telegram_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return int(count)


def move_item_to_house_storage(telegram_id, item_id):
    house = get_house(telegram_id)
    if not house:
        return False, "❌ У тебя ещё нет дома."

    item = get_item(telegram_id, item_id)
    if not item:
        return False, "❌ Предмет не найден."

    if int(item[13]) == 1:
        return False, "❌ Сначала сними предмет, потом клади его в склад."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM house_storage WHERE telegram_id = ? AND item_id = ?", (telegram_id, item_id))
    if cursor.fetchone():
        conn.close()
        return False, "❌ Этот предмет уже лежит в складе."

    current_count = get_house_storage_count(telegram_id)
    storage_slots = int(house[4])
    if current_count >= storage_slots:
        conn.close()
        return False, "❌ Склад дома заполнен. Улучши дом, чтобы расширить склад."

    cursor.execute("""
    INSERT INTO house_storage (telegram_id, item_id, stored_date)
    VALUES (?, ?, date('now'))
    """, (telegram_id, item_id))
    conn.commit()
    conn.close()

    return True, f"📦 Предмет отправлен в склад дома:\n\n{item[2]}"


def move_item_from_house_storage(telegram_id, item_id):
    house = get_house(telegram_id)
    if not house:
        return False, "❌ У тебя ещё нет дома."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT inventory_items.item_name
    FROM inventory_items
    INNER JOIN house_storage ON inventory_items.id = house_storage.item_id
    WHERE house_storage.telegram_id = ? AND house_storage.item_id = ?
    """, (telegram_id, item_id))
    result = cursor.fetchone()

    if not result:
        conn.close()
        return False, "❌ Предмет не найден в складе дома."

    cursor.execute("DELETE FROM house_storage WHERE telegram_id = ? AND item_id = ?", (telegram_id, item_id))
    conn.commit()
    conn.close()

    return True, f"🎒 Предмет возвращён в инвентарь:\n\n{result[0]}"



LAND_TYPES = {
    "лес": {
        "name": "🌲 Лесной участок",
        "resource_type": "wood",
        "resource_name": "🪵 Древесина",
        "amount": 10,
        "cost": {"gold": 700, "wood": 30, "stone": 15, "iron": 0, "herbs": 0, "leather": 0},
        "description": "Даёт древесину для домов, участков и будущего строительства."
    },
    "карьер": {
        "name": "🪨 Каменный карьер",
        "resource_type": "stone",
        "resource_name": "🪨 Камень",
        "amount": 8,
        "cost": {"gold": 700, "wood": 20, "stone": 25, "iron": 0, "herbs": 0, "leather": 0},
        "description": "Даёт камень для улучшений владений и будущих укреплений."
    },
    "шахта": {
        "name": "⛓ Железная шахта",
        "resource_type": "iron",
        "resource_name": "⛓ Железная руда",
        "amount": 5,
        "cost": {"gold": 900, "wood": 25, "stone": 25, "iron": 10, "herbs": 0, "leather": 0},
        "description": "Даёт железо для кузницы, крафта и будущего производства."
    },
    "ферма": {
        "name": "🌿 Травяная ферма",
        "resource_type": "herbs",
        "resource_name": "🌿 Травы",
        "amount": 10,
        "cost": {"gold": 650, "wood": 25, "stone": 10, "iron": 0, "herbs": 10, "leather": 0},
        "description": "Даёт травы для будущей алхимии, лечения и экономики."
    },
}

RESOURCE_COLUMN_NAMES = {
    "wood": "wood",
    "stone": "stone",
    "iron": "iron",
    "herbs": "herbs",
    "leather": "leather",
}


def get_land(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, telegram_id, land_type, land_level, resource_type, resource_amount,
           collect_interval, last_collected_ts, created_date
    FROM land_plots
    WHERE telegram_id = ?
    """, (telegram_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def get_land_type_config(land_key):
    return LAND_TYPES.get(str(land_key).lower())


def format_land_shop():
    text = "🏞 Земельные участки\n\n"
    text += "Для покупки нужен дом. Можно иметь один участок.\n\n"
    for key, data in LAND_TYPES.items():
        cost = data["cost"]
        text += (
            f"{data['name']}\n"
            f"Доход: {data['resource_name']} +{data['amount']} каждые 8 часов\n"
            f"Стоимость: 💰 {cost['gold']} | 🪵 {cost['wood']} | 🪨 {cost['stone']} | ⛓ {cost['iron']} | 🌿 {cost['herbs']}\n"
            f"Команда: купить участок {key}\n\n"
        )
    return text.strip()


def buy_land(telegram_id, land_key):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."
    if not get_house(telegram_id):
        return False, "❌ Сначала нужен дом. Открой 🏠 Дом и купи дом."
    if get_land(telegram_id):
        return False, "❌ У тебя уже есть участок. В v0.16 можно иметь один участок."

    data = get_land_type_config(land_key)
    if not data:
        return False, format_land_shop()

    cost = data["cost"]
    gold, wood, stone, iron, herbs, leather = int(char[7]), int(char[13]), int(char[14]), int(char[15]), int(char[16]), int(char[17])
    if gold < cost["gold"] or wood < cost["wood"] or stone < cost["stone"] or iron < cost["iron"] or herbs < cost["herbs"] or leather < cost["leather"]:
        return False, (
            "❌ Не хватает ресурсов для покупки участка.\n\n"
            f"Нужно:\n💰 Золото: {cost['gold']}\n🪵 Древесина: {cost['wood']}\n🪨 Камень: {cost['stone']}\n⛓ Железо: {cost['iron']}\n🌿 Травы: {cost['herbs']}"
        )

    now_ts = int(time.time())
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET gold = gold - ?, wood = wood - ?, stone = stone - ?, iron = iron - ?, herbs = herbs - ?, leather = leather - ?
    WHERE telegram_id = ?
    """, (cost["gold"], cost["wood"], cost["stone"], cost["iron"], cost["herbs"], cost["leather"], telegram_id))
    cursor.execute("""
    INSERT INTO land_plots (
        telegram_id, land_type, land_level, resource_type, resource_amount,
        collect_interval, last_collected_ts, created_date
    )
    VALUES (?, ?, 1, ?, ?, 28800, ?, date('now'))
    """, (telegram_id, data["name"], data["resource_type"], data["amount"], now_ts))
    conn.commit()
    conn.close()

    return True, (
        "🏞 Участок куплен!\n\n"
        f"Тип: {data['name']}\n"
        f"Доход: {data['resource_name']} +{data['amount']} каждые 8 часов\n\n"
        "Команда для сбора:\n"
        "собрать участок"
    )


def get_land_status_text(telegram_id):
    land = get_land(telegram_id)
    if not land:
        return format_land_shop()

    now_ts = int(time.time())
    interval = int(land[6])
    passed = max(0, now_ts - int(land[7]))
    ready = passed >= interval
    remaining = max(0, interval - passed)
    hours = remaining // 3600
    minutes = (remaining % 3600) // 60

    resource_type = land[4]
    amount = int(land[5]) * int(land[3])
    resource_name = next((v["resource_name"] for v in LAND_TYPES.values() if v["resource_type"] == resource_type), resource_type)

    status = "✅ Можно собрать" if ready else f"⏳ До сбора: {hours}ч {minutes}м"
    return (
        "🏞 Твой участок\n\n"
        f"Тип: {land[2]}\n"
        f"Уровень: {land[3]}\n"
        f"Доход: {resource_name} +{amount} каждые 8 часов\n"
        f"Статус: {status}\n\n"
        "Команды:\n"
        "собрать участок\n"
        "улучшить участок"
    )


def collect_land_resources(telegram_id):
    land = get_land(telegram_id)
    if not land:
        return False, "❌ У тебя ещё нет участка. Открой 🏠 Дом → 🏞 Участок."

    now_ts = int(time.time())
    interval = int(land[6])
    passed = now_ts - int(land[7])
    if passed < interval:
        remaining = interval - passed
        hours = remaining // 3600
        minutes = (remaining % 3600) // 60
        return False, f"⏳ Ресурсы ещё не готовы. Осталось: {hours}ч {minutes}м."

    resource_type = land[4]
    amount = int(land[5]) * int(land[3])
    column = RESOURCE_COLUMN_NAMES.get(resource_type)
    if not column:
        return False, "❌ Ошибка типа ресурса участка."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE characters SET {column} = {column} + ? WHERE telegram_id = ?", (amount, telegram_id))
    cursor.execute("UPDATE land_plots SET last_collected_ts = ? WHERE telegram_id = ?", (now_ts, telegram_id))
    conn.commit()
    conn.close()

    resource_name = next((v["resource_name"] for v in LAND_TYPES.values() if v["resource_type"] == resource_type), resource_type)
    return True, (
        "⛏ Ресурсы собраны!\n\n"
        f"Получено: {resource_name} x{amount}\n\n"
        "Следующий сбор будет доступен через 8 часов."
    )


def upgrade_land(telegram_id):
    char = get_character(telegram_id)
    land = get_land(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."
    if not land:
        return False, "❌ У тебя ещё нет участка."

    level = int(land[3])
    if level >= 3:
        return False, "🏞 Участок уже улучшен до максимума версии v0.16."

    next_level = level + 1
    need_gold = 800 * next_level
    need_wood = 25 * next_level
    need_stone = 20 * next_level
    need_iron = 8 * next_level

    gold, wood, stone, iron = int(char[7]), int(char[13]), int(char[14]), int(char[15])
    if gold < need_gold or wood < need_wood or stone < need_stone or iron < need_iron:
        return False, (
            "❌ Не хватает ресурсов для улучшения участка.\n\n"
            f"Нужно:\n💰 Золото: {need_gold}\n🪵 Древесина: {need_wood}\n🪨 Камень: {need_stone}\n⛓ Железо: {need_iron}"
        )

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET gold = gold - ?, wood = wood - ?, stone = stone - ?, iron = iron - ?
    WHERE telegram_id = ?
    """, (need_gold, need_wood, need_stone, need_iron, telegram_id))
    cursor.execute("UPDATE land_plots SET land_level = land_level + 1 WHERE telegram_id = ?", (telegram_id,))
    conn.commit()
    conn.close()

    return True, (
        "✅ Участок улучшен!\n\n"
        f"Новый уровень: {next_level}\n"
        "Доход участка увеличен."
    )


PRODUCTION_CONFIG = {
    "wood": {
        "building": "🪚 Лесопилка",
        "input_column": "wood",
        "input_name": "🪵 Древесина",
        "output_column": "planks",
        "output_name": "🪚 Доски",
        "command": "произвести",
        "need": 10,
        "result": 1,
    },
    "stone": {
        "building": "🧱 Камнерезня",
        "input_column": "stone",
        "input_name": "🪨 Камень",
        "output_column": "stone_blocks",
        "output_name": "🧱 Каменные блоки",
        "command": "произвести",
        "need": 10,
        "result": 1,
    },
    "iron": {
        "building": "🔥 Плавильня",
        "input_column": "iron",
        "input_name": "⛓ Железная руда",
        "output_column": "iron_ingots",
        "output_name": "🔩 Железные слитки",
        "command": "произвести",
        "need": 10,
        "result": 1,
    },
    "herbs": {
        "building": "🧪 Алхимическая лаборатория",
        "input_column": "herbs",
        "input_name": "🌿 Травы",
        "output_column": "health_potions",
        "output_name": "🧪 Зелья здоровья",
        "command": "произвести",
        "need": 10,
        "result": 1,
    },
}


def get_safe_resource_amount(char, index):
    try:
        return int(char[index])
    except (IndexError, TypeError, ValueError):
        return 0


def get_production_config_for_player(telegram_id):
    land = get_land(telegram_id)
    if not land:
        return None
    return PRODUCTION_CONFIG.get(land[4])


def get_production_status_text(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return "❌ Сначала создай персонажа."
    if not get_house(telegram_id):
        return "❌ Сначала нужен дом. Открой 🏠 Дом и напиши: купить дом"
    land = get_land(telegram_id)
    if not land:
        return "❌ Сначала нужен участок. Открой 🏠 Дом → 🏞 Участок."

    config = get_production_config_for_player(telegram_id)
    if not config:
        return "❌ Для этого участка производство пока не настроено."

    planks = get_safe_resource_amount(char, 19)
    stone_blocks = get_safe_resource_amount(char, 20)
    iron_ingots = get_safe_resource_amount(char, 21)
    health_potions = get_safe_resource_amount(char, 22)

    return (
        "⚒ Производство\n\n"
        f"Твой участок: {land[2]}\n"
        f"Здание: {config['building']}\n\n"
        "Цепочка производства:\n"
        f"{config['input_name']} x{config['need']} → {config['output_name']} x{config['result']}\n\n"
        "Твои материалы:\n"
        f"🪚 Доски: {planks}\n"
        f"🧱 Каменные блоки: {stone_blocks}\n"
        f"🔩 Железные слитки: {iron_ingots}\n"
        f"🧪 Зелья здоровья: {health_potions}\n\n"
        "Команды:\n"
        "произвести\n"
        "выпить зелье"
    )


def produce_material(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."
    if not get_house(telegram_id):
        return False, "❌ Сначала нужен дом."
    if not get_land(telegram_id):
        return False, "❌ Сначала нужен участок."

    config = get_production_config_for_player(telegram_id)
    if not config:
        return False, "❌ Для этого участка производство пока не настроено."

    input_column = config["input_column"]
    output_column = config["output_column"]
    need = int(config["need"])
    result = int(config["result"])

    input_indexes = {
        "wood": 13,
        "stone": 14,
        "iron": 15,
        "herbs": 16,
        "leather": 17,
    }
    current_input = get_safe_resource_amount(char, input_indexes[input_column])

    if current_input < need:
        return False, (
            "❌ Не хватает сырья для производства.\n\n"
            f"Нужно: {config['input_name']} x{need}\n"
            f"У тебя: {config['input_name']} x{current_input}"
        )

    allowed_columns = {"wood", "stone", "iron", "herbs", "planks", "stone_blocks", "iron_ingots", "health_potions"}
    if input_column not in allowed_columns or output_column not in allowed_columns:
        return False, "❌ Ошибка производственной цепочки."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(f"""
    UPDATE characters
    SET {input_column} = {input_column} - ?, {output_column} = {output_column} + ?
    WHERE telegram_id = ?
    """, (need, result, telegram_id))
    conn.commit()
    conn.close()

    return True, (
        "✅ Производство завершено!\n\n"
        f"Потрачено: {config['input_name']} x{need}\n"
        f"Получено: {config['output_name']} x{result}"
    )


def drink_health_potion(telegram_id, max_health):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."

    health_potions = get_safe_resource_amount(char, 22)
    if health_potions <= 0:
        return False, "❌ У тебя нет зелий здоровья. Сделай их в ⚒ Производство."

    current_health = int(char[12])
    max_health = int(max_health)
    if current_health >= max_health:
        return False, "❤️ Здоровье уже полное."

    heal_amount = 50
    new_health = min(max_health, current_health + heal_amount)

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET health_potions = health_potions - 1, current_health = ?
    WHERE telegram_id = ?
    """, (new_health, telegram_id))
    conn.commit()
    conn.close()

    return True, (
        "🧪 Зелье здоровья выпито!\n\n"
        f"❤️ Здоровье: {current_health} → {new_health}/{max_health}\n"
        f"🧪 Осталось зелий: {health_potions - 1}"
    )




MARKET_FEE_PERCENT = 5

MARKET_RESOURCE_ALIASES = {
    "дерево": "wood", "древесина": "wood", "wood": "wood",
    "камень": "stone", "stone": "stone",
    "железо": "iron", "руда": "iron", "iron": "iron",
    "травы": "herbs", "трава": "herbs", "herbs": "herbs",
    "кожа": "leather", "leather": "leather",
    "доски": "planks", "доска": "planks", "planks": "planks",
    "блоки": "stone_blocks", "блок": "stone_blocks", "stone_blocks": "stone_blocks",
    "слитки": "iron_ingots", "слиток": "iron_ingots", "iron_ingots": "iron_ingots",
    "зелья": "health_potions", "зелье": "health_potions", "health_potions": "health_potions",
}

MARKET_RESOURCE_NAMES = {
    "wood": "🪵 Древесина", "stone": "🪨 Камень", "iron": "⛓ Железная руда",
    "herbs": "🌿 Травы", "leather": "🧵 Кожа", "planks": "🪚 Доски",
    "stone_blocks": "🧱 Каменные блоки", "iron_ingots": "🔩 Железные слитки",
    "health_potions": "🧪 Зелья здоровья",
}

MARKET_RESOURCE_INDEXES = {
    "wood": 13, "stone": 14, "iron": 15, "herbs": 16, "leather": 17,
    "planks": 19, "stone_blocks": 20, "iron_ingots": 21, "health_potions": 22,
}


def normalize_market_resource(name):
    return MARKET_RESOURCE_ALIASES.get(str(name).lower().strip())


def is_item_on_market(telegram_id, item_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id FROM market_lots
    WHERE seller_id = ? AND item_id = ? AND lot_type = 'item' AND sold = 0
    """, (telegram_id, item_id))
    result = cursor.fetchone()
    conn.close()
    return result is not None


def get_market_text(limit=10):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, seller_id, lot_type, resource_key, item_id, item_name, item_rarity,
           item_level, item_enhance_level, quantity, price_per_unit, total_price
    FROM market_lots
    WHERE sold = 0
    ORDER BY id DESC
    LIMIT ?
    """, (limit,))
    lots = cursor.fetchall()
    conn.close()

    if not lots:
        return (
            "🏪 Рынок игроков\n\n"
            "Сейчас активных лотов нет.\n\n"
            "Продажа ресурсов:\n"
            "продать дерево 100 5\n"
            "продать слитки 20 50\n\n"
            "Продажа предмета:\n"
            "продать предмет ID цена\n\n"
            "Покупка:\n"
            "купить ID_лота"
        )

    text = "🏪 Рынок игроков\n\nАктивные лоты:\n\n"
    for lot in lots:
        lot_id, seller_id, lot_type, resource_key, item_id, item_name, item_rarity, item_level, item_enhance, quantity, price_per_unit, total_price = lot
        if lot_type == "resource":
            resource_name = MARKET_RESOURCE_NAMES.get(resource_key, resource_key)
            text += (
                f"Лот #{lot_id}\n"
                f"{resource_name} x{quantity}\n"
                f"Цена за шт.: {price_per_unit} золота\n"
                f"Итого: {total_price} золота\n\n"
            )
        elif lot_type == "item":
            text += (
                f"Лот #{lot_id}\n"
                f"{item_rarity} {item_name} +{item_enhance}\n"
                f"⭐ Уровень предмета: {item_level}\n"
                f"Цена: {total_price} золота\n\n"
            )

    text += (
        "Команды:\n"
        "купить ID_лота\n"
        "продать ресурс количество цена_за_штуку\n"
        "продать предмет ID цена\n\n"
        "Примеры:\n"
        "купить 3\n"
        "продать дерево 100 5\n"
        "продать предмет 12 500"
    )
    return text


def create_resource_lot(telegram_id, resource_name, quantity, price_per_unit):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."

    resource_key = normalize_market_resource(resource_name)
    if not resource_key:
        return False, (
            "❌ Неизвестный ресурс.\n\n"
            "Можно продавать:\n"
            "дерево, камень, железо, травы, кожа, доски, блоки, слитки, зелья"
        )

    try:
        quantity = int(quantity)
        price_per_unit = int(price_per_unit)
    except (TypeError, ValueError):
        return False, "❌ Количество и цена должны быть числами."

    if quantity <= 0 or price_per_unit <= 0:
        return False, "❌ Количество и цена должны быть больше нуля."

    index = MARKET_RESOURCE_INDEXES.get(resource_key)
    current_amount = get_safe_resource_amount(char, index)
    if current_amount < quantity:
        return False, (
            "❌ Не хватает ресурса для продажи.\n\n"
            f"Ресурс: {MARKET_RESOURCE_NAMES.get(resource_key, resource_key)}\n"
            f"Нужно: {quantity}\n"
            f"У тебя: {current_amount}"
        )

    total_price = quantity * price_per_unit
    allowed_columns = set(MARKET_RESOURCE_INDEXES.keys())
    if resource_key not in allowed_columns:
        return False, "❌ Ошибка ресурса."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE characters SET {resource_key} = {resource_key} - ? WHERE telegram_id = ?", (quantity, telegram_id))
    cursor.execute("""
    INSERT INTO market_lots (
        seller_id, lot_type, resource_key, quantity, price_per_unit, total_price, created_ts, sold
    )
    VALUES (?, 'resource', ?, ?, ?, ?, ?, 0)
    """, (telegram_id, resource_key, quantity, price_per_unit, total_price, int(time.time())))
    lot_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return True, (
        "✅ Лот выставлен на рынок!\n\n"
        f"Лот #{lot_id}\n"
        f"Товар: {MARKET_RESOURCE_NAMES.get(resource_key, resource_key)} x{quantity}\n"
        f"Цена за шт.: {price_per_unit} золота\n"
        f"Итого: {total_price} золота"
    )


def create_item_lot(telegram_id, item_id, total_price):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."

    try:
        item_id = int(item_id)
        total_price = int(total_price)
    except (TypeError, ValueError):
        return False, "❌ ID предмета и цена должны быть числами."

    if total_price <= 0:
        return False, "❌ Цена должна быть больше нуля."

    item = get_item(telegram_id, item_id)
    if not item:
        return False, "❌ Предмет не найден."
    if int(item[13]) == 1:
        return False, "❌ Сначала сними предмет, потом выставляй на рынок."
    if is_item_on_market(telegram_id, item_id):
        return False, "❌ Этот предмет уже выставлен на рынке."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM house_storage WHERE telegram_id = ? AND item_id = ?", (telegram_id, item_id))
    if cursor.fetchone():
        conn.close()
        return False, "❌ Сначала забери предмет из склада дома."

    cursor.execute("""
    INSERT INTO market_lots (
        seller_id, lot_type, item_id, item_name, item_rarity, item_level,
        item_enhance_level, quantity, price_per_unit, total_price, created_ts, sold
    )
    VALUES (?, 'item', ?, ?, ?, ?, ?, 1, ?, ?, ?, 0)
    """, (telegram_id, item_id, item[2], item[4], int(item[5]), int(item[6]), total_price, total_price, int(time.time())))
    lot_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return True, (
        "✅ Предмет выставлен на рынок!\n\n"
        f"Лот #{lot_id}\n"
        f"{item[4]} {item[2]} +{item[6]}\n"
        f"Цена: {total_price} золота"
    )


def buy_market_lot(buyer_id, lot_id):
    buyer = get_character(buyer_id)
    if not buyer:
        return False, "❌ Сначала создай персонажа."

    try:
        lot_id = int(lot_id)
    except (TypeError, ValueError):
        return False, "❌ ID лота должен быть числом."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, seller_id, lot_type, resource_key, item_id, item_name, item_rarity,
           item_level, item_enhance_level, quantity, price_per_unit, total_price
    FROM market_lots
    WHERE id = ? AND sold = 0
    """, (lot_id,))
    lot = cursor.fetchone()

    if not lot:
        conn.close()
        return False, "❌ Лот не найден или уже куплен."

    lot_id, seller_id, lot_type, resource_key, item_id, item_name, item_rarity, item_level, item_enhance, quantity, price_per_unit, total_price = lot

    if int(seller_id) == int(buyer_id):
        conn.close()
        return False, "❌ Нельзя купить свой собственный лот."

    buyer_gold = int(buyer[7])
    if buyer_gold < int(total_price):
        conn.close()
        return False, (
            "❌ Не хватает золота для покупки.\n\n"
            f"Нужно: {total_price}\n"
            f"У тебя: {buyer_gold}"
        )

    fee = int(total_price * MARKET_FEE_PERCENT / 100)
    seller_income = int(total_price) - fee

    if lot_type == "resource":
        if resource_key not in MARKET_RESOURCE_INDEXES:
            conn.close()
            return False, "❌ Ошибка ресурса в лоте."
        cursor.execute("UPDATE characters SET gold = gold - ?, " + resource_key + " = " + resource_key + " + ? WHERE telegram_id = ?", (total_price, quantity, buyer_id))
        cursor.execute("UPDATE characters SET gold = gold + ? WHERE telegram_id = ?", (seller_income, seller_id))
        cursor.execute("UPDATE market_lots SET sold = 1 WHERE id = ?", (lot_id,))
        conn.commit()
        conn.close()
        return True, (
            "✅ Покупка совершена!\n\n"
            f"Куплено: {MARKET_RESOURCE_NAMES.get(resource_key, resource_key)} x{quantity}\n"
            f"Цена: {total_price} золота\n"
            f"Комиссия рынка: {fee} золота"
        )

    if lot_type == "item":
        cursor.execute("SELECT telegram_id FROM inventory_items WHERE id = ?", (item_id,))
        owner = cursor.fetchone()
        if not owner or int(owner[0]) != int(seller_id):
            cursor.execute("UPDATE market_lots SET sold = 1 WHERE id = ?", (lot_id,))
            conn.commit()
            conn.close()
            return False, "❌ Предмет больше не принадлежит продавцу. Лот закрыт."
        cursor.execute("UPDATE characters SET gold = gold - ? WHERE telegram_id = ?", (total_price, buyer_id))
        cursor.execute("UPDATE characters SET gold = gold + ? WHERE telegram_id = ?", (seller_income, seller_id))
        cursor.execute("UPDATE inventory_items SET telegram_id = ?, equipped = 0 WHERE id = ?", (buyer_id, item_id))
        cursor.execute("UPDATE market_lots SET sold = 1 WHERE id = ?", (lot_id,))
        conn.commit()
        conn.close()
        return True, (
            "✅ Предмет куплен!\n\n"
            f"{item_rarity} {item_name} +{item_enhance}\n"
            f"Цена: {total_price} золота\n"
            f"Комиссия рынка: {fee} золота"
        )

    conn.close()
    return False, "❌ Неизвестный тип лота."



# =========================
# v0.19 — КЛАНЫ
# =========================

CLAN_CREATE_COST = 5000
CLAN_MAX_LOGS = 50
CASTLE_MAX_LOGS = 50

CASTLE_LEVELS = {
    1: {"capacity": 10, "xp_bonus": 0, "gold_bonus": 0},
    2: {"capacity": 15, "xp_bonus": 1, "gold_bonus": 0},
    3: {"capacity": 20, "xp_bonus": 2, "gold_bonus": 0},
    4: {"capacity": 25, "xp_bonus": 3, "gold_bonus": 0},
    5: {"capacity": 30, "xp_bonus": 5, "gold_bonus": 2},
    6: {"capacity": 35, "xp_bonus": 6, "gold_bonus": 3},
    7: {"capacity": 40, "xp_bonus": 8, "gold_bonus": 4},
    8: {"capacity": 45, "xp_bonus": 10, "gold_bonus": 5},
    9: {"capacity": 48, "xp_bonus": 12, "gold_bonus": 7},
    10: {"capacity": 50, "xp_bonus": 15, "gold_bonus": 10},
}

CASTLE_UPGRADE_COSTS = {
    2: {"gold": 5000, "planks": 50, "stone_blocks": 50, "iron_ingots": 25},
    3: {"gold": 10000, "planks": 100, "stone_blocks": 100, "iron_ingots": 50},
    4: {"gold": 20000, "planks": 200, "stone_blocks": 200, "iron_ingots": 100},
    5: {"gold": 35000, "planks": 350, "stone_blocks": 350, "iron_ingots": 175},
    6: {"gold": 50000, "planks": 500, "stone_blocks": 500, "iron_ingots": 250},
    7: {"gold": 75000, "planks": 750, "stone_blocks": 750, "iron_ingots": 375},
    8: {"gold": 100000, "planks": 1000, "stone_blocks": 1000, "iron_ingots": 500},
    9: {"gold": 150000, "planks": 1500, "stone_blocks": 1500, "iron_ingots": 750},
    10: {"gold": 250000, "planks": 2500, "stone_blocks": 2500, "iron_ingots": 1250},
}

CLAN_ROLE_NAMES = {
    "leader": "👑 Глава",
    "deputy": "⚔ Заместитель",
    "warlord": "🛡 Воевода",
    "treasurer": "📦 Казначей",
    "member": "👤 Участник",
}


def clan_member_limit(level):
    # Старый параметр level сохранён для совместимости.
    # С v0.21 лимит участников определяется уровнем замка.
    return 10


def get_castle_capacity(castle_level):
    level = max(1, min(10, int(castle_level)))
    return int(CASTLE_LEVELS[level]["capacity"])


def get_clan_member_limit(clan_id):
    castle = get_clan_castle(clan_id)
    if not castle:
        return 10
    return get_castle_capacity(castle[2])


def clan_exp_to_next(level):
    level = int(level)
    if level <= 1:
        return 10000
    if level == 2:
        return 25000
    if level == 3:
        return 50000
    return 999999


def get_character_name(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return f"Игрок {telegram_id}"
    return str(char[2])


def add_clan_log(clan_id, text):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO clan_logs (clan_id, log_text, created_ts) VALUES (?, ?, ?)",
        (clan_id, text, int(time.time()))
    )
    cursor.execute("""
    DELETE FROM clan_logs
    WHERE clan_id = ?
      AND id NOT IN (
          SELECT id FROM clan_logs WHERE clan_id = ? ORDER BY id DESC LIMIT ?
      )
    """, (clan_id, clan_id, CLAN_MAX_LOGS))
    conn.commit()
    conn.close()


def get_player_clan_member(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, clan_id, telegram_id, role, joined_ts, donated_gold
    FROM clan_members
    WHERE telegram_id = ?
    """, (telegram_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def get_clan(clan_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, name, leader_id, clan_level, clan_exp, clan_gold, announcement, created_ts
    FROM clans
    WHERE id = ?
    """, (clan_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def get_clan_by_name(name):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, name, leader_id, clan_level, clan_exp, clan_gold, announcement, created_ts
    FROM clans
    WHERE LOWER(name) = LOWER(?)
    """, (name,))
    result = cursor.fetchone()
    conn.close()
    return result


def get_clan_member_count(clan_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM clan_members WHERE clan_id = ?", (clan_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return int(count)


def get_clan_castle(clan_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR IGNORE INTO clan_castles (clan_id, castle_level, stored_gold, stored_planks, stored_stone_blocks, stored_iron_ingots, created_ts)
    VALUES (?, 1, 0, 0, 0, 0, ?)
    """, (clan_id, int(time.time())))
    cursor.execute("""
    SELECT id, clan_id, castle_level, stored_gold, stored_planks, stored_stone_blocks, stored_iron_ingots, created_ts
    FROM clan_castles
    WHERE clan_id = ?
    """, (clan_id,))
    result = cursor.fetchone()
    conn.commit()
    conn.close()
    return result


def add_castle_log(clan_id, text):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO clan_castle_logs (clan_id, log_text, created_ts) VALUES (?, ?, ?)",
        (clan_id, text, int(time.time()))
    )
    cursor.execute("""
    DELETE FROM clan_castle_logs
    WHERE clan_id = ?
      AND id NOT IN (
          SELECT id FROM clan_castle_logs WHERE clan_id = ? ORDER BY id DESC LIMIT ?
      )
    """, (clan_id, clan_id, CASTLE_MAX_LOGS))
    conn.commit()
    conn.close()


def get_castle_bonus_by_level(level):
    level = max(1, min(10, int(level)))
    return CASTLE_LEVELS[level]


def get_player_castle_bonuses(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return {"xp_bonus": 0, "gold_bonus": 0, "capacity": 0, "castle_level": 0}
    castle = get_clan_castle(member[1])
    if not castle:
        return {"xp_bonus": 0, "gold_bonus": 0, "capacity": 10, "castle_level": 1}
    data = get_castle_bonus_by_level(castle[2])
    return {
        "xp_bonus": int(data["xp_bonus"]),
        "gold_bonus": int(data["gold_bonus"]),
        "capacity": int(data["capacity"]),
        "castle_level": int(castle[2]),
    }


def format_castle_cost(cost):
    return (
        f"💰 Золото: {cost['gold']}\n"
        f"🪚 Доски: {cost['planks']}\n"
        f"🧱 Блоки: {cost['stone_blocks']}\n"
        f"🔩 Слитки: {cost['iron_ingots']}"
    )


def get_castle_progress_text(castle, cost):
    return (
        f"💰 Золото: {castle[3]}/{cost['gold']}\n"
        f"🪚 Доски: {castle[4]}/{cost['planks']}\n"
        f"🧱 Блоки: {castle[5]}/{cost['stone_blocks']}\n"
        f"🔩 Слитки: {castle[6]}/{cost['iron_ingots']}"
    )


def get_clan_castle_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    clan = get_clan(member[1])
    if not clan:
        return "❌ Клан не найден."
    castle = get_clan_castle(member[1])
    level = int(castle[2])
    bonus = get_castle_bonus_by_level(level)
    members_count = get_clan_member_count(member[1])
    text = (
        f"🏰 Замок клана {clan[1]}\n\n"
        f"Уровень: {level}/10\n"
        f"👥 Вместимость: {members_count}/{bonus['capacity']}\n"
        f"⭐ Бонус опыта: +{bonus['xp_bonus']}%\n"
        f"💰 Бонус золота: +{bonus['gold_bonus']}%\n\n"
    )
    if level >= 4:
        text += "📦 Склад клана: открыт\n"
    else:
        text += "📦 Склад клана: откроется на 4 уровне\n"
    text += (
        "\nРазделы:\n"
        "🏗 Строительство\n"
        "📊 Бонусы замка\n"
        "📜 История замка\n"
    )
    return text


def get_castle_construction_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    clan = get_clan(member[1])
    castle = get_clan_castle(member[1])
    level = int(castle[2])
    if level >= 10:
        return (
            f"🏗 Строительство замка\n\n"
            f"Замок клана {clan[1]} уже достиг максимального 10 уровня."
        )
    next_level = level + 1
    cost = CASTLE_UPGRADE_COSTS[next_level]
    next_bonus = get_castle_bonus_by_level(next_level)
    return (
        f"🏗 Строительство замка\n\n"
        f"Клан: {clan[1]}\n"
        f"Текущий уровень: {level}\n"
        f"Следующий уровень: {next_level}\n\n"
        f"После улучшения:\n"
        f"👥 Вместимость: {next_bonus['capacity']}\n"
        f"⭐ Опыт: +{next_bonus['xp_bonus']}%\n"
        f"💰 Золото: +{next_bonus['gold_bonus']}%\n\n"
        f"Нужно для улучшения:\n{format_castle_cost(cost)}\n\n"
        f"Собрано:\n{get_castle_progress_text(castle, cost)}\n\n"
        "Вкладывать могут все участники:\n"
        "внести в замок золото 1000\n"
        "внести в замок доски 50\n"
        "внести в замок блоки 50\n"
        "внести в замок слитки 20\n\n"
        "Улучшить могут 👑 Глава, ⚔ Заместитель и 📦 Казначей:\n"
        "улучшить замок"
    )


def get_castle_bonuses_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    castle = get_clan_castle(member[1])
    current_level = int(castle[2])
    text = "📊 Бонусы замка\n\n"
    for level in range(1, 11):
        data = get_castle_bonus_by_level(level)
        marker = "✅" if level <= current_level else "🔒"
        text += (
            f"{marker} Ур.{level}: 👥 {data['capacity']} | "
            f"⭐ +{data['xp_bonus']}% | 💰 +{data['gold_bonus']}%\n"
        )
        if level == 4:
            text += "   📦 Открывает склад клана\n"
    return text.strip()


def get_castle_history_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    clan_id = member[1]
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT log_text, created_ts
    FROM clan_castle_logs
    WHERE clan_id = ?
    ORDER BY id DESC
    LIMIT 50
    """, (clan_id,))
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        return "📜 История строительства\n\nПока нет записей."
    text = "📜 История строительства\n\n"
    for log_text, created_ts in rows:
        text += f"• {log_text}\n"
    return text.strip()


def contribute_to_castle(telegram_id, resource_name, amount):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False, "❌ Количество должно быть числом."
    if amount <= 0:
        return False, "❌ Количество должно быть больше нуля."

    aliases = {
        "золото": ("gold", "stored_gold", "💰 Золото", 7),
        "доски": ("planks", "stored_planks", "🪚 Доски", 19),
        "блоки": ("stone_blocks", "stored_stone_blocks", "🧱 Блоки", 20),
        "слитки": ("iron_ingots", "stored_iron_ingots", "🔩 Слитки", 21),
    }
    key = str(resource_name).lower().strip()
    if key not in aliases:
        return False, "❌ Можно внести: золото, доски, блоки, слитки."

    char_column, castle_column, display_name, char_index = aliases[key]
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."
    current = get_safe_resource_amount(char, char_index)
    if current < amount:
        return False, f"❌ Не хватает ресурса.\n\nНужно: {display_name} x{amount}\nУ тебя: {current}"

    allowed_char_columns = {"gold", "planks", "stone_blocks", "iron_ingots"}
    allowed_castle_columns = {"stored_gold", "stored_planks", "stored_stone_blocks", "stored_iron_ingots"}
    if char_column not in allowed_char_columns or castle_column not in allowed_castle_columns:
        return False, "❌ Ошибка ресурса."

    clan_id = member[1]
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE characters SET {char_column} = {char_column} - ? WHERE telegram_id = ?", (amount, telegram_id))
    cursor.execute(f"""
    INSERT OR IGNORE INTO clan_castles (clan_id, castle_level, stored_gold, stored_planks, stored_stone_blocks, stored_iron_ingots, created_ts)
    VALUES (?, 1, 0, 0, 0, 0, ?)
    """, (clan_id, int(time.time())))
    cursor.execute(f"UPDATE clan_castles SET {castle_column} = {castle_column} + ? WHERE clan_id = ?", (amount, clan_id))
    conn.commit()
    conn.close()

    add_castle_log(clan_id, f"{get_character_name(telegram_id)} внес {display_name} x{amount}.")
    return True, f"✅ Вклад в строительство замка внесён!\n\n{display_name} x{amount}"


def can_upgrade_castle(role):
    return role in ["leader", "deputy", "treasurer"]


def upgrade_clan_castle(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if not can_upgrade_castle(member[3]):
        return False, "❌ Улучшать замок могут только 👑 Глава, ⚔ Заместитель и 📦 Казначей."

    clan_id = member[1]
    castle = get_clan_castle(clan_id)
    level = int(castle[2])
    if level >= 10:
        return False, "🏰 Замок уже максимального 10 уровня."
    next_level = level + 1
    cost = CASTLE_UPGRADE_COSTS[next_level]

    if int(castle[3]) < cost["gold"] or int(castle[4]) < cost["planks"] or int(castle[5]) < cost["stone_blocks"] or int(castle[6]) < cost["iron_ingots"]:
        return False, (
            "❌ Не хватает ресурсов в строительстве замка.\n\n"
            f"Нужно:\n{format_castle_cost(cost)}\n\n"
            f"Собрано:\n{get_castle_progress_text(castle, cost)}"
        )

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE clan_castles
    SET castle_level = castle_level + 1,
        stored_gold = stored_gold - ?,
        stored_planks = stored_planks - ?,
        stored_stone_blocks = stored_stone_blocks - ?,
        stored_iron_ingots = stored_iron_ingots - ?
    WHERE clan_id = ?
    """, (cost["gold"], cost["planks"], cost["stone_blocks"], cost["iron_ingots"], clan_id))
    conn.commit()
    conn.close()

    bonus = get_castle_bonus_by_level(next_level)
    add_castle_log(clan_id, f"🏰 {get_character_name(telegram_id)} улучшил замок до Ур.{next_level}.")
    add_clan_log(clan_id, f"🏰 Замок клана улучшен до Ур.{next_level}.")
    return True, (
        "✅ Замок улучшен!\n\n"
        f"Новый уровень: {next_level}/10\n"
        f"👥 Вместимость: {bonus['capacity']}\n"
        f"⭐ Бонус опыта: +{bonus['xp_bonus']}%\n"
        f"💰 Бонус золота: +{bonus['gold_bonus']}%"
    )


def get_clan_members(clan_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT clan_members.telegram_id, clan_members.role, clan_members.donated_gold, characters.name, characters.level
    FROM clan_members
    LEFT JOIN characters ON clan_members.telegram_id = characters.telegram_id
    WHERE clan_members.clan_id = ?
    ORDER BY
      CASE clan_members.role
        WHEN 'leader' THEN 1
        WHEN 'deputy' THEN 2
        WHEN 'warlord' THEN 3
        WHEN 'treasurer' THEN 4
        ELSE 5
      END,
      clan_members.donated_gold DESC
    """, (clan_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows


def validate_clan_name(name):
    name = str(name).strip()
    if len(name) < 3 or len(name) > 20:
        return False, "❌ Название клана должно быть от 3 до 20 символов."
    forbidden = ["/", "\\", "@", "#", "`"]
    if any(symbol in name for symbol in forbidden):
        return False, "❌ В названии клана есть запрещённые символы."
    return True, name


def create_clan(telegram_id, name):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."
    if get_player_clan_member(telegram_id):
        return False, "❌ Ты уже состоишь в клане."

    valid, result = validate_clan_name(name)
    if not valid:
        return False, result
    name = result

    if get_clan_by_name(name):
        return False, "❌ Клан с таким названием уже существует."

    gold = int(char[7])
    if gold < CLAN_CREATE_COST:
        return False, (
            "❌ Не хватает золота для создания клана.\n\n"
            f"Нужно: {CLAN_CREATE_COST}\n"
            f"У тебя: {gold}"
        )

    conn = connect()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE characters SET gold = gold - ? WHERE telegram_id = ?", (CLAN_CREATE_COST, telegram_id))
        cursor.execute("""
        INSERT INTO clans (name, leader_id, clan_level, clan_exp, clan_gold, announcement, created_ts)
        VALUES (?, ?, 1, 0, 0, '', ?)
        """, (name, telegram_id, int(time.time())))
        clan_id = cursor.lastrowid
        cursor.execute("""
        INSERT INTO clan_members (clan_id, telegram_id, role, joined_ts, donated_gold)
        VALUES (?, ?, 'leader', ?, 0)
        """, (clan_id, telegram_id, int(time.time())))
        cursor.execute("""
        INSERT INTO clan_castles (clan_id, castle_level, stored_gold, stored_planks, stored_stone_blocks, stored_iron_ingots, created_ts)
        VALUES (?, 1, 0, 0, 0, 0, ?)
        """, (clan_id, int(time.time())))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        conn.close()
        return False, "❌ Не удалось создать клан. Возможно, название уже занято."
    conn.close()

    add_clan_log(clan_id, f"👑 {get_character_name(telegram_id)} создал клан.")
    return True, (
        "🏰 Клан создан!\n\n"
        f"Название: {name}\n"
        f"Стоимость: {CLAN_CREATE_COST} золота\n\n"
        "Ты стал 👑 Главой клана."
    )


def get_clan_list_text():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT clans.id, clans.name, clans.clan_level, clans.clan_gold, COUNT(clan_members.id) AS members_count
    FROM clans
    LEFT JOIN clan_members ON clans.id = clan_members.clan_id
    GROUP BY clans.id
    ORDER BY clans.clan_level DESC, members_count DESC, clans.id ASC
    LIMIT 10
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return (
            "🏰 Список кланов\n\n"
            "Пока нет ни одного клана.\n\n"
            "Создать клан:\n"
            "создать клан Название"
        )

    text = "🏰 Список кланов\n\n"
    for clan_id, name, level, gold, members_count in rows:
        text += (
            f"#{clan_id} — {name}\n"
            f"⭐ Ур. {level} | 👥 {members_count}/{get_clan_member_limit(clan_id)} | 💰 {gold}\n"
            f"Команда: подать заявку {clan_id}\n\n"
        )
    return text.strip()


def get_clan_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return (
            "🏰 Клан\n\n"
            "Ты не состоишь в клане.\n\n"
            "Создать клан:\n"
            f"💰 {CLAN_CREATE_COST} золота\n"
            "Команда: создать клан Название\n\n"
            "Посмотреть кланы:\n"
            "кланы\n\n"
            "Подать заявку:\n"
            "подать заявку ID"
        )

    clan_id = member[1]
    role = member[3]
    donated = int(member[5])
    clan = get_clan(clan_id)
    if not clan:
        return "❌ Клан не найден."

    members_count = get_clan_member_count(clan_id)
    leader_name = get_character_name(clan[2])
    limit = get_clan_member_limit(clan_id)
    exp_need = clan_exp_to_next(clan[3])
    announcement = clan[6] if clan[6] else "Нет объявления."

    return (
        f"🏰 {clan[1]}\n\n"
        f"👑 Глава: {leader_name}\n"
        f"⭐ Уровень: {clan[3]}\n"
        f"✨ Опыт: {clan[4]}/{exp_need}\n"
        f"👥 Участников: {members_count}/{limit}\n"
        f"💰 Казна: {clan[5]}\n\n"
        f"🎖 Твоя роль: {CLAN_ROLE_NAMES.get(role, role)}\n"
        f"💰 Твой вклад: {donated}\n\n"
        f"📢 Объявление:\n{announcement}\n\n"
        "Команды:\n"
        "участники клана\n"
        "история клана\n"
        "заявки клана\n"
        "вклад 1000\n"
        "покинуть клан"
    )


def apply_clan_leveling(cursor, clan_id):
    cursor.execute("SELECT clan_level, clan_exp FROM clans WHERE id = ?", (clan_id,))
    row = cursor.fetchone()
    if not row:
        return None
    level, exp = int(row[0]), int(row[1])
    old_level = level
    while level < 4 and exp >= clan_exp_to_next(level):
        exp -= clan_exp_to_next(level)
        level += 1
    if level != old_level:
        cursor.execute("UPDATE clans SET clan_level = ?, clan_exp = ? WHERE id = ?", (level, exp, clan_id))
        return level
    cursor.execute("UPDATE clans SET clan_exp = ? WHERE id = ?", (exp, clan_id))
    return None


def donate_clan_gold(telegram_id, amount):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False, "❌ Сумма должна быть числом."
    if amount <= 0:
        return False, "❌ Сумма должна быть больше нуля."

    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."
    if int(char[7]) < amount:
        return False, "❌ У тебя не хватает золота."

    clan_id = member[1]
    exp_gain = amount // 100
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE characters SET gold = gold - ? WHERE telegram_id = ?", (amount, telegram_id))
    cursor.execute("UPDATE clans SET clan_gold = clan_gold + ?, clan_exp = clan_exp + ? WHERE id = ?", (amount, exp_gain, clan_id))
    cursor.execute("UPDATE clan_members SET donated_gold = donated_gold + ? WHERE telegram_id = ?", (amount, telegram_id))
    new_level = apply_clan_leveling(cursor, clan_id)
    conn.commit()
    conn.close()

    add_clan_log(clan_id, f"💰 {get_character_name(telegram_id)} внес {amount} золота в казну.")
    text = (
        "✅ Вклад внесён!\n\n"
        f"💰 Золото: {amount}\n"
        f"✨ Опыт клана: +{exp_gain}"
    )
    if new_level:
        add_clan_log(clan_id, f"⭐ Клан достиг {new_level} уровня.")
        text += f"\n\n⭐ Клан достиг {new_level} уровня!"
    return True, text


def withdraw_clan_gold(telegram_id, amount):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if member[3] not in ["leader", "deputy", "treasurer"]:
        return False, "❌ Снимать золото может только Глава или Заместитель."
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False, "❌ Сумма должна быть числом."
    if amount <= 0:
        return False, "❌ Сумма должна быть больше нуля."

    clan_id = member[1]
    clan = get_clan(clan_id)
    if not clan or int(clan[5]) < amount:
        return False, "❌ В казне клана не хватает золота."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE clans SET clan_gold = clan_gold - ? WHERE id = ?", (amount, clan_id))
    cursor.execute("UPDATE characters SET gold = gold + ? WHERE telegram_id = ?", (amount, telegram_id))
    conn.commit()
    conn.close()

    add_clan_log(clan_id, f"💸 {get_character_name(telegram_id)} снял {amount} золота из казны.")
    return True, f"✅ Из казны снято {amount} золота."


def apply_to_clan(telegram_id, clan_id):
    if not get_character(telegram_id):
        return False, "❌ Сначала создай персонажа."
    if get_player_clan_member(telegram_id):
        return False, "❌ Ты уже состоишь в клане."
    clan = get_clan(clan_id)
    if not clan:
        return False, "❌ Клан не найден."
    if get_clan_member_count(clan_id) >= get_clan_member_limit(clan_id):
        return False, "❌ В клане нет свободных мест."

    conn = connect()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO clan_applications (clan_id, telegram_id, created_ts) VALUES (?, ?, ?)", (clan_id, telegram_id, int(time.time())))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return False, "❌ Ты уже подал заявку в этот клан."
    conn.close()

    add_clan_log(clan_id, f"📨 {get_character_name(telegram_id)} подал заявку в клан.")
    return True, f"📨 Заявка подана в клан {clan[1]}."


def can_manage_applications(role):
    return role in ["leader", "deputy", "warlord"]


def can_manage_members(role):
    return role in ["leader", "deputy"]


def get_clan_applications_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    if not can_manage_applications(member[3]):
        return "❌ Заявки видят Глава, Заместитель и Воевода."

    clan_id = member[1]
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT clan_applications.telegram_id, characters.name, characters.level
    FROM clan_applications
    LEFT JOIN characters ON clan_applications.telegram_id = characters.telegram_id
    WHERE clan_applications.clan_id = ?
    ORDER BY clan_applications.id ASC
    """, (clan_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return "📨 Заявок в клан пока нет."

    text = "📨 Заявки в клан\n\n"
    for tg_id, name, level in rows:
        text += f"ID {tg_id} | {name or 'Без имени'} | ⭐ {level or 1}\nКоманды: принять {tg_id} / отклонить {tg_id}\n\n"
    return text.strip()


def accept_clan_application(telegram_id, applicant_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if not can_manage_applications(member[3]):
        return False, "❌ Принимать заявки могут Глава, Заместитель и Воевода."

    clan_id = member[1]
    clan = get_clan(clan_id)
    if get_clan_member_count(clan_id) >= get_clan_member_limit(clan_id):
        return False, "❌ В клане нет свободных мест."
    if get_player_clan_member(applicant_id):
        return False, "❌ Этот игрок уже состоит в клане."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM clan_applications WHERE clan_id = ? AND telegram_id = ?", (clan_id, applicant_id))
    if not cursor.fetchone():
        conn.close()
        return False, "❌ Заявка не найдена."
    cursor.execute("DELETE FROM clan_applications WHERE telegram_id = ?", (applicant_id,))
    cursor.execute("""
    INSERT INTO clan_members (clan_id, telegram_id, role, joined_ts, donated_gold)
    VALUES (?, ?, 'member', ?, 0)
    """, (clan_id, applicant_id, int(time.time())))
    conn.commit()
    conn.close()

    add_clan_log(clan_id, f"✅ {get_character_name(applicant_id)} принят в клан.")
    return True, f"✅ Игрок {get_character_name(applicant_id)} принят в клан."


def reject_clan_application(telegram_id, applicant_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if not can_manage_applications(member[3]):
        return False, "❌ Отклонять заявки могут Глава, Заместитель и Воевода."

    clan_id = member[1]
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clan_applications WHERE clan_id = ? AND telegram_id = ?", (clan_id, applicant_id))
    changed = cursor.rowcount
    conn.commit()
    conn.close()
    if not changed:
        return False, "❌ Заявка не найдена."
    add_clan_log(clan_id, f"❌ Заявка {get_character_name(applicant_id)} отклонена.")
    return True, "❌ Заявка отклонена."


def leave_clan(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    clan_id = member[1]
    if member[3] == "leader":
        if get_clan_member_count(clan_id) > 1:
            return False, "❌ Глава не может выйти, пока в клане есть участники. Сначала передай лидерство или исключи участников."
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clan_members WHERE clan_id = ?", (clan_id,))
        cursor.execute("DELETE FROM clan_applications WHERE clan_id = ?", (clan_id,))
        cursor.execute("DELETE FROM clan_logs WHERE clan_id = ?", (clan_id,))
        cursor.execute("DELETE FROM clans WHERE id = ?", (clan_id,))
        conn.commit()
        conn.close()
        return True, "🏰 Клан распущен."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clan_members WHERE telegram_id = ?", (telegram_id,))
    conn.commit()
    conn.close()
    add_clan_log(clan_id, f"🚪 {get_character_name(telegram_id)} покинул клан.")
    return True, "🚪 Ты покинул клан."


def kick_clan_member(telegram_id, target_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if not can_manage_members(member[3]):
        return False, "❌ Исключать участников могут только Глава и Заместитель."
    clan_id = member[1]
    target = get_player_clan_member(target_id)
    if not target or target[1] != clan_id:
        return False, "❌ Этот игрок не состоит в твоём клане."
    if target[3] == "leader":
        return False, "❌ Нельзя исключить Главу клана."
    if member[3] == "deputy" and target[3] in ["deputy", "warlord"]:
        return False, "❌ Заместитель может исключать только обычных участников."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clan_members WHERE telegram_id = ?", (target_id,))
    conn.commit()
    conn.close()
    add_clan_log(clan_id, f"⚠️ {get_character_name(target_id)} исключён из клана.")
    return True, f"⚠️ Игрок {get_character_name(target_id)} исключён из клана."


def set_clan_role(telegram_id, target_id, new_role):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if member[3] != "leader":
        return False, "❌ Назначать должности может только Глава клана."
    clan_id = member[1]
    target = get_player_clan_member(target_id)
    if not target or target[1] != clan_id:
        return False, "❌ Этот игрок не состоит в твоём клане."
    if target[3] == "leader":
        return False, "❌ Нельзя менять должность Главы этой командой."
    if new_role not in ["deputy", "warlord", "treasurer", "member"]:
        return False, "❌ Неизвестная должность."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE clan_members SET role = ? WHERE telegram_id = ?", (new_role, target_id))
    conn.commit()
    conn.close()
    add_clan_log(clan_id, f"🎖 {get_character_name(target_id)} получил должность: {CLAN_ROLE_NAMES[new_role]}.")
    return True, f"✅ Назначена должность: {CLAN_ROLE_NAMES[new_role]}."


def transfer_clan_leadership(telegram_id, target_id):
    member = get_player_clan_member(telegram_id)
    if not member or member[3] != "leader":
        return False, "❌ Передать лидерство может только Глава клана."
    clan_id = member[1]
    target = get_player_clan_member(target_id)
    if not target or target[1] != clan_id:
        return False, "❌ Этот игрок не состоит в твоём клане."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE clan_members SET role = 'member' WHERE telegram_id = ?", (telegram_id,))
    cursor.execute("UPDATE clan_members SET role = 'leader' WHERE telegram_id = ?", (target_id,))
    cursor.execute("UPDATE clans SET leader_id = ? WHERE id = ?", (target_id, clan_id))
    conn.commit()
    conn.close()
    add_clan_log(clan_id, f"👑 {get_character_name(target_id)} стал новым Главой клана.")
    return True, f"👑 Лидерство передано игроку {get_character_name(target_id)}."


def set_clan_announcement(telegram_id, text):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if member[3] not in ["leader", "deputy", "warlord"]:
        return False, "❌ Объявления могут писать Глава, Заместитель и Воевода."
    text = str(text).strip()
    if len(text) < 3:
        return False, "❌ Текст объявления слишком короткий."
    if len(text) > 300:
        return False, "❌ Объявление не должно быть длиннее 300 символов."

    clan_id = member[1]
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE clans SET announcement = ? WHERE id = ?", (text, clan_id))
    conn.commit()
    conn.close()
    add_clan_log(clan_id, f"📢 {get_character_name(telegram_id)} обновил объявление клана.")
    return True, f"📢 Объявление обновлено:\n\n{text}"


def get_clan_members_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    clan_id = member[1]
    rows = get_clan_members(clan_id)
    if not rows:
        return "👥 Участников не найдено."
    text = "👥 Участники клана\n\n"
    for tg_id, role, donated, name, level in rows:
        text += f"ID {tg_id} | {CLAN_ROLE_NAMES.get(role, role)} | {name or 'Без имени'} | ⭐ {level or 1} | 💰 вклад {donated}\n"
    return text.strip()


def get_clan_logs_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    clan_id = member[1]
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT log_text FROM clan_logs WHERE clan_id = ? ORDER BY id DESC LIMIT 50", (clan_id,))
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        return "📜 История клана пока пуста."
    text = "📜 История клана\n\n"
    for row in rows:
        text += f"• {row[0]}\n"
    return text.strip()


def get_clan_help_text():
    return (
        "🏰 Помощь по кланам\n\n"
        "Создание:\n"
        "создать клан Название\n\n"
        "Вступление:\n"
        "кланы\n"
        "подать заявку ID\n\n"
        "Управление:\n"
        "заявки клана\n"
        "принять ID\n"
        "отклонить ID\n"
        "исключить ID\n\n"
        "Должности:\n"
        "назначить зам ID\n"
        "назначить воевода ID\n"
        "снять должность ID\n"
        "передать главу ID\n\n"
        "Казна:\n"
        "вклад 1000\n"
        "снять 500\n\n"
        "Информация:\n"
        "участники клана\n"
        "история клана\n"
        "объявление текст"
    )




# =========================
# v0.22 — СКЛАД КЛАНА
# =========================

CLAN_STORAGE_MAX_LOGS = 50

CLAN_STORAGE_CAPACITY = {
    4: 1000,
    5: 2000,
    6: 3500,
    7: 5000,
    8: 7500,
    9: 10000,
    10: 15000,
}

CLAN_STORAGE_RESOURCE_ALIASES = {
    "дерево": "wood", "древесина": "wood", "wood": "wood",
    "камень": "stone", "stone": "stone",
    "железо": "iron", "руда": "iron", "iron": "iron",
    "травы": "herbs", "трава": "herbs", "herbs": "herbs",
    "доски": "planks", "доска": "planks", "planks": "planks",
    "блоки": "stone_blocks", "блок": "stone_blocks", "stone_blocks": "stone_blocks",
    "слитки": "iron_ingots", "слиток": "iron_ingots", "iron_ingots": "iron_ingots",
    "зелья": "health_potions", "зелье": "health_potions", "health_potions": "health_potions",
}

CLAN_STORAGE_RESOURCE_NAMES = {
    "wood": "🪵 Древесина",
    "stone": "🪨 Камень",
    "iron": "⛓ Железо",
    "herbs": "🌿 Травы",
    "planks": "🪚 Доски",
    "stone_blocks": "🧱 Блоки",
    "iron_ingots": "🔩 Слитки",
    "health_potions": "🧪 Зелья",
}

CLAN_STORAGE_RESOURCE_INDEXES = {
    "wood": 13,
    "stone": 14,
    "iron": 15,
    "herbs": 16,
    "planks": 19,
    "stone_blocks": 20,
    "iron_ingots": 21,
    "health_potions": 22,
}

CLAN_STORAGE_COLUMNS = set(CLAN_STORAGE_RESOURCE_NAMES.keys())


def normalize_clan_storage_resource(name):
    return CLAN_STORAGE_RESOURCE_ALIASES.get(str(name).lower().strip())


def get_clan_storage_capacity(castle_level):
    try:
        level = int(castle_level)
    except (TypeError, ValueError):
        return 0
    if level < 4:
        return 0
    level = max(4, min(10, level))
    return int(CLAN_STORAGE_CAPACITY[level])


def can_withdraw_clan_storage(role):
    return role in ["leader", "deputy", "treasurer"]


def ensure_clan_storage(clan_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR IGNORE INTO clan_storage (
        clan_id, wood, stone, iron, herbs, planks, stone_blocks, iron_ingots, health_potions, created_ts
    )
    VALUES (?, 0, 0, 0, 0, 0, 0, 0, 0, ?)
    """, (clan_id, int(time.time())))
    conn.commit()
    conn.close()


def get_clan_storage_row(clan_id):
    ensure_clan_storage(clan_id)
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, clan_id, wood, stone, iron, herbs, planks, stone_blocks, iron_ingots, health_potions, created_ts
    FROM clan_storage
    WHERE clan_id = ?
    """, (clan_id,))
    row = cursor.fetchone()
    conn.close()
    return row


def get_clan_storage_used_by_row(storage):
    if not storage:
        return 0
    total = 0
    for index in range(2, 10):
        total += int(storage[index] or 0)
    return total


def add_clan_storage_log(clan_id, telegram_id, action, resource_key, amount):
    player_name = get_character_name(telegram_id)
    resource_name = CLAN_STORAGE_RESOURCE_NAMES.get(resource_key, resource_key)
    action_text = "внёс" if action == "deposit" else "забрал"
    sign = "+" if action == "deposit" else "-"
    log_text = f"{player_name} {action_text} {resource_name} {sign}{amount}."

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO clan_storage_logs (clan_id, telegram_id, player_name, action, resource_key, amount, log_text, created_ts)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (clan_id, telegram_id, player_name, action, resource_key, int(amount), log_text, int(time.time())))
    cursor.execute("""
    DELETE FROM clan_storage_logs
    WHERE clan_id = ?
      AND id NOT IN (
          SELECT id FROM clan_storage_logs WHERE clan_id = ? ORDER BY id DESC LIMIT ?
      )
    """, (clan_id, clan_id, CLAN_STORAGE_MAX_LOGS))
    conn.commit()
    conn.close()


def get_clan_storage_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."

    clan_id = member[1]
    clan = get_clan(clan_id)
    castle = get_clan_castle(clan_id)
    castle_level = int(castle[2])

    if castle_level < 4:
        return (
            "📦 Склад клана\n\n"
            "🔒 Склад закрыт.\n\n"
            "Он откроется на 4 уровне замка клана.\n"
            f"Текущий уровень замка: {castle_level}/10"
        )

    storage = get_clan_storage_row(clan_id)
    used = get_clan_storage_used_by_row(storage)
    capacity = get_clan_storage_capacity(castle_level)
    role = member[3]

    text = (
        f"📦 Склад клана {clan[1] if clan else ''}\n\n"
        f"🏰 Замок: {castle_level}/10\n"
        f"📊 Заполнено: {used}/{capacity}\n\n"
        f"🪵 Древесина: {storage[2]}\n"
        f"🪨 Камень: {storage[3]}\n"
        f"⛓ Железо: {storage[4]}\n"
        f"🌿 Травы: {storage[5]}\n"
        f"🪚 Доски: {storage[6]}\n"
        f"🧱 Блоки: {storage[7]}\n"
        f"🔩 Слитки: {storage[8]}\n"
        f"🧪 Зелья: {storage[9]}\n\n"
        "Команды:\n"
        "внести в склад дерево 100\n"
        "внести в склад камень 100\n"
        "внести в склад железо 100\n"
        "внести в склад травы 100\n"
        "внести в склад доски 100\n"
        "внести в склад блоки 100\n"
        "внести в склад слитки 100\n"
        "внести в склад зелья 10\n\n"
    )

    if can_withdraw_clan_storage(role):
        text += (
            "Забирать могут 👑 Глава, ⚔ Заместитель и 📦 Казначей:\n"
            "забрать из склада дерево 100\n"
            "забрать из склада доски 50\n\n"
        )
    else:
        text += "Забирать ресурсы могут только 👑 Глава, ⚔ Заместитель и 📦 Казначей.\n\n"

    text += "Дополнительно:\nистория склада\nвкладчики склада"
    return text.strip()


def deposit_to_clan_storage(telegram_id, resource_name, amount):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."

    clan_id = member[1]
    castle = get_clan_castle(clan_id)
    castle_level = int(castle[2])
    if castle_level < 4:
        return False, "🔒 Склад клана откроется только на 4 уровне замка."

    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False, "❌ Количество должно быть числом."
    if amount <= 0:
        return False, "❌ Количество должно быть больше нуля."

    resource_key = normalize_clan_storage_resource(resource_name)
    if not resource_key:
        return False, "❌ Можно внести: дерево, камень, железо, травы, доски, блоки, слитки, зелья."
    if resource_key not in CLAN_STORAGE_COLUMNS:
        return False, "❌ Ошибка ресурса склада."

    char = get_character(telegram_id)
    if not char:
        return False, "❌ Сначала создай персонажа."

    char_index = CLAN_STORAGE_RESOURCE_INDEXES[resource_key]
    current_amount = get_safe_resource_amount(char, char_index)
    if current_amount < amount:
        return False, (
            "❌ Не хватает ресурса.\n\n"
            f"Ресурс: {CLAN_STORAGE_RESOURCE_NAMES[resource_key]}\n"
            f"Нужно: {amount}\n"
            f"У тебя: {current_amount}"
        )

    storage = get_clan_storage_row(clan_id)
    used = get_clan_storage_used_by_row(storage)
    capacity = get_clan_storage_capacity(castle_level)
    if used + amount > capacity:
        return False, (
            "❌ В складе не хватает места.\n\n"
            f"Заполнено: {used}/{capacity}\n"
            f"Свободно: {capacity - used}\n"
            f"Ты пытаешься внести: {amount}"
        )

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE characters SET {resource_key} = {resource_key} - ? WHERE telegram_id = ?", (amount, telegram_id))
    cursor.execute(f"UPDATE clan_storage SET {resource_key} = {resource_key} + ? WHERE clan_id = ?", (amount, clan_id))
    cursor.execute("""
    INSERT INTO clan_storage_contributors (clan_id, telegram_id, player_name, total_contributed)
    VALUES (?, ?, ?, ?)
    ON CONFLICT(clan_id, telegram_id) DO UPDATE SET
        player_name = excluded.player_name,
        total_contributed = total_contributed + excluded.total_contributed
    """, (clan_id, telegram_id, get_character_name(telegram_id), amount))
    conn.commit()
    conn.close()

    add_clan_storage_log(clan_id, telegram_id, "deposit", resource_key, amount)
    add_clan_log(clan_id, f"📦 {get_character_name(telegram_id)} внёс в склад: {CLAN_STORAGE_RESOURCE_NAMES[resource_key]} x{amount}.")
    return True, f"✅ Ресурс внесён в склад клана.\n\n{CLAN_STORAGE_RESOURCE_NAMES[resource_key]} x{amount}"


def withdraw_from_clan_storage(telegram_id, resource_name, amount):
    member = get_player_clan_member(telegram_id)
    if not member:
        return False, "❌ Ты не состоишь в клане."
    if not can_withdraw_clan_storage(member[3]):
        return False, "❌ Забирать со склада могут только 👑 Глава, ⚔ Заместитель и 📦 Казначей."

    clan_id = member[1]
    castle = get_clan_castle(clan_id)
    castle_level = int(castle[2])
    if castle_level < 4:
        return False, "🔒 Склад клана откроется только на 4 уровне замка."

    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False, "❌ Количество должно быть числом."
    if amount <= 0:
        return False, "❌ Количество должно быть больше нуля."

    resource_key = normalize_clan_storage_resource(resource_name)
    if not resource_key:
        return False, "❌ Можно забрать: дерево, камень, железо, травы, доски, блоки, слитки, зелья."
    if resource_key not in CLAN_STORAGE_COLUMNS:
        return False, "❌ Ошибка ресурса склада."

    storage = get_clan_storage_row(clan_id)
    storage_indexes = {
        "wood": 2,
        "stone": 3,
        "iron": 4,
        "herbs": 5,
        "planks": 6,
        "stone_blocks": 7,
        "iron_ingots": 8,
        "health_potions": 9,
    }
    current_storage_amount = int(storage[storage_indexes[resource_key]] or 0)
    if current_storage_amount < amount:
        return False, (
            "❌ На складе не хватает ресурса.\n\n"
            f"Ресурс: {CLAN_STORAGE_RESOURCE_NAMES[resource_key]}\n"
            f"Нужно: {amount}\n"
            f"На складе: {current_storage_amount}"
        )

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE clan_storage SET {resource_key} = {resource_key} - ? WHERE clan_id = ?", (amount, clan_id))
    cursor.execute(f"UPDATE characters SET {resource_key} = {resource_key} + ? WHERE telegram_id = ?", (amount, telegram_id))
    conn.commit()
    conn.close()

    add_clan_storage_log(clan_id, telegram_id, "withdraw", resource_key, amount)
    add_clan_log(clan_id, f"📦 {get_character_name(telegram_id)} забрал со склада: {CLAN_STORAGE_RESOURCE_NAMES[resource_key]} x{amount}.")
    return True, f"✅ Ресурс забран со склада клана.\n\n{CLAN_STORAGE_RESOURCE_NAMES[resource_key]} x{amount}"


def get_clan_storage_history_text(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    clan_id = member[1]

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT log_text, created_ts
    FROM clan_storage_logs
    WHERE clan_id = ?
    ORDER BY id DESC
    LIMIT 50
    """, (clan_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return "📜 История склада\n\nПока нет операций."

    text = "📜 История склада\n\n"
    for log_text, created_ts in rows:
        text += f"• {log_text}\n"
    return text.strip()


def get_clan_storage_contributors_text(telegram_id, limit=10):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "❌ Ты не состоишь в клане."
    clan_id = member[1]

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT telegram_id, player_name, total_contributed
    FROM clan_storage_contributors
    WHERE clan_id = ?
    ORDER BY total_contributed DESC, id ASC
    LIMIT ?
    """, (clan_id, limit))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return "🏆 Вкладчики склада\n\nПока никто не вносил ресурсы."

    medals = ["🥇", "🥈", "🥉"]
    text = "🏆 Вкладчики склада\n\n"
    for idx, (tg_id, player_name, total) in enumerate(rows, start=1):
        mark = medals[idx - 1] if idx <= 3 else f"{idx}."
        text += f"{mark} {player_name or get_character_name(tg_id)} — {total}\nID: {tg_id}\n\n"
    return text.strip()


# =========================
# v0.20 — СОЦИАЛЬНАЯ СИСТЕМА
# =========================

NOTE_LIMIT = 10


def record_player_activity(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE characters SET last_online_ts = ? WHERE telegram_id = ?", (int(time.time()), telegram_id))
    conn.commit()
    conn.close()


def record_monster_kill(telegram_id, gold_amount=0):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET monsters_killed = COALESCE(monsters_killed, 0) + 1,
        gold_earned = COALESCE(gold_earned, 0) + ?,
        last_online_ts = ?
    WHERE telegram_id = ?
    """, (int(gold_amount), int(time.time()), telegram_id))
    conn.commit()
    conn.close()


def format_ts_date(ts):
    try:
        ts = int(ts)
    except (TypeError, ValueError):
        ts = 0
    if ts <= 0:
        return "Неизвестно"
    return time.strftime("%d.%m.%Y", time.localtime(ts))


def get_player_notes(telegram_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, note_text, created_ts, author_id
    FROM player_notes
    WHERE telegram_id = ?
    ORDER BY id ASC
    """, (telegram_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_player_clan_name_and_rep(telegram_id):
    member = get_player_clan_member(telegram_id)
    if not member:
        return "Нет клана", 0, ""
    clan = get_clan(member[1])
    donated = int(member[5])
    joined_ts = int(member[4] or 0)
    days = 0
    if joined_ts > 0:
        days = max(0, (int(time.time()) - joined_ts) // 86400)
    reputation = donated // 100 + days * 2
    return clan[1] if clan else "Неизвестный клан", reputation, CLAN_ROLE_NAMES.get(member[3], member[3])


def get_player_profile_text(viewer_id, target_id=None):
    target_id = int(target_id or viewer_id)
    char = get_character(target_id)
    if not char:
        return "❌ Игрок не найден или ещё не создал персонажа."

    house = get_house(target_id)
    land = get_land(target_id)
    clan_name, clan_rep, clan_role = get_player_clan_name_and_rep(target_id)

    created_ts = get_safe_resource_amount(char, 26)
    monsters_killed = get_safe_resource_amount(char, 24)
    gold_earned = get_safe_resource_amount(char, 25)
    pvp_wins = get_safe_resource_amount(char, 23)

    text = (
        f"👤 Профиль игрока\n\n"
        f"ID: {target_id}\n"
        f"📝 Имя: {char[2]}\n"
        f"🧬 Раса: {char[3]}\n"
        f"⭐ Уровень: {char[5]}\n"
        f"💰 Золото сейчас: {char[7]}\n\n"
        f"⚔ PvP побед: {pvp_wins}\n"
        f"👹 Монстров убито: {monsters_killed}\n"
        f"💰 Золота заработано: {gold_earned}\n"
        f"📅 Герой создан: {format_ts_date(created_ts)}\n\n"
        f"🏰 Клан: {clan_name}\n"
    )
    if clan_role:
        text += f"🎖 Роль: {clan_role}\n"
    text += f"🏅 Репутация клана: {clan_rep}\n\n"
    text += f"🏠 Дом: {house[2] if house else 'Нет'}\n"
    text += f"🏞 Участок: {land[2] if land else 'Нет'}\n\n"

    notes = get_player_notes(target_id)
    text += "━━━━━━━━━━━━\n\n📜 Заметки Древних\n\n"
    if not notes:
        text += "Пока нет.\n"
    else:
        for idx, row in enumerate(notes, start=1):
            text += f"{idx}. 🟨 {row[1]}\n"
    return text.strip()


def get_top_players_text(limit=10):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT telegram_id, name, level, monsters_killed, gold_earned
    FROM characters
    ORDER BY level DESC, experience DESC, monsters_killed DESC
    LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        return "🏆 Герои мира пока не найдены."
    medals = ["🥇", "🥈", "🥉"]
    text = "🏆 Герои мира\n\n"
    for i, (tg_id, name, level, killed, earned) in enumerate(rows, start=1):
        mark = medals[i-1] if i <= 3 else f"{i}."
        text += f"{mark} {name} — ⭐ Ур.{level} | 👹 {killed or 0}\nID: {tg_id}\n\n"
    text += "Команды:\nпрофиль ID\n/top_hunters\n/top_gold\n/top_clans"
    return text.strip()


def get_top_hunters_text(limit=10):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT telegram_id, name, level, monsters_killed
    FROM characters
    ORDER BY monsters_killed DESC, level DESC
    LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    text = "⚔ Великие охотники\n\n"
    if not rows:
        return text + "Пока нет данных."
    for i, (tg_id, name, level, killed) in enumerate(rows, start=1):
        text += f"{i}. {name} — 👹 {killed or 0} | ⭐ {level} | ID {tg_id}\n"
    return text.strip()


def get_top_gold_text(limit=10):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT telegram_id, name, level, gold_earned, gold
    FROM characters
    ORDER BY gold_earned DESC, gold DESC
    LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    text = "💰 Богачи Элариона\n\n"
    if not rows:
        return text + "Пока нет данных."
    for i, (tg_id, name, level, earned, gold) in enumerate(rows, start=1):
        text += f"{i}. {name} — заработано {earned or 0} | сейчас {gold or 0} | ID {tg_id}\n"
    return text.strip()


def get_top_clans_text(limit=10):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT clans.id, clans.name, clans.clan_level, clans.clan_exp, clans.clan_gold, COUNT(clan_members.id) AS members_count
    FROM clans
    LEFT JOIN clan_members ON clans.id = clan_members.clan_id
    GROUP BY clans.id
    ORDER BY clans.clan_level DESC, clans.clan_exp DESC, clans.clan_gold DESC
    LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        return "🏆 Кланов пока нет."
    medals = ["🥇", "🥈", "🥉"]
    text = "🏆 Рейтинг кланов\n\n"
    for i, (clan_id, name, level, exp, gold, members) in enumerate(rows, start=1):
        mark = medals[i-1] if i <= 3 else f"{i}."
        text += f"{mark} {name}\nID: {clan_id} | ⭐ Ур.{level} | ✨ {exp} | 👥 {members} | 💰 {gold}\n\n"
    return text.strip()


def admin_add_player_note(telegram_id, note_text, author_id):
    char = get_character(telegram_id)
    if not char:
        return False, "❌ Игрок не найден."
    note_text = str(note_text).strip()
    if len(note_text) < 3:
        return False, "❌ Заметка слишком короткая."
    if len(note_text) > 200:
        return False, "❌ Заметка не должна быть длиннее 200 символов."
    if len(get_player_notes(telegram_id)) >= NOTE_LIMIT:
        return False, f"❌ У игрока уже максимум заметок: {NOTE_LIMIT}."
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO player_notes (telegram_id, note_text, author_id, created_ts)
    VALUES (?, ?, ?, ?)
    """, (telegram_id, note_text, author_id, int(time.time())))
    conn.commit()
    conn.close()
    return True, f"✅ Заметка Древних добавлена игроку {char[2]}.\n\n🟨 {note_text}"


def admin_remove_player_note(telegram_id, note_number):
    notes = get_player_notes(telegram_id)
    if not notes:
        return False, "❌ У игрока нет заметок."
    if note_number < 1 or note_number > len(notes):
        return False, "❌ Неверный номер заметки."
    note_id = notes[note_number - 1][0]
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM player_notes WHERE id = ? AND telegram_id = ?", (note_id, telegram_id))
    conn.commit()
    conn.close()
    return True, f"✅ Заметка #{note_number} удалена."


def admin_get_player_notes_text(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return "❌ Игрок не найден."
    notes = get_player_notes(telegram_id)
    text = f"📜 Заметки Древних\n\nИгрок: {char[2]}\nID: {telegram_id}\n\n"
    if not notes:
        return text + "Заметок пока нет."
    for i, (_, note, created_ts, author_id) in enumerate(notes, start=1):
        text += f"{i}. 🟨 {note}\n"
    return text.strip()


# =========================
# v0.23 — ФУНКЦИИ КАРТЫ МИРА
# =========================

def format_location_name(location_key):
    data = WORLD_LOCATIONS.get(location_key, WORLD_LOCATIONS[START_LOCATION_KEY])
    return f"{data['icon']} {data['name']}"


def format_seconds(seconds):
    seconds = max(0, int(seconds))
    minutes = seconds // 60
    rest = seconds % 60
    if minutes <= 0:
        return f"{rest} сек"
    if rest <= 0:
        return f"{minutes} мин"
    return f"{minutes} мин {rest} сек"


def calculate_travel_seconds(distance_versts, mount_speed_bonus=0):
    base = min(TRAVEL_MAX_SECONDS_FOOT, max(TRAVEL_MIN_SECONDS, int(distance_versts) * TRAVEL_SECONDS_PER_VERST))
    bonus = max(0, int(mount_speed_bonus or 0))
    if bonus > 0:
        base = int(base * 100 / (100 + bonus))
    return max(TRAVEL_MIN_SECONDS, base)


def get_player_location_key(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return START_LOCATION_KEY
    try:
        location = str(char[28] or START_LOCATION_KEY)
    except (IndexError, TypeError):
        location = START_LOCATION_KEY
    if location not in WORLD_LOCATIONS:
        location = START_LOCATION_KEY
    return location


def get_player_mount_speed_bonus(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return 0
    try:
        return int(char[33] or 0)
    except (IndexError, TypeError, ValueError):
        return 0


def get_travel_raw(telegram_id):
    char = get_character(telegram_id)
    if not char:
        return None
    try:
        return {
            "current_location": str(char[28] or START_LOCATION_KEY),
            "travel_from": str(char[29] or ""),
            "travel_to": str(char[30] or ""),
            "travel_started_ts": int(char[31] or 0),
            "travel_arrival_ts": int(char[32] or 0),
            "mount_speed_bonus": int(char[33] or 0),
        }
    except (IndexError, TypeError, ValueError):
        return {
            "current_location": START_LOCATION_KEY,
            "travel_from": "",
            "travel_to": "",
            "travel_started_ts": 0,
            "travel_arrival_ts": 0,
            "mount_speed_bonus": 0,
        }


def get_player_travel_status(telegram_id):
    raw = get_travel_raw(telegram_id)
    if not raw:
        return None
    now_ts = int(time.time())
    is_traveling = bool(raw["travel_to"] and raw["travel_arrival_ts"] > 0)
    arrived = is_traveling and now_ts >= raw["travel_arrival_ts"]
    remaining = max(0, raw["travel_arrival_ts"] - now_ts) if is_traveling else 0
    raw.update({"is_traveling": is_traveling, "arrived": arrived, "remaining": remaining})
    return raw


def finish_player_travel(telegram_id):
    status = get_player_travel_status(telegram_id)
    if not status or not status["is_traveling"]:
        return ""
    destination = status["travel_to"]
    if destination not in WORLD_LOCATIONS:
        destination = START_LOCATION_KEY
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET current_location = ?, travel_from = '', travel_to = '', travel_started_ts = 0, travel_arrival_ts = 0
    WHERE telegram_id = ?
    """, (destination, telegram_id))
    conn.commit()
    conn.close()
    return f"✅ Ты прибыл.\n\n📍 Текущая локация:\n{format_location_name(destination)}"


def cancel_player_travel(telegram_id):
    status = get_player_travel_status(telegram_id)
    if not status or not status["is_traveling"]:
        return False, "❌ Ты сейчас не в пути."
    origin = status["travel_from"] if status["travel_from"] in WORLD_LOCATIONS else status["current_location"]
    if origin not in WORLD_LOCATIONS:
        origin = START_LOCATION_KEY
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET current_location = ?, travel_from = '', travel_to = '', travel_started_ts = 0, travel_arrival_ts = 0
    WHERE telegram_id = ?
    """, (origin, telegram_id))
    conn.commit()
    conn.close()
    return True, f"↩️ Путь отменён.\n\nТы вернулся в локацию:\n{format_location_name(origin)}"


def get_travel_status_text(telegram_id):
    status = get_player_travel_status(telegram_id)
    if not status or not status["is_traveling"]:
        return get_world_text(telegram_id)
    if status["arrived"]:
        return finish_player_travel(telegram_id)
    return (
        "🚶 Ты в пути\n\n"
        f"Маршрут:\n{format_location_name(status['travel_from'])} → {format_location_name(status['travel_to'])}\n\n"
        f"Осталось:\n{format_seconds(status['remaining'])}\n\n"
        "Во время путешествия нельзя охотиться, торговать, крафтить и управлять владениями.\n"
        "Можно только открыть карту или отменить путь."
    )


def get_available_routes(location_key):
    location_key = location_key if location_key in WORLD_LOCATIONS else START_LOCATION_KEY
    routes = []
    for from_key, to_key, distance in WORLD_ROUTES:
        if from_key == location_key:
            routes.append({
                "from_key": from_key,
                "to_key": to_key,
                "distance": int(distance),
                "button": format_location_name(to_key),
            })
        elif to_key == location_key:
            routes.append({
                "from_key": location_key,
                "to_key": from_key,
                "distance": int(distance),
                "button": format_location_name(from_key),
            })
    routes.sort(key=lambda r: (r["distance"], r["button"]))
    return routes


def get_available_routes_for_player(telegram_id):
    status = get_player_travel_status(telegram_id)
    if status and status["is_traveling"] and not status["arrived"]:
        return []
    if status and status["arrived"]:
        finish_player_travel(telegram_id)
    return get_available_routes(get_player_location_key(telegram_id))


def find_location_by_button(text):
    text = str(text).strip().lower()
    for key, data in WORLD_LOCATIONS.items():
        variants = {
            key.lower(),
            data["name"].lower(),
            f"{data['icon']} {data['name']}".lower(),
        }
        if text in variants:
            return key
    return None


def get_world_text(telegram_id):
    if not get_character(telegram_id):
        return "❌ Сначала создай персонажа."
    status = get_player_travel_status(telegram_id)
    if status and status["is_traveling"] and not status["arrived"]:
        return get_travel_status_text(telegram_id)
    if status and status["arrived"]:
        arrival = finish_player_travel(telegram_id)
        return arrival + "\n\n" + get_world_text(telegram_id)
    location_key = get_player_location_key(telegram_id)
    routes = get_available_routes(location_key)
    text = (
        "🗺 Мир Элариона\n\n"
        f"📍 Сейчас:\n{format_location_name(location_key)}\n\n"
        "Доступные дороги:\n"
    )
    if not routes:
        text += "Поблизости нет открытых маршрутов."
    else:
        for route in routes:
            travel_seconds = calculate_travel_seconds(route["distance"], get_player_mount_speed_bonus(telegram_id))
            text += f"• {format_location_name(route['to_key'])} — {route['distance']} верст, {format_seconds(travel_seconds)}\n"
    text += "\nВыбери локацию кнопкой, чтобы отправиться в путь."
    return text.strip()


def get_location_text(telegram_id):
    if not get_character(telegram_id):
        return "❌ Сначала создай персонажа."
    status = get_player_travel_status(telegram_id)
    if status and status["is_traveling"] and not status["arrived"]:
        return get_travel_status_text(telegram_id)
    if status and status["arrived"]:
        finish_player_travel(telegram_id)
    location_key = get_player_location_key(telegram_id)
    data = WORLD_LOCATIONS.get(location_key, WORLD_LOCATIONS[START_LOCATION_KEY])
    owner = "Нет"
    capturable = "Да" if data.get("capturable") else "Нет"
    safe = "Да" if data.get("safe_zone") else "Нет"
    monsters = LOCATION_MONSTERS.get(location_key, [])
    monster_text = "Нет монстров" if not monsters else ", ".join(m["name"] for m in monsters[:3])
    return (
        f"{format_location_name(location_key)}\n\n"
        f"Рекомендуемый уровень: {data['level_range']}\n"
        f"Безопасная зона: {safe}\n"
        f"Территория кланов: {capturable}\n"
        f"Владелец: {owner}\n\n"
        f"Описание:\n{data['description']}\n\n"
        f"Монстры:\n{monster_text}\n\n"
        "Команды:\n"
        "⚔ Охота\n"
        "🗺 Мир"
    )


def start_travel_to_location(telegram_id, destination_text):
    if not get_character(telegram_id):
        return False, "❌ Сначала создай персонажа."
    status = get_player_travel_status(telegram_id)
    if status and status["is_traveling"]:
        if status["arrived"]:
            finish_player_travel(telegram_id)
        else:
            return False, get_travel_status_text(telegram_id)
    current = get_player_location_key(telegram_id)
    destination = find_location_by_button(destination_text)
    if not destination:
        return False, "❌ Локация не найдена. Открой 🗺 Мир и выбери доступный маршрут."
    if destination == current:
        return False, "📍 Ты уже находишься в этой локации."
    route = None
    for r in get_available_routes(current):
        if r["to_key"] == destination:
            route = r
            break
    if not route:
        return False, "❌ Из текущей локации нет прямой дороги туда. Открой 🗺 Мир и выбери доступный маршрут."
    distance = int(route["distance"])
    speed_bonus = get_player_mount_speed_bonus(telegram_id)
    travel_seconds = calculate_travel_seconds(distance, speed_bonus)
    now_ts = int(time.time())
    arrival_ts = now_ts + travel_seconds
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE characters
    SET travel_from = ?, travel_to = ?, travel_started_ts = ?, travel_arrival_ts = ?
    WHERE telegram_id = ?
    """, (current, destination, now_ts, arrival_ts, telegram_id))
    conn.commit()
    conn.close()
    mount_text = f"\n🐎 Бонус скорости: +{speed_bonus}%" if speed_bonus else ""
    return True, (
        "🚶 Путешествие началось\n\n"
        f"Откуда:\n{format_location_name(current)}\n\n"
        f"Куда:\n{format_location_name(destination)}\n\n"
        f"Расстояние: {distance} верст\n"
        f"Время в пути: {format_seconds(travel_seconds)}"
        f"{mount_text}\n\n"
        "Во время путешествия нельзя выполнять игровые действия.\n"
        "Кнопка отмены вернёт тебя в прошлую локацию."
    )


def get_current_location_monsters(telegram_id):
    status = get_player_travel_status(telegram_id)
    if status and status["is_traveling"] and not status["arrived"]:
        return []
    if status and status["arrived"]:
        finish_player_travel(telegram_id)
    return LOCATION_MONSTERS.get(get_player_location_key(telegram_id), [])
