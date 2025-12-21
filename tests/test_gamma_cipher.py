import unittest

from scr.gamma_cipher import GammaXORCipher


class TestGammaXORCipher(unittest.TestCase):
    def test_roundtrip_text_base64(self):
        cipher = GammaXORCipher("my secret key")
        text = "Привіт, світе! Hello! 123 ҐЄІЇ."
        enc_b64 = cipher.encrypt_text_to_b64(text)
        dec = cipher.decrypt_text_from_b64(enc_b64)
        self.assertEqual(text, dec)

    def test_roundtrip_bytes(self):
        cipher = GammaXORCipher("key123")
        data = b"\x00\x01\x02\xFF\x10\x20binary-data"
        enc = cipher.xor_bytes(data)
        dec = cipher.xor_bytes(enc)
        self.assertEqual(data, dec)

    def test_wrong_key_fails_text_decode(self):
        cipher1 = GammaXORCipher("key-one")
        cipher2 = GammaXORCipher("key-two")

        text = "Тестовий рядок"
        enc_b64 = cipher1.encrypt_text_to_b64(text)

        try:
            dec = cipher2.decrypt_text_from_b64(enc_b64)
            self.assertNotEqual(text, dec)
        except ValueError:
            self.assertTrue(True)

    def test_key_validation(self):
        with self.assertRaises(ValueError):
            GammaXORCipher("  ").encrypt_text_to_b64("hello")


if __name__ == "__main__":
    unittest.main(verbosity=2)
