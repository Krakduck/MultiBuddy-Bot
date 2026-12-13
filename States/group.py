from aiogram.fsm.state import StatesGroup, State

class UpdateName(StatesGroup): # класс создается как контейнер. он нужен для логического объединения функций, относящихся к регистрации
    waiting_for_data = State()# это и есть создание конкретного «статуса» (состояния). Когда пользователь пишет боту, aiogram смотрит на этого пользователя и спрашивает у своей памяти:
                          # «У Романа сейчас включен маркер Registration.waiting_for_data?». Если да, то сообщение отправляется в функцию регистрации, а не в игру или главное меню.
                         #Грубо говоря, aiogram внутри себя превращает это в обычную строку, например: "Registration:waiting_for_data".Там лежит объект-указатель, имя которого строго привязано к твоему классу.

class Delete(StatesGroup):
    waiting_for_delete = State()

class Answer (StatesGroup):
    waiting_for_answer = State()

class Citation (StatesGroup):
    waiting_for_citation = State()

class CreateEvent (StatesGroup):
    waiting_for_event = State()

class DiceWar (StatesGroup):
    waiting_for_bet = State()
    waiting_for_player_roll = State()

class Help (StatesGroup):
    waiting_for_help = State()