import os

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.types import Message
from aiogram.filters.command import CommandStart
from aiogram.enums import ParseMode

TELEGRAM_API_TOKEN = os.getenv("TELEGRAM_API_TOKEN")


bot = Bot(TELEGRAM_API_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Привет! Ты запустил моего помощника.")

@dp.message(lambda msg: "привет" in msg.text.lower())
async def handle_hello(message: Message):
    await message.answer(f"Здравствуй, {message.from_user.full_name}!")

if __name__ == "__main__":
    dp.run_polling(bot)