import random
from datetime import datetime


RARITIES = {
    "⚪ Обычный": {"chance": 70, "multiplier": 1.0},
    "🟢 Необычный": {"chance": 20, "multiplier": 1.35},
    "🔵 Редкий": {"chance": 7, "multiplier": 1.8},
    "🟣 Эпический": {"chance": 2, "multiplier": 2.7},
    "🟠 Легендарный": {"chance": 1, "multiplier": 4.5},
}


ITEM_NAMES = {
    "weapon": {
        "⚪ Обычный": "🗡 Ржавый меч",
        "🟢 Необычный": "🗡 Закалённый меч",
        "🔵 Редкий": "🗡 Клинок ветерана",
        "🟣 Эпический": "🗡 Клинок героя",
        "🟠 Легендарный": "🗡 Клинок Древних Королей",
    },
    "armor": {
        "⚪ Обычный": "🛡 Потёртая броня",
        "🟢 Необычный": "🛡 Укреплённая броня",
        "🔵 Редкий": "🛡 Броня стража",
        "🟣 Эпический": "🛡 Латы героя",
        "🟠 Легендарный": "🛡 Доспех Повелителя Севера",
    },
    "helmet": {
        "⚪ Обычный": "⛑ Старый шлем",
        "🟢 Необычный": "⛑ Усиленный шлем",
        "🔵 Редкий": "⛑ Шлем стража",
        "🟣 Эпический": "⛑ Шлем героя",
        "🟠 Легендарный": "⛑ Корона Железных Гор",
    },
    "boots": {
        "⚪ Обычный": "🥾 Старые сапоги",
        "🟢 Необычный": "🥾 Сапоги следопыта",
        "🔵 Редкий": "🥾 Сапоги рейнджера",
        "🟣 Эпический": "🥾 Сапоги призрачного охотника",
        "🟠 Легендарный": "🥾 Сапоги Владыки Бурь",
    },
    "amulet": {
        "⚪ Обычный": "📿 Медный амулет",
        "🟢 Необычный": "📿 Амулет ученика",
        "🔵 Редкий": "📿 Амулет ветерана",
        "🟣 Эпический": "📿 Амулет древней крови",
        "🟠 Легендарный": "📿 Сердце Первого Короля",
    },
    "ring": {
        "⚪ Обычный": "💍 Простое кольцо",
        "🟢 Необычный": "💍 Кольцо силы",
        "🔵 Редкий": "💍 Кольцо стража",
        "🟣 Эпический": "💍 Кольцо героя",
        "🟠 Легендарный": "💍 Перстень Древнего Трона",
    },
}


ITEM_TYPES = {
    "weapon": "Оружие",
    "armor": "Броня",
    "helmet": "Шлем",
    "boots": "Сапоги",
    "amulet": "Амулет",
    "ring": "Кольцо",
}


def roll_rarity():
    roll = random.randint(1, 100)

    if roll <= 1:
        return "🟠 Легендарный"
    if roll <= 3:
        return "🟣 Эпический"
    if roll <= 10:
        return "🔵 Редкий"
    if roll <= 30:
        return "🟢 Необычный"

    return "⚪ Обычный"


def generate_item(player_level):
    item_slot = random.choice([
        "weapon",
        "armor",
        "helmet",
        "boots",
        "amulet",
        "ring",
    ])

    rarity = roll_rarity()

    item_level = max(
        1,
        random.randint(
            max(1, player_level - 2),
            player_level + 2
        )
    )

    multiplier = RARITIES[rarity]["multiplier"]

    attack = 0
    defense = 0
    health = 0

    if item_slot == "weapon":
        attack = int((item_level * 3) * multiplier)

    elif item_slot == "armor":
        defense = int((item_level * 3) * multiplier)
        health = int((item_level * 5) * multiplier)

    elif item_slot == "helmet":
        defense = int((item_level * 2) * multiplier)
        health = int((item_level * 2) * multiplier)

    elif item_slot == "boots":
        defense = int((item_level * 1.5) * multiplier)
        health = int((item_level * 2) * multiplier)

    elif item_slot == "amulet":
        attack = int((item_level * 1.5) * multiplier)
        health = int((item_level * 4) * multiplier)

    elif item_slot == "ring":
        attack = int((item_level * 1.2) * multiplier)
        defense = int((item_level * 1.2) * multiplier)
        health = int((item_level * 2) * multiplier)

    sell_price = max(
        10,
        int((attack + defense + health + item_level) * 6 * multiplier)
    )

    return {
        "name": ITEM_NAMES[item_slot][rarity],
        "type": ITEM_TYPES[item_slot],
        "slot": item_slot,
        "rarity": rarity,
        "item_level": item_level,
        "attack": attack,
        "defense": defense,
        "health": health,
        "sell_price": sell_price,
        "obtained_date": datetime.now().strftime("%d.%m.%Y")
    }