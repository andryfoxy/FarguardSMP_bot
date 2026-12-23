"""Вайтлист для пиратского сервера (online-mode=false)."""
import hashlib
import json
import os
import shutil
import uuid

from config import RCON_HOST, RCON_PASS, RCON_PORT, WHITELIST_PATH
from rcon import rcon


def offline_uuid(nickname: str) -> str:
    """Тот же UUID, что сервер выдаёт игроку без лицензии. Регистр ника важен."""
    digest = hashlib.md5(f"OfflinePlayer:{nickname}".encode("utf-8")).digest()
    return str(uuid.UUID(bytes=digest, version=3))


def _load() -> list:
    with open(WHITELIST_PATH, encoding="utf-8") as f:
        return json.load(f)


def _save(entries: list) -> None:
    tmp = WHITELIST_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
    # сохраняем права и владельца, чтобы сервер мог менять файл дальше
    shutil.copymode(WHITELIST_PATH, tmp)
    try:
        st = os.stat(WHITELIST_PATH)
        os.chown(tmp, st.st_uid, st.st_gid)
    except (AttributeError, PermissionError):
        pass
    os.replace(tmp, WHITELIST_PATH)


def _without(entries: list, nickname: str) -> list:
    return [e for e in entries if e.get("name", "").lower() != nickname.lower()]


async def _command(command: str) -> str:
    return await rcon(RCON_HOST, RCON_PASS, command, RCON_PORT)


async def whitelist_add(nickname: str) -> str:
    if not WHITELIST_PATH:
        await _command(f"whitelist add {nickname}")
    else:
        entries = _without(_load(), nickname)
        entries.append({"uuid": offline_uuid(nickname), "name": nickname})
        _save(entries)
    return await _command("whitelist reload")


async def whitelist_remove(nickname: str) -> str:
    if not WHITELIST_PATH:
        await _command(f"whitelist remove {nickname}")
    else:
        _save(_without(_load(), nickname))
    return await _command("whitelist reload")
