from sqlalchemy import Column, String
from SaitamaRobot.modules.sql import BASE, SESSION


class Pinning(BASE):
    __tablename__ = "pinsdb"
    chat_id = Column(String(14), primary_key=True)

    def __init__(self, chat_id):
        self.chat_id = chat_id


Pinning.__table__.create(checkfirst=True)


def add_antichannelpin(chat_id: str):
    addantipin = Pinning(chat_id)
    SESSION.add(addantipin)
    SESSION.commit()


def rm_antichannelpin(chat_id: str):
    if rmantipin := SESSION.query(Pinning).get(chat_id):
        SESSION.delete(rmantipin)
        SESSION.commit()


def get_all_chat_id():
    stark = SESSION.query(Pinning).all()
    SESSION.close()
    return stark


def is_Pinning_indb(chat_id: str):
    try:
        if s__ := SESSION.query(Pinning).get(chat_id):
            return str(s__.chat_id)
    finally:
        SESSION.close()
