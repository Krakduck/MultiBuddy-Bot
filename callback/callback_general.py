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
        f"Статус: {'Администратор' if user_data['is_admin'] else 'Пользователь'}"
    )

@router.callback_query(F.data == "delete_admin")
async def delete_admin(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    if await db.delete_user(callback.from_user.id):
        try:
            await callback.message.edit_message_text("Ваш аккаунт удален")
        except:
            await callback.message.answer("<UNK> <UNK> <UNK>")
    else:
        try:
            await callback.message.edit_message_text("Что-то пошло не так")
        except:
            await callback.message.answer("Что-то пошло не так")

@router.callback_query(F.data == "delete_all")
async def delete_all(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    if await db.delete_all_users():
        try:
            await callback.message.edit_message_text("База успешна удалена")
        except:
            await callback.message.answer("База успешна удалена")
    else:
        try:
            await callback.message.edit_message_text("Что-то пошло не так")
        except:
            await callback.message.answer("Что-то пошло не так")

@router.callback_query(F.data == "user_info")
async def process_user_info(callback: CallbackQuery, db: UserDatabase):
    # Гасим анимацию загрузки на кнопке
    await callback.answer()

    user = await db.get_user(callback.from_user.id)
    if user:
        text = format_user_profile(user)  # Используем общую функцию
        try:
            await callback.message.edit_message_text(text)
        except:
            await callback.message.answer(text)
    else:
        try:
            await callback.message.edit_message_text("❌ Вы не зарегистрированы. Напишите /start")
        except:
            await callback.message.answer("❌ Вы не зарегистрированы. Напишите /start")