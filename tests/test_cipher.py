# tests/test_cipher.py

import unittest

from scr.cipher import CaesarCipher


class TestCaesarCipher(unittest.TestCase):
    def test_encrypt_decrypt_roundtrip_ua_en(self):
        """UA+EN: після decrypt(encrypt(text)) маємо отримати той самий текст."""
        cipher = CaesarCipher(3)
        text = "Привіт, світе! Hello, world! ҐЄІЇ."
        enc = cipher.encrypt(text)
        dec = cipher.decrypt(enc)
        self.assertEqual(text, dec)

    def test_non_letters_are_not_changed(self):
        """Цифри/пунктуація/пробіли не мають змінюватися."""
        cipher = CaesarCipher(5)
        text = "12345 !?.,:;()[]{} - _ @ # $ %"
        enc = cipher.encrypt(text)
        self.assertEqual(text, enc)

    def test_key_validation_rejects_zero_or_negative(self):
        """Ключ <= 0 має викликати помилку."""
        with self.assertRaises(ValueError):
            CaesarCipher(0).encrypt("test")
        with self.assertRaises(ValueError):
            CaesarCipher(-2).encrypt("test")

    def test_key_validation_rejects_non_int(self):
        """Нецілий ключ має викликати помилку."""
        with self.assertRaises(ValueError):
            CaesarCipher("3").encrypt("test")  # type: ignore[arg-type]

    def test_shift_modulo_works(self):
        """Перевірка, що великий зсув працює через модуль."""
        text = "Hello"
        c1 = CaesarCipher(3)
        c2 = CaesarCipher(3 + 26)  # для англ це те саме (3 mod 26)
        self.assertEqual(c1.encrypt(text), c2.encrypt(text))


if __name__ == "__main__":
    unittest.main(verbosity=2)
