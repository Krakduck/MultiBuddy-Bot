from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from database import UserDatabase
from state.group import Delete
from config import admin_id

router = Router()

@router.message(Command('start'))
async def start_reg(message: Message, db: UserDatabase):
    if await db.get_user(message.from_user.id) is None:
        user_id = message.from_user.id
        name = f"@{message.from_user.username}" if message.from_user.username else f"Пользователь_{message.from_user.id}"
        is_admin = False
        if user_id == 1422346075:
            is_admin = True
        await db.add_user(user_id, is_admin, name, None)
        try:
            await message.edit_text('Пожалуйста, измените имя в настройках профиля, чтобы участники беседы понимали кто Вы')
        except:
            await message.answer('Пожалуйста, измените имя в настройках профиля, чтобы участники беседы понимали кто Вы')
    await help_user(message)

@router.message(Command("profile"))
async def call_menu(message: Message):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="👤 Мой профиль",
        callback_data="user_info"
    ))
    builder.add(InlineKeyboardButton(
        text="📝 Задать ответ на пинг",
        callback_data="auto_answer"
    ))
    builder.adjust(1)
    try:
        await message.edit_text( "Выбери, что тебя интересует 👇", reply_markup=builder.as_markup())
    except:
        await message.answer( "Выбери, что тебя интересует 👇", reply_markup=builder.as_markup())

@router.message(Command("del_profile"))
async def del_profile(message: Message, state: FSMContext):
    if message.from_user.id == admin_id:
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(text="Снести всю базу", callback_data="delete_all"))
        builder.add(InlineKeyboardButton(text="Удалить себя", callback_data="delete_admin"))
        builder.adjust(1)
        try:
            await message.edit_text('Что именно удалить?', reply_markup=builder.as_markup())
        except:
            await message.answer('Что именно удалить?', reply_markup=builder.as_markup())
    else:
        try:
            await message.edit_text("Вы уверены, что хотите удалить аккаунт? Напишите да/нет")
        except:
            await message.answer("Вы уверены, что хотите удалить аккаунт? Напишите да/нет")
        await state.set_state(Delete.waiting_for_delete)

@router.message(Command("help"))
async def help_user(message: Message):
    help_text = (
        "🤖 **Многофункциональный Бот-Помощник**\n\n"

        "💰 **РАСХОДЫ И ДОЛГИ**\n"
        "🔹 /spent — Добавить новую трату (например: `1000 пицца все` или `25 вода @username`).\n"
        "🔹 /debts — Показать баланс чата и оптимальную цепочку переводов для закрытия долгов.\n"
        "🔹 /clear_debt — Сбросить всю историю трат группы (доступно только админам).\n\n"

        "📅 **ОТ СЛЕЖИВАНИЕ СОБЫТИЙ И СЕРИЙ**\n"
        "🔹 /event — Меню управления событиями. Позволяет создавать и удалять трекеры, а также продлевать серии дней вручную или автоматически.\n\n"

        "💬 **ЦИТАТНИК**\n"
        "🔹 /save — Сохранить сообщение в базу цитат (вызывать *в ответ* на нужное сообщение).\n"
        "🔹 /citations — Посмотреть все сохраненные цитаты или найти фразы конкретного человека.\n\n"

        "⚙️ **ПРОЧЕЕ И НАСТРОЙКИ**\n"
        "🔹 /profile — Настройки твоего профиля (изменение имени, установка автоответа на пинг).\n"
        "🔹 /random — Выбрать случайного участника беседы.\n"
        "🔹 /all — Тегнуть всех зарегистрированных участников чата.\n"
        "🔹 /del_profile — Удалить свой аккаунт или очистить базу (для админов)."
    )
    try:
        await message.edit_text(help_text, parse_mode="Markdown")
    except:
        await message.answer(help_text, parse_mode="Markdown")


