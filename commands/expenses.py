from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import UserDatabase
from state.group import Spent
from config import admin_id

router = Router()

@router.message(Command("spent"))
async def spent(message: Message, state: FSMContext):
    try:
        await message.edit_text('Напиши сообщение в формате "сумма описание имя"\n'
                         'К примеру, 1000 пицца все,\n'
                         '25 рублей вода @123.\n'
                         'Учти, что в поле "имя" нужно писать либо юзернейм человека, либо "все"')
    except:
        await message.answer('Напиши сообщение в формате "сумма описание имя"\n'
                         'К примеру, 1000 пицца все,\n'
                         '25 рублей вода @123.\n'
                         'Учти, что в поле "имя" нужно писать либо юзернейм человека, либо "все"')
    await state.set_state(Spent.waiting_for_spent)

@router.message(Command("debts"))
async def debt_await(message: Message, db: UserDatabase):
    await debts(message, db)

@router.message(Command("clear_debt"))
async def clear_debt(message: Message, db: UserDatabase):
    if message.from_user.id == admin_id:
        if await db.clear_debt(message.chat.id):
            try:
                await message.edit_text('Все долги списаны!')
            except:
                await message.answer('Все долги списаны!')
        else:
            try:
                await message.edit_text('Что-то пошло не так')
            except:
                await message.answer('Что-то пошло не так')
    else:
        try:
            await message.edit_text('Долги списать может только админ')
        except:
            await message.answer('Долги списать может только админ')

async def debts(message: Message,db: UserDatabase):
    users= await db.get_all_users_id()
    balances={}
    mes=''
    if users:
        for user in users:
            balances[user] = 0
        transactions = await db.get_transaction(message.chat.id)
        for trans in transactions:
            if trans['debtor_id'] is None:
                balances[trans['buyer_id']] += trans['amount']
                for user in users:
                     balances[user] -= trans['amount']/len(users)
            else:
                balances[trans['buyer_id']] += trans['amount']
                balances[trans['debtor_id']] -= trans['amount']
        named_balances = {}
        for user_id, balance in balances.items():
            user_data = await db.get_user(user_id)
            if user_data:
                # Берём имя пользователя из БД
                name = user_data['username']
                named_balances[name] = balance

        debtors = [[u, abs(b)] for u, b in balances.items() if b < 0]
        creditors = [[u, b] for u, b in balances.items() if b > 0]

        # Пока у нас есть должники и кредиторы
        while debtors and creditors:
            # Берем первых из списка
            debtor = debtors[0]
            creditor = creditors[0]

            # Находим минимальную сумму для перевода между ними
            amount_to_pay = min(debtor[1], creditor[1])

            # Записываем, кто кому переводит
            mes += f"👤 ID {debtor[0]} ➡️ должен перевести {amount_to_pay:.2f} руб. ➡️ ID {creditor[0]}\n"

            # Вычитаем переведенную сумму из их текущего долга/кредита
            debtor[1] -= amount_to_pay
            creditor[1] -= amount_to_pay

            # Если долг или кредит закрыт — удаляем участника из списка
            if debtor[1] == 0:
                debtors.pop(0)
            if creditor[1] == 0:
                creditors.pop(0)
        if not mes.strip():
            mes = "✅ Никто никому ничего не должен! Все в расчете."
        await message.answer(mes)