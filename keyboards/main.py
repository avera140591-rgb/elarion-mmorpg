from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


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
        [KeyboardButton(text="🔨 Кузница"), KeyboardButton(text="👑 Руны")],
        [KeyboardButton(text="👤 Профиль"), KeyboardButton(text="❤️ Лечение")],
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
