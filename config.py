import os
from dotenv import load_dotenv

# завантаження змінних середовища .env
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN")
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")