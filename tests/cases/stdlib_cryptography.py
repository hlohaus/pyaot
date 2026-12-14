import base64

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.hazmat.primitives.hmac import HMAC
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.padding import PKCS7
from cryptography.exceptions import InvalidSignature, InvalidTag

from Crypto.Cipher import AES, PKCS1_OAEP, PKCS1_v1_5
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15, pss
from Crypto.Util.Padding import pad, unpad

# --- RSA keygen / PEM / numbers (g4f gui/server/crypto pattern)
private_key = rsa.generate_private_key(public_exponent=65537,
                                       key_size=2048)
public_key = private_key.public_key()
print("key_size", private_key.key_size, public_key.key_size)
numbers = public_key.public_numbers()
print("e", numbers.e, "n bits", numbers.n.bit_length())
private_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption())
public_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo)
print("pem headers", private_pem.split(b"\n")[0],
      public_pem.split(b"\n")[0])
loaded_private = serialization.load_pem_private_key(private_pem,
                                                    password=None)
loaded_public = serialization.load_pem_public_key(public_pem)
print("roundtrip n", loaded_private.public_key()
      .public_numbers().n == numbers.n,
      loaded_public.public_numbers().n == numbers.n)
encrypted_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.BestAvailableEncryption(
        b"secret-pw"))
print("enc pem header", encrypted_pem.split(b"\n")[0])
reloaded = serialization.load_pem_private_key(encrypted_pem,
                                              password=b"secret-pw")
print("enc roundtrip", reloaded.public_key()
      .public_numbers().n == numbers.n)
trad_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.TraditionalOpenSSL,
    encryption_algorithm=serialization.NoEncryption())
print("trad header", trad_pem.split(b"\n")[0])
print("trad load", serialization.load_pem_private_key(
    trad_pem, password=None).public_key()
    .public_numbers().n == numbers.n)
der = private_key.private_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption())
print("der load", serialization.load_der_private_key(
    der, password=None).public_key()
    .public_numbers().n == numbers.n)

# PKCS1v15 encrypt/decrypt (g4f encrypt_data/decrypt_data)
ciphertext = public_key.encrypt(b"hello rsa", padding.PKCS1v15())
print("pkcs1 len", len(ciphertext))
print("pkcs1 decrypt", private_key.decrypt(
    ciphertext, padding.PKCS1v15()))

# OAEP
oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),
                    algorithm=hashes.SHA256(), label=None)
ciphertext = public_key.encrypt(b"oaep secret", oaep)
print("oaep decrypt", private_key.decrypt(ciphertext, oaep))

# Sign/verify PKCS1v15 + PSS
signature = private_key.sign(b"message", padding.PKCS1v15(),
                             hashes.SHA256())
print("sig len", len(signature))
public_key.verify(signature, b"message", padding.PKCS1v15(),
                  hashes.SHA256())
print("verify ok")
try:
    public_key.verify(signature, b"other", padding.PKCS1v15(),
                      hashes.SHA256())
    print("verify bad accepted")
except InvalidSignature:
    print("verify bad rejected")
pss_pad = padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                      salt_length=padding.PSS.DIGEST_LENGTH)
pss_sig = private_key.sign(b"message", pss_pad, hashes.SHA256())
public_key.verify(pss_sig, b"message", pss_pad, hashes.SHA256())
print("pss ok", len(pss_sig))

# Numbers reconstruction
rebuilt = rsa.RSAPublicNumbers(numbers.e, numbers.n).public_key()
print("rebuilt n", rebuilt.public_numbers().n == numbers.n)
priv_numbers = private_key.private_numbers()
print("priv numbers", priv_numbers.p * priv_numbers.q == numbers.n)
rebuilt_priv = priv_numbers.private_key()
print("rebuilt priv", rebuilt_priv.decrypt(
    public_key.encrypt(b"x", padding.PKCS1v15()),
    padding.PKCS1v15()))

# --- Hashes / HMAC
digest = hashes.Hash(hashes.SHA256())
digest.update(b"hello ")
digest.update(b"world")
print("sha256", digest.finalize().hex())
mac = HMAC(b"key", hashes.SHA256())
mac.update(b"message")
print("hmac", mac.finalize().hex())

# --- AES CBC with PKCS7 (deterministic)
key = b"0123456789abcdef0123456789abcdef"
iv = b"0123456789abcdef"
padder = PKCS7(128).padder()
padded = padder.update(b"hello aes cbc!") + padder.finalize()
encryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
ct = encryptor.update(padded) + encryptor.finalize()
print("aes-cbc", ct.hex())
decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
plain_padded = decryptor.update(ct) + decryptor.finalize()
unpadder = PKCS7(128).unpadder()
print("aes-cbc plain",
      unpadder.update(plain_padded) + unpadder.finalize())
enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
print("aes-ECB", (enc.update(b"0123456789abcdef") +
                  enc.finalize()).hex())
enc = Cipher(algorithms.AES(key), modes.CTR(iv)).encryptor()
print("aes-CTR", (enc.update(b"0123456789abcdef") +
                  enc.finalize()).hex())
enc = Cipher(algorithms.AES(key), modes.CFB(iv)).encryptor()
print("aes-CFB", (enc.update(b"0123456789abcdef") +
                  enc.finalize()).hex())
enc = Cipher(algorithms.AES(key), modes.OFB(iv)).encryptor()
print("aes-OFB", (enc.update(b"0123456789abcdef") +
                  enc.finalize()).hex())

# --- AESGCM (g4f mcp pattern) + ChaCha20Poly1305
aesgcm = AESGCM(key)
nonce = b"123456789012"
sealed = aesgcm.encrypt(nonce, b"secret data", b"aad")
print("aesgcm", sealed.hex())
print("aesgcm open", aesgcm.decrypt(nonce, sealed, b"aad"))
try:
    aesgcm.decrypt(nonce, sealed, b"wrong")
    print("aesgcm bad accepted")
except InvalidTag:
    print("aesgcm bad rejected")
chacha = ChaCha20Poly1305(key)
sealed = chacha.encrypt(nonce, b"secret data", None)
print("chacha", sealed.hex())
print("chacha open", chacha.decrypt(nonce, sealed, None))

# --- KDFs
pbkdf2 = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                    salt=b"salt", iterations=1000)
print("pbkdf2", pbkdf2.derive(b"password").hex())
hkdf = HKDF(algorithm=hashes.SHA256(), length=32, salt=b"salt",
            info=b"info")
print("hkdf", hkdf.derive(b"input key material").hex())
scrypt = Scrypt(salt=b"salt", length=32, n=1024, r=8, p=1)
print("scrypt", scrypt.derive(b"password").hex())

# --- Fernet (fixed key, decrypt a token made at fixed time is
# random-IV; roundtrip + tamper instead)
fernet_key = base64.urlsafe_b64encode(
    b"0123456789abcdef0123456789abcdef")
fernet = Fernet(fernet_key)
token = fernet.encrypt_at_time(b"fernet secret", 1700000000)
print("fernet ts", fernet.extract_timestamp(token))
print("fernet open", fernet.decrypt_at_time(token, 60,
                                            1700000000))
try:
    Fernet(Fernet.generate_key()).decrypt(token)
    print("fernet bad accepted")
except InvalidToken:
    print("fernet bad rejected")

# --- Crypto (pycryptodome) AES-CBC (g4f openai/qwen pattern)
aes = AES.new(key, AES.MODE_CBC, iv)
ct = aes.encrypt(pad(b"hello pycryptodome", AES.block_size))
print("crypto aes-cbc", ct.hex())
aes = AES.new(key, AES.MODE_CBC, iv)
print("crypto aes plain", unpad(aes.decrypt(ct), AES.block_size))
aes = AES.new(key, AES.MODE_GCM, nonce=nonce)
ct, tag = aes.encrypt_and_digest(b"gcm data")
print("crypto gcm", ct.hex(), tag.hex())
aes = AES.new(key, AES.MODE_GCM, nonce=nonce)
print("crypto gcm open", aes.decrypt_and_verify(ct, tag))

# --- Crypto RSA
rsa_key = RSA.generate(2048)
print("crypto rsa bits", rsa_key.size_in_bits(), rsa_key.e)
exported = rsa_key.export_key()
print("crypto export header", exported.split(b"\n")[0])
imported = RSA.import_key(exported)
print("crypto import n", imported.n == rsa_key.n,
      imported.has_private())
public_export = rsa_key.publickey().export_key()
print("crypto pub header", public_export.split(b"\n")[0])
oaep_cipher = PKCS1_OAEP.new(rsa_key.publickey(),
                             hashAlgo=SHA256.new())
ct = oaep_cipher.encrypt(b"oaep via crypto")
print("crypto oaep", PKCS1_OAEP.new(
    rsa_key, hashAlgo=SHA256.new()).decrypt(ct))
v15_cipher = PKCS1_v1_5.new(rsa_key.publickey())
ct = v15_cipher.encrypt(b"v15 via crypto")
print("crypto v15", PKCS1_v1_5.new(rsa_key).decrypt(ct, None))
hash_obj = SHA256.new(b"message")
sig = pkcs1_15.new(rsa_key).sign(hash_obj)
print("crypto sig len", len(sig))
pkcs1_15.new(rsa_key.publickey()).verify(SHA256.new(b"message"),
                                         sig)
print("crypto verify ok")
try:
    pkcs1_15.new(rsa_key.publickey()).verify(
        SHA256.new(b"other"), sig)
    print("crypto verify bad accepted")
except ValueError:
    print("crypto verify bad rejected")
pss_sig = pss.new(rsa_key).sign(SHA256.new(b"message"))
pss.new(rsa_key.publickey()).verify(SHA256.new(b"message"),
                                    pss_sig)
print("crypto pss ok", len(pss_sig))
constructed = RSA.construct((rsa_key.n, rsa_key.e))
print("crypto construct", constructed.n == rsa_key.n,
      constructed.has_private())
