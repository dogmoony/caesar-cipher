from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import Literal

from Crypto.Cipher import DES
from Crypto.Random import get_random_bytes


ModeName = Literal["ECB", "CBC", "CFB", "OFB"]


def _pkcs7_pad(data: bytes, block_size: int = 8) -> bytes:
    pad_len = block_size - (len(data) % block_size)
    return data + bytes([pad_len]) * pad_len


def _pkcs7_unpad(data: bytes, block_size: int = 8) -> bytes:
    if not data or len(data) % block_size != 0:
        raise ValueError("Некоректна довжина даних для зняття padding.")
    pad_len = data[-1]
    if pad_len < 1 or pad_len > block_size:
        raise ValueError("Некоректний padding.")
    if data[-pad_len:] != bytes([pad_len]) * pad_len:
        raise ValueError("Некоректний padding.")
    return data[:-pad_len]


@dataclass
class DESConfig:
    key: bytes
    mode: ModeName
    iv: bytes | None = None


class DESCipher:
    BLOCK_SIZE = 8

    def __init__(self, cfg: DESConfig):
        self.cfg = cfg
        self.validate()

    @staticmethod
    def random_key() -> bytes:
        return get_random_bytes(8)

    @staticmethod
    def random_iv() -> bytes:
        return get_random_bytes(8)

    def validate(self) -> None:
        if not isinstance(self.cfg.key, (bytes, bytearray)) or len(self.cfg.key) != 8:
            raise ValueError("Ключ DES має бути рівно 8 байт.")
        if self.cfg.mode not in ("ECB", "CBC", "CFB", "OFB"):
            raise ValueError("Непідтримуваний режим. Доступно: ECB, CBC, CFB, OFB.")

        if self.cfg.mode == "ECB":
            return

        if self.cfg.iv is None:
            raise ValueError("Для режимів CBC/CFB/OFB потрібен IV (8 байт).")
        if not isinstance(self.cfg.iv, (bytes, bytearray)) or len(self.cfg.iv) != 8:
            raise ValueError("IV має бути рівно 8 байт.")

    def _cipher(self, encrypt: bool):
        mode_map = {
            "ECB": DES.MODE_ECB,
            "CBC": DES.MODE_CBC,
            "CFB": DES.MODE_CFB,
            "OFB": DES.MODE_OFB,
        }
        m = mode_map[self.cfg.mode]
        if self.cfg.mode == "ECB":
            return DES.new(self.cfg.key, m)
        return DES.new(self.cfg.key, m, iv=self.cfg.iv)

    def encrypt_bytes(self, data: bytes) -> bytes:
        if not isinstance(data, (bytes, bytearray)):
            raise ValueError("Дані мають бути bytes/bytearray.")
        cipher = self._cipher(encrypt=True)

        if self.cfg.mode in ("ECB", "CBC"):
            data = _pkcs7_pad(data, self.BLOCK_SIZE)

        return cipher.encrypt(data)

    def decrypt_bytes(self, data: bytes) -> bytes:
        if not isinstance(data, (bytes, bytearray)):
            raise ValueError("Дані мають бути bytes/bytearray.")
        cipher = self._cipher(encrypt=False)
        plain = cipher.decrypt(data)

        if self.cfg.mode in ("ECB", "CBC"):
            plain = _pkcs7_unpad(plain, self.BLOCK_SIZE)

        return plain

    # ----- для GUI (текст) -----
    def encrypt_text_to_b64(self, text: str) -> str:
        raw = text.encode("utf-8")
        enc = self.encrypt_bytes(raw)
        return base64.b64encode(enc).decode("ascii")

    def decrypt_text_from_b64(self, b64_text: str) -> str:
        enc = base64.b64decode(b64_text.encode("ascii"))
        raw = self.decrypt_bytes(enc)
        return raw.decode("utf-8")
