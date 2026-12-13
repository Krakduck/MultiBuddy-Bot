from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message
import logging
import html
from database import UserDatabase
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
import random
from google import genai
from config import api_key

client = genai.Client(api_key=api_key)

with open('all_image_links.txt') as f:
    s = f.readlines()

router = Router()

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
    await message.answer(mes, parse_mode="HTML")

@router.message(Command("save"))
async def save_reply_message(message: Message, db: UserDatabase):
    if not message.reply_to_message:
        await message.answer("❌ Эту команду нужно вызывать в ответ на сообщение, которое вы хотите сохранить!")
        return

    target_message = message.reply_to_message
    text=target_message.text
    tg_id = target_message.from_user.id
    if await db.save_citation(tg_id, text):
        await message.answer("Сообщение успешно сохранено!")
    else:
        await message.answer("Произошла ошибка сохранения!")

@router.message(Command("game"))
async def save_reply_message(message: Message):
    logging.info('введена команда games')
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="\"Битва за число\" (кости)",
        callback_data="dice_war"
    ))
    builder.adjust(1)
    await message.answer("Выбери игру по душе. Правила расскажу позже", reply_markup=builder.as_markup())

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
    builder.add(InlineKeyboardButton(
        text="Удалить цитаты",
        callback_data="del_citations"
    ))
    builder.adjust(1)
    await message.answer("Выбери, что тебя интересует 👇",reply_markup=builder.as_markup())

@router.message(Command("event"))
async def counter(message: Message):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Показать события",
        callback_data="view_event"
    ))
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
    await message.answer( "Выбери, что тебя интересует 👇", reply_markup=builder.as_markup())

@router.message(F.text.startwith('@'))
async def echo_message(message: Message, db: UserDatabase):
    text = message.text.split()
    words = [i for i in text if '@' in i]
    for word in words:
        logging.info(word)
        tg_id =await db.get_user_by_username(word)
        logging.info(f"tg_id {tg_id}")
        data=await db.get_user(tg_id)
        logging.info(f"ответ пользователя {data}")
        if data:
            mes=data['auto_answer']
            if mes is None:
                 continue
            else:
                await message.answer(f'{word} тебе ответил: "{mes}"')

@router.message(Command("mems"))
async def echo_message(message: Message):
    rs=random.choice(s)
    await message.answer_photo(photo=rs)

@router.message(Command("ask"))
async def ask_genai(message: Message):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Привет! Расскажи короткую шутку."
    )
    await message.answer(response.text)
    await message.answer(response.candidates)

@router.message()
async def reply_message(message: Message):
    s=message.text.strip().lower()
    if "пошел нахуй" in s or "пошел на хуй" in s :
        await message.answer_photo(photo="https://i.pinimg.com/736x/d2/12/3c/d2123c4a02915a160a1bcb0d6d450919.jpg")