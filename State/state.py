from State.group import Citation, CreateEvent, Delete, Answer, Spent
from aiogram import Router,Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import UserDatabase
from apscheduler.schedulers.asyncio import AsyncIOScheduler

router = Router()

async def scheduled_task(bot: Bot, chat_id: int, db: UserDatabase, event_id: int):
    if await db.event_continue_streak(event_id):
        await bot.send_message(chat_id=chat_id, text="⏰ Серия продлена!")

@router.message(Delete.waiting_for_delete)
async def delete_user(message: Message, state: FSMContext, db: UserDatabase):
    if message.text.strip().lower() == "да":
        await db.delete_user(message.from_user.id)
        await state.clear()
    elif message.text.strip().lower() == "нет":
        await message.answer("Операция прекращена")
        await state.clear()
    else:
        await message.answer("Напишите да/нет")

@router.message(Spent.waiting_for_spent)
async def process_spent(message: Message, state: FSMContext, db: UserDatabase):
    data = message.text.strip().split()
    if len(data) == 3:
        amount_str,description,target=data
        buyer_id= message.from_user.id
        # 1. Проверяем сумму
        try:
            amount = float(amount_str)
        except ValueError:
            await message.answer("❌ Сумма должна быть числом!")
            return
        # 2. Определяем должника
        if target.lower() == "все":
            debtor_id = None
        else:
            # Ищем ID пользователя среди упоминаний в сообщении
            #debtor_id = None
            #if message.entities:
            #    for entity in message.entities:
            #        if entity.type == "text_mention":  # Если у пользователя нет @username, но его имя кликабельно
            #            debtor_id = entity.user.id
            #        elif entity.type == "mention":  # Если это обычный @username
            #            # Для обычного mention нам придется спросить нашу БД,
            #            # успел ли этот @username хоть раз отметиться в боте
            #            debtor_id = await db.get_user_by_username(target)
            debtor_id=await db.get_user_by_username(target.lower())

        # 3. Записываем в базу
        if target.lower() != "все" and debtor_id is None:
             await message.answer("❌ Я не знаю этого пользователя. Пусть он сначала напишет мне в ЛС /start")
             return

        await db.add_transaction(message.chat.id, buyer_id, amount, description, debtor_id)
        await message.answer(f"✅ Трата успешно записана!")
        await state.clear()
    else:
        await message.answer("❌ Неверный формат. Нужно: `Сумма Описание Кому`")

@router.message(Answer.waiting_for_answer)
async def process_answer(message: Message, db: UserDatabase, state: FSMContext):
    text =message.text.strip().lower()
    if await db.update_user_param(message.from_user.id,'auto_answer',text):
        await message.answer('Фраза успешно изменена!')
    await state.clear()

@router.message(Citation.waiting_for_citation)
async def process_someone_citations(message: Message, db: UserDatabase, state: FSMContext):
    if len(message.text.strip().split()) == 1:
        tg_id= await db.get_user_by_username(message.text)
        data = await db.get_citation(tg_id)
        mes=f'Вот все цитаты {message.text}:\n\n'
        for cit in data:
            mes+=f'"{cit}"\n'
        await message.answer(mes)
        await state.clear()
    else:
        await message.answer("Отправь ТОЛЬКО юз человека ")

@router.message(CreateEvent.waiting_for_event)
async def process_create_event(message: Message, db: UserDatabase, state: FSMContext, scheduler: AsyncIOScheduler):
    current_chat_id = message.chat.id
    # Добавляем задачу (Job)
    data = await state.get_data()
    counter_type = data.get("counter_type")
    text = message.text.strip()
    event_id = await db.add_event(0, text, counter_type)
    if event_id is not None:
        scheduler.add_job(
            scheduled_task,
            trigger='cron',
            hour=0,
            minute=0,
            kwargs={
                'bot': message.bot,  # Передаем живой объект бота из message
                'chat_id': current_chat_id,
                'db': db,  # Передаем нашу базу
                'event_id': event_id  # Передаем ID события
            },
            id=f"job_{current_chat_id}_{event_id}"
            # Делаем ID уникальным, чтобы задачи разных чатов не затирали друг друга
        )
        await message.answer('Событие добавлено!')
    else:
        await message.answer('Ошибка добавления!')

    await state.clear()