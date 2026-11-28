from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from config import admin_id

from database import UserDatabase
from States.group import Citation, CreateEvent, Answer
from aiogram.filters.callback_data import CallbackData
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
import logging

router = Router()

class DeleteEventCallback(CallbackData, prefix="del_evt"):
    event_id: int

class ContinueEventCallback(CallbackData, prefix="cont_evt"):
    event_id: int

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

@router.callback_query(F.data == "someone_citations")
async def someone_citations(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer('Напиши юз человека, чьи цитаты хочешь посмотреть ')
    await state.set_state(Citation.waiting_for_citation)

@router.callback_query(F.data == "del_citations")
async def process_all_citations(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    if callback.message.from_user.id==admin_id:
        if await db.delete_citation():
            await callback.message.answer("Все цитаты удалены")
        else:
            await callback.message.answer("Ошибка удаления")
    else:
        await callback.message.answer("У вас нет прав админа")

@router.callback_query(F.data == "view_event")
async def someone_citations(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    data = await db.get_all_event()
    if data:
        msg=''
        for event in data:
            text = event[2]
            streak = event[1]
            msg+=f'\"{text}\" - {streak} дней\n'
        try:
            await callback.message.edit_text(msg)
        except Exception:
            await callback.message.answer(msg)
    else:
        try:
            await callback.message.edit_text("У вас пока нет созданных событий.")
        except Exception:
            await callback.message.answer("У вас пока нет созданных событий.")

@router.callback_query(F.data == "create_event")
async def create_event(callback: CallbackQuery):
    await callback.answer()
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Автоматическое продление серии",
        callback_data="auto_counter"
    ))
    builder.add(InlineKeyboardButton(
        text="Ручное продление серии",
        callback_data="manual_counter"
    ))
    builder.adjust(1)
    try:
        await callback.message.edit_text("Выберите режим события", reply_markup=builder.as_markup())
    except Exception:
        await callback.message.answer("Выберите режим события", reply_markup=builder.as_markup())

@router.callback_query(F.data == "del_event")
async def delete_event(callback: CallbackQuery, db: UserDatabase):
    await callback.answer()
    builder = InlineKeyboardBuilder()
    data = await db.get_all_event()
    if data:
        for event in data:
            text = event[2]
            ev_id=event[0]
            builder.add(InlineKeyboardButton(
                text=text,
                callback_data=DeleteEventCallback(event_id=ev_id).pack()
            ))
        builder.adjust(1)
        try:
            await callback.message.edit_text("Выберите событие для удаления:", reply_markup=builder.as_markup())
        except Exception:
            await callback.message.answer("Выберите событие для удаления:", reply_markup=builder.as_markup())
    else:
        try:
            await callback.message.edit_text("У вас пока нет созданных событий.")
        except Exception:
            await callback.message.answer("У вас пока нет созданных событий.")

@router.callback_query(F.data == "continue_event")
async def continue_event(callback: CallbackQuery,  db: UserDatabase):
    await callback.answer()
    builder = InlineKeyboardBuilder()
    data = await db.get_all_event()
    if data:
        for event in data:
            if event[3]=='manual':
                text = event[2]
                ev_id = event[0]
                builder.add(InlineKeyboardButton(
                    text=text,
                    callback_data=ContinueEventCallback(event_id=ev_id).pack()
                ))
        builder.adjust(1)
        try:
            await callback.message.edit_text("Выберите событие для продления серии:", reply_markup=builder.as_markup())
        except Exception:
            await callback.message.answer("Выберите событие для продления серии:", reply_markup=builder.as_markup())
    else:
        try:
            await callback.message.edit_text("У вас пока нет созданных событий.")
        except Exception:
            await callback.message.answer("У вас пока нет созданных событий.")

@router.callback_query(F.data == "auto_counter")
async def auto_counter(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(counter_type="auto")
    try:
        await callback.message.edit_text('Напиши название события')
    except Exception:
        await callback.message.answer('Напиши название события')
    await state.set_state(CreateEvent.waiting_for_event)
    logging.info(f"Установлено состояние: {await state.get_state()}")

@router.callback_query(F.data == "manual_counter")
async def manual_counter(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(counter_type="manual")
    try:
        await callback.message.edit_text('Напиши название события')
    except Exception:
        await callback.message.answer('Напиши название события')
    await state.set_state(CreateEvent.waiting_for_event)
    logging.info(f"Установлено состояние: {await state.get_state()}")

@router.callback_query(F.data == "auto_answer")
async def set_auto_answer(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    try:
        await callback.message.edit_text('Напишите в чат фразу, которой бот будет отвечать на то, когда вас упоминают')
    except Exception:
        await callback.message.answer('Напишите в чат фразу, которой бот будет отвечать на то, когда вас упоминают')
    await state.set_state(Answer.waiting_for_answer)

@router.callback_query(DeleteEventCallback.filter())
async def process_delete_event(callback: CallbackQuery, callback_data: DeleteEventCallback, db: UserDatabase):
    target_id = callback_data.event_id
    await db.delete_event(target_id)
    try:
        await callback.message.edit_text("Событие успешно удалено!")
    except Exception:
        await callback.message.answer("Событие успешно удалено!")

@router.callback_query(ContinueEventCallback.filter())
async def process_continue_event(callback: CallbackQuery, callback_data: ContinueEventCallback, db: UserDatabase):
    target_id = callback_data.event_id
    if await db.event_continue_streak(target_id):
        try:
            await callback.message.edit_text("Событие успешно продлено!")
        except Exception:
            await callback.message.answer("Событие успешно продлено!")
    else:
        try:
            await callback.message.edit_text("Ошибка продления!")
        except Exception:
            await callback.message.answer("Ошибка продления!")