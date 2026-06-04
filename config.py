# config.py
import os
import logging
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise ValueError("❌ BOT_TOKEN not found in .env file!")

# Example admin ID – 🔴 CHANGE THIS TO YOUR REAL TELEGRAM ID
ADMIN_IDS = [1476990814] # TODO: replace with your own numeric Telegram user ID

# Logging configuration
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
