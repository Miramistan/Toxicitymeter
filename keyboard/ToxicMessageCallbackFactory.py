from aiogram.filters.callback_data import CallbackData
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import Optional

class ToxicMessageCallbackFactory(CallbackData, prefix="fabtoxmes"):
    message_id: int
    chat_id: int
    user_id: int
    action: str
    duration: Optional[int] = None

def get_keyboard_fab(message_id: int, chat_id: int, user_id):
    builder = InlineKeyboardBuilder()

    builder.button(
        text="Удалить", callback_data=ToxicMessageCallbackFactory(message_id=message_id,
                                                                  chat_id=chat_id,
                                                                  user_id=user_id,
                                                                  action="delete")
    )
    builder.button(
        text="Замутить на час", callback_data=ToxicMessageCallbackFactory(message_id=message_id,
                                                                  chat_id=chat_id,
                                                                  user_id=user_id,
                                                                  action="mute",
                                                                  duration=1)
    )
    builder.button(
        text="Забанить", callback_data=ToxicMessageCallbackFactory(message_id=message_id,
                                                                  chat_id=chat_id,
                                                                  user_id=user_id,
                                                                  action="ban")
    )
    return builder.as_markup()