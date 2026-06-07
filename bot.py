
import asyncio
import random
import sqlite3
import os

from aiogram import Bot, Dispatcher, F, BaseMiddleware
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, FSInputFile

from config import TOKEN, GAME_NAME
from database import (
    init_db,
    get_character,
    create_character,
    get_inventory,
    add_item,
    equip_item,
    unequip_item,
    sell_item,
    get_item,
    get_equipped_items,
    update_health,
    spend_resources,
    enhance_item,
    get_enhance_preview,
    get_dominance_runes,
    get_house,
    buy_house,
    upgrade_house,
    get_house_health_bonus,
    get_house_storage_items,
    get_house_storage_count,
    move_item_to_house_storage,
    move_item_from_house_storage,
    get_land,
    buy_land,
    get_land_status_text,
    collect_land_resources,
    upgrade_land,
    get_production_status_text,
    produce_material,
    drink_health_potion,
    get_market_text,
    create_resource_lot,
    create_item_lot,
    buy_market_lot,
    get_clan_text,
    get_clan_list_text,
    create_clan,
    apply_to_clan,
    get_clan_applications_text,
    accept_clan_application,
    reject_clan_application,
    donate_clan_gold,
    withdraw_clan_gold,
    leave_clan,
    kick_clan_member,
    set_clan_role,
    transfer_clan_leadership,
    set_clan_announcement,
    get_clan_members_text,
    get_clan_logs_text,
    get_clan_help_text,
    record_monster_kill,
    record_player_activity,
    get_player_profile_text,
    get_top_players_text,
    get_top_hunters_text,
    get_top_gold_text,
    get_top_clans_text,
    get_clan_castle_text,
    get_castle_construction_text,
    get_castle_bonuses_text,
    get_castle_history_text,
    contribute_to_castle,
    upgrade_clan_castle,
    get_player_castle_bonuses,
    admin_add_player_note,
    admin_remove_player_note,
    admin_get_player_notes_text,
    get_clan_storage_text,
    deposit_to_clan_storage,
    withdraw_from_clan_storage,
    get_clan_storage_history_text,
    get_clan_storage_contributors_text,
    WORLD_LOCATION_BUTTONS,
    get_world_text,
    get_location_text,
    get_available_routes_for_player,
    start_travel_to_location,
    get_player_travel_status,
    get_travel_status_text,
    cancel_player_travel,
    finish_player_travel,
    get_current_location_monsters,
    get_player_location_key,
    format_location_name,
)
from game_data import generate_item


bot = Bot(token=TOKEN)
dp = Dispatcher()
creation_stage = {}
MAP_IMAGE_PATH = "elarion_map.png"

# =========================
# АДМИН-ДОСТУП
# =========================
# 1) Запусти бота.
# 2) Напиши боту команду: /admin_id
# 3) Скопируй свой Telegram ID и вставь его вместо 0 ниже.
# Пример: ADMIN_IDS = {123456789}
# Можно добавить несколько админов: ADMIN_IDS = {123456789, 987654321}
ADMIN_IDS = {0}


def is_admin(telegram_id):
    return int(telegram_id) in ADMIN_IDS


def admin_get_character_by_id(telegram_id):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()
    cursor.execute("SELECT telegram_id, name, level, gold FROM characters WHERE telegram_id = ?", (telegram_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def admin_add_gold_to_player(telegram_id, amount):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, gold FROM characters WHERE telegram_id = ?", (telegram_id,))
    result = cursor.fetchone()
    if not result:
        conn.close()
        return False, "❌ Персонаж с таким Telegram ID не найден."

    cursor.execute("UPDATE characters SET gold = gold + ? WHERE telegram_id = ?", (amount, telegram_id))
    cursor.execute("SELECT name, gold FROM characters WHERE telegram_id = ?", (telegram_id,))
    name, new_gold = cursor.fetchone()
    conn.commit()
    conn.close()
    return True, f"✅ Золото добавлено.\n\nИгрок: {name}\nTelegram ID: {telegram_id}\n💰 Добавлено: {amount}\n💰 Теперь золота: {new_gold}"


def admin_add_levels_to_player(telegram_id, amount):
    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, level FROM characters WHERE telegram_id = ?", (telegram_id,))
    result = cursor.fetchone()
    if not result:
        conn.close()
        return False, "❌ Персонаж с таким Telegram ID не найден."

    cursor.execute("UPDATE characters SET level = level + ? WHERE telegram_id = ?", (amount, telegram_id))
    cursor.execute("SELECT name, level FROM characters WHERE telegram_id = ?", (telegram_id,))
    name, new_level = cursor.fetchone()
    conn.commit()
    conn.close()
    return True, f"✅ Уровни добавлены.\n\nИгрок: {name}\nTelegram ID: {telegram_id}\n⭐ Добавлено уровней: {amount}\n⭐ Теперь уровень: {new_level}"


main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🗺 Мир"), KeyboardButton(text="⚔ Битва")],
        [KeyboardButton(text="⚒ Ремесло"), KeyboardButton(text="🏪 Рынок")],
        [KeyboardButton(text="🏠 Дом"), KeyboardButton(text="🏰 Клан")],
        [KeyboardButton(text="👤 Персонаж"), KeyboardButton(text="📜 Меню")],
    ],
    resize_keyboard=True
)

character_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎒 Инвентарь"), KeyboardButton(text="🧍 Экипировка")],
        [KeyboardButton(text="📊 Характеристики"), KeyboardButton(text="👤 Профиль")],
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

battle_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🌲 Лесной Союз")],
        [KeyboardButton(text="⛰ Железные Горы")],
        [KeyboardButton(text="🌾 Равнины Королей")],
        [KeyboardButton(text="⬅️ Назад")]
    ],
    resize_keyboard=True
)

house_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏞 Участок"), KeyboardButton(text="⛏ Собрать ресурсы")],
        [KeyboardButton(text="📦 Склад дома"), KeyboardButton(text="⚒ Производство")],
        [KeyboardButton(text="⬆️ Улучшить дом")],
        [KeyboardButton(text="⬅️ Назад")]
    ],
    resize_keyboard=True
)

clan_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👥 Состав"), KeyboardButton(text="📨 Заявки")],
        [KeyboardButton(text="🏦 Казна"), KeyboardButton(text="📢 Объявления")],
        [KeyboardButton(text="📜 История"), KeyboardButton(text="🏆 Рейтинг")],
        [KeyboardButton(text="🏰 Замок")],
        [KeyboardButton(text="⬅️ Назад")]
    ],
    resize_keyboard=True
)

service_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👤 Профиль"), KeyboardButton(text="🏆 Рейтинги")],
        [KeyboardButton(text="📜 Заметки Древних"), KeyboardButton(text="❓ Помощь")],
        [KeyboardButton(text="⬅️ Назад")],
    ],
    resize_keyboard=True
)


castle_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏗 Строительство"), KeyboardButton(text="📊 Бонусы замка")],
        [KeyboardButton(text="📦 Склад клана"), KeyboardButton(text="📜 История замка")],
        [KeyboardButton(text="⬅️ Назад")]
    ],
    resize_keyboard=True
)

ratings_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏆 Герои мира"), KeyboardButton(text="⚔ Охотники")],
        [KeyboardButton(text="💰 Богачи"), KeyboardButton(text="🏰 Топ кланов")],
        [KeyboardButton(text="⬅️ Назад")],
    ],
    resize_keyboard=True
)

location_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="⚔ Охота"), KeyboardButton(text="👥 Игроки рядом")],
        [KeyboardButton(text="🏰 Владение"), KeyboardButton(text="📜 История локации")],
        [KeyboardButton(text="🗺 Мир"), KeyboardButton(text="🔎 Исследовать")],
        [KeyboardButton(text="⬅️ Назад")],
    ],
    resize_keyboard=True
)

travel_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🗺 Мир")],
        [KeyboardButton(text="❌ Отменить путь")],
    ],
    resize_keyboard=True
)


def make_world_menu(telegram_id):
    routes = get_available_routes_for_player(telegram_id)
    keyboard = []
    row = []
    for route in routes:
        row.append(KeyboardButton(text=route["button"]))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([KeyboardButton(text="📍 Локация"), KeyboardButton(text="⬅️ Назад")])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


class TravelLockMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if isinstance(event, Message) and event.text:
            text = event.text.strip()
            user_id = event.from_user.id

            if text.startswith("/"):
                return await handler(event, data)

            if not get_character(user_id):
                return await handler(event, data)

            status = get_player_travel_status(user_id)
            if status and status.get("is_traveling"):
                if status.get("arrived"):
                    await event.answer(finish_player_travel(user_id), reply_markup=location_menu)
                    return await handler(event, data)

                allowed = text in ["🗺 Мир", "📍 Локация", "❌ Отменить путь"] or text.lower() == "отменить путь"
                if not allowed:
                    await event.answer(get_travel_status_text(user_id), reply_markup=travel_menu)
                    return

        return await handler(event, data)


dp.message.middleware(TravelLockMiddleware())


regions = {
    "🌲 Лесной Союз": [
        {"name": "🐺 Волк", "hp": 45, "attack": 8, "defense": 2, "xp": 25, "gold": 10, "resource": "leather"},
        {"name": "🕷 Лесной паук", "hp": 35, "attack": 7, "defense": 1, "xp": 20, "gold": 8, "resource": "herbs"},
    ],
    "⛰ Железные Горы": [
        {"name": "🧌 Горный гоблин", "hp": 70, "attack": 12, "defense": 4, "xp": 40, "gold": 18, "resource": "iron"},
        {"name": "🐗 Каменный кабан", "hp": 65, "attack": 11, "defense": 5, "xp": 35, "gold": 15, "resource": "stone"},
    ],
    "🌾 Равнины Королей": [
        {"name": "🦌 Дикий олень", "hp": 35, "attack": 6, "defense": 1, "xp": 18, "gold": 7, "resource": "leather"},
        {"name": "🧟 Разбойник", "hp": 60, "attack": 11, "defense": 3, "xp": 35, "gold": 15, "resource": "wood"},
    ],
}

resource_names = {
    "wood": "🪵 Древесина",
    "stone": "🪨 Камень",
    "iron": "⛓ Железная руда",
    "herbs": "🌿 Травы",
    "leather": "🧵 Кожа",
    "planks": "🪚 Доски",
    "stone_blocks": "🧱 Каменные блоки",
    "iron_ingots": "🔩 Железные слитки",
    "health_potions": "🧪 Зелья здоровья",
}


def xp_to_next_level(level):
    return int(100 * (int(level) ** 1.5))


def enhanced_value(value, enhance_level):
    try:
        value = int(value)
        enhance_level = int(enhance_level)
    except (TypeError, ValueError):
        return 0

    return int(value * (1 + enhance_level * 0.10))


def add_rewards(telegram_id, xp, gold, resource):
    bonuses = get_player_castle_bonuses(telegram_id)
    xp_bonus_percent = int(bonuses.get("xp_bonus", 0))
    gold_bonus_percent = int(bonuses.get("gold_bonus", 0))

    final_xp = int(xp) + int(int(xp) * xp_bonus_percent / 100)
    final_gold = int(gold) + int(int(gold) * gold_bonus_percent / 100)

    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT level, experience, gold
    FROM characters
    WHERE telegram_id = ?
    """, (telegram_id,))

    level, experience, current_gold = cursor.fetchone()

    level = int(level)
    experience = int(experience) + int(final_xp)
    current_gold = int(current_gold) + int(final_gold)
    leveled_up = False

    while experience >= xp_to_next_level(level):
        experience -= xp_to_next_level(level)
        level += 1
        leveled_up = True

    cursor.execute(f"""
    UPDATE characters
    SET level = ?, experience = ?, gold = ?, {resource} = {resource} + 1,
        monsters_killed = COALESCE(monsters_killed, 0) + 1,
        gold_earned = COALESCE(gold_earned, 0) + ?,
        last_online_ts = strftime('%s','now')
    WHERE telegram_id = ?
    """, (level, experience, current_gold, int(final_gold), telegram_id))

    conn.commit()
    conn.close()

    return level, experience, current_gold, leveled_up, final_xp, final_gold, xp_bonus_percent, gold_bonus_percent


def get_total_stats(telegram_id):
    char = get_character(telegram_id)

    strength = int(char[8])
    stamina = int(char[9])
    agility = int(char[10])
    mastery = int(char[11])

    equipped = get_equipped_items(telegram_id)

    bonus_attack = 0
    bonus_defense = 0
    bonus_health = get_house_health_bonus(telegram_id)

    for item in equipped:
        enhance = int(item[6])
        bonus_attack += enhanced_value(item[8], enhance)
        bonus_defense += enhanced_value(item[9], enhance)
        bonus_health += enhanced_value(item[10], enhance)

    return {
        "attack": strength + bonus_attack,
        "defense": stamina + bonus_defense,
        "max_health": 100 + stamina * 10 + bonus_health,
        "agility": agility,
        "mastery": mastery,
        "bonus_attack": bonus_attack,
        "bonus_defense": bonus_defense,
        "bonus_health": bonus_health
    }


def simulate_battle(telegram_id, monster):
    char = get_character(telegram_id)
    stats = get_total_stats(telegram_id)

    player_hp = int(char[12])
    monster_hp = int(monster["hp"])

    log = []
    rounds = 0

    while player_hp > 0 and monster_hp > 0 and rounds < 20:
        rounds += 1

        damage = max(1, stats["attack"] + random.randint(1, 6) - monster["defense"])

        if random.randint(1, 100) <= min(25, stats["mastery"] * 2):
            damage *= 2
            log.append(f"💥 Раунд {rounds}: критический удар на {damage} урона.")
        else:
            log.append(f"⚔ Раунд {rounds}: ты наносишь {damage} урона.")

        monster_hp -= damage

        if monster_hp <= 0:
            break

        if random.randint(1, 100) <= min(25, stats["agility"] * 2):
            log.append(f"💨 Раунд {rounds}: ты уклонился.")
            continue

        enemy_damage = max(1, monster["attack"] + random.randint(1, 5) - stats["defense"])
        player_hp -= enemy_damage
        log.append(f"🩸 Раунд {rounds}: враг наносит {enemy_damage} урона.")

    if player_hp <= 0:
        player_hp = 1
        update_health(telegram_id, player_hp)
        return False, player_hp, log

    update_health(telegram_id, player_hp)
    return True, player_hp, log


@dp.message(Command("admin_id"))
async def admin_id_command(message: Message):
    await message.answer(
        "🛡 Твой Telegram ID:\n\n"
        f"{message.from_user.id}\n\n"
        "Чтобы выдать себе админку, открой bot.py и вставь этот ID в строку:\n"
        "ADMIN_IDS = {твой_id}"
    )


@dp.message(Command("admin_help"))
async def admin_help_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У тебя нет доступа к админ-командам.")
        return

    await message.answer(
        "🛡 Админ-команды\n\n"
        "Узнать свой ID:\n"
        "/admin_id\n\n"
        "Добавить золото себе:\n"
        "/addgold me 1000\n\n"
        "Добавить золото игроку:\n"
        "/addgold TELEGRAM_ID 1000\n\n"
        "Добавить уровни себе:\n"
        "/addlevel me 5\n\n"
        "Добавить уровни игроку:\n"
        "/addlevel TELEGRAM_ID 5\n\n"
        "Посмотреть игрока:\n"
        "/player TELEGRAM_ID"
    )


@dp.message(Command("player"))
async def admin_player_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У тебя нет доступа к админ-командам.")
        return

    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: /player TELEGRAM_ID")
        return

    target_id = int(parts[1])
    player = admin_get_character_by_id(target_id)
    if not player:
        await message.answer("❌ Персонаж с таким Telegram ID не найден.")
        return

    await message.answer(
        "👤 Игрок\n\n"
        f"Telegram ID: {player[0]}\n"
        f"Имя: {player[1]}\n"
        f"⭐ Уровень: {player[2]}\n"
        f"💰 Золото: {player[3]}"
    )


@dp.message(Command("addgold"))
async def admin_addgold_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У тебя нет доступа к админ-командам.")
        return

    parts = message.text.split()
    if len(parts) != 3 or not parts[2].lstrip("-").isdigit():
        await message.answer("Напиши так: /addgold me 1000 или /addgold TELEGRAM_ID 1000")
        return

    target_id = message.from_user.id if parts[1].lower() == "me" else int(parts[1]) if parts[1].isdigit() else None
    if target_id is None:
        await message.answer("❌ ID игрока должен быть числом или словом me.")
        return

    amount = int(parts[2])
    if amount == 0:
        await message.answer("❌ Количество золота не должно быть 0.")
        return

    success, text = admin_add_gold_to_player(target_id, amount)
    await message.answer(text)


@dp.message(Command("addlevel"))
async def admin_addlevel_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У тебя нет доступа к админ-командам.")
        return

    parts = message.text.split()
    if len(parts) != 3 or not parts[2].lstrip("-").isdigit():
        await message.answer("Напиши так: /addlevel me 5 или /addlevel TELEGRAM_ID 5")
        return

    target_id = message.from_user.id if parts[1].lower() == "me" else int(parts[1]) if parts[1].isdigit() else None
    if target_id is None:
        await message.answer("❌ ID игрока должен быть числом или словом me.")
        return

    amount = int(parts[2])
    if amount == 0:
        await message.answer("❌ Количество уровней не должно быть 0.")
        return

    success, text = admin_add_levels_to_player(target_id, amount)
    await message.answer(text)




@dp.message(Command("addnote"))
async def admin_addnote_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У тебя нет доступа к админ-командам.")
        return

    parts = message.text.split(maxsplit=2)
    if len(parts) != 3 or not parts[1].isdigit():
        await message.answer("Напиши так: /addnote TELEGRAM_ID текст")
        return

    success, text = admin_add_player_note(int(parts[1]), parts[2], message.from_user.id)
    await message.answer(text)


@dp.message(Command("removenote"))
async def admin_removenote_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У тебя нет доступа к админ-командам.")
        return

    parts = message.text.split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Напиши так: /removenote TELEGRAM_ID номер")
        return

    success, text = admin_remove_player_note(int(parts[1]), int(parts[2]))
    await message.answer(text)


@dp.message(Command("notes"))
async def admin_notes_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У тебя нет доступа к админ-командам.")
        return

    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: /notes TELEGRAM_ID")
        return

    await message.answer(admin_get_player_notes_text(int(parts[1])))


@dp.message(Command("profile"))
async def slash_profile_command(message: Message):
    parts = message.text.split()
    target_id = message.from_user.id
    if len(parts) == 2 and parts[1].isdigit():
        target_id = int(parts[1])
    await message.answer(get_player_profile_text(message.from_user.id, target_id), reply_markup=character_menu)


@dp.message(Command("top_hunters"))
async def slash_top_hunters_command(message: Message):
    await message.answer(get_top_hunters_text(), reply_markup=main_menu)


@dp.message(Command("top_gold"))
async def slash_top_gold_command(message: Message):
    await message.answer(get_top_gold_text(), reply_markup=main_menu)


@dp.message(Command("top_clans"))
async def slash_top_clans_command(message: Message):
    await message.answer(get_top_clans_text(), reply_markup=main_menu)

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        f"🏰 Добро пожаловать в {GAME_NAME}!\n\n"
        "Твоя история начинается здесь.",
        reply_markup=main_menu
    )


@dp.message(F.text == "👤 Персонаж")
async def character(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        creation_stage[message.from_user.id] = {"stage": "name"}
        await message.answer("👤 У тебя ещё нет персонажа.\n\nВведи имя героя:")
        return

    stats = get_total_stats(message.from_user.id)

    await message.answer(
        f"👤 Персонаж\n\n"
        f"📝 Имя: {char[2]}\n"
        f"🧬 Раса: {char[3]}\n"
        f"🎓 Боевая школа: {char[4]}\n\n"
        f"⭐ Уровень: {char[5]}\n"
        f"✨ Опыт: {char[6]}/{xp_to_next_level(char[5])}\n"
        f"💰 Золото: {char[7]}\n"
        f"👑 Руны господства: {get_dominance_runes(message.from_user.id)}\n\n"
        f"📊 Характеристики:\n"
        f"💪 Сила: {char[8]}\n"
        f"🛡 Стойкость: {char[9]}\n"
        f"💨 Ловкость: {char[10]}\n"
        f"🎯 Мастерство: {char[11]}\n\n"
        f"⚔ Атака: {stats['attack']} (+{stats['bonus_attack']})\n"
        f"🛡 Защита: {stats['defense']} (+{stats['bonus_defense']})\n"
        f"❤️ Здоровье: {char[12]}/{stats['max_health']} (+{stats['bonus_health']})",
        reply_markup=character_menu
    )


@dp.message(F.text == "🎒 Инвентарь")
async def inventory(message: Message):
    items = get_inventory(message.from_user.id)

    if not items:
        await message.answer("🎒 Инвентарь пуст.\n\nДобывай предметы в ⚔ Битва.")
        return

    text = "🎒 Инвентарь\n\n"

    for item in items:
        status = "✅" if int(item[13]) else "🎒"
        text += f"{status} 🆔 {item[0]} | {item[4]} {item[2]} +{item[6]} | ⭐ {item[5]}\n"

    text += (
        "\nКоманды:\n"
        "🔎 предмет ID\n"
        "🧍 надеть ID\n"
        "📤 снять ID\n"
        "💰 продать ID\n"
        "📦 в склад ID\n"
        "🔨 кузница ID\n"
        "🔨 заточить ID\n"
        "👑 заточить ID руна\n\n"
        "Пример: кузница 3"
    )

    await message.answer(text, reply_markup=character_menu)


@dp.message(F.text.startswith("предмет "))
async def item_info(message: Message):
    parts = message.text.split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: предмет 3")
        return

    item = get_item(message.from_user.id, int(parts[1]))

    if not item:
        await message.answer("❌ Предмет не найден.")
        return

    enhance = int(item[6])
    status = "✅ Надето" if int(item[13]) else "🎒 В сумке"

    await message.answer(
        f"🔎 Предмет\n\n"
        f"🆔 ID: {item[0]}\n"
        f"{item[2]} +{enhance}\n"
        f"{item[4]}\n\n"
        f"⭐ Уровень предмета: {item[5]}\n"
        f"📦 Тип: {item[3]}\n"
        f"🎯 Слот: {item[7]}\n\n"
        f"⚔ Атака: +{enhanced_value(item[8], enhance)}\n"
        f"🛡 Защита: +{enhanced_value(item[9], enhance)}\n"
        f"❤️ Здоровье: +{enhanced_value(item[10], enhance)}\n\n"
        f"💰 Цена продажи: {item[11]}\n"
        f"📜 Получен: {item[12]}\n"
        f"Статус: {status}\n\n"
        f"Команды:\n"
        f"надеть {item[0]}\n"
        f"снять {item[0]}\n"
        f"продать {item[0]}\n"
        f"кузница {item[0]}\n"
        f"заточить {item[0]}\n"
        f"заточить {item[0]} руна",
        reply_markup=character_menu
    )


@dp.message(F.text.startswith("надеть "))
async def equip_command(message: Message):
    parts = message.text.split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: надеть 3")
        return

    if equip_item(message.from_user.id, int(parts[1])):
        await message.answer("✅ Предмет экипирован.", reply_markup=character_menu)
    else:
        await message.answer("❌ Предмет не найден.")


@dp.message(F.text.startswith("снять "))
async def unequip_command(message: Message):
    parts = message.text.split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: снять 3")
        return

    unequip_item(message.from_user.id, int(parts[1]))
    await message.answer("📤 Предмет снят.", reply_markup=character_menu)


@dp.message(F.text.regexp(r"^продать [0-9]+$"))
async def sell_command(message: Message):
    parts = message.text.split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: продать 3")
        return

    success, text = sell_item(message.from_user.id, int(parts[1]))
    await message.answer(text, reply_markup=character_menu)


@dp.message(F.text == "👑 Руны")
async def runes_info(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа.")
        return

    runes = get_dominance_runes(message.from_user.id)

    await message.answer(
        "👑 Руны\n\n"
        f"Руна господства: {runes}\n\n"
        "Эффект Руны господства:\n"
        "✨ +10% к шансу заточки\n"
        "🛡 При провале ресурсы не тратятся\n\n"
        "Использование:\n"
        "заточить ID руна\n\n"
        "Пример:\n"
        "заточить 3 руна",
        reply_markup=character_menu
    )


@dp.message(F.text == "🔨 Кузница")
async def forge_menu(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа.")
        return

    runes = get_dominance_runes(message.from_user.id)

    await message.answer(
        "🔨 Кузница\n\n"
        "Здесь можно улучшать предметы до +15.\n\n"
        "Команды:\n"
        "кузница ID — посмотреть шанс и стоимость\n"
        "кузница ID руна — посмотреть шанс с Руной господства\n"
        "заточить ID — обычная попытка\n"
        "заточить ID руна — попытка с Руной господства\n\n"
        f"👑 Рун господства: {runes}\n\n"
        "Пример:\n"
        "кузница 3",
        reply_markup=character_menu
    )


@dp.message(F.text.startswith("кузница "))
async def forge_preview(message: Message):
    parts = message.text.split()

    if len(parts) not in [2, 3] or not parts[1].isdigit():
        await message.answer("Напиши так: кузница 3 или кузница 3 руна")
        return

    use_rune = len(parts) == 3 and parts[2].lower() == "руна"

    success, text = get_enhance_preview(
        message.from_user.id,
        int(parts[1]),
        use_dominance_rune=use_rune
    )

    await message.answer(text, reply_markup=character_menu)


@dp.message(F.text.startswith("заточить "))
async def enhance_command(message: Message):
    parts = message.text.split()

    if len(parts) not in [2, 3] or not parts[1].isdigit():
        await message.answer("Напиши так: заточить 3 или заточить 3 руна")
        return

    use_rune = len(parts) == 3 and parts[2].lower() == "руна"

    success, text = enhance_item(
        message.from_user.id,
        int(parts[1]),
        use_dominance_rune=use_rune
    )

    await message.answer(text, reply_markup=character_menu)


@dp.message(F.text == "🧍 Экипировка")
async def equipment(message: Message):
    items = get_equipped_items(message.from_user.id)

    if not items:
        await message.answer("🧍 Экипировка пуста.")
        return

    text = "🧍 Экипировка\n\n"

    for item in items:
        enhance = int(item[6])
        text += (
            f"{item[2]} +{enhance}\n"
            f"{item[4]}\n"
            f"⭐ Ур. предмета: {item[5]}\n"
            f"⚔ +{enhanced_value(item[8], enhance)} | "
            f"🛡 +{enhanced_value(item[9], enhance)} | "
            f"❤️ +{enhanced_value(item[10], enhance)}\n\n"
        )

    await message.answer(text, reply_markup=character_menu)


@dp.message(F.text == "❤️ Лечение")
async def heal(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        await message.answer("Сначала создай персонажа.")
        return

    stats = get_total_stats(message.from_user.id)
    max_health = stats["max_health"]

    conn = sqlite3.connect("game.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE characters SET current_health = ? WHERE telegram_id = ?", (max_health, message.from_user.id))
    conn.commit()
    conn.close()

    await message.answer(f"❤️ Здоровье восстановлено до {max_health}.", reply_markup=character_menu)


@dp.message(F.text == "⚔ Битва")
async def battle(message: Message):
    if not get_character(message.from_user.id):
        await message.answer("Сначала создай персонажа в 👤 Персонаж.")
        return

    await message.answer(get_location_text(message.from_user.id), reply_markup=location_menu)


@dp.message(F.text == "⚔ Охота")
async def hunt(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        await message.answer("Сначала создай персонажа.")
        return

    if int(char[12]) <= 1:
        await message.answer("❤️ Ты слишком ранен. Используй лечение.")
        return

    monsters = get_current_location_monsters(message.from_user.id)
    if not monsters:
        await message.answer("⚔ В этой локации охота недоступна. Открой 🗺 Мир и отправляйся в опасные земли.", reply_markup=location_menu)
        return

    region_name = format_location_name(get_player_location_key(message.from_user.id))
    monster = random.choice(monsters)

    victory, hp, log = simulate_battle(message.from_user.id, monster)
    short_log = "\n".join(log[:8])

    if not victory:
        await message.answer(
            f"💀 Поражение!\n\n"
            f"👹 Противник: {monster['name']}\n\n"
            f"{short_log}\n\n"
            f"❤️ Осталось здоровья: {hp}",
            reply_markup=location_menu
        )
        return

    level, exp, gold, leveled_up, rewarded_xp, rewarded_gold, xp_bonus_percent, gold_bonus_percent = add_rewards(
        message.from_user.id,
        monster["xp"],
        monster["gold"],
        monster["resource"]
    )

    item_text = ""

    if random.randint(1, 100) <= 35:
        generated = generate_item(level)

        add_item(
            message.from_user.id,
            generated["name"],
            generated["type"],
            generated["rarity"],
            generated["item_level"],
            generated["slot"],
            generated["attack"],
            generated["defense"],
            generated["health"],
            generated["sell_price"],
            generated["obtained_date"]
        )

        item_text = (
            f"\n\n🎁 Найден предмет!\n\n"
            f"{generated['rarity'].upper()}\n"
            f"{generated['name']}\n\n"
            f"⭐ Уровень предмета: {generated['item_level']}\n"
            f"⚔ Атака: +{generated['attack']}\n"
            f"🛡 Защита: +{generated['defense']}\n"
            f"❤️ Здоровье: +{generated['health']}\n"
            f"💰 Цена продажи: {generated['sell_price']}"
        )

    text = (
        f"⚔ Победа!\n\n"
        f"📍 Регион: {region_name}\n"
        f"👹 Противник: {monster['name']}\n\n"
        f"{short_log}\n\n"
        f"❤️ Здоровье после боя: {hp}\n\n"
        f"✨ Опыт: +{rewarded_xp}" + (f" (замок +{xp_bonus_percent}%)" if xp_bonus_percent else "") + "\n"
        f"💰 Золото: +{rewarded_gold}" + (f" (замок +{gold_bonus_percent}%)" if gold_bonus_percent else "") + "\n"
        f"🎒 Добыто: {resource_names[monster['resource']]} x1\n\n"
        f"⭐ Уровень: {level}\n"
        f"✨ Опыт: {exp}/{xp_to_next_level(level)}\n"
        f"💰 Золото: {gold}"
        f"{item_text}"
    )

    if leveled_up:
        text += "\n\n🎉 Новый уровень!"

    await message.answer(text, reply_markup=location_menu)


@dp.message(F.text == "⚒ Ремесло")
async def craft(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        await message.answer("Сначала создай персонажа.")
        return

    await message.answer(
        "⚒ Мастерская\n\n"
        f"🪵 Древесина: {char[13]}\n"
        f"🪨 Камень: {char[14]}\n"
        f"⛓ Железо: {char[15]}\n"
        f"🌿 Травы: {char[16]}\n"
        f"🧵 Кожа: {char[17]}\n"
        f"🪚 Доски: {char[19] if len(char) > 19 else 0}\n"
        f"🧱 Блоки: {char[20] if len(char) > 20 else 0}\n"
        f"🔩 Слитки: {char[21] if len(char) > 21 else 0}\n"
        f"🧪 Зелья: {char[22] if len(char) > 22 else 0}\n\n"
        "Доступные рецепты:\n\n"
        "⚔ меч — нужно ⛓ железо x5\n"
        "🛡 броня — нужно 🧵 кожа x5\n\n"
        "Напиши: меч или броня"
    )


@dp.message(F.text.lower() == "меч")
async def craft_sword(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        await message.answer("Сначала создай персонажа.")
        return

    if int(char[15]) < 5:
        await message.answer("❌ Нужно 5 железа.")
        return

    spend_resources(message.from_user.id, iron=5)

    add_item(
        message.from_user.id,
        "⚔ Железный меч",
        "Оружие",
        "🟢 Необычный",
        max(1, int(char[5])),
        "weapon",
        5,
        0,
        0,
        50,
        "Сегодня"
    )

    await message.answer(
        "⚒ Создан предмет!\n\n"
        "⚔ Железный меч\n"
        "⚔ +5 атаки",
        reply_markup=character_menu
    )


@dp.message(F.text.lower() == "броня")
async def craft_armor(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        await message.answer("Сначала создай персонажа.")
        return

    if int(char[17]) < 5:
        await message.answer("❌ Нужно 5 кожи.")
        return

    spend_resources(message.from_user.id, leather=5)

    add_item(
        message.from_user.id,
        "🛡 Кожаный доспех",
        "Броня",
        "🟢 Необычный",
        max(1, int(char[5])),
        "armor",
        0,
        5,
        25,
        50,
        "Сегодня"
    )

    await message.answer(
        "⚒ Создан предмет!\n\n"
        "🛡 Кожаный доспех\n"
        "🛡 +5 защиты\n"
        "❤️ +25 здоровья",
        reply_markup=character_menu
    )


@dp.message(F.text == "🗺 Мир")
async def world(message: Message):
    status = get_player_travel_status(message.from_user.id)
    if status and status.get("is_traveling") and not status.get("arrived"):
        await message.answer(get_travel_status_text(message.from_user.id), reply_markup=travel_menu)
        return

    world_text = get_world_text(message.from_user.id)
    world_keyboard = make_world_menu(message.from_user.id)

    if os.path.exists(MAP_IMAGE_PATH):
        await message.answer_photo(
            FSInputFile(MAP_IMAGE_PATH),
            caption=world_text,
            reply_markup=world_keyboard
        )
    else:
        await message.answer(world_text, reply_markup=world_keyboard)


@dp.message(F.text == "📍 Локация")
async def current_location_button(message: Message):
    await message.answer(get_location_text(message.from_user.id), reply_markup=location_menu)


@dp.message(F.text.in_(WORLD_LOCATION_BUTTONS))
async def travel_to_location_button(message: Message):
    success, text = start_travel_to_location(message.from_user.id, message.text)
    await message.answer(text, reply_markup=travel_menu if success else make_world_menu(message.from_user.id))


@dp.message(F.text == "❌ Отменить путь")
async def cancel_travel_button(message: Message):
    success, text = cancel_player_travel(message.from_user.id)
    await message.answer(text, reply_markup=location_menu if success else main_menu)


@dp.message(F.text.lower() == "отменить путь")
async def cancel_travel_text(message: Message):
    success, text = cancel_player_travel(message.from_user.id)
    await message.answer(text, reply_markup=location_menu if success else main_menu)


@dp.message(F.text == "🔎 Исследовать")
async def explore_location_button(message: Message):
    await message.answer(
        "🔎 Исследование локации\n\n"
        "Ты внимательно осматриваешь местность.\n"
        "Случайные события в пути и исследования будут добавлены в следующих версиях.",
        reply_markup=location_menu
    )


@dp.message(F.text == "👥 Игроки рядом")
async def nearby_players_button(message: Message):
    await message.answer(
        "👥 Игроки рядом\n\n"
        "Список игроков в текущей локации будет добавлен в следующем этапе карты мира.",
        reply_markup=location_menu
    )


@dp.message(F.text == "🏰 Владение")
async def location_ownership_button(message: Message):
    await message.answer(
        "🏰 Владение территорией\n\n"
        "Клановый захват территорий будет реализован в v0.24.\n"
        "Сейчас карта уже готовит основу под владение землями.",
        reply_markup=location_menu
    )


@dp.message(F.text == "📜 История локации")
async def location_history_button(message: Message):
    await message.answer(
        "📜 История локации\n\n"
        "Летопись владений, битв и событий появится после запуска территорий.",
        reply_markup=location_menu
    )


@dp.message(F.text == "🏪 Рынок")
async def market(message: Message):
    await message.answer(get_market_text(), reply_markup=main_menu)


@dp.message(F.text.lower() == "рынок")
async def market_command(message: Message):
    await message.answer(get_market_text(), reply_markup=main_menu)


@dp.message(F.text.lower().startswith("купить "))
async def buy_market_command(message: Message):
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: купить 3")
        return

    success, text = buy_market_lot(message.from_user.id, int(parts[1]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("продать предмет "))
async def sell_market_item_command(message: Message):
    parts = message.text.split()
    if len(parts) != 4 or not parts[2].isdigit() or not parts[3].isdigit():
        await message.answer("Напиши так: продать предмет 12 500")
        return

    success, text = create_item_lot(message.from_user.id, int(parts[2]), int(parts[3]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("продать "))
async def sell_market_resource_command(message: Message):
    parts = message.text.split()
    if len(parts) != 4 or not parts[2].isdigit() or not parts[3].isdigit():
        await message.answer(
            "Продажа ресурсов:\n"
            "продать дерево 100 5\n"
            "продать слитки 20 50\n\n"
            "Продажа предмета:\n"
            "продать предмет ID цена"
        )
        return

    success, text = create_resource_lot(message.from_user.id, parts[1], int(parts[2]), int(parts[3]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text == "🏠 Дом")
async def house(message: Message):
    char = get_character(message.from_user.id)

    if not char:
        await message.answer("Сначала создай персонажа в 👤 Персонаж.")
        return

    house_data = get_house(message.from_user.id)

    if not house_data:
        await message.answer(
            "🏠 У тебя пока нет дома.\n\n"
            "Дом — это личное владение героя.\n"
            "Он даёт бонус к здоровью и открывает склад предметов.\n\n"
            "Доступно сейчас:\n"
            "🏚 Хижина\n\n"
            "Стоимость:\n"
            "💰 Золото: 500\n"
            "🪵 Древесина: 20\n"
            "🪨 Камень: 10\n\n"
            "Бонусы:\n"
            "❤️ +50 к максимальному здоровью\n"
            "📦 Склад: 20 предметов\n\n"
            "Команда:\n"
            "купить дом"
        )
        return

    storage_count = get_house_storage_count(message.from_user.id)

    await message.answer(
        f"🏠 Твой дом\n\n"
        f"Тип: {house_data[2]}\n"
        f"Уровень: {house_data[3]}\n\n"
        f"❤️ Бонус здоровья: +{house_data[5]}\n"
        f"📦 Склад: {storage_count}/{house_data[4]} предметов\n\n"
        f"Команды:\n"
        f"📦 Склад дома\n"
        f"⬆️ Улучшить дом\n"
        f"в склад ID\n"
        f"из склада ID",
        reply_markup=house_menu
    )


@dp.message(F.text.lower() == "купить дом")
async def buy_house_command(message: Message):
    success, text = buy_house(message.from_user.id)
    await message.answer(text, reply_markup=house_menu if success else main_menu)


@dp.message(F.text == "📦 Склад дома")
async def house_storage(message: Message):
    house_data = get_house(message.from_user.id)

    if not house_data:
        await message.answer("❌ У тебя ещё нет дома. Напиши: купить дом")
        return

    items = get_house_storage_items(message.from_user.id)
    storage_count = get_house_storage_count(message.from_user.id)

    if not items:
        await message.answer(
            f"📦 Склад дома\n\n"
            f"Сейчас пусто.\n"
            f"Мест занято: {storage_count}/{house_data[4]}\n\n"
            f"Чтобы положить предмет из инвентаря:\n"
            f"в склад ID\n\n"
            f"Пример: в склад 3",
            reply_markup=house_menu
        )
        return

    text = f"📦 Склад дома\n\nМест занято: {storage_count}/{house_data[4]}\n\n"

    for item in items:
        text += f"🆔 {item[0]} | {item[4]} {item[2]} +{item[6]} | ⭐ {item[5]}\n"

    text += "\nКоманды:\nиз склада ID\n\nПример: из склада 3"

    await message.answer(text, reply_markup=house_menu)


@dp.message(F.text == "⬆️ Улучшить дом")
async def upgrade_house_button(message: Message):
    house_data = get_house(message.from_user.id)

    if not house_data:
        await message.answer("❌ У тебя ещё нет дома. Напиши: купить дом")
        return

    if int(house_data[3]) >= 2:
        await message.answer("🏠 Дом уже улучшен до максимума версии v0.15.", reply_markup=house_menu)
        return

    await message.answer(
        "⬆️ Улучшение дома\n\n"
        "Хижина → Дом\n\n"
        "Стоимость:\n"
        "💰 Золото: 1000\n"
        "🪵 Древесина: 50\n"
        "🪨 Камень: 30\n\n"
        "После улучшения:\n"
        "❤️ +100 к максимальному здоровью\n"
        "📦 Склад: 50 предметов\n\n"
        "Команда:\n"
        "улучшить дом",
        reply_markup=house_menu
    )


@dp.message(F.text.lower() == "улучшить дом")
async def upgrade_house_command(message: Message):
    success, text = upgrade_house(message.from_user.id)
    await message.answer(text, reply_markup=house_menu)


@dp.message(F.text.lower().startswith("в склад "))
async def move_to_storage_command(message: Message):
    parts = message.text.split()

    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: в склад 3")
        return

    success, text = move_item_to_house_storage(message.from_user.id, int(parts[2]))
    await message.answer(text, reply_markup=house_menu if success else character_menu)


@dp.message(F.text.lower().startswith("из склада "))
async def move_from_storage_command(message: Message):
    parts = message.text.split()

    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: из склада 3")
        return

    success, text = move_item_from_house_storage(message.from_user.id, int(parts[2]))
    await message.answer(text, reply_markup=house_menu)



@dp.message(F.text == "🏞 Участок")
async def land_menu(message: Message):
    char = get_character(message.from_user.id)
    if not char:
        await message.answer("Сначала создай персонажа.")
        return
    if not get_house(message.from_user.id):
        await message.answer("❌ Сначала нужен дом. Открой 🏠 Дом и напиши: купить дом")
        return

    await message.answer(get_land_status_text(message.from_user.id), reply_markup=house_menu)


@dp.message(F.text.lower().startswith("купить участок"))
async def buy_land_command(message: Message):
    parts = message.text.lower().split()
    if len(parts) != 3:
        await message.answer(get_land_status_text(message.from_user.id), reply_markup=house_menu)
        return

    success, text = buy_land(message.from_user.id, parts[2])
    await message.answer(text, reply_markup=house_menu)


@dp.message(F.text == "⛏ Собрать ресурсы")
async def collect_land_button(message: Message):
    success, text = collect_land_resources(message.from_user.id)
    await message.answer(text, reply_markup=house_menu)


@dp.message(F.text.lower() == "собрать участок")
async def collect_land_command(message: Message):
    success, text = collect_land_resources(message.from_user.id)
    await message.answer(text, reply_markup=house_menu)


@dp.message(F.text.lower() == "улучшить участок")
async def upgrade_land_command(message: Message):
    success, text = upgrade_land(message.from_user.id)
    await message.answer(text, reply_markup=house_menu)


@dp.message(F.text == "⚒ Производство")
async def production_button(message: Message):
    await message.answer(get_production_status_text(message.from_user.id), reply_markup=house_menu)


@dp.message(F.text.lower() == "производство")
async def production_command(message: Message):
    await message.answer(get_production_status_text(message.from_user.id), reply_markup=house_menu)


@dp.message(F.text.lower() == "произвести")
async def produce_command(message: Message):
    success, text = produce_material(message.from_user.id)
    await message.answer(text, reply_markup=house_menu)


@dp.message(F.text.lower() == "выпить зелье")
async def drink_potion_command(message: Message):
    char = get_character(message.from_user.id)
    if not char:
        await message.answer("Сначала создай персонажа.")
        return

    stats = get_total_stats(message.from_user.id)
    success, text = drink_health_potion(message.from_user.id, stats["max_health"])
    await message.answer(text, reply_markup=character_menu if success else house_menu)




@dp.message(F.text == "👤 Профиль")
async def profile_button(message: Message):
    await message.answer(get_player_profile_text(message.from_user.id), reply_markup=character_menu)


@dp.message(F.text.lower().startswith("профиль"))
async def profile_text_command(message: Message):
    parts = message.text.split()
    target_id = message.from_user.id
    if len(parts) == 2 and parts[1].isdigit():
        target_id = int(parts[1])
    elif len(parts) > 1:
        await message.answer("Напиши так: профиль или профиль ID")
        return
    await message.answer(get_player_profile_text(message.from_user.id, target_id), reply_markup=character_menu)


@dp.message(F.text == "🏆 Герои мира")
async def heroes_button(message: Message):
    await message.answer(get_top_players_text(), reply_markup=ratings_menu)


@dp.message(F.text.lower() == "герои мира")
async def heroes_text_command(message: Message):
    await message.answer(get_top_players_text(), reply_markup=ratings_menu)


@dp.message(F.text.lower() == "топ охотники")
async def top_hunters_text_command(message: Message):
    await message.answer(get_top_hunters_text(), reply_markup=ratings_menu)


@dp.message(F.text.lower() == "топ золото")
async def top_gold_text_command(message: Message):
    await message.answer(get_top_gold_text(), reply_markup=ratings_menu)


@dp.message(F.text.lower() == "топ кланы")
async def top_clans_text_command(message: Message):
    await message.answer(get_top_clans_text(), reply_markup=ratings_menu)


@dp.message(F.text == "🏆 Рейтинги")
async def ratings_button(message: Message):
    await message.answer(
        "🏆 Рейтинги Элариона\n\n"
        "Выбери раздел:\n"
        "🏆 Герои мира — топ по уровню\n"
        "⚔ Охотники — топ по убитым монстрам\n"
        "💰 Богачи — топ по золоту\n"
        "🏰 Топ кланов — лучшие кланы",
        reply_markup=ratings_menu
    )


@dp.message(F.text == "⚔ Охотники")
async def top_hunters_button(message: Message):
    await message.answer(get_top_hunters_text(), reply_markup=ratings_menu)


@dp.message(F.text == "💰 Богачи")
async def top_gold_button(message: Message):
    await message.answer(get_top_gold_text(), reply_markup=ratings_menu)


@dp.message(F.text == "🏰 Топ кланов")
async def top_clans_button(message: Message):
    await message.answer(get_top_clans_text(), reply_markup=ratings_menu)


@dp.message(F.text == "📜 Заметки Древних")
async def ancient_notes_info_button(message: Message):
    await message.answer(
        "📜 Заметки Древних\n\n"
        "Это особые исторические отметки персонажа.\n"
        "Их выдаёт только администрация за важные заслуги в мире Элариона.\n\n"
        "Посмотреть свои заметки можно в профиле: профиль",
        reply_markup=service_menu
    )


@dp.message(F.text == "❓ Помощь")
async def help_button(message: Message):
    await message.answer(
        "❓ Помощь\n\n"
        "Основные разделы:\n"
        "👤 Персонаж — герой, инвентарь, экипировка\n"
        "⚔ Битва — охота в текущей локации\n"
        "🗺 Мир — карта, дороги и путешествия\n"
        "🏠 Дом — дом, участок, склад, производство\n"
        "🏪 Рынок — торговля между игроками\n"
        "🏰 Клан — кланы и социальные функции\n"
        "📜 Меню — профиль, рейтинги и справка",
        reply_markup=service_menu
    )

@dp.message(F.text == "🏰 Клан")
async def clan(message: Message):
    await message.answer(get_clan_text(message.from_user.id), reply_markup=clan_menu)


@dp.message(F.text.lower() == "кланы")
async def clans_list_command(message: Message):
    await message.answer(get_clan_list_text(), reply_markup=clan_menu)


@dp.message(F.text.lower() == "помощь клан")
async def clan_help_command(message: Message):
    await message.answer(get_clan_help_text(), reply_markup=clan_menu)


@dp.message(F.text.lower().startswith("создать клан "))
async def create_clan_command(message: Message):
    name = message.text[len("создать клан "):].strip()
    success, text = create_clan(message.from_user.id, name)
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("подать заявку "))
async def apply_clan_command(message: Message):
    parts = message.text.split()
    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: подать заявку 3")
        return
    success, text = apply_to_clan(message.from_user.id, int(parts[2]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower() == "заявки клана")
async def clan_applications_command(message: Message):
    await message.answer(get_clan_applications_text(message.from_user.id), reply_markup=clan_menu)


@dp.message(F.text.lower().startswith("принять "))
async def accept_application_command(message: Message):
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: принять ID")
        return
    success, text = accept_clan_application(message.from_user.id, int(parts[1]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("отклонить "))
async def reject_application_command(message: Message):
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: отклонить ID")
        return
    success, text = reject_clan_application(message.from_user.id, int(parts[1]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("вклад "))
async def clan_donate_command(message: Message):
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: вклад 1000")
        return
    success, text = donate_clan_gold(message.from_user.id, int(parts[1]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("снять "))
async def clan_withdraw_command(message: Message):
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: снять 500")
        return
    success, text = withdraw_clan_gold(message.from_user.id, int(parts[1]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower() == "покинуть клан")
async def leave_clan_command(message: Message):
    success, text = leave_clan(message.from_user.id)
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("исключить "))
async def kick_clan_member_command(message: Message):
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Напиши так: исключить ID")
        return
    success, text = kick_clan_member(message.from_user.id, int(parts[1]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("назначить зам "))
async def set_deputy_command(message: Message):
    parts = message.text.split()
    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: назначить зам ID")
        return
    success, text = set_clan_role(message.from_user.id, int(parts[2]), "deputy")
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("назначить воевода "))
async def set_warlord_command(message: Message):
    parts = message.text.split()
    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: назначить воевода ID")
        return
    success, text = set_clan_role(message.from_user.id, int(parts[2]), "warlord")
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("снять должность "))
async def remove_role_command(message: Message):
    parts = message.text.split()
    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: снять должность ID")
        return
    success, text = set_clan_role(message.from_user.id, int(parts[2]), "member")
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("передать главу "))
async def transfer_leader_command(message: Message):
    parts = message.text.split()
    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: передать главу ID")
        return
    success, text = transfer_clan_leadership(message.from_user.id, int(parts[2]))
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower().startswith("объявление "))
async def clan_announcement_command(message: Message):
    text_value = message.text[len("объявление "):].strip()
    success, text = set_clan_announcement(message.from_user.id, text_value)
    await message.answer(text, reply_markup=main_menu)


@dp.message(F.text.lower() == "участники клана")
async def clan_members_command(message: Message):
    await message.answer(get_clan_members_text(message.from_user.id), reply_markup=clan_menu)


@dp.message(F.text.lower() == "история клана")
async def clan_history_command(message: Message):
    await message.answer(get_clan_logs_text(message.from_user.id), reply_markup=clan_menu)




@dp.message(F.text == "👥 Состав")
async def clan_members_button(message: Message):
    await message.answer(get_clan_members_text(message.from_user.id), reply_markup=clan_menu)


@dp.message(F.text == "📨 Заявки")
async def clan_apps_button(message: Message):
    await message.answer(get_clan_applications_text(message.from_user.id), reply_markup=clan_menu)


@dp.message(F.text == "🏦 Казна")
async def clan_treasury_button(message: Message):
    await message.answer(get_clan_text(message.from_user.id), reply_markup=clan_menu)


@dp.message(F.text == "📢 Объявления")
async def clan_announce_button(message: Message):
    await message.answer("📢 Объявления клана\n\nЧтобы изменить объявление, напиши:\nобъявление Текст", reply_markup=clan_menu)


@dp.message(F.text == "📜 История")
async def clan_logs_button(message: Message):
    await message.answer(get_clan_logs_text(message.from_user.id), reply_markup=clan_menu)


@dp.message(F.text == "🏆 Рейтинг")
async def clan_rating_button(message: Message):
    await message.answer(get_top_clans_text(), reply_markup=clan_menu)

@dp.message(F.text == "🏰 Замок")
async def clan_castle_button(message: Message):
    await message.answer(get_clan_castle_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text.lower() == "замок")
async def clan_castle_command(message: Message):
    await message.answer(get_clan_castle_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text == "🏗 Строительство")
async def castle_construction_button(message: Message):
    await message.answer(get_castle_construction_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text.lower() == "строительство замка")
async def castle_construction_command(message: Message):
    await message.answer(get_castle_construction_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text == "📊 Бонусы замка")
async def castle_bonuses_button(message: Message):
    await message.answer(get_castle_bonuses_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text == "📜 История замка")
async def castle_history_button(message: Message):
    await message.answer(get_castle_history_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text == "📦 Склад клана")
async def clan_storage_button(message: Message):
    await message.answer(get_clan_storage_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text.lower() == "склад клана")
async def clan_storage_text_command(message: Message):
    await message.answer(get_clan_storage_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text.lower().startswith("внести в склад "))
async def deposit_clan_storage_command(message: Message):
    parts = message.text.split()
    if len(parts) != 5 or not parts[4].isdigit():
        await message.answer(
            "Напиши так:\n"
            "внести в склад дерево 100\n"
            "внести в склад камень 100\n"
            "внести в склад железо 100\n"
            "внести в склад травы 100\n"
            "внести в склад доски 100\n"
            "внести в склад блоки 100\n"
            "внести в склад слитки 100\n"
            "внести в склад зелья 10",
            reply_markup=castle_menu
        )
        return

    success, text = deposit_to_clan_storage(message.from_user.id, parts[3], int(parts[4]))
    await message.answer(text, reply_markup=castle_menu)


@dp.message(F.text.lower().startswith("забрать из склада "))
async def withdraw_clan_storage_command(message: Message):
    parts = message.text.split()
    if len(parts) != 5 or not parts[4].isdigit():
        await message.answer(
            "Напиши так:\n"
            "забрать из склада дерево 100\n"
            "забрать из склада доски 50",
            reply_markup=castle_menu
        )
        return

    success, text = withdraw_from_clan_storage(message.from_user.id, parts[3], int(parts[4]))
    await message.answer(text, reply_markup=castle_menu)


@dp.message(F.text.lower() == "история склада")
async def clan_storage_history_command(message: Message):
    await message.answer(get_clan_storage_history_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text.lower() == "вкладчики склада")
async def clan_storage_contributors_command(message: Message):
    await message.answer(get_clan_storage_contributors_text(message.from_user.id), reply_markup=castle_menu)


@dp.message(F.text.lower().startswith("внести в замок "))
async def contribute_castle_command(message: Message):
    parts = message.text.split()
    if len(parts) != 5 or not parts[4].isdigit():
        await message.answer(
            "Напиши так:\n"
            "внести в замок золото 1000\n"
            "внести в замок доски 50\n"
            "внести в замок блоки 50\n"
            "внести в замок слитки 20",
            reply_markup=castle_menu
        )
        return

    success, text = contribute_to_castle(message.from_user.id, parts[3], int(parts[4]))
    await message.answer(text, reply_markup=castle_menu)


@dp.message(F.text.lower() == "улучшить замок")
async def upgrade_castle_command(message: Message):
    success, text = upgrade_clan_castle(message.from_user.id)
    await message.answer(text, reply_markup=castle_menu)



@dp.message(F.text.lower().startswith("назначить казначей "))
async def set_treasurer_command(message: Message):
    parts = message.text.split()
    if len(parts) != 3 or not parts[2].isdigit():
        await message.answer("Напиши так: назначить казначей ID")
        return
    success, text = set_clan_role(message.from_user.id, int(parts[2]), "treasurer")
    await message.answer(text, reply_markup=clan_menu)

@dp.message(F.text == "📜 Меню")
async def menu(message: Message):
    await message.answer(
        "📜 Меню\n\n"
        "👤 Профиль — твоя социальная карточка\n"
        "🏆 Рейтинги — герои, охотники, богачи и кланы\n"
        "📜 Заметки Древних — особые отметки администрации\n"
        "❓ Помощь — краткая справка",
        reply_markup=service_menu
    )


@dp.message(F.text == "⬅️ Назад")
async def back(message: Message):
    await message.answer("Главное меню открыто.", reply_markup=main_menu)


@dp.message()
async def text_handler(message: Message):
    user_id = message.from_user.id

    if user_id not in creation_stage:
        await message.answer("Выбери действие в меню.", reply_markup=main_menu)
        return

    stage = creation_stage[user_id]

    if stage["stage"] == "name":
        stage["name"] = message.text
        stage["stage"] = "race"
        await message.answer("Выбери расу:", reply_markup=race_menu)
        return

    if stage["stage"] == "race":
        if message.text not in ["Люди", "Эльфы", "Гномы", "Орки"]:
            await message.answer("Выбери расу кнопкой.")
            return

        create_character(user_id, stage["name"], message.text)
        del creation_stage[user_id]

        await message.answer(
            f"🎉 Персонаж создан!\n\n"
            f"📝 Имя: {stage['name']}\n"
            f"🧬 Раса: {message.text}\n"
            f"🎓 Боевая школа: Отсутствует",
            reply_markup=main_menu
        )


async def main():
    init_db()
    print("MMORPG Core v0.23.1 — Карта мира с визуальной картой запущена")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

