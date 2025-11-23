from urllib.parse import quote

from requests import get
from telegram import ParseMode, Update
from telegram.ext import CallbackContext

from SaitamaRobot import dispatcher
from SaitamaRobot.modules.disable import DisableAbleCommandHandler


def totranslate(update: Update, _: CallbackContext):
    msg = update.effective_message
    try:
        text = ""
        if msg.reply_to_message:
            args = msg.text.split(None, 1)
            if msg.reply_to_message.text:
                text = msg.reply_to_message.text
            elif msg.reply_to_message.caption:
                text = msg.reply_to_message.caption
            try:
                dest_lang = args[1].split(None, 1)[0]
            except:
                dest_lang = "en"
        else:
            args = update.effective_message.text.split(None, 2)
            dest_lang = args[1]
            text = args[2]
        data = get(quote(
            f"https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=auto&tl={dest_lang}&q={text}",
            safe=":/_-&=?",
        )).json()
        msg.reply_text(
            f"Translated from <code>{data[0][1]}</code> to <code>{dest_lang}</code>:\n<code>{data[0][0]}</code>",
            parse_mode=ParseMode.HTML,
        )
    except (KeyError, IndexError, ValueError):
        update.effective_message.reply_text("The intended language is not found or you have requested in wrong format! See [List of Language Codes](t.me/ashupdates) for a list of language codes.", parse_mode="markdown", disable_web_page_preview=True)
    return


TRANSLATE_HANDLER = DisableAbleCommandHandler(["tr", "tl"], totranslate, run_async=True)

dispatcher.add_handler(TRANSLATE_HANDLER)

__command_list__ = ["tr", "tl"]
__handlers__ = [TRANSLATE_HANDLER]
