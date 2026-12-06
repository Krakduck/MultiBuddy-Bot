from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from database import UserDatabase
from States.group import Citation, BetDiceWar
from aiogram.filters.callback_data import CallbackData
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
import logging

router = Router()

@router.callback_query(F.data == "dice_war")
async def process_all_citations(callback: CallbackQuery, state: FSMContext):
    logging.info('сработал callback dice_war')
    await callback.answer()
    await callback.message.answer("Сначала загадай число и сделай ставку. Я сделаю такую же. Напиши сначала загаданное число, потом ставку")
    await state.set_state(BetDiceWar.waiting_for_bet_dice_war)

@router.callback_query(F.data == "stop_dice_war")
async def process_all_citations(callback: CallbackQuery, state: FSMContext):
    logging.info('сработал callback continue_dice_war')
    await callback.answer()
    await callback.message.answer("Игра завершена")
    await state.clear_state(BetDiceWar.waiting_for_bet_dice_war)

@router.callback_query(F.data == "all_citations")
async def process_all_citations(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    data = await db.get_all_citation()
    mes=''
    for cit in data:
        tg_id, citation = cit
        user_info=await db.get_user(tg_id)
        username = user_info['username']
        mes+=f'{username} сказал:\n"{citation}"\n\n'
    if mes:
        await callback.message.answer(mes)
    else:
        await callback.message.answer("У вас пока нет цитат")

@router.callback_query(F.data == "someone_citations")
async def someone_citations(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer('Напиши юз человека, чьи цитаты хочешь посмотреть ')
    await state.set_state(Citation.waiting_for_citation)

@router.callback_query(F.data == "del_citations")
async def process_all_citations(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    if await db.delete_citation():
        await callback.message.answer("Все цитаты удалены")
    else:
        await callback.message.answer("Ошибка удаления")
