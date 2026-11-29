from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from database import UserDatabase

router = Router()

def format_user_profile(user_data: dict) -> str:
    return (
        f"👤 **Профиль пользователя**\n\n"
        f"ID: `{user_data['telegram_id']}`\n"
        f"Имя: {user_data['username']}\n"
        f"Статус: {'Администратор' if user_data['is_admin'] else 'Пользователь'}\n"
        f"Счет: {user_data['credits']}\n"
    )

@router.callback_query(F.data == "delete_admin")
async def delete_admin(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    if await db.delete_user(callback.from_user.id):
        try:
            await callback.message.edit_text("Ваш аккаунт удален")
        except Exception:
            await callback.message.answer("Ваш аккаунт удален")
    else:
        try:
            await callback.message.edit_text("Что-то пошло не так")
        except Exception:
            await callback.message.answer("Что-то пошло не так")

@router.callback_query(F.data == "delete_all")
async def delete_all(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    if await db.delete_all_users():
        try:
            await callback.message.edit_text("База успешна удалена")
        except Exception:
            await callback.message.answer("База успешна удалена")
    else:
        try:
            await callback.message.edit_text("Что-то пошло не так")
        except Exception:
            await callback.message.answer("Что-то пошло не так")

@router.callback_query(F.data == "user_info")
async def process_user_info(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()

    user = await db.get_user(callback.from_user.id)
    if user:
        text = format_user_profile(user)
        try:
            await callback.message.edit_text(text, parse_mode="Markdown")
        except Exception:
            await callback.message.answer(text, parse_mode="Markdown")
    else:
        try:
            await callback.message.edit_text("❌ Вы не зарегистрированы. Напишите /start")
        except Exception:
            await callback.message.answer("❌ Вы не зарегистрированы. Напишите /start")