#src/crypto.py
import secrets
import hashlib
import base64

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
from cryptography.hazmat.primitives import hashes

def generer_sel(lenght: int = 16) ->bytes:
    return secrets.token_bytes(lenght)

def b64_encode(data: bytes) -> str:
    return base64.b64encode(data).decode("utf-8")

def b64_decode(data_str: str) -> bytes:
    return base64.b64decode(data_str.encode("utf-8"))

#commde mon boy le prof demande - utilisateurs doit être chiffré en utilisant l’algorithme SHA-256. Vous devez également produire un sel cryptographique de 16 octets
def hash_master_password(master_password : str,salt:bytes) ->str:
    digest = hashlib.sha256(master_password.encode("utf-8")+salt).digest()
    return b64_encode(digest)

#j<utilise le master password et le mots de passe dde la bd dans le env pour la derivation pour faoire en sorte qu'un hacker qui a seulement la bd mais sans le .env soit completement fourré 
def deriver_cle_aes(master_mdp :str,sel_kdf: bytes,mpd_bd: str,iterations: int= 100_000) ->bytes:
    material = (master_mdp+mpd_bd).encode("utf-8")
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=sel_kdf,
        iterations=iterations
    )
    
    return kdf.derive(material)

def chiffrer_mdp(mdp_brut:str,cle:bytes) -> tuple[str,str,str]:
    nonce = secrets.token_bytes(12)
    cipher = Cipher(algorithms.AES(cle),modes.GCM(nonce))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(mdp_brut.encode("utf-8")) +encryptor.finalize()
    tag = encryptor.tag
    
    return b64_encode(ciphertext), b64_encode(nonce),b64_encode(tag)

def dechiffrer_mdp(b64_ciphertext:str,b64_nonce:str,b64_tag:str,cle:bytes)->str:
    ciphertext= b64_decode(b64_ciphertext)
    nonce = b64_decode(b64_nonce)
    tag = b64_decode(b64_tag)
    
    cipher = Cipher(algorithms.AES(cle),modes.GCM(nonce,tag))
    decryptor = cipher.decryptor()
    plain = decryptor.update(ciphertext) + decryptor.finalize()
    return plain.decode("utf-8")