import asyncio
from States.group import Citation, CreateEvent, Delete, Answer, DiceWar, Help
from aiogram import Router,Bot,F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import UserDatabase
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
import logging
import random
from config import admin_id
router = Router()

async def scheduled_task(bot: Bot, chat_id: int, db: UserDatabase, event_id: int):
    if await db.event_continue_streak(event_id):
        await bot.send_message(chat_id=chat_id, text="⏰ Серия продлена!")

async def dice_war(bet,choice,message: Message,bot_choice, credits, db: UserDatabase, player_value):
    await asyncio.sleep(4)
    if player_value == choice:
        logging.info('Игрок выиграл')
        await message.answer('Ты выиграл...')
        if await db.update_user_param(message.from_user.id,'credits',credits+bet):
            logging.info('выигрыш начислен')
            await message.answer(f'*совершен перевод в размере {bet}*')
        else:
            logging.info('ошибка начисления кредитов')
            await message.answer('*ошибка перевода*')
        return 1
    else:
        await message.answer('Мой ход')
        msg = await message.answer_dice(emoji="🎲")
        await asyncio.sleep(4)
        value = msg.dice.value
        if value == bot_choice:
            logging.info('Игрок проиграл')
            await message.answer('Я выиграл! ЛООХ!')
            if await db.update_user_param(message.from_user.id, 'credits', credits - bet):
                logging.info('деньги проиграны')
                await message.answer(f'ты мне должен {bet} кредитов')
            else:
                logging.info('ошибка начисления кредитов')
                await message.answer('*ошибка перевода*')
            return 2
        else:
            logging.info('игра продолжается')
            await message.answer('Играем дальше!')
            return 3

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

    await state.clear()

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

    await state.clear()

@router.message(CreateEvent.waiting_for_event)
async def process_create_event(message: Message, db: UserDatabase, state: FSMContext, scheduler: AsyncIOScheduler):
    logging.info("PROCESS_CREATE_EVENT ВЫЗВАН")
    logging.info(f"Получено сообщение: {message.text}")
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

@router.message(DiceWar.waiting_for_bet)
async def process_dice_war(message: Message, db: UserDatabase, state: FSMContext):
    logging.info("активировано состояние BetDiceWar.waiting_for_bet_dice_war")
    if message.text:
        info = await db.get_user(message.from_user.id)
        if info is None:
            logging.info('ошибка получения данных пользователя')
            await message.answer('Хмм... какая-то проблема. У меня нет о тебе никаких данных. Так мы играть не сможем')
            state.clear()

        choice,bet = message.text.strip().split()
        if choice.isdigit() and bet.isdigit():
            choice = int(choice)
            bet = int(bet)
            if 1<=choice<=6 and bet>0:
                ch =[1,2,3,4,5,6]
                ch.remove(choice)
                bot_choice = random.choice(ch)
                await state.update_data(
                    bet=bet,
                    choice=choice,
                    bot_choice=bot_choice,
                    credits=info['credits']
                )
                await message.answer(f'Я выбрал {bot_choice}. Теперь бросай кубик!')
                await state.set_state(DiceWar.waiting_for_player_roll)

@router.message(DiceWar.waiting_for_player_roll, F.dice.emoji == "🎲")# сверяет пришедшее сообщение F.dice.emoji == "🎲"
async def process_player_roll(message: Message,db: UserDatabase,state: FSMContext):
    player_value = message.dice.value

    data = await state.get_data()

    bet = data['bet']
    choice = data['choice']
    bot_choice = data['bot_choice']
    credits = data['credits']

    logging.info(f"Игрок выбросил: {player_value}")

    result = await dice_war(
        bet=bet,
        choice=choice,
        player_value=player_value,
        message=message,
        bot_choice=bot_choice,
        credits=credits,
        db=db
    )

    if result in (1, 2):
        await state.set_state(DiceWar.waiting_for_bet)
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(
            text="Стоп",
            callback_data="stop_dice_war"
        ))
        builder.adjust(1)
        await message.answer("Хочешь продолжить? Если да - делай выбор, ставку!", reply_markup=builder.as_markup())

@router.message(Help.waiting_for_help)
async def process_help(message: Message, db: UserDatabase):
    info= await db.get_user(message.from_user.id)
    username = info["username"]
    await message.bot.send_message(admin_id, f'\"{message.text}\"\n- от {username}')