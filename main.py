import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import ErrorEvent
from config import BOT_TOKEN
from database import init_db
# імпорт роутерів
from handlers_common import common_router
from handlers_pay import pay_router


# Налаштування логування
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        handlers=[
            logging.FileHandler("bot.log", encoding="utf-8"),  # Запис у файл
            logging.StreamHandler(sys.stdout)  # Вивід у консоль
        ]
    )


async def main():
    # 1. Запуск логування
    setup_logging()
    logging.info(" СТАРТ БОТА")

    # 2. Ініціалізація БД
    try:
        init_db()
        logging.info("База даних успішно підключена.")
    except Exception as e:
        logging.critical(f"Помилка при підключенні до БД: {e}")
        return

    # 3. Створення бота і диспетчера
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    # 4. Підключення роутерів
    dp.include_router(pay_router)
    dp.include_router(common_router)

    # 5. Глобальний обробник помилок (Catch-all)
    # Якщо в якомусь хендлері станеться аварія, цей код її перехопить і запише в лог
    @dp.error()
    async def global_error_handler(event: ErrorEvent):
        logging.error(f"Критична помилка в обробнику: {event.exception}", exc_info=True)

    # 6. Запуск polling
    print("✅ Бот успішно запущено! (Логи пишуться у bot.log)")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logging.error(f"Помилка під час роботи бота: {e}")
    finally:
        logging.info("--- БОТ ЗУПИНЕНО ---")
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот вимкнено вручну.")