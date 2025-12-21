from __future__ import annotations

import base64
import hashlib


class GammaXORCipher:
    """
    XOR-гамування:
    - генеруємо "гаму" (потік байтів) на основі ключа
    - XOR з даними
    - для тексту: показуємо ciphertext як Base64 (бо XOR-байти можуть не бути UTF-8)
    """

    def __init__(self, key: str):
        self.key = key

    # Валідація ключа
    def validate_key(self) -> None:
        if not isinstance(self.key, str):
            raise ValueError("Ключ має бути рядком.")
        if len(self.key.strip()) < 3:
            raise ValueError("Ключ має містити щонайменше 3 символи (не пробіли).")

    # Валідація даних
    def validate_data_bytes(self, data: bytes) -> None:
        if not isinstance(data, (bytes, bytearray)):
            raise ValueError("Дані мають бути bytes/bytearray.")

    def _keystream(self, nbytes: int) -> bytes:
        self.validate_key()
        if nbytes < 0:
            raise ValueError("Довжина даних не може бути від'ємною.")

        key_bytes = self.key.encode("utf-8")
        out = bytearray()
        counter = 0

        while len(out) < nbytes:
            # 32 байти за блок
            block = hashlib.sha256(key_bytes + counter.to_bytes(8, "big")).digest()
            out.extend(block)
            counter += 1

        return bytes(out[:nbytes])

    def xor_bytes(self, data: bytes) -> bytes:
        self.validate_data_bytes(data)
        gamma = self._keystream(len(data))
        return bytes(b ^ g for b, g in zip(data, gamma))

    # Зручні методи для GUI 
    def encrypt_text_to_b64(self, plaintext: str) -> str:
        if not isinstance(plaintext, str):
            raise ValueError("Текст має бути рядком.")
        raw = plaintext.encode("utf-8")
        enc = self.xor_bytes(raw)
        return base64.b64encode(enc).decode("ascii")

    def decrypt_text_from_b64(self, b64_ciphertext: str) -> str:
        if not isinstance(b64_ciphertext, str):
            raise ValueError("Шифротекст має бути рядком Base64.")
        try:
            enc = base64.b64decode(b64_ciphertext.encode("ascii"), validate=True)
        except Exception as e:
            raise ValueError("Невірний формат Base64 для розшифрування.") from e

        dec = self.xor_bytes(enc)
        try:
            return dec.decode("utf-8")
        except UnicodeDecodeError as e:
            raise ValueError("Не вдалося декодувати результат у UTF-8. Можливо, ключ неправильний.") from e
