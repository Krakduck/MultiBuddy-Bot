from States.group import Citation, CreateEvent, Delete, Answer, BetDiceWar
from aiogram import Router,Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import UserDatabase
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
import logging
import time
import random
router = Router()

async def scheduled_task(bot: Bot, chat_id: int, db: UserDatabase, event_id: int):
    if await db.event_continue_streak(event_id):
        await bot.send_message(chat_id=chat_id, text="⏰ Серия продлена!")

async def dice_war(bet,choice,message: Message,bot_choice, db: UserDatabase):
    logging.info('обработчик ходов dice_war запущен')
    info = await db.get_user(message.from_user.id)
    if info is None:
        logging.info('ошибка получения данных пользователя')
        await message.answer('Хмм... какая-то проблема. У меня нет о тебе никаких данных. Так мы играть не сможем')
        return 0
    msg = await message.answer_dice(emoji="🎲")
    time.sleep(4)
    value = msg.dice.value

    if value == choice:
        logging.info('Игрок выиграл')
        await message.answer('Ты выиграл...')
        if await db.update_user_param(message.from_user.id,'credits',info['credits']+bet):
            logging.info('выигрыш начислен')
            await message.answer(f'*совершен перевод в размере {bet}*')
        else:
            logging.info('ошибка начисления кредитов')
            await message.answer('*ошибка перевода*')
        return 1
    else:
        await message.answer('Мой ход')
        msg = await message.answer_dice(emoji="🎲")
        time.sleep(5)
        value = msg.dice.value
        if value == bot_choice:
            logging.info('Игрок проиграл')
            await message.answer('Я выиграл! ЛООХ!')
            if await db.update_user_param(message.from_user.id, 'credits', info['credits'] - bet):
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

    await state.clear(Delete.waiting_for_delete)

@router.message(Answer.waiting_for_answer)
async def process_answer(message: Message, db: UserDatabase, state: FSMContext):
    text =message.text.strip().lower()
    if await db.update_user_param(message.from_user.id,'auto_answer',text):
        await message.answer('Фраза успешно изменена!')

    await state.clear(Answer.waiting_for_answer)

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

    await state.clear(Citation.waiting_for_citation)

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

    await state.clear(CreateEvent.waiting_for_event)

@router.message(BetDiceWar.waiting_for_bet_dice_war)
async def process_create_event(message: Message, db: UserDatabase, state: FSMContext):
    logging.info("активировано состояние BetDiceWar.waiting_for_bet_dice_war")
    if message.text:
        choice,bet = message.text.strip().split()
        if choice.isdigit() and bet.isdigit():
            choice = int(choice)
            bet = int(bet)
            if 1<=choice<=6 and bet>0:
                ch =[1,2,3,4,5,6]
                ch.remove(choice)
                bot_choice = random.choice(ch)
                await message.answer(f'Я выбрал {bot_choice}')

                while True:
                    res = await dice_war(bet, choice, message, bot_choice,db=db)
                    if res == 3:
                        continue
                    elif res == 1 or res == 2:
                        logging.info('while true завершен')
                        builder = InlineKeyboardBuilder()
                        builder.add(InlineKeyboardButton(
                            text="Стоп",
                            callback_data="stop_dice_war"
                        ))
                        builder.adjust(1)
                        await message.answer("Хочешь продолжить? Если да - делай выбор, ставку!", reply_markup=builder.as_markup())
                        break
                    elif res == 0:
                        logging.info('while true завершен с ошибкой')
                        state.clear(Delete.waiting_for_bet_dice_war)
                        break
            else:
                await message.answer('Ну логически подумай, у кубика 6 сторон, значит ты должен загадать число от 1 до 6. А ставка должна быть больше 0')
        else:
            await message.answer('Ты должен написать числа!')



    #number=''
    #if message.text:
    #    if message.text in '123456':
    #        number = message.text
    #        await message.answer('я сделаю ставку пожалуй нааа...\n'
    #                             f'число {random.randint(1, 6)}')
    #    elif 'стоп' in message.text:
    #        await message.answer('Игра остановлена. Запустите заново через команду')
    #        state.clear()
    #elif message.dice and message.dice.emoji=='🎲':
    #    if message.dice.value == number:
    #        await message.answer('Ты выиграл! Вот твои заслуженные ')