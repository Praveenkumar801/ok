import requests
from telegram import Update, ParseMode
from telegram.ext import CallbackContext, CommandHandler

from SaitamaRobot import dispatcher


def define(update: Update, context: CallbackContext):
    msg = update.effective_message
    word = " ".join(context.args)
    res = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}")
    if res.status_code != 200:
        msg.reply_text("No results found!")
    info = res.json()[0]["meanings"]
    phonetics = res.json()[0]["phonetics"]
    query_word = res.json()[0]["word"]
    pronunciation = []
    if phonetics:
        pronunciation.extend(phonetic.get("text") for phonetic in phonetics)
    if not info:
        return
    meaning = (
        f"*{query_word.capitalize()}* {' or '.join(pronunciation)}\n\n"
        if len(pronunciation)
        else f"*Word:*{query_word}\n\n"
    )

    count = 1
    for partOfSpeech in info:
        meaning += f"*Category:* {partOfSpeech.get('partOfSpeech').capitalize()}\n"
        definitions = partOfSpeech.get("definitions")

        for definition in definitions:
            for cnt, (key, value) in enumerate(definition.items()):
                if not cnt:
                    meaning += f"*{count}.* `{value}`\n"
                elif key == "synonyms":
                    meaning += f"*{key.capitalize()}:*`{', '.join(value)}`\n"
                else:
                    meaning += f"*{key.capitalize()}:* `{value}`\n"
            count += 1
        meaning += "\n"
    msg.reply_text(meaning, parse_mode=ParseMode.MARKDOWN)


DEFINE_HANDLER = CommandHandler(
    ["define", "df"], define, pass_args=True, run_async=True
)

dispatcher.add_handler(DEFINE_HANDLER)

__command_list__ = ["define"]
__handlers__ = [DEFINE_HANDLER]
