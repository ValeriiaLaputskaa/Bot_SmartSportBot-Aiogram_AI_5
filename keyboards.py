from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# головне меню
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏃‍♂️ Біг"), KeyboardButton(text="🏋️‍♂️ Зал"), KeyboardButton(text="🧘‍♀️ Йога")],
        [KeyboardButton(text="🌤 Погода і поради"), KeyboardButton(text="👤 Особистий кабінет")],
        [KeyboardButton(text="ℹ️ Про нас"), KeyboardButton(text="🆘 Допомога")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Оберіть категорію..."
)

# меню кабінету
profile_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💰 Перевірити баланс"), KeyboardButton(text="💳 Поповнити баланс")],
        [KeyboardButton(text="🔙 Головне меню")]
    ],
    resize_keyboard=True
)

# кнопка скасування
cancel_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="🔙 Скасувати")]],
    resize_keyboard=True
)

# 1. Посилання для БІГУ
run_shop_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="👟 Nike Running", url="https://www.nike.com/running"),
         InlineKeyboardButton(text="👟 Adidas Running", url="https://www.adidas.com/running")],
        [InlineKeyboardButton(text="📞 Підтримка", url="https://t.me/telegram")]
    ]
)

# 2. Посилання для ЗАЛУ
gym_shop_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="👟 Nike Training", url="https://www.nike.com/training"),
         InlineKeyboardButton(text="👟 Adidas Gym", url="https://www.adidas.com/training")],
        [InlineKeyboardButton(text="📞 Підтримка", url="https://t.me/telegram")]
    ]
)

# 3. Посилання для ЙОГИ
yoga_shop_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🧘‍♀️ Все для йоги (Decathlon)", url="https://www.decathlon.ua/uk/19904-joga")],
        [InlineKeyboardButton(text="🧘‍♀️ Одяг (Opt-Kolo)", url="https://opt-kolo.com.ua/category/odjazh-dlja-jogi/")],
        [InlineKeyboardButton(text="📞 Підтримка", url="https://t.me/telegram")]
    ]
)