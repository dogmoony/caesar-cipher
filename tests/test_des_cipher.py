import unittest
from Crypto.Random import get_random_bytes

from scr.des_cipher import DESCipher, DESConfig


class TestDESCipher(unittest.TestCase):
    def test_roundtrip_ecb(self):
        cfg = DESConfig(key=get_random_bytes(8), mode="ECB", iv=None)
        c = DESCipher(cfg)
        data = b"hello world"  # padding буде доданий
        enc = c.encrypt_bytes(data)
        dec = c.decrypt_bytes(enc)
        self.assertEqual(data, dec)

    def test_roundtrip_cbc(self):
        cfg = DESConfig(key=get_random_bytes(8), mode="CBC", iv=get_random_bytes(8))
        c = DESCipher(cfg)
        data = b"hello DES CBC"
        enc = c.encrypt_bytes(data)
        dec = c.decrypt_bytes(enc)
        self.assertEqual(data, dec)

    def test_roundtrip_cfb(self):
        cfg = DESConfig(key=get_random_bytes(8), mode="CFB", iv=get_random_bytes(8))
        c = DESCipher(cfg)
        data = b"\x00\x01\x02\xffbinary\x10\x20"
        enc = c.encrypt_bytes(data)
        dec = c.decrypt_bytes(enc)
        self.assertEqual(data, dec)

    def test_roundtrip_ofb(self):
        cfg = DESConfig(key=get_random_bytes(8), mode="OFB", iv=get_random_bytes(8))
        c = DESCipher(cfg)
        data = b"OFBOFBOFB"
        enc = c.encrypt_bytes(data)
        dec = c.decrypt_bytes(enc)
        self.assertEqual(data, dec)

    def test_key_validation(self):
        with self.assertRaises(ValueError):
            DESCipher(DESConfig(key=b"short", mode="ECB", iv=None))

    def test_iv_required_for_cbc(self):
        with self.assertRaises(ValueError):
            DESCipher(DESConfig(key=get_random_bytes(8), mode="CBC", iv=None))


if __name__ == "__main__":
    unittest.main(verbosity=2)
