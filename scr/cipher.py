class CaesarCipher:
    """
    Шифр Цезаря з підтримкою українського та англійського алфавітів.
    Шифруються лише літери. Інші символи (пробіли, цифри, пунктуація) не змінюються.
    """

    UA_UPPER = "АБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ"
    UA_LOWER = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
    EN_UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    EN_LOWER = "abcdefghijklmnopqrstuvwxyz"

    def __init__(self, shift: int):
        self.shift = shift

    # Валідація ключа
    def validate_key(self) -> None:
        if not isinstance(self.shift, int):
            raise ValueError("Ключ повинен бути цілим числом.")
        if self.shift <= 0:
            raise ValueError("Ключ повинен бути більшим за 0.")
    
    
    # Валідація даних
    def validate_data(self, text: str) -> None:
        if not isinstance(text, str):
            raise ValueError("Дані мають бути рядком.")
    
    def _shift_char(self, char: str, alphabet: str, shift: init) -> str:
        idx = alphabet.find(char)
        if idx == -1:
            return char
        return alphabet[(idx + shift) % len(alphabet)]
    
    # Шифрування
    def encrypt(self, plaintext: str) -> str:
        self.validate_key()
        self.validate_data(plaintext)

        s_en = self.shift % len(self.EN_UPPER)
        s_ua = self.shift % len(self.UA_UPPER)

        out = []
        for ch in plaintext:
            if ch in self.EN_UPPER:
                out.append(self._shift_char(ch, self.EN_UPPER, s_en))
            elif ch in self.EN_LOWER:
                out.append(self._shift_char(ch, self.EN_LOWER, s_en))
            elif ch in self.UA_UPPER:
                out.append(self._shift_char(ch, self.UA_UPPER, s_ua))
            elif ch in self.UA_LOWER:
                out.append(self._shift_char(ch, self.UA_LOWER, s_ua))
            else:
                out.append(ch)
        return "".join(out)
    
    # Розшифрування
    def decrypt(self, ciphertext: str) -> str:
        self.validate_key()
        self.validate_data(ciphertext)

        s_en = self.shift % len(self.EN_UPPER)
        s_ua = self.shift % len(self.UA_UPPER)

        out = []
        for ch in ciphertext:
            if ch in self.EN_UPPER:
                out.append(self._shift_char(ch, self.EN_UPPER, - s_en))
            elif ch in self.EN_LOWER:
                out.append(self._shift_char(ch, self.EN_LOWER, - s_en))
            elif ch in self.UA_UPPER:
                out.append(self._shift_char(ch, self.UA_UPPER, - s_ua))
            elif ch in self.UA_LOWER:
                out.append(self._shift_char(ch, self.UA_LOWER, - s_ua))
            else:
                out.append(ch)
        return "".join(out)
    
