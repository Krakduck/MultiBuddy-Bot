from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
import random
import html
from database import UserDatabase
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

router = Router()

@router.message(Command("random"))
async def random_user(message: Message, db: UserDatabase):
    users = await db.get_all_users_id()
    if users:
        random_id = random.choice(users)
        user_data=await db.get_user(random_id)
        # html.escape превратит небезопасные <, >, & в безопасные сущности
        safe_name = html.escape(user_data['username'])
        mes = f'<a href="tg://user?id={random_id}">{safe_name}</a>'
        try:
            await message.edit_text(mes, parse_mode="HTML")
        except:
            await message.answer(mes, parse_mode="HTML")

@router.message(Command("all"))
async def all_user(message: Message, db: UserDatabase):
    mes=''
    users = await db.get_all_users_id()
    for user_id in users:
        # Получаем данные пользователя по его ID
        user_data = await db.get_user(user_id)
        if user_data:
            safe_name = html.escape(user_data['username'])
            mes += f'<a href="tg://user?id={user_id}">{safe_name}</a> '
    try:
        await message.edit_text(mes, parse_mode="HTML")
    except:
        await message.answer(mes, parse_mode="HTML")

@router.message(Command("save"))
async def save_reply_message(message: Message, db: UserDatabase):
    if not message.reply_to_message:
        try:
            await message.edit_text("❌ Эту команду нужно вызывать в ответ на сообщение, которое вы хотите сохранить!")
        except:
            await message.answer("❌ Эту команду нужно вызывать в ответ на сообщение, которое вы хотите сохранить!")
        return

    target_message = message.reply_to_message
    text=target_message.text
    tg_id = target_message.from_user.id
    if await db.save_citation(tg_id, text):
        try:
            await message.edit_text("Сообщение успешно сохранено!")
        except:
            await message.answer("Сообщение успешно сохранено!")
    else:
        try:
            await message.edit_text("Произошла ошибка сохранения!")
        except:
            await message.answer("Произошла ошибка сохранения!")

@router.message(Command("citations"))
async def citations(message: Message):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Все цитаты",
        callback_data="all_citations"
    ))
    builder.add(InlineKeyboardButton(
        text="Цитаты конкретного человека",
        callback_data="someone_citations"
    ))
    builder.adjust(1)
    try:
        await message.edit_text("Выбери, что тебя интересует 👇",reply_markup=builder.as_markup())
    except:
        await message.answer("Выбери, что тебя интересует 👇",reply_markup=builder.as_markup())

@router.message(Command("event"))
async def counter(message: Message):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Создать событие",
        callback_data="create_event"
    ))
    builder.add(InlineKeyboardButton(
        text="Удалить событие",
        callback_data="del_event"
    ))
    builder.add(InlineKeyboardButton(
        text="Продлить вручную",
        callback_data="continue_event"
    ))
    builder.adjust(1)
    try:
        await message.edit_text( "Выбери, что тебя интересует 👇", reply_markup=builder.as_markup())
    except:
        await message.answer( "Выбери, что тебя интересует 👇", reply_markup=builder.as_markup())

@router.message()
async def echo_message(message: Message, db: UserDatabase):
    if message.text and '@' in message.text:
        text = message.text.split()
        words = [i for i in text if '@' in i]
        for word in words:
            #tg_id = None
            #if message.entities:
            #    for entity in message.entities:
            #        if entity.type == "text_mention":  # Если у пользователя нет @username, но его имя кликабельно
            #            tg_id = entity.user.id
            #        elif entity.type == "mention":  # Если это обычный @username
            #            # Для обычного mention нам придется спросить нашу БД,
            #            # успел ли этот @username хоть раз отметиться в боте
            #            tg_id = await db.get_user_by_username(word)
            tg_id =await db.get_user_by_username(word.lower())
            data=await db.get_user(tg_id)
            if data:
                mes=data['auto_answer']
                if mes is None:
                    continue
                else:
                    try:
                        await message.edit_text(f'{word} сказал/а: "{mes}"')
                    except:
                        await message.answer(f'{word} сказал/а: "{mes}"')