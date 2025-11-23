from contextlib import suppress
from time import time

from telegram import MessageEntity, Update
from telegram.error import BadRequest
from telegram.ext import Filters, MessageHandler, CallbackContext

from SaitamaRobot import REDIS
from SaitamaRobot import dispatcher
from SaitamaRobot.modules.disable import (
    DisableAbleCommandHandler,
    DisableAbleMessageHandler,
)
from SaitamaRobot.modules.helper_funcs.readable_time import get_readable_time
from SaitamaRobot.modules.sql.afk_redis import (
    start_afk,
    end_afk,
    is_user_afk,
    afk_reason,
)
from SaitamaRobot.modules.users import get_user_id

AFK_GROUP = 7
AFK_REPLY_GROUP = 8


def afk(update: Update, _: CallbackContext):
    args = update.effective_message.text.split(None, 1)
    user = update.effective_user
    if not user:
        return

    if user.id in (777000, 1087968824):
        return
    start_afk_time = time()
    reason = args[1] if len(args) >= 2 else "none"
    start_afk(update.effective_user.id, reason)
    REDIS.set(f"afk_time_{update.effective_user.id}", start_afk_time)
    fname = update.effective_user.first_name
    with suppress(BadRequest):
        update.effective_message.reply_text(f"{fname} is now Away!")


def no_longer_afk(update: Update, _: CallbackContext):
    user = update.effective_user
    message = update.effective_message
    if not user:
        return

    if not is_user_afk(user.id):
        return
    end_afk_time = get_readable_time(
        (time() - float(REDIS.get(f"afk_time_{user.id}")))
    )
    REDIS.delete(f"afk_time_{user.id}")
    if end_afk(user.id):
        if message.new_chat_members:
            return
        firstname = update.effective_user.first_name
        try:
            message.reply_text(
                f"{firstname} is no longer AFK!\nTime you were AFK for: {end_afk_time}"
            )

        except Exception:
            return


def reply_afk(update: Update, context: CallbackContext):
    message = update.effective_message
    userc = update.effective_user
    userc_id = userc.id
    if message.entities and message.parse_entities(
        [MessageEntity.TEXT_MENTION, MessageEntity.MENTION]
    ):
        entities = message.parse_entities(
            [MessageEntity.TEXT_MENTION, MessageEntity.MENTION]
        )

        chk_users = []
        for ent in entities:
            if ent.type == MessageEntity.TEXT_MENTION:
                user_id = ent.user.id
                fst_name = ent.user.first_name

                if user_id in chk_users:
                    return
                chk_users.append(user_id)

            elif ent.type == MessageEntity.MENTION:
                user_id = get_user_id(
                    message.text[ent.offset: ent.offset + ent.length]
                )
                if not user_id:
                    return

                if user_id in chk_users:
                    return
                chk_users.append(user_id)

                try:
                    chat = context.bot.get_chat(user_id)
                except BadRequest:
                    print(f"Error: Could not fetch userid {user_id} for AFK module")
                    return
                fst_name = chat.first_name

            else:
                return

            check_afk(update, user_id, fst_name, userc_id)

    elif message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
        fst_name = message.reply_to_message.from_user.first_name
        check_afk(update, user_id, fst_name, userc_id)


def check_afk(update: Update, user_id, fst_name, userc_id):
    if is_user_afk(user_id):
        reason = afk_reason(user_id)
        since_afk = get_readable_time(
            (time() - float(REDIS.get(f"afk_time_{user_id}")))
        )
        if int(userc_id) == int(user_id):
            return
        if reason == "none":
            res = f"{fst_name} is AFK!\nSince: {since_afk}"
        else:
            res = f"{fst_name} is AFK! Says it's because of:\n{reason}\nSince: {since_afk}"

        update.effective_message.reply_text(res)


def __user_info__(user_id):
    if is_user_afk(user_id):
        since_afk = get_readable_time(
            (time() - float(REDIS.get(f"afk_time_{user_id}")))
        )
        text = "<i>This user is currently afk (away from keyboard).</i>"
        text += f"\n<i>Since: {since_afk}</i>"

    else:
        text = "<i>This user is currently isn't afk (away from keyboard).</i>"
    return text


def __gdpr__(user_id):
    end_afk(user_id)


__mod_name__ = "AFK"

__help__ = """
  - /afk <reason>: Mark yourself as AFK.
  - brb <reason>: Same as the afk command, but not a command.\n
  When marked as AFK, any mentions will be replied to with a message stating that you're not available!
"""

AFK_HANDLER = DisableAbleCommandHandler("afk", afk, run_async=True)
AFK_REGEX_HANDLER = DisableAbleMessageHandler(
    Filters.regex(fr"^brb(@{dispatcher.bot.username})?(?: |$)(.*)"),
    afk,
    friendly="afk",
)
NO_AFK_HANDLER = MessageHandler(
    Filters.all & Filters.chat_type.groups, no_longer_afk, run_async=True
)
AFK_REPLY_HANDLER = MessageHandler(
    Filters.all & Filters.chat_type.groups, reply_afk, run_async=True
)

dispatcher.add_handler(AFK_HANDLER, AFK_GROUP)
dispatcher.add_handler(AFK_REGEX_HANDLER, AFK_GROUP)
dispatcher.add_handler(NO_AFK_HANDLER, AFK_GROUP)
dispatcher.add_handler(AFK_REPLY_HANDLER, AFK_REPLY_GROUP)

__command_list__ = ["afk"]
__handlers__ = [
    (AFK_HANDLER, AFK_GROUP),
    (AFK_REGEX_HANDLER, AFK_GROUP),
    (NO_AFK_HANDLER, AFK_GROUP),
    (AFK_REPLY_HANDLER, AFK_REPLY_GROUP),
]
