from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from config import admin_id
from States.group import Delete
import html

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

@router.callback_query(F.data == "delete_me")
async def delete_me(callback: CallbackQuery, db: UserDatabase):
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

@router.callback_query(F.data == "del_profile")
async def del_profile(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id == admin_id:
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(text="Снести всю базу", callback_data="delete_all"))
        builder.add(InlineKeyboardButton(text="Удалить себя", callback_data="delete_admin"))
        builder.adjust(1)
        await callback.message.edit_text('Что именно удалить?', reply_markup=builder.as_markup())
    else:
        await callback.message.edit_text("Вы уверены, что хотите удалить аккаунт? Напишите да/нет")
        await state.set_state(Delete.waiting_for_delete)

@router.callback_query(F.data == "user_info")
async def process_user_info(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()

    user = await db.get_user(callback.from_user.id)
    if user:
        text = format_user_profile(user)
        try:
            await callback.message.edit_text(text) #!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        except Exception:
            await callback.message.answer(text)
    else:
        try:
            await callback.message.edit_text("❌ Вы не зарегистрированы. Напишите /start")
        except Exception:
            await callback.message.answer("❌ Вы не зарегистрированы. Напишите /start")