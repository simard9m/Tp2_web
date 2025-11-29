#src/db.py

import sqlite3
from pathlib import Path
from dotenv import load_dotenv
import os
import sys
import hashlib
import sys

#Vas chercher la BD SQITe
DB_PATH = Path(__file__).resolve().parent.parent / "db" / "data.sqlite"

#Vas chercher le password dans le .env

def get_db_mdp()-> str:
    #charger le .env
    load_dotenv()
    db_mdp = os.getenv("DB_PASSWORD")
    
    if not db_mdp:
        print("[ERREUR] DB_PASSWORD n'est pas definie dans le fichier .env", file=sys.stderr)
        sys.exit(1)
    
    return db_mdp

def get_connexion() -> sqlite3.Connection:
    #On vas juste s'assurer que le mdp de .env est la 
    _ = get_db_mdp()
    
    DB_PATH.parent.mkdir(parents=True,exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;") #Check les FKSS pour de vrai
    return conn

#init de la base de donnee
def init_db():
    conn = get_connexion()
    cur = conn.cursor()
    
    #Table des usuers
    cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            kdf_salt TEXT NOT NULL
        );
    """)
    
    #Tables mdps
    cur.execute("""
    CREATE TABLE IF NOT EXISTS passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            label TEXT NOT NULL,
            ciphertext TEXT NOT NULL,
            nonce TEXT NOT NULL,
            tag TEXT NOT NULL,
            UNIQUE(user_id, label),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ); 
    """)
    
    #Talbe pour verifier si le db passsword est bon sinon j<avais des erreurs de merde et la bd permettais quand meme d<enregistere des nouceau mdp avec une .env change
    cur.execute("""
        CREATE TABLE IF NOT EXISTS meta (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            db_password_hash TEXT NOT NULL
        );
    """)
    
    conn.commit()
    
    #debut du check pour le .env
    db_mdp = get_db_mdp()
    db_mdp_hash = hashlib.sha256(db_mdp.encode("utf-8")).hexdigest()
    
    #verif si existe dans meta
    cur.execute("SELECT db_password_hash FROM meta WHERE id = 1;")
    row = cur.fetchone()
    
    #premiere execution donc on le save
    if row is None:
        cur.execute(
            "INSERT INTO meta (id, db_password_hash) VALUES (1, ?);",
            (db_mdp_hash,)
        )
        conn.commit()
    else:
        #Cas ou il est deja dedan je comapre
        hash_meta = row[0]
        if hash_meta != db_mdp_hash:
            print("[ERREUR] Le mot de passe de la base (.env) a été modifié.")
            print("Les données chiffrées existantes ne sont plus déchiffrables avec ce .env.")
            conn.close()
            sys.exit(1)
    
    conn.commit()
    conn.close()