import aiohttp
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db_register_user, db_get_balance
from keyboards import main_kb, profile_kb, run_shop_kb, gym_shop_kb, yoga_shop_kb, cancel_kb

common_router = Router()


#  стани для погоди
class WeatherState(StatesGroup):
    waiting_for_city = State()


# ф-ції API
async def get_coordinates(city_name):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=uk&format=json"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    if "results" in data and len(data["results"]) > 0:
                        city = data["results"][0]
                        return city["name"], city["latitude"], city["longitude"]
    except:
        pass
    return None


async def get_weather_advice(lat, lon, city_name):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m&timezone=auto"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    current = data['current']
                    temp = current['temperature_2m']
                    feels_like = current['apparent_temperature']
                    wind = current['wind_speed_10m']
                    humidity = current['relative_humidity_2m']

                    report = (
                        f"🌤 <b>Погода у місті {city_name}:</b>\n"
                        f"🌡 Температура: <b>{temp}°C</b> (відчувається як {feels_like}°C)\n"
                        f"💨 Вітер: <b>{wind} км/год</b>\n"
                        f"💧 Вологість: <b>{humidity}%</b>\n\n"
                        f"📢 <b>Порада:</b>\n"
                    )

                    if wind > 20: report += "⚠️ <i>Сильний вітер! Вітровка обов'язкова.</i> "
                    if temp < 5:
                        report += "🥶 Холодно. Вдягайтеся тепло."
                    elif 5 <= temp < 15:
                        report += "🧥 Прохолодно. Лонгслів та жилетка."
                    elif 15 <= temp < 25:
                        report += "🏃 Комфортно! Футболка і шорти."
                    else:
                        report += "🔥 Спекотно. Беріть воду і кепку!"
                    return report
                return "❌ Не вдалося отримати дані."
    except:
        return "⚠️ Сервіс погоди недоступний."


# обробник команд
@common_router.message(CommandStart())
@common_router.message(F.text == "🔙 Головне меню")
async def start_handler(message: Message, state: FSMContext):
    await state.clear()
    db_register_user(message.from_user.id, message.from_user.full_name)
    try:
        await message.answer_sticker("CAACAgIAAxkBAAEgIqtk5zptiyRrkQABCzkOq0-tVlO7AAOwAACtgO0GiTQz84l_mGQvbAQ")
    except:
        pass
    await message.answer(f"👋 <b>Привіт!</b> Я SmartSportBot.\nОбери дію:", reply_markup=main_kb,
                         parse_mode=ParseMode.HTML)


@common_router.message(Command("register"))
async def register_cmd(message: Message, state: FSMContext):
    await state.clear()
    if db_register_user(message.from_user.id, message.from_user.full_name):
        await message.answer("✅ Реєстрація успішна!", reply_markup=main_kb)
    else:
        await message.answer("ℹ️ Ви вже зареєстровані.", reply_markup=main_kb)


@common_router.message(Command("balance"))
@common_router.message(F.text == "💰 Перевірити баланс")
async def balance_cmd(message: Message, state: FSMContext):
    await state.clear()
    bal = db_get_balance(message.from_user.id)
    await message.answer(f"💰 <b>Стан рахунку:</b> {bal:,.2f} UAH", parse_mode=ParseMode.HTML)


@common_router.message(F.text == "👤 Особистий кабінет")
async def cabinet_handler(message: Message, state: FSMContext):
    await state.clear()

    # Отримуємо дані з БД (вже розшифровані всередині функції)
    from database import db_get_user_info
    user_data = db_get_user_info(message.from_user.id)

    if user_data:
        name, bal = user_data
        #  🔒 дані захищені
        await message.answer(
            f"👤 <b>Особистий кабінет</b> 🔒\n\n"
            f"🔑 <b>ID:</b> <code>{message.from_user.id}</code>\n"
            f"👤 <b>Ім'я (розшифровано):</b> {name}\n"
            f"💳 <b>Баланс:</b> {bal} UAH\n\n"
            f"<i>Ваші персональні дані зашифровані алгоритмом Fernet (AES).</i>",
            reply_markup=profile_kb, parse_mode=ParseMode.HTML
        )
    else:
        await message.answer("Помилка доступу до даних.", reply_markup=main_kb)

# логіка погоди

@common_router.message(F.text == "🌤 Погода і поради")
async def ask_city_handler(message: Message, state: FSMContext):
    # "Скасувати", щоб користувач міг вийти
    await message.answer(
        "🌍 <b>Введіть назву міста</b>:\n"
        "<i>Наприклад: Київ, Львів, London</i>\n\n"
        "Натисніть 'Скасувати' для виходу.",
        parse_mode=ParseMode.HTML,
        reply_markup=cancel_kb
    )
    await state.set_state(WeatherState.waiting_for_city)


# Обробка кнопки "Скасувати" саме для погоди
@common_router.message(WeatherState.waiting_for_city, F.text == "🔙 Скасувати")
async def stop_weather(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Пошук погоди завершено. Повертаємось в меню.", reply_markup=main_kb)


@common_router.message(WeatherState.waiting_for_city)
async def process_city_weather(message: Message, state: FSMContext):
    # Якщо користувач натиснув якусь кнопку меню замість міста - виходимо з режиму
    if message.text in ["🏃‍♂️ Біг", "🏋️‍♂️ Зал", "🧘‍♀️ Йога", "👤 Особистий кабінет", "ℹ️ Про нас", "🆘 Допомога",
                        "🔙 Головне меню"]:
        await state.clear()
        await message.answer("Вихід з режиму погоди.", reply_markup=main_kb)
        return

    city_name = message.text
    wait_msg = await message.answer(f"🔍 Шукаю погоду: <b>{city_name}</b>...", parse_mode=ParseMode.HTML)

    coords = await get_coordinates(city_name)

    if coords:
        real_name, lat, lon = coords
        text = await get_weather_advice(lat, lon, real_name)
        # підказка, що можна ввести ще одне місто
        text += "\n👇 <i>Введіть інше місто або натисніть 'Скасувати'.</i>"
        await wait_msg.edit_text(text, parse_mode=ParseMode.HTML)
    else:
        await wait_msg.edit_text(f"❌ Місто <b>{city_name}</b> не знайдено. Спробуйте ще раз.",
                                 parse_mode=ParseMode.HTML)


# спортивні категорії
@common_router.message(F.text == "🏃‍♂️ Біг")
async def run_h(message: Message):
    photo = "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a3/Ludovic_and_Lauren_%288425515069%29.jpg/640px-Ludovic_and_Lauren_%288425515069%29.jpg"
    caption = "🏃‍♂️ <b>КАТЕГОРІЯ: БІГ</b>\n\nОбирай кросівки з амортизацією та одяг Dri-Fit."
    try:
        await message.answer_photo(photo, caption=caption, parse_mode=ParseMode.HTML, reply_markup=run_shop_kb)
    except:
        await message.answer(caption, parse_mode=ParseMode.HTML, reply_markup=run_shop_kb)


@common_router.message(F.text == "🏋️‍♂️ Зал")
async def gym_h(message: Message):
    photo = "https://peaksport.com.ua/images_banner/%D0%9D%D0%BE%D0%B2%D0%BE%D1%81%D1%82%D0%B8/21%2C10%2C2021-statia-pol-02.jpg"
    caption = "🏋️‍♂️ <b>КАТЕГОРІЯ: ЗАЛ</b>\n\nОбирай взуття з пласкою підошвою та компресійний одяг."
    try:
        await message.answer_photo(photo, caption=caption, parse_mode=ParseMode.HTML, reply_markup=gym_shop_kb)
    except:
        await message.answer(caption, parse_mode=ParseMode.HTML, reply_markup=gym_shop_kb)


@common_router.message(F.text == "🧘‍♀️ Йога")
async def yoga_h(message: Message):
    photo = "https://opt-kolo.com.ua/content/uploads/images/sport-odezhda-dlya-jogi.jpg"
    caption = "🧘‍♀️ <b>КАТЕГОРІЯ: ЙОГА</b>\n\nГоловне — килимок та еластичний одяг."
    try:
        await message.answer_photo(photo, caption=caption, parse_mode=ParseMode.HTML, reply_markup=yoga_shop_kb)
    except:
        await message.answer(caption, parse_mode=ParseMode.HTML, reply_markup=yoga_shop_kb)


@common_router.message(F.text == "ℹ️ Про нас")
async def info_h(message: Message):
    text = (
        "ℹ️ <b>Про SmartSportBot v2.5</b>\n"
        "━━━━━━━━━━━━━━━━\n\n"
        "🤖 <b>Хто ми?</b>\n"
        "Це ваш розумний цифровий асистент для спорту та активного способу життя.\n\n"
        "🎯 <b>Що робить цей бот:</b>\n"
        "1️⃣ <b>Експертні поради:</b> Допомагає підібрати правильне екіпірування.\n"
        "2️⃣ <b>Аналіз погоди:</b> Перевіряє температуру у будь-якому місті.\n"
        "3️⃣ <b>Власний гаманець:</b> Вбудована система балансу та тестових покупок.\n\n"
        "<i>Ми робимо спорт технологічним та доступним!</i> 💪"
    )
    await message.answer(text, parse_mode=ParseMode.HTML)


@common_router.message(Command("help"))
@common_router.message(F.text == "🆘 Допомога")
async def help_h(message: Message):
    text = (
        "🆘 <b>ДОВІДНИК КОМАНД</b>\n\n"
        "🏁 <b>/start</b> — Головне меню\n"
        "📝 <b>/register</b> — Реєстрація\n"
        "💰 <b>/balance</b> — Перевірити рахунок\n"
        "💳 <b>/topup</b> — Поповнити баланс\n"
        "❓ <b>/help</b> — Ця довідка"
    )
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=main_kb)

# обробники для спілкування

# 1. Реакція на вітання
@common_router.message(F.text.lower().in_({"привіт", "добрий день", "hello", "hi", "вітаю", "хай", "доброго ранку", "добрий вечір"}))
async def greeting_handler(message: Message):
    await message.answer("Привіт! 👋 Чим можу допомогти сьогодні? Обирай категорію в меню!", reply_markup=main_kb)

# 2. Реакція на подяку
@common_router.message(F.text.lower().in_({"дякую", "спасибі", "thanks", "дяк", "danke", "сенк ю"}))
async def thanks_handler(message: Message):
    await message.answer("Будь ласка! 😉 Завжди радий допомогти. Звертайся ще!", reply_markup=main_kb)

# 3. Реакція на прощання
@common_router.message(F.text.lower().in_({"бувай", "до побачення", "папа", "bye", "goodbye", "на добраніч", "до зустрічі"}))
async def farewell_handler(message: Message):
    await message.answer("До зустрічі! 👋 Повертайтеся, коли будете готові до нових тренувань!", reply_markup=main_kb)

# 4. Реакція на похвалу/позитив
@common_router.message(F.text.lower().in_({"супер", "клас", "круто", "бомба", "вау", "cool", "wow", "great", "молодець"}))
async def praise_handler(message: Message):
    await message.answer("Дякую! 😎 Я стараюсь бути корисним. Продовжуємо в тому ж дусі!", reply_markup=main_kb)

# 5. Реакція на питання "Хто ти?"
@common_router.message(F.text.lower().contains("хто ти") | F.text.lower().contains("що ти вмієш"))
async def who_are_you_handler(message: Message):
    await message.answer(
        "Я — <b>SmartSportBot</b> 🤖\n"
        "Твій цифровий тренер і помічник.\n"
        "Натисни кнопку <b>ℹ️ Про нас</b>, щоб дізнатися деталі!",
        parse_mode=ParseMode.HTML,
        reply_markup=main_kb
    )

# 6. для всього іншого
@common_router.message()
async def unknown_message_handler(message: Message):
    await message.answer(
        "🤔 <b>Я не розумію цього повідомлення.</b>\n\n"
        "Я бот, тому розумію лише команди, натискання кнопок та прості фрази (привіт, дякую, бувай).\n"
        "Будь ласка, скористайтеся меню внизу екрану 👇",
        parse_mode=ParseMode.HTML,
        reply_markup=main_kb
    )