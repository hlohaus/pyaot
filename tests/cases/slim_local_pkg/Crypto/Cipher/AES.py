from Crypto.Cipher import _create_cipher

def new():
    return _create_cipher("AES")
