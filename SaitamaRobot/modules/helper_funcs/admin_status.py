from telegram import User, Chat


def user_can_changeinfo(chat: Chat, user: User, _: int) -> bool:
    return chat.get_member(user.id).can_change_info
