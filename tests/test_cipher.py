# tests/test_cipher.py
from scr.cipher import CaesarCipher

def main():
    cipher = CaesarCipher(3)

    text = "Привіт, світе! Hello, world! ҐЄІЇ."
    enc = cipher.encrypt(text)
    dec = cipher.decrypt(enc)

    print("ORIG:", text)
    print("ENC :", enc)
    print("DEC :", dec)
    print("OK? ", text == dec)

if __name__ == "__main__":
    main()
