from sqlalchemy import Column, String
from SaitamaRobot.modules.sql import BASE, SESSION


class Pinnings(BASE):
    __tablename__ = "pindb"
    chat_id = Column(String(14), primary_key=True)

    def __init__(self, chat_id):
        self.chat_id = chat_id


Pinnings.__table__.create(checkfirst=True)


def add_cleanpin(chat_id: str):
    addcleanpin = Pinnings(chat_id)
    SESSION.add(addcleanpin)
    SESSION.commit()


def rm_cleanlinked(chat_id: str):
    if rmcleanpin := SESSION.query(Pinnings).get(chat_id):
        SESSION.delete(rmcleanpin)
        SESSION.commit()


def get_all_chat_ids():
    stark = SESSION.query(Pinnings).all()
    SESSION.close()
    return stark


def is_Pinnings_indb(chat_id: str):
    try:
        if s__ := SESSION.query(Pinnings).get(chat_id):
            return str(s__.chat_id)
    finally:
        SESSION.close()
