from SaitamaRobot import REDIS


def is_user_afk(userid: int):
    return bool(REDIS.get(f"is_afk_{userid}"))


def start_afk(userid: int, reason: str):
    REDIS.set(f"is_afk_{userid}", reason)


def afk_reason(userid: int):
    return REDIS.get(f"is_afk_{userid}")


def end_afk(userid: int):
    REDIS.delete(f"is_afk_{userid}")
    return 1
