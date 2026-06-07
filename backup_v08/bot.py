import asyncio
import random
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

TOKEN = "8891908874:AAFrj630cnaNUjCRT9sOccYYia7NQN-K-js"

bot = Bot(token=TOKEN)
dp = Dispatcher()


def init_db():
    conn = sqlite3.connect("game.db")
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
        leather INTEGER DEFAULT 0
    )
    """)

    character_columns = {
        "wood": "INTEGER DEFAULT 0",
        "stone": "INTEGER DEFAULT 0",
        "iron": "INTEGER DEFAULT 0",
        "herbs": "INTEGER DEFAULT 0",
        "leather": "INTEGER DEFAULT 0",
        "current_health": "INTEGER DEFAULT 150"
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

    equipped INTEGER DEFAULT 0
)
""")
   
    item_columns = {
    "slot": "TEXT DEFAULT 'none'",
    "health": "INTEGER DEFAULT 0",
    "equipped": "INTEGER DEFAULT 0",

    "item_level": "INTEGER DEFAULT 1",
    "sell_price": "INTEGER DEFAULT 0",
    "obtained_date": "TEXT DEFAULT ''"
}
    for column, column_type in item_columns.items():
        try:
            cursor.execute(f"ALTER TABLE inventory_items ADD COLUMN {column} {column_type}")
        except sqlite3.OperationalError:
            pass

    cursor.execute("""
    UPDATE inventory_items
    SET slot = CASE
        WHEN item_type = 'Оружие' THEN 'weapon'
        WHEN item_name LIKE '%шлем%' OR item_name LIKE '%Шлем%' THEN 'helmet'
        WHEN item_type = 'Броня' THEN 'armor'
        ELSE 'none'
    END
    WHERE slot IS NULL OR slot = 'none'
    """)

    conn.commit()
    conn.close()


def get_character(telegram_id):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT name, race, combat_school, level, experience, gold,
           strength, stamina, agility, mastery, current_health,
           wood, stone, iron, herbs, leather
    FROM characters
    WHERE telegram_id = ?
    """, (telegram_id,))

    character = cursor.fetchone()
    conn.close()
    return character


def create_character(telegram_id, name, race):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO characters (
        telegram_id, name, race, combat_school, current_health
    ) VALUES (?, ?, ?, ?, ?)
    """, (telegram_id, name, race, "Отсутствует", 150))

    conn.commit()
    conn.close()


def update_health(telegram_id, health):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE characters
    SET current_health = ?
    WHERE telegram_id = ?
    """, (health, telegram_id))

    conn.commit()
    conn.close()


def spend_gold_and_heal(telegram_id, max_health):
    char = get_character(telegram_id)
    if not char:
        return "Сначала создай персонажа."

    gold = char[5]
    current_health = char[10]

    if current_health >= max_health:
        return "❤️ У тебя уже полное здоровье."

    missing_health = max_health - current_health
    cost = missing_health

    if gold < cost:
        return (
            f"Недостаточно золота.\n\n"
            f"Нужно: {cost}\n"
            f"У тебя: {gold}"
        )

    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE characters
    SET gold = gold - ?, current_health = ?
    WHERE telegram_id = ?
    """, (cost, max_health, telegram_id))

    conn.commit()
    conn.close()

    return f"❤️ Ты полностью восстановил здоровье за {cost} золота."


def add_item(telegram_id, item):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO inventory_items (
        telegram_id, item_name, item_type, rarity, slot, attack, defense, health, equipped
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)
    """, (
        telegram_id,
        item["name"],
        item["type"],
        item["rarity"],
        item["slot"],
        item.get("attack", 0),
        item.get("defense", 0),
        item.get("health", 0)
    ))

    conn.commit()
    conn.close()


def get_inventory(telegram_id):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, item_name, item_type, rarity, slot, attack, defense, health, equipped
    FROM inventory_items
    WHERE telegram_id = ?
    ORDER BY id DESC
    """, (telegram_id,))

    items = cursor.fetchall()
    conn.close()
    return items


def get_item_by_id(telegram_id, item_id):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, item_name, item_type, rarity, slot, attack, defense, health, equipped
    FROM inventory_items
    WHERE telegram_id = ? AND id = ?
    """, (telegram_id, item_id))

    item = cursor.fetchone()
    conn.close()
    return item


def equip_item(telegram_id, item_id):
    item = get_item_by_id(telegram_id, item_id)

    if not item:
        return False, "Предмет не найден."

    item_id, name, item_type, rarity, slot, attack, defense, health, equipped = item

    if slot == "none":
        return False, "Этот предмет нельзя экипировать."

    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE inventory_items
    SET equipped = 0
    WHERE telegram_id = ? AND slot = ?
    """, (telegram_id, slot))

    cursor.execute("""
    UPDATE inventory_items
    SET equipped = 1
    WHERE telegram_id = ? AND id = ?
    """, (telegram_id, item_id))

    conn.commit()
    conn.close()

    return True, f"✅ Экипировано: {name}"


def unequip_slot(telegram_id, slot):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE inventory_items
    SET equipped = 0
    WHERE telegram_id = ? AND slot = ?
    """, (telegram_id, slot))

    conn.commit()
    conn.close()


def get_equipped_items(telegram_id):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT item_name, slot, attack, defense, health
    FROM inventory_items
    WHERE telegram_id = ? AND equipped = 1
    """, (telegram_id,))

    items = cursor.fetchall()
    conn.close()
    return items


def get_equipment_bonuses(telegram_id):
    items = get_equipped_items(telegram_id)

    attack = 0
    defense = 0
    health = 0

    for item in items:
        attack += item[2]
        defense += item[3]
        health += item[4]

    return attack, defense, health


def get_total_stats(telegram_id):
    char = get_character(telegram_id)

    if not char:
        return None

    strength = char[6]
    stamina = char[7]
    agility = char[8]
    mastery = char[9]

    bonus_attack, bonus_defense, bonus_health = get_equipment_bonuses(telegram_id)

    total_attack = strength + bonus_attack
    total_defense = stamina + bonus_defense
    max_health = 100 + stamina * 10 + bonus_health

    return {
        "attack": total_attack,
        "defense": total_defense,
        "max_health": max_health,
        "agility": agility,
        "mastery": mastery,
        "bonus_attack": bonus_attack,
        "bonus_defense": bonus_defense,
        "bonus_health": bonus_health
    }


def xp_to_next_level(level):
    return int(100 * (level ** 1.5))


def add_hunt_rewards(telegram_id, xp_reward, gold_reward, resource_key, resource_amount):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT level, experience, gold
    FROM characters
    WHERE telegram_id = ?
    """, (telegram_id,))

    level, experience, gold = cursor.fetchone()

    experience += xp_reward
    gold += gold_reward

    leveled_up = False

    while experience >= xp_to_next_level(level):
        experience -= xp_to_next_level(level)
        level += 1
        leveled_up = True

    cursor.execute(f"""
    UPDATE characters
    SET level = ?, experience = ?, gold = ?, {resource_key} = {resource_key} + ?
    WHERE telegram_id = ?
    """, (level, experience, gold, resource_amount, telegram_id))

    conn.commit()
    conn.close()

    return level, experience, gold, leveled_up


main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👤 Персонаж"), KeyboardButton(text="🗺 Мир")],
        [KeyboardButton(text="⚔ Битва"), KeyboardButton(text="⚒ Ремесло")],
        [KeyboardButton(text="🏪 Рынок"), KeyboardButton(text="🏠 Дом")],
        [KeyboardButton(text="🏰 Клан"), KeyboardButton(text="📜 Меню")],
    ],
    resize_keyboard=True
)

character_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎒 Инвентарь"), KeyboardButton(text="🧍 Экипировка")],
        [KeyboardButton(text="❤️ Лечение")],
        [KeyboardButton(text="⬅️ Назад")]
    ],
    resize_keyboard=True
)

inventory_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎒 Инвентарь")],
        [KeyboardButton(text="🧍 Экипировка")],
        [KeyboardButton(text="⬅️ Назад")]
    ],
    resize_keyboard=True
)

race_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Люди"), KeyboardButton(text="Эльфы")],
        [KeyboardButton(text="Гномы"), KeyboardButton(text="Орки")],
    ],
    resize_keyboard=True
)

battle_region_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🌲 Лесной Союз")],
        [KeyboardButton(text="⛰ Железные Горы")],
        [KeyboardButton(text="🌾 Равнины Королей")],
        [KeyboardButton(text="⬅️ Назад")],
    ],
    resize_keyboard=True
)

unequip_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Снять оружие"), KeyboardButton(text="Снять шлем")],
        [KeyboardButton(text="Снять броню"), KeyboardButton(text="Снять перчатки")],
        [KeyboardButton(text="Снять сапоги"), KeyboardButton(text="Снять амулет")],
        [KeyboardButton(text="Снять кольцо")],
        [KeyboardButton(text="⬅️ Назад")]
    ],
    resize_keyboard=True
)


creation_stage = {}

slot_names = {
    "weapon": "Оружие",
    "helmet": "Шлем",
    "armor": "Броня",
    "gloves": "Перчатки",
    "boots": "Сапоги",
    "amulet": "Амулет",
    "ring": "Кольцо",
    "none": "Нет слота"
}

resource_names = {
    "wood": "🪵 Древесина",
    "stone": "🪨 Камень",
    "iron": "⛓ Железная руда",
    "herbs": "🌿 Травы",
    "leather": "🧵 Кожа",
}

possible_items = [
    {"name": "🗡 Ржавый меч", "type": "Оружие", "rarity": "Обычный", "slot": "weapon", "attack": 2, "defense": 0, "health": 0},
    {"name": "🪓 Старый топор", "type": "Оружие", "rarity": "Обычный", "slot": "weapon", "attack": 3, "defense": 0, "health": 0},
    {"name": "🏹 Охотничий лук", "type": "Оружие", "rarity": "Обычный", "slot": "weapon", "attack": 3, "defense": 0, "health": 0},
    {"name": "🛡 Кожаная броня", "type": "Броня", "rarity": "Обычный", "slot": "armor", "attack": 0, "defense": 2, "health": 5},
    {"name": "⛑ Железный шлем", "type": "Броня", "rarity": "Необычный", "slot": "helmet", "attack": 0, "defense": 3, "health": 0},
    {"name": "🧤 Перчатки следопыта", "type": "Броня", "rarity": "Обычный", "slot": "gloves", "attack": 1, "defense": 1, "health": 0},
    {"name": "🥾 Сапоги странника", "type": "Броня", "rarity": "Обычный", "slot": "boots", "attack": 0, "defense": 1, "health": 3},
    {"name": "📿 Медный амулет", "type": "Украшение", "rarity": "Необычный", "slot": "amulet", "attack": 1, "defense": 1, "health": 5},
    {"name": "💍 Простое кольцо", "type": "Украшение", "rarity": "Обычный", "slot": "ring", "attack": 0, "defense": 0, "health": 10},
]

regions = {
    "🌲 Лесной Союз": [
        {
            "name": "🐺 Волк",
            "hp": 45,
            "attack": 8,
            "defense": 2,
            "xp": 25,
            "gold": 10,
            "resources": [("leather", 1, 3), ("wood", 1, 2), ("herbs", 1, 2)]
        },
        {
            "name": "🕷 Лесной паук",
            "hp": 35,
            "attack": 7,
            "defense": 1,
            "xp": 20,
            "gold": 8,
            "resources": [("herbs", 1, 3), ("wood", 1, 2)]
        },
        {
            "name": "🦊 Дикая лиса",
            "hp": 30,
            "attack": 6,
            "defense": 1,
            "xp": 15,
            "gold": 6,
            "resources": [("leather", 1, 2), ("herbs", 1, 1)]
        },
    ],
    "⛰ Железные Горы": [
        {
            "name": "🦇 Пещерная летучая мышь",
            "hp": 50,
            "attack": 9,
            "defense": 3,
            "xp": 30,
            "gold": 12,
            "resources": [("stone", 1, 3), ("iron", 1, 1)]
        },
        {
            "name": "🧌 Горный гоблин",
            "hp": 70,
            "attack": 12,
            "defense": 4,
            "xp": 40,
            "gold": 18,
            "resources": [("iron", 1, 3), ("stone", 1, 2)]
        },
        {
            "name": "🐗 Каменный кабан",
            "hp": 65,
            "attack": 11,
            "defense": 5,
            "xp": 35,
            "gold": 15,
            "resources": [("stone", 2, 4), ("leather", 1, 2)]
        },
    ],
    "🌾 Равнины Королей": [
        {
            "name": "🦌 Дикий олень",
            "hp": 35,
            "attack": 6,
            "defense": 1,
            "xp": 18,
            "gold": 7,
            "resources": [("leather", 1, 3), ("herbs", 1, 2)]
        },
        {
            "name": "🧟 Разбойник",
            "hp": 60,
            "attack": 11,
            "defense": 3,
            "xp": 35,
            "gold": 15,
            "resources": [("iron", 1, 1), ("wood", 1, 2)]
        },
        {
            "name": "🐺 Степной волк",
            "hp": 48,
            "attack": 9,
            "defense": 2,
            "xp": 28,
            "gold": 11,
            "resources": [("leather", 1, 3)]
        },
    ],
}


def simulate_battle(telegram_id, monster):
    char = get_character(telegram_id)
    stats = get_total_stats(telegram_id)

    current_health = char[10]
    player_hp = current_health
    monster_hp = monster["hp"]

    player_attack = stats["attack"]
    player_defense = stats["defense"]
    player_agility = stats["agility"]
    player_mastery = stats["mastery"]

    battle_log = []
    rounds = 0

    while player_hp > 0 and monster_hp > 0 and rounds < 20:
        rounds += 1

        dodge_chance = min(25, player_agility * 2)
        crit_chance = min(25, player_mastery * 2)

        player_damage = player_attack + random.randint(1, 6) - monster["defense"]
        player_damage = max(1, player_damage)

        is_crit = random.randint(1, 100) <= crit_chance
        if is_crit:
            player_damage *= 2

        monster_hp -= player_damage

        if is_crit:
            battle_log.append(f"Раунд {rounds}: ты наносишь критический удар на {player_damage} урона.")
        else:
            battle_log.append(f"Раунд {rounds}: ты наносишь {player_damage} урона.")

        if monster_hp <= 0:
            break

        is_dodge = random.randint(1, 100) <= dodge_chance

        if is_dodge:
            battle_log.append(f"Раунд {rounds}: ты уклонился от атаки.")
            continue

        monster_damage = monster["attack"] + random.randint(1, 5) - player_defense
        monster_damage = max(1, monster_damage)

        player_hp -= monster_damage
        battle_log.append(f"Раунд {rounds}: враг наносит тебе {monster_damage} урона.")

    if player_hp <= 0:
        player_hp = 1
        update_health(telegram_id, player_hp)
        return False, player_hp, battle_log

    update_health(telegram_id, player_hp)
    return True, player_hp, battle_log


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Добро пожаловать в Эларион!\n\n"
        "Твоя история начинается здесь.",
        reply_markup=main_menu
    )


@dp.message(F.text == "👤 Персонаж")
async def character(message: Message):
    char = get_character(message.from_user.id)

    if char:
        (
            name, race, school, level, exp, gold,
            strength, stamina, agility, mastery, current_health,
            wood, stone, iron, herbs, leather
        ) = char

        stats = get_total_stats(message.from_user.id)

        if current_health > stats["max_health"]:
            current_health = stats["max_health"]
            update_health(message.from_user.id, current_health)

        await message.answer(
            f"👤 Персонаж\n\n"
            f"Имя: {name}\n"
            f"Раса: {race}\n"
            f"Боевая школа: {school}\n\n"
            f"Уровень: {level}\n"
            f"Опыт: {exp}/{xp_to_next_level(level)}\n"
            f"Золото: {gold}\n\n"
            f"Характеристики:\n"
            f"Сила: {strength}\n"
            f"Стойкость: {stamina}\n"
            f"Ловкость: {agility}\n"
            f"Мастерство: {mastery}\n\n"
            f"Боевые параметры:\n"
            f"⚔ Атака: {stats['attack']} (+{stats['bonus_attack']})\n"
            f"🛡 Защита: {stats['defense']} (+{stats['bonus_defense']})\n"
            f"❤️ Здоровье: {current_health}/{stats['max_health']} (+{stats['bonus_health']})",
            reply_markup=character_menu
        )
    else:
        creation_stage[message.from_user.id] = {"stage": "name"}
        await message.answer("У тебя ещё нет персонажа.\n\nВведи имя своего героя:")


@dp.message(F.text == "❤️ Лечение")
async def heal(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа в разделе 👤 Персонаж.")
        return

    stats = get_total_stats(message.from_user.id)
    result = spend_gold_and_heal(message.from_user.id, stats["max_health"])
    await message.answer(result, reply_markup=character_menu)


@dp.message(F.text == "🎒 Инвентарь")
async def inventory(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа в разделе 👤 Персонаж.")
        return

    items = get_inventory(message.from_user.id)

    if not items:
        await message.answer(
            "🎒 Инвентарь\n\n"
            "У тебя пока нет предметов.\n\n"
            "Добывай предметы в ⚔ Битва.",
            reply_markup=inventory_menu
        )
        return

    text = "🎒 Инвентарь\n\n"

    for item in items:
        item_id, name, item_type, rarity, slot, attack, defense, health, equipped = item
        status = "✅ Надето" if equipped == 1 else "🎒 В сумке"

        text += (
            f"ID: {item_id}\n"
            f"{name}\n"
            f"Тип: {item_type}\n"
            f"Редкость: {rarity}\n"
            f"Слот: {slot_names.get(slot, slot)}\n"
            f"Атака: +{attack}\n"
            f"Защита: +{defense}\n"
            f"Здоровье: +{health}\n"
            f"Статус: {status}\n\n"
        )

    text += (
        "Чтобы надеть предмет, напиши:\n"
        "надеть ID\n\n"
        "Пример:\n"
        "надеть 3"
    )

    await message.answer(text, reply_markup=inventory_menu)


@dp.message(F.text == "🧍 Экипировка")
async def equipment(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа в разделе 👤 Персонаж.")
        return

    equipped_items = get_equipped_items(message.from_user.id)

    equipped_by_slot = {
        "weapon": "Пусто",
        "helmet": "Пусто",
        "armor": "Пусто",
        "gloves": "Пусто",
        "boots": "Пусто",
        "amulet": "Пусто",
        "ring": "Пусто",
    }

    for name, slot, attack, defense, health in equipped_items:
        equipped_by_slot[slot] = f"{name} | ⚔ +{attack}, 🛡 +{defense}, ❤️ +{health}"

    bonus_attack, bonus_defense, bonus_health = get_equipment_bonuses(message.from_user.id)

    await message.answer(
        "🧍 Экипировка персонажа\n\n"
        f"Оружие: {equipped_by_slot['weapon']}\n"
        f"Шлем: {equipped_by_slot['helmet']}\n"
        f"Броня: {equipped_by_slot['armor']}\n"
        f"Перчатки: {equipped_by_slot['gloves']}\n"
        f"Сапоги: {equipped_by_slot['boots']}\n"
        f"Амулет: {equipped_by_slot['amulet']}\n"
        f"Кольцо: {equipped_by_slot['ring']}\n\n"
        f"Бонусы экипировки:\n"
        f"⚔ Атака: +{bonus_attack}\n"
        f"🛡 Защита: +{bonus_defense}\n"
        f"❤️ Здоровье: +{bonus_health}",
        reply_markup=unequip_menu
    )


@dp.message(F.text.startswith("надеть "))
async def equip_command(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа в разделе 👤 Персонаж.")
        return

    parts = message.text.split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: надеть 3")
        return

    item_id = int(parts[1])
    success, text = equip_item(message.from_user.id, item_id)

    await message.answer(text, reply_markup=inventory_menu)


@dp.message(F.text.in_([
    "Снять оружие", "Снять шлем", "Снять броню", "Снять перчатки",
    "Снять сапоги", "Снять амулет", "Снять кольцо"
]))
async def unequip_command(message: Message):
    slot_map = {
        "Снять оружие": "weapon",
        "Снять шлем": "helmet",
        "Снять броню": "armor",
        "Снять перчатки": "gloves",
        "Снять сапоги": "boots",
        "Снять амулет": "amulet",
        "Снять кольцо": "ring",
    }

    slot = slot_map[message.text]
    unequip_slot(message.from_user.id, slot)

    await message.answer("✅ Предмет снят.", reply_markup=character_menu)


@dp.message(F.text == "🗺 Мир")
async def world(message: Message):
    await message.answer(
        "🗺 Мир Элариона\n\n"
        "Доступные регионы:\n\n"
        "🏛 Центральные Земли — безопасная стартовая зона.\n"
        "🌲 Лесной Союз — древесина, травы и кожа.\n"
        "⛰ Железные Горы — камень и железная руда.\n"
        "🌾 Равнины Королей — кожа, травы и первые земли для домов."
    )


@dp.message(F.text == "⚔ Битва")
async def battle(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа в разделе 👤 Персонаж.")
        return

    await message.answer("⚔ Выбери регион для охоты:", reply_markup=battle_region_menu)


@dp.message(F.text.in_(["🌲 Лесной Союз", "⛰ Железные Горы", "🌾 Равнины Королей"]))
async def hunt_region(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа в разделе 👤 Персонаж.")
        return

    char = get_character(message.from_user.id)
    current_health = char[10]
    stats = get_total_stats(message.from_user.id)

    if current_health <= 1:
        await message.answer(
            "❤️ Ты слишком ранен для боя.\n\n"
            "Открой 👤 Персонаж и нажми ❤️ Лечение.",
            reply_markup=character_menu
        )
        return

    region_name = message.text
    monster = random.choice(regions[region_name])

    victory, remaining_hp, battle_log = simulate_battle(message.from_user.id, monster)

    short_log = "\n".join(battle_log[:8])
    if len(battle_log) > 8:
        short_log += "\n..."

    if not victory:
        await message.answer(
            f"💀 Поражение!\n\n"
            f"Регион: {region_name}\n"
            f"Противник: {monster['name']}\n\n"
            f"{short_log}\n\n"
            f"Ты выжил, но остался с 1 здоровьем.\n"
            f"Награда не получена.\n\n"
            f"Совет: надень экипировку или восстанови здоровье.",
            reply_markup=battle_region_menu
        )
        return

    resource_key, min_amount, max_amount = random.choice(monster["resources"])
    resource_amount = random.randint(min_amount, max_amount)

    level, exp, gold, leveled_up = add_hunt_rewards(
        message.from_user.id,
        monster["xp"],
        monster["gold"],
        resource_key,
        resource_amount
    )

    item_text = ""
    if random.randint(1, 100) <= 30:
        item = random.choice(possible_items)
        add_item(message.from_user.id, item)
        item_text = (
            f"\n\n🎁 Найден предмет:\n"
            f"{item['name']}\n"
            f"Тип: {item['type']}\n"
            f"Редкость: {item['rarity']}\n"
            f"Слот: {slot_names[item['slot']]}\n"
            f"Атака: +{item['attack']}\n"
            f"Защита: +{item['defense']}\n"
            f"Здоровье: +{item['health']}"
        )

    text = (
        f"⚔ Победа!\n\n"
        f"Регион: {region_name}\n"
        f"Противник: {monster['name']}\n\n"
        f"{short_log}\n\n"
        f"❤️ Здоровье после боя: {remaining_hp}/{stats['max_health']}\n\n"
        f"Получено опыта: +{monster['xp']}\n"
        f"Получено золота: +{monster['gold']}\n"
        f"Добыто: {resource_names[resource_key]} x{resource_amount}\n\n"
        f"Текущий уровень: {level}\n"
        f"Опыт: {exp}/{xp_to_next_level(level)}\n"
        f"Золото: {gold}"
        f"{item_text}"
    )

    if leveled_up:
        text += "\n\n🎉 Новый уровень!"

    await message.answer(text, reply_markup=battle_region_menu)


@dp.message(F.text == "⚒ Ремесло")
async def craft(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        await message.answer("Сначала создай персонажа в разделе 👤 Персонаж.")
        return

    (
        name, race, school, level, exp, gold,
        strength, stamina, agility, mastery, current_health,
        wood, stone, iron, herbs, leather
    ) = char

    await message.answer(
        "⚒ Ремесло и ресурсы\n\n"
        f"🪵 Древесина: {wood}\n"
        f"🪨 Камень: {stone}\n"
        f"⛓ Железная руда: {iron}\n"
        f"🌿 Травы: {herbs}\n"
        f"🧵 Кожа: {leather}\n\n"
        "Крафт предметов будет добавлен позже."
    )


@dp.message(F.text == "🏪 Рынок")
async def market(message: Message):
    await message.answer(
        "🏪 Рынок\n\n"
        "Сейчас рынок ещё закрыт.\n\n"
        "В будущих версиях здесь можно будет продавать предметы, покупать ресурсы и создавать контракты."
    )


@dp.message(F.text == "🏠 Дом")
async def house(message: Message):
    await message.answer(
        "🏠 Дом\n\n"
        "У тебя пока нет участка.\n\n"
        "Система участков и домов будет добавлена позже."
    )


@dp.message(F.text == "🏰 Клан")
async def clan(message: Message):
    await message.answer(
        "🏰 Клан\n\n"
        "Ты пока не состоишь в клане.\n\n"
        "Кланы, замки и территории будут добавлены позже."
    )


@dp.message(F.text == "📜 Меню")
async def menu(message: Message):
    await message.answer("📜 Главное меню открыто.", reply_markup=main_menu)


@dp.message(F.text == "⬅️ Назад")
async def back_to_menu(message: Message):
    await message.answer("Главное меню открыто.", reply_markup=main_menu)


@dp.message()
async def text_handler(message: Message):
    user_id = message.from_user.id

    if user_id not in creation_stage:
        await message.answer("Выбери действие в меню.", reply_markup=main_menu)
        return

    stage_data = creation_stage[user_id]

    if stage_data["stage"] == "name":
        stage_data["name"] = message.text
        stage_data["stage"] = "race"
        await message.answer("Выбери расу персонажа:", reply_markup=race_menu)
        return

    if stage_data["stage"] == "race":
        if message.text not in ["Люди", "Эльфы", "Гномы", "Орки"]:
            await message.answer("Выбери расу кнопкой.")
            return

        stage_data["race"] = message.text

        create_character(
            telegram_id=user_id,
            name=stage_data["name"],
            race=stage_data["race"]
        )

        del creation_stage[user_id]

        await message.answer(
            "🎉 Персонаж создан!\n\n"
            f"Имя: {stage_data['name']}\n"
            f"Раса: {stage_data['race']}\n"
            f"Боевая школа: Отсутствует\n\n"
            "Теперь ты можешь отправиться в ⚔ Битва.",
            reply_markup=main_menu
        )


async def main():
    init_db()
    print("MMORPG v0.08 запущена")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())