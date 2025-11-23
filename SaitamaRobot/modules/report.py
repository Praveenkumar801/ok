from pyrogram import filters
from pyrogram.enums import ChatMembersFilter
from pyrogram.types import Message
from telegram import ParseMode, Update
from telegram.ext import CallbackContext, CommandHandler

from SaitamaRobot import dispatcher, pbot
from SaitamaRobot.modules.helper_funcs.chat_status import IMMUNE_USERS, user_admin
from SaitamaRobot.modules.sql import reporting_sql as sql


async def list_admins(chat_id: int):
    return [
        member.user.id
        async for member in pbot.get_chat_members(chat_id, filter=ChatMembersFilter.ADMINISTRATORS)
    ]


@user_admin
def report_setting(update: Update, context: CallbackContext):
    bot, args = context.bot, context.args
    chat = update.effective_chat
    msg = update.effective_message

    if chat.type == chat.PRIVATE:
        if len(args) >= 1:
            if args[0].lower() in ("yes", "on"):
                sql.set_user_setting(chat.id, True)
                msg.reply_text(
                    "Turned on reporting! You'll be notified whenever anyone reports something."
                )

            elif args[0].lower() in ("no", "off"):
                sql.set_user_setting(chat.id, False)
                msg.reply_text("Turned off reporting! You wont get any reports.")
        else:
            msg.reply_text(
                f"Your current report preference is: `{sql.user_should_report(chat.id)}`",
                parse_mode=ParseMode.MARKDOWN,
            )

    elif len(args) >= 1:
        if args[0].lower() in ("yes", "on"):
            sql.set_chat_setting(chat.id, True)
            msg.reply_text(
                "Turned on reporting! Admins who have turned on reports will be notified when /report "
                "or @admin is called."
            )

        elif args[0].lower() in ("no", "off"):
            sql.set_chat_setting(chat.id, False)
            msg.reply_text(
                "Turned off reporting! No admins will be notified on /report or @admin."
            )
    else:
        msg.reply_text(
            f"This group's current setting is: `{sql.chat_should_report(chat.id)}`",
            parse_mode=ParseMode.MARKDOWN,
        )


@pbot.on_message(filters.command(["admins", "admin"], prefixes=["@"]) & filters.group)
async def report_user(_: pbot, message: Message):
    me = await pbot.get_me()
    list_of_admins = await list_admins(message.chat.id)

    if not sql.chat_should_report(message.chat.id):
        return
    if not message.reply_to_message:
        await message.reply_text("Reply to a message to report that user.")
        return
    if message.reply_to_message.from_user.id == me.id:
        await message.reply_text("Noice.")
        return
    if message.reply_to_message.from_user.id in list_of_admins:
        await message.reply_text("Are u a fool ?")
        return
    if message.from_user.id in list_of_admins:
        await message.reply_text("Wanna play ?? But I am not interested.")
        return
    if message.reply_to_message.from_user.id in IMMUNE_USERS:
        await message.reply_text("Hmm, Nothing can be done.")
        return

    user_mention = message.reply_to_message.from_user.mention
    text = f"Reported {user_mention} to admins."
    for admin in list_of_admins:
        text += f"[\u2063](tg://user?id={admin})"
    await message.reply_to_message.reply_text(text)


@pbot.on_message(filters.command("report") & filters.group)
async def report_user(_: pbot, message: Message):
    me = await pbot.get_me()
    list_of_admins = await list_admins(message.chat.id)

    if not sql.chat_should_report(message.chat.id):
        return
    if not message.reply_to_message:
        await message.reply_text("Reply to a message to report that user.")
        return
    if message.reply_to_message.from_user.id == me.id:
        await message.reply_text("Noice.")
        return
    if message.reply_to_message.from_user.id in list_of_admins:
        await message.reply_text("Are u a fool ?")
        return
    if message.from_user.id in list_of_admins:
        await message.reply_text("Wanna play ?? But I am not interested.")
        return
    if message.reply_to_message.from_user.id in IMMUNE_USERS:
        await message.reply_text("Hmm, Nothing can be done.")
        return

    reported_user = message.reply_to_message.from_user
    admin_data = await pbot.get_chat_members(
        chat_id=message.chat.id, filter="administrators"
    )

    ADMINS_TAG = str()
    TAG = "\u200b"
    for admin in admin_data:
        if not admin.user.is_bot:
            ADMINS_TAG = f"{ADMINS_TAG}[{TAG}](tg://user?id={admin.user.id})"

    await message.reply_to_message.reply(
        f"Reported {reported_user.mention} to admins.{ADMINS_TAG}"
    )


def __migrate__(old_chat_id, new_chat_id):
    sql.migrate_chat(old_chat_id, new_chat_id)


def __chat_settings__(chat_id, _):
    return f"This chat is setup to send user reports to admins, via /report and @admin: `{sql.chat_should_report(chat_id)}`"


def __user_settings__(user_id):
    return (
        "You will receive reports from chats you're admin."
        if sql.user_should_report(user_id) is True
        else "You will *not* receive reports from chats you're admin."
    )


__help__ = """
*「 User commands 」*
✪ /report *:* Reply to a message to report it to admins.
✪ `@admin` or `@admins`*:* reply to a message to report it to admins.
*「 Admins commands 」*
✪ /reports <on/off>*:* change report setting, or view current status.
   • If done in pm, toggles your status.
   • If in group, toggles that groups's status.
"""

SETTING_HANDLER = CommandHandler("reports", report_setting, run_async=True)

dispatcher.add_handler(SETTING_HANDLER)

__mod_name__ = "Reporting"
__handlers__ = [SETTING_HANDLER]
