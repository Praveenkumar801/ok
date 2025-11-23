from telegram import TelegramError
from telegram import Update
from telegram.ext import CommandHandler
from telegram.ext.dispatcher import CallbackContext

from SaitamaRobot import dispatcher, LOGGER
from SaitamaRobot.modules.helper_funcs.filters import CustomFilters

USERS_GROUP = 4


def snipe(update: Update, context: CallbackContext):
    args = context.args
    bot = context.bot
    try:
        chat_id = str(args[0])
        del args[0]
    except TypeError:
        update.effective_message.reply_text("Please give me a chat to echo to!")
    to_send = " ".join(args)
    if len(to_send) >= 2:
        try:
            bot.sendMessage(int(chat_id), to_send)
        except TelegramError:
            LOGGER.warning("Couldn't send to group %s", chat_id)
            update.effective_message.reply_text(
                "Couldn't send the message. Perhaps I'm not part of that group?"
            )


SNIPE_HANDLER = CommandHandler(
    "snipe", snipe, pass_args=True, filters=CustomFilters.sudo_filter, run_async=True
)

dispatcher.add_handler(SNIPE_HANDLER)
