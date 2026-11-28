import asyncio
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command
from aiogram.filters.callback_data import CallbackData
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from database import UserDatabase
from commands import general,entertainment
from callback import callback_general
from callback import callback_entertainment
from States import state
from config import bot_token
import logging

# Создаем роутер (маршрутизатор) для наших обработчиков
router = Router()

async def main():
    bot = Bot(token=bot_token)
    dp=Dispatcher()
    db=UserDatabase()

    # 1. Инициализируем ЕДИНОЕ соединение с БД перед созданием таблиц
    await db.connect()

    # 2. Подключаем обработчики
    dp.include_router(router)
    dp.include_router(general.router)
    dp.include_router(entertainment.router)

    dp.include_router(callback_general.router)
    dp.include_router(callback_entertainment.router)

    dp.include_router(state.router)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        handlers=[
            logging.StreamHandler()
        ],
        force=True
    )

    # 3. А вот так мы запускаем создание таблицы при старте!
    print("Создаем таблицы в базе данных...")
    await db.create_table()

    # Инициализируем планировщик
    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.start()

    # 4. Запускаем бота (polling)
    print("Бот успешно запущен!")
    await dp.start_polling(bot,db=db, scheduler=scheduler)

if __name__ == "__main__":
    asyncio.run(main())

