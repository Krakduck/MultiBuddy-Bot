from aiogram.fsm.state import StatesGroup, State

class UpdateName(StatesGroup): # класс создается как контейнер. он нужен для логического объединения функций, относящихся к регистрации
    waiting_for_data = State()# это и есть создание конкретного «статуса» (состояния). Когда пользователь пишет боту, aiogram смотрит на этого пользователя и спрашивает у своей памяти:
                          # «У Романа сейчас включен маркер Registration.waiting_for_data?». Если да, то сообщение отправляется в функцию регистрации, а не в игру или главное меню.
                         #Грубо говоря, aiogram внутри себя превращает это в обычную строку, например: "Registration:waiting_for_data".Там лежит объект-указатель, имя которого строго привязано к твоему классу.

#waiting_for_event = State()      # Шаг 1: Ждем текст/название
#waiting_for_description = State() # Шаг 2: Ждем описание (если нужно)
#waiting_for_date = State()        # Шаг 3: Ждем дату (если нужно)

class Delete(StatesGroup):
    waiting_for_delete = State()

class Spent(StatesGroup):
    waiting_for_spent = State()

class Answer (StatesGroup):
    waiting_for_answer = State()

class Citation (StatesGroup):
    waiting_for_citation = State()

class CreateEvent (StatesGroup):
    waiting_for_event = State()