import asyncio
import logging
import sys
from os import getenv
from typing import Optional
from datetime import datetime, date, time, timedelta

from aiogram.filters.callback_data import CallbackData
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv
from model import get_toxicity

from aiogram import F
from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, ChatPermissions, InlineKeyboardButton

load_dotenv()

# Bot token can be obtained via https://t.me/BotFather
TOKEN = getenv("BOT_TOKEN")

# Initialize Bot instance with default bot properties which will be passed to all API calls
bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

# All handlers should be attached to the Router (or Dispatcher)
dp = Dispatcher()

toxicity_threshold = 0.8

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

@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """
    This handler receives messages with `/start` command
    """
    # Most event objects have aliases for API methods that can be called in events' context
    # For example if you want to answer to incoming message you can use `message.answer(...)` alias
    # and the target chat will be passed to :ref:`aiogram.methods.send_message.SendMessage`
    # method automatically or call API method directly via
    # Bot instance: `bot.send_message(chat_id=message.chat.id, ...)`
    await message.answer(f"Hello, {html.bold(message.from_user.full_name)}!")


@dp.message()
async def echo_handler(message: Message) -> None:
    """
    Handler will forward receive a message back to the sender

    By default, message handler will handle all message types (like a text, photo, sticker etc.)
    """

    admins = await bot.get_chat_administrators(message.chat_id)
    admin_ids = [member.user.id for member in admins]

    if get_toxicity(message.text)[1] > toxicity_threshold:
        for admin_id in admin_ids:
            await bot.forward_message(chat_id=admin_id, from_chat_id=message.chat.id, message_id=message.message_id)
            await bot.send_message(chat_id=admin_id, text=f"Your message rating is {get_toxicity(message.text)[1]}",
                                   reply_markup=get_keyboard_fab(message_id=message.message_id, chat_id=message.chat.id,
                                                                 user_id=message.from_user.id))

@dp.callback_query(ToxicMessageCallbackFactory.filter())
async def callbacks_toxic_message_action_fab(
        callback: CallbackQuery,
        callback_data: ToxicMessageCallbackFactory
):

    mute_permissions = ChatPermissions(can_send_messages=False)
    today = datetime.now()
    action_done_markup = get_keyboard_fab(callback_data.message_id, callback_data.chat_id,
                                            callback_data.user_id)

    if callback_data.action == 'delete':

        action_done_markup.inline_keyboard[0][0] = InlineKeyboardButton(text="Успешно!", callback_data='action_done')

        await bot.delete_message(callback_data.chat_id, callback_data.message_id)
        await callback.message.edit_reply_markup(callback.inline_message_id, reply_markup=action_done_markup)

    elif callback_data.action == 'mute':

        duration = timedelta(hours=1) * callback_data.duration
        end_of_mute = int((today + duration).timestamp())

        action_done_markup.inline_keyboard[0][1] = InlineKeyboardButton(text="Успешно!", callback_data='action_done')

        await bot.restrict_chat_member(callback_data.chat_id, callback_data.user_id,
                                       mute_permissions, until_date=end_of_mute)
        await callback.message.edit_reply_markup(callback.inline_message_id, reply_markup=action_done_markup)

    elif callback_data.action == 'ban':

        action_done_markup.inline_keyboard[0][2] = InlineKeyboardButton(text="Успешно!", callback_data='action_done')

        await bot.ban_chat_member(callback_data.chat_id, callback_data.user_id)
        await callback.message.edit_reply_markup(callback.inline_message_id, reply_markup=action_done_markup)

async def main() -> None:

    # And the run events dispatching
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())