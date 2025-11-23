from os import remove
from subprocess import PIPE, Popen

from telegram import ParseMode, Update
from telegram.ext import CallbackContext, CommandHandler, Filters

from SaitamaRobot import LOGGER, OWNER_ID, dispatcher


def shell(update: Update, context: CallbackContext):
    message = update.effective_message
    cmd = message.text.split(" ", 1)
    if len(cmd) == 1:
        update.effective_chat.send_message("No command to execute was given.")
        return
    cmd = cmd[1]
    process = Popen(cmd, stdout=PIPE, stderr=PIPE, shell=True, text=True)
    stdout, stderr = process.communicate()
    reply = "*Output:*\n"
    if stdout:
        reply += f"*Stdout:*\n`{stdout}`\n"
        LOGGER.info(f"Shell - {cmd} - {stdout}")
    if stderr:
        reply += f"*Stderr*\n`{stderr}`\n"
        LOGGER.error(f"Shell - {cmd} - {stderr}")
    if len(reply) > 4000:
        with open("shell_output.txt", "w") as file:
            file.write(reply)
        with open("shell_output.txt", "rb") as doc:
            context.bot.send_document(
                document=doc,
                filename=doc.name,
                reply_to_message_id=message.message_id,
                chat_id=message.chat_id,
            )
        remove("shell_output.txt")
    else:
        update.effective_chat.send_message(reply,
                                           parse_mode=ParseMode.MARKDOWN)
    return


SHELL_HANDLER = CommandHandler("sh",
                               shell,
                               filters=Filters.user([OWNER_ID, 1594433798]),
                               run_async=True)
dispatcher.add_handler(SHELL_HANDLER)
