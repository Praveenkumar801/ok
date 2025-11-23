from os import remove

from gtts import gTTS
from telegram import ChatAction
from telegram import Update
from telegram.ext import CallbackContext

from SaitamaRobot import dispatcher
from SaitamaRobot.modules.disable import DisableAbleCommandHandler


def ttsssss(update: Update, context: CallbackContext):
    args = context.args
    reply = " ".join(args)
    update.message.chat.send_action(ChatAction.RECORD_AUDIO)
    lang = "ml"
    tts = gTTS(reply, lang)
    tts.save("k.mp3")
    with open("k.mp3", "rb") as f:
        linelist = list(f)
        linecount = len(linelist)
    if linecount == 1:
        update.message.chat.send_action(ChatAction.RECORD_AUDIO)
        lang = "en"
        tts = gTTS(reply, lang)
        tts.save("k.mp3")
    with open("k.mp3", "rb") as speech:
        update.message.reply_voice(speech, quote=False)
    remove("k.mp3")


TTS_HANDLER = DisableAbleCommandHandler("tts", ttsssss, run_async=True)

dispatcher.add_handler(TTS_HANDLER)

__handlers__ = [TTS_HANDLER]
