import time
from asyncio import sleep

from telethon.tl import types
from telethon.tl.functions.channels import EditBannedRequest

from SaitamaRobot import telethn, DEV_USERS, dispatcher
from telethon import events, Button
from telethon.tl.types import ChannelParticipantsAdmins, ChatBannedRights
from telethon.errors.rpcerrorlist import MessageDeleteForbiddenError, UserAdminInvalidError, ChatAdminRequiredError

from SaitamaRobot.modules.helper_funcs.chat_status import can_delete_messages, user_is_admin, can_change_info, user_can_delete

BANNED_RIGHTS = ChatBannedRights(
    until_date=None,
    view_messages=True,
    send_messages=True,
    send_media=True,
    send_stickers=True,
    send_gifs=True,
    send_games=True,
    send_inline=True,
    embed_links=True,
)

UNBAN_RIGHTS = ChatBannedRights(
    until_date=None,
    send_messages=None,
    send_media=None,
    send_stickers=None,
    send_gifs=None,
    send_games=None,
    send_inline=None,
    embed_links=None,
)


# Check if user has admin rights
async def is_administrator(user_id: int, message):
    admin = False
    async for user in telethn.iter_participants(
            message.chat_id, filter=ChannelParticipantsAdmins
    ):
        if user_id == user.id or user_id in DEV_USERS:
            admin = True
            break
    return admin


PURGE = {}


# Purge From
@telethn.on(events.NewMessage(pattern=fr"(?i)^[!/]purgefrom(@{dispatcher.bot.username.lower()})?(?!\S)"))
async def purge_from(event):
    if event.fwd_from:
        return

    if not await is_administrator(
            user_id=event.sender_id, message=event
    ) and event.from_id is not None:
        await event.reply("You're Not An Admin!")
        return
    elif not await user_can_delete(event):
        await event.reply("You can't delete messages here!")
        return
    msg = await event.get_reply_message()
    if not msg:
        await event.reply("Reply to a message to select where to start purging from.")
        return

    PURGE[event.chat_id] = event.reply_to_msg_id
    await event.respond(
        "This Message marked for deletion. Reply to another message with /purgeto to delete all messages in between.",
    )


# Purge To
@telethn.on(events.NewMessage(pattern=fr"(?i)^[!/]purgeto(@{dispatcher.bot.username.lower()})?(?!\S)"))
async def purge_to(event):
    if event.fwd_from:
        return

    if not await is_administrator(
            user_id=event.sender_id, message=event
    ) and event.from_id is not None:
        await event.reply("You're Not An Admin!")
        return
    elif await user_can_delete(event):
        await event.reply("You can't delete messages here!")
        return
    msg = await event.get_reply_message()
    if not msg:
        await event.reply("Reply to a message to select where to start purging from.")
        return

    try:
        purge_from = PURGE[event.chat_id]
    except KeyError:
        await event.reply(
            "You can only use this command after having used the /purgefrom command.",
        )
        return

    if not await can_delete_messages(message=event):
        PURGE.pop(event.chat_id)
        await event.reply(
            "I can't delete messages in this chat! Give me admin and message deleting rights first."
        )
        return

    reply = await event.get_reply_message()
    if not reply:
        await event.reply(
            "Reply to a message to let me know what to delete.",
        )
        return

    messages = []
    purge_to = reply.id
    try:
        await event.client.delete_messages(event.chat_id, event.message.id)
        messages.append(event.reply_to_msg_id)
        for message in range(purge_to, purge_from - 1, -1):
            messages.append(message)
            if len(messages) == 100:
                await event.client.delete_messages(event.chat_id, messages)
                messages = []

        if messages:
            await event.client.delete_messages(event.chat_id, messages)

        await event.respond("**Purged Completed!**")

    except MessageDeleteForbiddenError:
        PURGE.pop(event.chat_id)
    except Exception as e:
        PURGE.pop(event.chat_id)
        text = f"Error: {e}"
        await event.respond(text)


@telethn.on(events.NewMessage(pattern=fr"(?i)^[!/]purge(@{dispatcher.bot.username.lower()})?(?!\S)"))
async def purge(event):
    if event.fwd_from:
        return
    chat = event.chat_id
    start = time.perf_counter()
    msgs = []
    if not await is_administrator(
            user_id=event.sender_id, message=event
    ) and event.from_id is not None:
        await event.reply("You're Not An Admin!")
        return
    elif not await user_can_delete(event):
        await event.reply("You can't delete messages here!")
        return
    msg = await event.get_reply_message()
    if not msg:
        await event.reply("Reply to a message to select where to start purging from.")
        return

    try:
        msg_id = msg.id
        count = 0
        to_delete = event.message.id - 1
        await event.client.delete_messages(chat, event.message.id)
        msgs.append(event.reply_to_msg_id)
        for m_id in range(to_delete, msg_id - 1, -1):
            msgs.append(m_id)
            count += 1
            if len(msgs) == 100:
                await event.client.delete_messages(chat, msgs)
                msgs = []

        await event.client.delete_messages(chat, msgs)
        time_ = time.perf_counter() - start
        await event.client.send_message(
            event.chat_id, f"Purged {count} Messages In {time_:0.2f} Secs."
        )

    except MessageDeleteForbiddenError:
        text = (
                "Failed to delete messages.\n"
                + "Messages maybe too old or I'm not admin! or dont have delete rights!"
        )

        await event.respond(text, parse_mode="md")


@telethn.on(events.NewMessage(pattern=fr"(?i)^[!/]spurge(@{dispatcher.bot.username.lower()})?(?!\S)"))
async def spurge(event):
    if event.fwd_from:
        return
    chat = event.chat_id
    msgs = []

    if not await is_administrator(
            user_id=event.sender_id, message=event
    ) and event.from_id is not None:
        await event.reply("You're Not An Admin!")
        return
    elif not await user_can_delete(event):
        await event.reply("You can't delete messages here!")
        return
    msg = await event.get_reply_message()
    if not msg:
        await event.reply("Reply to a message to select where to start purging from.")
        return

    try:
        msg_id = msg.id
        count = 0
        to_delete = event.message.id - 1
        await event.client.delete_messages(chat, event.message.id)
        msgs.append(event.reply_to_msg_id)
        for m_id in range(to_delete, msg_id - 1, -1):
            msgs.append(m_id)
            count += 1
            if len(msgs) == 100:
                await event.client.delete_messages(chat, msgs)
                msgs = []

        await event.client.delete_messages(chat, msgs)

    except MessageDeleteForbiddenError:
        text = (
                "Failed to delete messages.\n"
                + "Messages maybe too old or I'm not admin! or dont have delete rights!"
        )

        await event.respond(text, parse_mode="md")


@telethn.on(events.NewMessage(pattern=fr"(?i)^[!/]del(@{dispatcher.bot.username.lower()})?(?!\S)"))
async def delete_messages(event):
    if event.fwd_from:
        return

    if not await user_is_admin(
            user_id=event.sender_id, message=event
    ) and event.from_id is not None:
        await event.reply("Only Admins are allowed to use this command")
        return
    elif not await user_can_delete(event):
        await event.reply("You can't delete messages here!")
        return
    if not await can_delete_messages(message=event):
        await event.reply("Can't seem to delete this?")
        return

    message = await event.get_reply_message()
    if not message:
        await event.reply("Whadya want to delete?")
        return
    chat = await event.get_input_chat()
    del_message = [message, event.message]
    await event.client.delete_messages(chat, del_message)


@telethn.on(events.CallbackQuery(data=b"rmdel"))
async def _(event):
    x = await event.client.get_entity(event.chat_id)
    title = x.title
    if not await is_administrator(user_id=event.query.user_id, message=event):
        return await event.answer("You should not do this !")
    elif not await user_can_delete(event):
        await event.reply("You can't do this!")
        return
    async for userr in telethn.iter_participants(
            event.chat_id, filter=types.ChannelParticipantsAdmins):
        if not isinstance(userr.participant,
                          types.ChannelParticipantCreator):
            aid = userr.id
            if int(event.sender_id) == int(aid):
                await event.answer("Only group creators can press this !")
                return
    del_u, del_a= 0, 0
    async for user in event.client.iter_participants(event.chat_id):
        if not await is_administrator(user_id=user.id,
                                      message=event) and user.deleted:
            try:
                await event.client(
                    EditBannedRequest(event.chat_id, user.id, UNBAN_RIGHTS))
            except ChatAdminRequiredError:
                return await event.client.edit_message(
                    event.chat_id,
                    event.query.msg_id,
                    "I Don't Have Ban Rights In This Group.",
                )
            except UserAdminInvalidError:
                del_u -= 1
                del_a += 1
            except Exception as e:
                print(e)
                return await event.answer(f"{e}")
            try:
                await event.client(
                    EditBannedRequest(event.chat_id, user.id, BANNED_RIGHTS))
                del_u += 1
            except UserAdminInvalidError:
                del_a += 1
            except Exception as e:
                print(e)
                return await event.answer(f"{e}")
    if del_u > 0:
        await event.client.edit_message(
            event.chat_id,
            event.query.msg_id,
            f"Removed all Zombie(s) account(s) in **{title}**. \n Zombie(s) = {del_u}",
        )
    else:
        await event.client.edit_message(
            event.chat_id,
            event.query.msg_id,
            f"The zombie(s) that were admin and i can't remove are: {del_a}. Demote them first then try again. \n Removed zombie(s) count = {del_u}",
        )


@telethn.on(events.CallbackQuery(data=b"cancel"))
async def ols(event):
    if not await is_administrator(user_id=event.query.user_id, message=event):
        return await event.answer("You should not do this !")
    async for userr in telethn.iter_participants(
            event.chat_id, filter=types.ChannelParticipantsAdmins):
        if not isinstance(userr.participant,
                          types.ChannelParticipantCreator):
            aid = userr.id
            if int(event.sender_id) == int(aid):
                await event.answer("Only group creators can press this !")
                return
    await event.client.edit_message(
        event.chat_id,
        event.query.msg_id,
        "Removing of all zombie(s) has been cancelled.",
    )


@telethn.on(
    events.NewMessage(
        pattern=fr"(?i)^[!/]zombies(@{dispatcher.bot.username.lower()})?(?!\S)")
)
async def rm_deletedacc(show):
    if not show.is_group:
        return
    chat = await show.get_chat()
    admin = chat.admin_rights.ban_users
    if not admin:
        await show.reply("I'm not admin with ban rights!")
        return
    else:
        async for userr in telethn.iter_participants(
                show.chat_id, filter=types.ChannelParticipantsAdmins):
            if not isinstance(userr.participant,
                              types.ChannelParticipantCreator):
                aid = userr.id
                if int(show.sender_id) == int(aid):
                    await show.reply(
                        "Only group creators can use this command!")
                    return
    if not await user_is_admin(user_id=show.sender_id, message=show):
        await show.reply(
            "Who dis non-admin telling me what to do? You want a kick?")
        return
    if not await can_change_info(message=show):
        await show.reply("Seems like You don't have permission to do so.")
        return
    del_u = 0
    del_status = "No deleted accounts found, Group is clean."
    x = await show.reply("Searching for deleted accounts...")
    async for user in show.client.iter_participants(show.chat_id):
        if user.deleted:
            del_u += 1
            await sleep(0.5)
    if del_u > 0:
        await show.client.delete_messages(show.chat_id, x.id)
        del_status = f"Found **{del_u}** deleted/zombies account(s) in this group,\
            \nclean them by clicking the button below."
        await show.client.send_message(
            show.chat_id,
            del_status,
            buttons=[
                [Button.inline("Clean Zombies", b"rmdel")],
                [Button.inline("Cancel", b"cancel")],
            ],
            reply_to=None,
        )
    else:
        await show.client.edit_message(show.chat_id, x.id, del_status)


__help__ = """
*Admin only:*
 • `/del`*:* deletes the message you replied to
 • `/purge`*:* deletes all messages between this and the replied to message.
 • `/purgefrom`*:* mark the start message to purge from
 • `/purgeto`*:* mark the end message, message between purgefrom and purgeto will be delete.
 • `/spurge`*:* deletes all messages between this and the replied to message without bot reply message.
"""
__mod_name__ = "Purges"
