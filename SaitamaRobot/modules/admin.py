import html
from os import remove, path

import requests as r
from telegram import ParseMode, Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.error import BadRequest
from telegram.ext import (
    CallbackContext,
    CommandHandler,
    Filters,
    CallbackQueryHandler,
    MessageHandler,
)
from telegram.utils.helpers import mention_html

from SaitamaRobot import DRAGONS, dispatcher, TOKEN
from SaitamaRobot.modules.disable import DisableAbleCommandHandler
from SaitamaRobot.modules.helper_funcs.admin_status import user_can_changeinfo
from SaitamaRobot.modules.helper_funcs.alternate import send_message
from SaitamaRobot.modules.helper_funcs.chat_status import (
    bot_admin,
    can_pin,
    can_promote,
    connection_status,
    promote_permission,
    user_admin,
    ADMIN_CACHE,
)
from SaitamaRobot.modules.helper_funcs.extraction import (
    extract_user,
    extract_user_and_text,
)
from SaitamaRobot.modules.log_channel import loggable
from SaitamaRobot.modules.sql import pin_sql as sqll
from SaitamaRobot.modules.sql import pins_sql as sql


@user_admin
@bot_admin
@can_pin
@loggable
def cleanpinning(update: Update, context: CallbackContext):
    bot, args = context.bot, context.args
    chat = update.effective_chat
    user = update.effective_user
    msg = update.effective_message
    if chat.type != "supergroup":
        return
    if len(args) >= 1:
        if args[0].lower() in ("yes", "on"):
            if sqll.is_Pinnings_indb(str(chat.id)):
                msg.reply_text("Cleanlinked was already turned on!")
                return
            sqll.add_cleanpin(str(chat.id))
            if sql.is_Pinning_indb(str(chat.id)):
                sql.rm_antichannelpin(str(chat.id))
            msg.reply_text("Turned on cleanlinked!")
        elif args[0].lower() in ("no", "off"):
            if not sqll.is_Pinnings_indb(str(chat.id)):
                msg.reply_text("Cleanlinked is off already!")
                return
            sqll.rm_cleanlinked(str(chat.id))
            msg.reply_text("Turned off cleanlinked!")
    else:
        cleanlinked = sqll.is_Pinnings_indb(str(chat.id))
        mode = "True" if cleanlinked else "False"
        msg.reply_text(
            f"This group's current setting is: `{mode}`", parse_mode=ParseMode.MARKDOWN
        )
    return f"<b>{html.escape(chat.title)}:</b>\n#CLEANPIN TOOGLE\n<b>Admin:</b> {mention_html(user.id, user.first_name)}"


@bot_admin
@can_pin
@user_admin
@loggable
def antipinning(update: Update, context: CallbackContext):
    bot, args = context.bot, context.args
    chat = update.effective_chat
    user = update.effective_user
    msg = update.effective_message
    if chat.type != "supergroup":
        return
    if len(args) >= 1:
        if args[0].lower() in ("yes", "on"):
            if sql.is_Pinning_indb(str(chat.id)):
                msg.reply_text("Antichannelpin was already turned on!")
                return
            sql.add_antichannelpin(str(chat.id))
            if sqll.is_Pinnings_indb(str(chat.id)):
                sqll.rm_cleanlinked(str(chat.id))
            msg.reply_text("Turned on antichannelpin!")
        elif args[0].lower() in ("no", "off"):
            if not sql.is_Pinning_indb(str(chat.id)):
                msg.reply_text("Antichannelpin is off alreadly!")
                return
            sql.rm_antichannelpin(str(chat.id))
            msg.reply_text("Turned off antichannelpin!")
    else:
        antichannelpin = sql.is_Pinning_indb(str(chat.id))
        mode = "True" if antichannelpin else "False"
        msg.reply_text(
            f"This group's current setting is: `{mode}`", parse_mode=ParseMode.MARKDOWN
        )
    return f"<b>{html.escape(chat.title)}:</b>\n#ANTIPIN TOOGLE\n<b>Admin:</b> {mention_html(user.id, user.first_name)}"


def pins(update: Update, _: CallbackContext):
    msg = update.effective_message
    chat = update.effective_chat
    user = update.effective_user
    cleanlinked = sqll.is_Pinnings_indb(str(chat.id))

    if chat.type != "supergroup":
        return
    try:
        if cleanlinked and user and user.id == 777000:
            msg.delete()
            return
    except BadRequest:
        pass
    try:
        if user and user.id == 777000:
            if sql.is_Pinning_indb(str(chat.id)):
                msg.unpin()
                return
    except BadRequest:
        pass


@bot_admin
@can_pin
@user_admin
def unpinall(update: Update, _: CallbackContext):
    chat = update.effective_chat
    user = update.effective_user
    member = chat.get_member(user.id)
    if member.status != "creator" and user.id not in DRAGONS:
        update.effective_message.reply_text("Only the chat owner can unpinall at once.")
    else:
        buttons = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton(text="Unpin all", callback_data="unpinall_user")],
                [InlineKeyboardButton(text="Cancel", callback_data="unpinall_cancel")],
            ]
        )
        update.effective_message.reply_text(
            f"Are you sure you would like to unpin ALL pinned messages in {chat.title}? This action cannot be undone.",
            reply_markup=buttons,
            parse_mode=ParseMode.MARKDOWN,
        )


@loggable
def unpinall_btn(update: Update, context: CallbackContext):
    query = update.callback_query
    chat = update.effective_chat
    message = update.effective_message
    member = chat.get_member(query.from_user.id)
    if query.data == "unpinall_user":
        if member.status == "creator" or query.from_user.id in DRAGONS:
            try:
                context.bot.unpin_all_chat_messages(chat.id)
            except BadRequest:
                pass
            query.message.edit_text(
                "Successfully Unpined all pinned messages in this Chat."
            )

            return ""
        if member.status == "administrator":
            query.answer("Only owner of the chat can do this.")
        if member.status == "member":
            query.answer("You need to be admin to do this.")
    elif query.data == "unpinall_cancel":
        if member.status == "creator" or query.from_user.id in DRAGONS:
            message.edit_text("Cancelled.")
            return ""
        if member.status == "administrator":
            query.answer("Only owner of the chat can do this.")
        if member.status == "member":
            query.answer("You need to be admin to do this.")

    return f"<b>{html.escape(chat.title)}:</b>\n#UNPINNED ALL\n<b>Admin:</b> {mention_html(query.from_user.id, query.from_user.first_name)}"


def pinned(update: Update, context: CallbackContext):
    bot = context.bot
    msg = update.effective_message
    chat_id = update.effective_chat.id
    chat_name = update.effective_chat.title
    chat = update.effective_chat
    link_chat_id = (str(chat_id)).replace("-100", "")

    if str(chat.type) == "private":
        msg.reply_text("Only in groups")
        return
    reply_text = (
        msg.reply_to_message.reply_text if msg.reply_to_message else msg.reply_text
    )
    try:
        pinned = bot.get_chat(chat_id).pinned_message

        if chat.type == chat.SUPERGROUP and chat.username:
            message_link = f"""https://t.me/{chat.username}/{pinned["message_id"]}"""
        else:
            message_link = f"""https://t.me/c/{link_chat_id}/{pinned["message_id"]}"""
        reply_text(
            f"The pinned message of {chat_name} is [Here]({message_link})",
            parse_mode="MARKDOWN",
            disable_web_page_preview=True,
        )
    except TypeError:
        reply_text(f"No pinned Message in {chat_name}")
        return


@bot_admin
@can_promote
@user_admin
@promote_permission
@loggable
def promote(update: Update, context: CallbackContext) -> None:
    bot = context.bot
    args = context.args
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user
    promoter = chat.get_member(user.id)
    user_id, title = extract_user_and_text(message, args)

    try:
        ADMIN_CACHE.pop(update.effective_chat.id)
    except KeyError:
        pass

    if (
        not promoter.can_promote_members
        and promoter.status != "creator"
        and user.id not in DRAGONS
    ):
        message.reply_text("You don't have the necessary rights to do that!")
        return

    if not user_id:
        message.reply_text(
            "You don't seem to be referring to a user or the ID specified is incorrect..",
        )
        return

    try:
        user_member = chat.get_member(user_id)
    except:
        return

    if user_member.status in ["administrator", "creator"]:
        message.reply_text("I meant to promote someone that's already an admin ?")
        return

    if user_id == bot.id:
        message.reply_text("I can't promote myself! Get an admin to do it for me.")
        return

    # set same perms as bot - bot can't assign higher perms than itself!
    bot_member = chat.get_member(bot.id)

    try:
        bot.promoteChatMember(
            chat.id,
            user_id,
            # can_change_info=bot_member.can_change_info,
            can_post_messages=bot_member.can_post_messages,
            can_edit_messages=bot_member.can_edit_messages,
            can_delete_messages=bot_member.can_delete_messages,
            can_invite_users=bot_member.can_invite_users,
            # can_promote_members=bot_member.can_promote_members,
            can_restrict_members=bot_member.can_restrict_members,
            can_pin_messages=bot_member.can_pin_messages,
            can_manage_voice_chats=bot_member.can_manage_voice_chats,
        )
    except Exception as err:
        if err.message == "User_not_mutual_contact":
            message.reply_text("I can't promote someone who isn't in the group.")
        else:
            message.reply_text("An error occurred while promoting.")
        return

    if len(title) > 16:
        message.reply_text(
            "The title length is longer than 16 characters.\nTruncating it to 16 characters.",
        )

    try:
        bot.setChatAdministratorCustomTitle(chat.id, user_id, title)
    except BadRequest:
        bot.sendMessage(
            chat.id,
            "*Either they aren't promoted by me or you set a title text that is impossible to set.*",
            parse_mode=ParseMode.MARKDOWN,
        )
    bot.sendMessage(
        chat.id,
        f"<b>{user_member.user.first_name or user_id}</b> was promoted by <b>{message.from_user.first_name}</b> in <b>{chat.title}</b>",
        parse_mode=ParseMode.HTML,
    )
    return f"<b>{html.escape(chat.title)}:</b>\n#PROMOTED\n<b>To Admin:</b> {mention_html(user.id, user.first_name)}\n<b>By:</b> {mention_html(user_member.user.id, user_member.user.first_name)}"


@bot_admin
@can_promote
@user_admin
@loggable
def demote(update: Update, context: CallbackContext) -> str:
    bot = context.bot
    args = context.args

    chat = update.effective_chat
    message = update.effective_message
    user = update.effective_user

    user_id = extract_user(message, args)
    if not user_id:
        message.reply_text(
            "You don't seem to be referring to a user or the ID specified is incorrect.."
        )
        return

    try:
        user_member = chat.get_member(user_id)
    except:
        return

    if user_member.status == "creator":
        message.reply_text("This person CREATED the chat, how would I demote them?")
        return

    if user_member.status != "administrator":
        message.reply_text("Can't demote what wasn't promoted!")
        return

    if user_id == bot.id:
        message.reply_text("I can't demote myself! Get an admin to do it for me.")
        return

    try:
        bot.promoteChatMember(
            chat.id,
            user_id,
            can_change_info=False,
            can_post_messages=False,
            can_edit_messages=False,
            can_delete_messages=False,
            can_invite_users=False,
            can_restrict_members=False,
            can_pin_messages=False,
            can_promote_members=False,
            can_manage_voice_chats=False,
        )

        bot.sendMessage(
            chat.id,
            f"Successfully demoted <b>{user_member.user.first_name or user_id}</b>!",
            parse_mode=ParseMode.HTML,
        )

        return f"<b>{html.escape(chat.title)}:</b>\n#DEMOTED\n<b>Admin:</b> {mention_html(user.id, user.first_name)}\n<b>User:</b> {mention_html(user_member.user.id, user_member.user.first_name)}"

    except BadRequest:
        message.reply_text(
            "Could not demote. I might not be admin, or the admin status was appointed by another"
            " user, so I can't act upon them!"
        )
        return


@bot_admin
@can_promote
@user_admin
@loggable
def fullpromote(update: Update, context: CallbackContext) -> str:
    bot = context.bot
    args = context.args

    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    promoter = chat.get_member(user.id)

    if (
        not promoter.can_promote_members
        and promoter.status != "creator"
        and user.id not in DRAGONS
    ):
        message.reply_text("You don't have the necessary rights to do that!")
        return

    user_id = extract_user(message, args)

    if not user_id:
        message.reply_text(
            "You don't seem to be referring to a user or the ID specified is incorrect.."
        )
        return

    try:
        user_member = chat.get_member(user_id)
    except:
        return

    if user_member.status in ["administrator", "creator"]:
        message.reply_text("How am I meant to promote someone that's already an admin?")
        return

    if user_id == bot.id:
        message.reply_text("I can't promote myself! Get an admin to do it for me.")
        return

    # set same perms as bot - bot can't assign higher perms than itself!
    bot_member = chat.get_member(bot.id)

    try:
        bot.promoteChatMember(
            chat.id,
            user_id,
            can_change_info=bot_member.can_change_info,
            can_post_messages=bot_member.can_post_messages,
            can_edit_messages=bot_member.can_edit_messages,
            can_delete_messages=bot_member.can_delete_messages,
            can_invite_users=bot_member.can_invite_users,
            can_promote_members=bot_member.can_promote_members,
            can_restrict_members=bot_member.can_restrict_members,
            can_pin_messages=bot_member.can_pin_messages,
            can_manage_voice_chats=bot_member.can_manage_voice_chats,
        )
    except Exception as err:
        if err.message == "User_not_mutual_contact":
            message.reply_text("I can't promote someone who isn't in the group.")
        else:
            message.reply_text("An error occurred while promoting.")
        return

    bot.sendMessage(
        chat.id,
        f"Sucessfully promoted with full rights <b>{user_member.user.first_name or user_id}</b>. Now Give Party🥳🥳!",
        parse_mode=ParseMode.HTML,
    )

    return f"<b>{html.escape(chat.title)}:</b>\n#FULLPROMOTED\n<b>Admin:</b> {mention_html(user.id, user.first_name)}\n<b>User:</b> {mention_html(user_member.user.id, user_member.user.first_name)}"


@user_admin
def refresh_admin(update, _):
    try:
        ADMIN_CACHE.pop(update.effective_chat.id)
    except KeyError:
        pass

    update.effective_message.reply_text("Admins cache refreshed!")


@bot_admin
@can_promote
@user_admin
def set_title(update: Update, context: CallbackContext):
    bot = context.bot
    args = context.args

    chat = update.effective_chat
    message = update.effective_message

    user_id, title = extract_user_and_text(message, args)
    try:
        user_member = chat.get_member(user_id)
    except:
        return

    if not user_id:
        message.reply_text(
            "You don't seem to be referring to a user or the ID specified is incorrect.."
        )
        return

    if user_member.status == "creator":
        message.reply_text(
            "This person CREATED the chat, how can i set custom title for him?"
        )
        return

    if user_member.status != "administrator":
        message.reply_text(
            "Can't set title for non-admins!\nPromote them first to set custom title!"
        )
        return

    if user_id == bot.id:
        message.reply_text(
            "I can't set my own title myself! Get the one who made me admin to do it for me."
        )
        return

    if not title:
        message.reply_text("Setting blank title doesn't do anything!")
        return

    if len(title) > 16:
        message.reply_text(
            "The title length is longer than 16 characters.\nTruncating it to 16 characters."
        )

    try:
        bot.setChatAdministratorCustomTitle(chat.id, user_id, title)
    except BadRequest:
        message.reply_text("I can't set custom title for admins that I didn't promote!")
        return

    bot.sendMessage(
        chat.id,
        f"Sucessfully set title for <code>{user_member.user.first_name or user_id}</code> "
        f"to <code>{html.escape(title[:16])}</code>!",
        parse_mode=ParseMode.HTML,
    )


@bot_admin
@can_pin
@user_admin
@loggable
def pin(update: Update, context: CallbackContext) -> str:
    bot = context.bot
    args = context.args
    user = update.effective_user
    chat = update.effective_chat
    is_group = chat.type not in ["private", "channel"]
    if update.effective_message.reply_to_message:
        prev_message = update.effective_message.reply_to_message
    else:
        message = update.effective_message

        message.reply_text("You have to reply this to a message to pin it!")
        return ""

    if is_group and chat.username:
        link = f"I've pinned [this message](https://t.me/{chat.username}/{prev_message.message_id})."
    else:
        link_chat_id = (str(chat.id)).replace("-100", "")
        link = f"I've pinned [this message](https://t.me/c/{link_chat_id}/{prev_message.message_id})."

    if prev_message and is_group:
        is_silent = (
            args[0].lower() not in ["notify", "loud", "violent"]
            if len(args) >= 1
            else True
        )

        try:
            bot.pinChatMessage(
                chat.id, prev_message.message_id, disable_notification=is_silent
            )
        except BadRequest as excp:
            if excp.message != "Chat_not_modified":
                raise

        bot.send_message(
            chat_id=chat.id,
            disable_web_page_preview=True,
            parse_mode=ParseMode.MARKDOWN,
            text=link,
        )
        return f"<b>{html.escape(chat.title)}:</b>\n#PINNED\n<b>Admin:</b> {mention_html(user.id, html.escape(user.first_name))}"


@bot_admin
@can_pin
@user_admin
@loggable
def unpin(update: Update, context: CallbackContext) -> str:
    bot = context.bot
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    is_group = chat.type not in ["private", "channel"]
    prev_message = message.reply_to_message
    link_chat_id = (str(chat.id)).replace("-100", "")

    if not is_group:
        message.reply_text("This command is made to be used in Groups only! ")
        return

    try:
        pinned = bot.get_chat(int(chat.id)).pinned_message
    except BadRequest as a:
        return message.reply_text(f"No pinned message! Error: {a}")

    try:
        if chat.username:
            link = (
                f"I've unpinned [this message](https://t.me/{chat.username}/{message.reply_to_message.message_id})."
                if message.reply_to_message
                else f"Unpinned the last [pinned message](https://t.me/{chat.username}/{pinned['message_id']})."
            )

        elif message.reply_to_message:
            link = f"I've unpinned [this message](https://t.me/c/{link_chat_id}/{message.reply_to_message.message_id})."
        else:
            link = f"Unpinned the last [pinned message](https://t.me/c/{link_chat_id}/{pinned['message_id']})."
    except Exception as e:
        return message.reply_text(f"No pinned message! Error: {e}")

    if prev_message and pinned:
        try:
            bot.unpinChatMessage(
                chat.id, api_kwargs={"message_id": prev_message.message_id}
            )
        except BadRequest as excp:
            if excp.message == "Message to unpin not found":
                bot.send_message(
                    chat_id=chat.id,
                    parse_mode=ParseMode.MARKDOWN,
                    text=f"Not a pinned message! Error: {excp}",
                )
                return
            if excp.message != "Chat_not_modified":
                raise
        bot.send_message(
            chat_id=chat.id,
            parse_mode=ParseMode.MARKDOWN,
            text=link,
            disable_web_page_preview=True,
        )
    else:
        try:
            bot.unpinChatMessage(chat.id)
        except BadRequest as excp:
            if excp.message == "Message to unpin not found":
                bot.send_message(
                    chat_id=chat.id,
                    parse_mode=ParseMode.MARKDOWN,
                    text=f"No pinned message! Error: {excp}",
                )
                return
            if excp.message != "Chat_not_modified":
                raise
        update.effective_chat.send_message(
            text=link,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )

    return f"<b>{html.escape(chat.title)}:</b>\n#UNPINNED\n<b>Admin:</b> {mention_html(user.id, html.escape(user.first_name))}"


@bot_admin
@user_admin
@connection_status
def invite(update: Update, context: CallbackContext):
    bot = context.bot
    chat = update.effective_chat

    if chat.username:
        update.effective_message.reply_text(f"https://t.me/{chat.username}")
    elif chat.type in [chat.SUPERGROUP, chat.CHANNEL]:
        bot_member = chat.get_member(bot.id)
        if bot_member.can_invite_users:
            invitelink = bot.exportChatInviteLink(chat.id)
            update.effective_message.reply_text(invitelink)
        else:
            update.effective_message.reply_text(
                "I don't have access to the invite link, try changing my permissions!"
            )
    else:
        update.effective_message.reply_text(
            "I can only give you invite links for supergroups and channels, sorry!"
        )


@bot_admin
@user_admin
def setchatpic(update: Update, context: CallbackContext):
    chat = update.effective_chat
    msg = update.effective_message
    user = update.effective_user

    if user_can_changeinfo(chat, user, context.bot.id) is False:
        msg.reply_text("You are missing right to change group info!")
        return

    if msg.reply_to_message:
        if msg.reply_to_message.photo:
            pic_id = msg.reply_to_message.photo[-1].file_id
        elif msg.reply_to_message.document:
            pic_id = msg.reply_to_message.document.file_id
        else:
            msg.reply_text("You can only set some photo as chat pic!")
            return
        dlmsg = msg.reply_text("Just a sec...")
        tpic = context.bot.get_file(pic_id)
        tpic.download("gpic.png")
        try:
            with open("gpic.png", "rb") as chatp:
                context.bot.set_chat_photo(int(chat.id), photo=chatp)
                msg.reply_text("Successfully set new chatpic!")
        except BadRequest as excp:
            msg.reply_text(f"Error! {excp.message}")
        finally:
            dlmsg.delete()
            if path.isfile("gpic.png"):
                remove("gpic.png")
    else:
        msg.reply_text("Reply to some photo or file to set new chat picture!")


@bot_admin
@user_admin
def rmchatpic(update: Update, context: CallbackContext):
    chat = update.effective_chat
    msg = update.effective_message
    user = update.effective_user

    if user_can_changeinfo(chat, user, context.bot.id) is False:
        msg.reply_text("You don't have enough rights to delete group photo")
        return
    try:
        context.bot.delete_chat_photo(int(chat.id))
        msg.reply_text("Successfully deleted chat's profile photo!")
    except BadRequest as excp:
        msg.reply_text(f"Error! {excp.message}.")
        return


@bot_admin
@user_admin
def setchat_title(update: Update, context: CallbackContext):
    chat = update.effective_chat
    msg = update.effective_message
    user = update.effective_user
    args = context.args

    if user_can_changeinfo(chat, user, context.bot.id) is False:
        msg.reply_text("You don't have enough rights to change chat info!")
        return

    title = " ".join(args)
    if not title:
        msg.reply_text("Enter some text to set new title in your chat!")
        return

    try:
        context.bot.set_chat_title(int(chat.id), title)
        msg.reply_text(
            f"Successfully set <b>{title}</b> as new chat title!",
            parse_mode=ParseMode.HTML,
        )
    except BadRequest as excp:
        msg.reply_text(f"Error! {excp.message}.")
        return


@bot_admin
@user_admin
def set_sticker(update: Update, context: CallbackContext):
    msg = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if user_can_changeinfo(chat, user, context.bot.id) is False:
        return msg.reply_text("You're missing rights to change chat info!")

    if msg.reply_to_message:
        if not msg.reply_to_message.sticker:
            return msg.reply_text(
                "You need to reply to some sticker to set chat sticker set!"
            )
        stkr = msg.reply_to_message.sticker.set_name
        try:
            context.bot.set_chat_sticker_set(chat.id, stkr)
            msg.reply_text(f"Successfully set new group stickers in {chat.title}!")
        except BadRequest as excp:
            if excp.message == "Participants_too_few":
                return msg.reply_text(
                    "Sorry, due to telegram restrictions chat needs to have minimum 100 members before they can have group stickers!"
                )
            msg.reply_text(f"Error! {excp.message}.")
    else:
        msg.reply_text("You need to reply to some sticker to set chat sticker set!")


@bot_admin
@user_admin
def set_desc(update: Update, context: CallbackContext):
    msg = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if user_can_changeinfo(chat, user, context.bot.id) is False:
        return msg.reply_text("You're missing rights to change chat info!")

    tesc = msg.text.split(None, 1)
    if len(tesc) >= 2:
        desc = tesc[1]
    else:
        return msg.reply_text("Setting empty description won't do anything!")
    try:
        if len(desc) > 255:
            return msg.reply_text("Description must needs to be under 255 characters!")
        context.bot.set_chat_description(chat.id, desc)
        msg.reply_text(f"Successfully updated chat description in {chat.title}!")
    except BadRequest as excp:
        msg.reply_text(f"Error! {excp.message}.")


@connection_status
def adminlist(update: Update, context: CallbackContext):
    bot = context.bot

    if update.effective_message.chat.type == "private":
        send_message(update.effective_message, "This command only works in Groups.")
        return

    chat_id = update.effective_chat.id

    try:
        msg = update.effective_message.reply_text(
            "Fetching group admins...", parse_mode=ParseMode.HTML
        )
    except BadRequest:
        msg = update.effective_message.reply_text(
            "Fetching group admins...", quote=False, parse_mode=ParseMode.HTML
        )

    administrators = bot.getChatAdministrators(chat_id)
    text = f"Admins in <b>{html.escape(update.effective_chat.title)}</b>:"

    bot_admin_list = []

    for admin in administrators:
        user = admin.user
        status = admin.status
        custom_title = admin.custom_title

        name = (
            "☠ Deleted Account"
            if user.first_name == ""
            else f'{mention_html(user.id, html.escape(f"{user.first_name} " + (user.last_name or "")))}'
        )

        if user.is_bot:
            bot_admin_list.append(name)
            administrators.remove(admin)
            continue

        # if user.username:
        #    name = escape_markdown("@" + user.username)
        if status == "creator":
            text += "\n 👑 Creator:"
            text += f"\n<code> • </code>{name}\n"

            if custom_title:
                text += f"<code> ┗━ {html.escape(custom_title)}</code>\n"

    text += "\n🔱 Admins:"

    custom_admin_list = {}
    normal_admin_list = []

    for admin in administrators:
        user = admin.user
        status = admin.status
        custom_title = admin.custom_title

        name = (
            "☠ Deleted Account"
            if user.first_name == ""
            else f'{mention_html(user.id, html.escape(f"{user.first_name} " + (user.last_name or "")))}'
        )

        if status == "administrator":
            if custom_title:
                try:
                    custom_admin_list[custom_title].append(name)
                except KeyError:
                    custom_admin_list[custom_title] = [name]
            else:
                normal_admin_list.append(name)

    for admin in normal_admin_list:
        text += f"\n<code> • </code>{admin}"

    for admin_group in custom_admin_list.copy():
        if len(custom_admin_list[admin_group]) == 1:
            text += f"\n<code> • </code>{custom_admin_list[admin_group][0]} | <code>{html.escape(admin_group)}</code>"

            custom_admin_list.pop(admin_group)

    text += "\n"
    for admin_group, value in custom_admin_list.items():
        text += f"\n🚨 <code>{admin_group}</code>"
        for admin in value:
            text += f"\n<code> • </code>{admin}"
        text += "\n"

    text += "\n🤖 Bots:"
    for each_bot in bot_admin_list:
        text += f"\n<code> • </code>{each_bot}"

    try:
        msg.edit_text(text, parse_mode=ParseMode.HTML)
    except BadRequest:  # if original message is deleted
        return


__help__ = """
 • `/admins`*:* list of admins in the chat
*Admins only:*
 • `/pin`*:* silently pins the message replied to - add `'loud'` or `'notify'` to give notify to users
 • `/pinned`*:* To get the current pinned message.
 • `/unpin`*:* unpins the currently pinned message
 • `/antichannelpin <on/off>`*:* Don't let telegram auto-pin linked channels. If no arguments are given, shows current setting.
 • `/cleanlinked <on/no>`*:* Delete messages sent by linked chanel.
 • `/unpinall`*:* unpins all message at once
 • `/invitelink`*:* gets invitelink.
 • `/promote`*:* promotes the user replied to.
 • `/demote`*:* demotes the user replied to.
 • `/fullpromote`*:* promotes the user replied to with full rights.
 • `/title <title here>`*:* sets a custom title for an admin that the bot promoted.
 • `/admincache`*:* force refresh the admins list.
 • `/zombies`*:* find deleted accounts in group.
 • `/setgpic`*:* as a reply to file or photo to set group profile pic!
 • `/delgpic`*:* same as above but to remove group profile pic.
 • `/setgtitle` <newtitle>*:* sets new chat title in your group.
 • `/setsticker` *:* sets replied sticker pack as group sticker.
 • `/setdes` <description>*:* Sets new chat description in group.
 *Note*: To set group sticker set, The group must needs to have min 100 members.
"""

ADMINLIST_HANDLER = DisableAbleCommandHandler("admins", adminlist, run_async=True)

PIN_HANDLER = CommandHandler(
    "pin", pin, filters=Filters.chat_type.groups, run_async=True
)
UNPIN_HANDLER = CommandHandler(
    "unpin", unpin, filters=Filters.chat_type.groups, run_async=True
)
UNPINALL_HANDLER = CommandHandler(
    "unpinall", unpinall, filters=Filters.chat_type.groups, run_async=True
)
UNPINALL_BTN = CallbackQueryHandler(
    unpinall_btn, pattern=r"unpinall_.*", run_async=True
)
INVITE_HANDLER = DisableAbleCommandHandler("invitelink", invite, run_async=True)

PROMOTE_HANDLER = DisableAbleCommandHandler("promote", promote, run_async=True)
FULLPROMOTE_HANDLER = DisableAbleCommandHandler(
    "fullpromote", fullpromote, run_async=True
)
DEMOTE_HANDLER = DisableAbleCommandHandler("demote", demote, run_async=True)

SET_TITLE_HANDLER = CommandHandler("title", set_title, run_async=True)
ADMIN_REFRESH_HANDLER = CommandHandler(
    "admincache", refresh_admin, filters=Filters.chat_type.groups
)
CPIN_HANDLER = MessageHandler(Filters.all, pins, run_async=True)
CLEANPIN_HANDLER = CommandHandler(
    "cleanlinked", cleanpinning, filters=Filters.chat_type.groups, run_async=True
)
ANTIPIN_HANDLER = CommandHandler(
    "antichannelpin", antipinning, filters=Filters.chat_type.groups, run_async=True
)
UNPINALL = DisableAbleCommandHandler("unpinall", unpinall)
CHAT_PIC_HANDLER = CommandHandler(
    "setgpic", setchatpic, filters=Filters.chat_type.groups, run_async=True
)
DEL_CHAT_PIC_HANDLER = CommandHandler(
    "delgpic", rmchatpic, filters=Filters.chat_type.groups, run_async=True
)
SETCHAT_TITLE_HANDLER = CommandHandler(
    "setgtitle", setchat_title, filters=Filters.chat_type.groups, run_async=True
)
SETSTICKET_HANDLER = CommandHandler(
    "setsticker", set_sticker, filters=Filters.chat_type.groups, run_async=True
)
SETDESC_HANDLER = CommandHandler(
    "setdes", set_desc, filters=Filters.chat_type.groups, run_async=True
)
PINNED = DisableAbleCommandHandler("pinned", pinned, run_async=True)

dispatcher.add_handler(ANTIPIN_HANDLER)
dispatcher.add_handler(CLEANPIN_HANDLER)
dispatcher.add_handler(CPIN_HANDLER, 69)
dispatcher.add_handler(ADMINLIST_HANDLER)
dispatcher.add_handler(PIN_HANDLER)
dispatcher.add_handler(UNPIN_HANDLER)
dispatcher.add_handler(UNPINALL_HANDLER)
dispatcher.add_handler(UNPINALL_BTN)
dispatcher.add_handler(INVITE_HANDLER)
dispatcher.add_handler(PROMOTE_HANDLER)
dispatcher.add_handler(FULLPROMOTE_HANDLER)
dispatcher.add_handler(DEMOTE_HANDLER)
dispatcher.add_handler(SET_TITLE_HANDLER)
dispatcher.add_handler(ADMIN_REFRESH_HANDLER)
dispatcher.add_handler(SET_TITLE_HANDLER)
dispatcher.add_handler(SETCHAT_TITLE_HANDLER)
dispatcher.add_handler(CHAT_PIC_HANDLER)
dispatcher.add_handler(DEL_CHAT_PIC_HANDLER)
dispatcher.add_handler(SETSTICKET_HANDLER)
dispatcher.add_handler(SETDESC_HANDLER)
dispatcher.add_handler(UNPINALL)
dispatcher.add_handler(UNPINALL_BTN)
dispatcher.add_handler(PINNED)

__mod_name__ = "Admins"
__command_list__ = [
    "adminlist",
    "admins",
    "invitelink",
    "promote",
    "demote",
    "delgpic",
    "admincache",
    "delgpic",
    "setdescription",
    "setsticker",
    "setgtitle",
    "setgpic",
]
__handlers__ = [
    ADMINLIST_HANDLER,
    PIN_HANDLER,
    ANTIPIN_HANDLER,
    CLEANPIN_HANDLER,
    UNPIN_HANDLER,
    INVITE_HANDLER,
    PROMOTE_HANDLER,
    FULLPROMOTE_HANDLER,
    SETCHAT_TITLE_HANDLER,
    DEMOTE_HANDLER,
    SETDESC_HANDLER,
    SETSTICKET_HANDLER,
    SETCHAT_TITLE_HANDLER,
    CHAT_PIC_HANDLER,
    DEL_CHAT_PIC_HANDLER,
    ADMIN_REFRESH_HANDLER,
]
