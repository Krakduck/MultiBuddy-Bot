from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from States.group import Help
from database import UserDatabase
from config import admin_id

router = Router()

@router.message(Command('start'))
async def start_reg(message: Message, db: UserDatabase):
    if await db.get_user(message.from_user.id) is None:
        user_id = message.from_user.id
        name = f"@{message.from_user.username}" if message.from_user.username else f"Пользователь_{message.from_user.id}"
        is_admin = False
        if user_id == admin_id:
            is_admin = True
        await db.add_user(user_id, is_admin, name, None, 1000)

    help_text = (
        "/event — Меню управления событиями. Позволяет создавать и удалять трекеры, а также продлевать серии дней вручную или автоматически.\n\n"
        "/save — Сохранить сообщение в базу цитат.\n"
        "/citations — Посмотреть все сохраненные цитаты или найти фразы конкретного человека.\n\n"
        "/profile — Настройки твоего профиля.\n"
        "/random — Выбрать случайного участника беседы.\n"
        "/all — Тегнуть всех зарегистрированных участников чата.\n"
        "/mems — рандомный мем.\n"
        "/help — написать админу.\n"
        "/stop — аварийная команда для отключения всех состояния ожидания сообщения"
    )
    await message.answer(help_text, parse_mode="Markdown")

@router.message(Command("profile"))
async def call_menu(message: Message):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="👤 Мой профиль",
        callback_data="user_info"
    ))
    builder.add(InlineKeyboardButton(
        text="Удалить профиль",
        callback_data="del_profile"
    ))
    builder.add(InlineKeyboardButton(
        text="📝 Задать ответ на пинг",
        callback_data="auto_answer"
    ))
    builder.adjust(1)
    await message.answer( "Выбери, что тебя интересует 👇", reply_markup=builder.as_markup())

@router.message(Command("help"))
async def help_user(message: Message,state: FSMContext):
    await message.answer('Напиши, что передать админу (по поводу мемов не писать. Ему лень их чистить)')
    await state.set_state(Help.waiting_for_help)

@router.message(Command("stop"))
async def stop(message: Message,state: FSMContext):
    await message.answer('Все ожидания сброшены')
    await state.clear_state()