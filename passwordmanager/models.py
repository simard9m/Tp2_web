# src/models.py
from typing import Optional

from .db import get_connexion, get_db_mdp
from .crypto import generer_sel,b64_encode,b64_decode,hash_master_password,deriver_cle_aes,chiffrer_mdp,dechiffrer_mdp
import secrets
import string

def _get_utilisateur(username:str)-> Optional[tuple]:
    conn = get_connexion()
    cur = conn.cursor()
    cur.execute(
    """
        SELECT id, username, password_hash, password_salt, kdf_salt
        FROM users
        WHERE username = ?;
    """,(username,)
    )
    
    row = cur.fetchone()
    conn.close()
    return row

def enregistrer_user(username:str,mdp_master:str):
    #check si le username est deja utilise
    if(_get_utilisateur(username)):
        print(f"[ERREUR] l'utilisateur '{username}' existe deja.")
        return
    
    sel = generer_sel()
    sel_kdf = generer_sel()
    
    hash_mdp = hash_master_password(mdp_master,sel)
    
    conn = get_connexion()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO users (username, password_hash, password_salt, kdf_salt)
        VALUES (?, ?, ?, ?);
    """, (
        username,
        hash_mdp,
        b64_encode(sel),
        b64_encode(sel_kdf),
    ))
    conn.commit()
    conn.close()
    
    print(f"[INFO] Utilisateur '{username}' enregistré")
    
def _verifier_mdp_master(ligne_usr, master_mdp: str) -> bool:
    #jai juste besoins du hash de sel donc
    _, _, stored_hash, b64_salt, _ = ligne_usr
    sel = b64_decode(b64_salt)
    hash = hash_master_password(master_mdp,sel)
    return hash == stored_hash

def ajouter_mdp(nom:str,mdp_master:str,label:str,mdp:str):
    #get la ligne de utilisateur dans la db
    ligne_user = _get_utilisateur(nom)
    
    #erreur si existe pas
    if not ligne_user:
        print(f"[ERREUR] l'utilisateur '{nom}' n'existe pas.")
        return
    
    #check de mdp master
    if not _verifier_mdp_master(ligne_user,mdp_master):
        print("[ERREUR] Master password invalide")
        return
    
    #besoins de id pis sel
    user_id, _, _, _, b64_kdf_salt = ligne_user
    kdf_salt = b64_decode(b64_kdf_salt)   
    
    #vas chercher la env mdp sette auiparavant
    mdp_db = get_db_mdp()
    
    #cle derivee des deux mots de passes
    cle = deriver_cle_aes(mdp_master,kdf_salt,mdp_db)
    
    ciphertext,nonce,tag = chiffrer_mdp(mdp,cle)
    
    conn = get_connexion()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO passwords (user_id, label, ciphertext, nonce, tag)
            VALUES (?, ?, ?, ?, ?);
        """, (user_id, label, ciphertext, nonce, tag))
        conn.commit()
        print(f"[INFO] Mots de passe '{label}' Ajouté à '{nom}'.")
    except conn.IntegrityError:
        #Label deja existant on remplace
        cur.execute("""
            UPDATE passwords
            SET ciphertext = ?, nonce = ?, tag = ?
            WHERE user_id = ? AND label = ?;
        """, (ciphertext, nonce, tag, user_id, label))
        conn.commit()
        print(f"[INFO] Mots de passe '{label}' mis a jours pour :'{nom}'.")
    finally:
        conn.close()
        

def show_mdp(nom:str,mdp_master:str,label:str):
    ligne_user = _get_utilisateur(nom)
    
    #erreur si existe pas
    if not ligne_user:
        print(f"[ERREUR] l'utilisateur '{nom}' n'existe pas.")
        return
    
    #check de mdp master
    if not _verifier_mdp_master(ligne_user,mdp_master):
        print("[ERREUR] Master password invalide")
        return
    
    #besions de id pis sel
    user_id, _, _, _, b64_kdf_salt = ligne_user
    kdf_salt = b64_decode(b64_kdf_salt)   
    
    #vas chercher la env mdp sette auiparavant
    mdp_db = get_db_mdp()
    
    #cle derivee des deux mots de passes
    cle = deriver_cle_aes(mdp_master,kdf_salt,mdp_db)
    
    conn = get_connexion()
    cur = conn.cursor()
    cur.execute("""
        SELECT ciphertext, nonce, tag
        FROM passwords
        WHERE user_id = ? AND label = ?;
    """, (user_id, label))
    row = cur.fetchone()
    conn.close()
    
    if not row:
        print(f"[ERREUR] Pas de mots de passe pour la label: '{label}'.")
        return
    
    ciphertext, nonce, tag = row
    brut = dechiffrer_mdp(ciphertext, nonce, tag, cle)
    print(f"--> Mots de passe pour {label} est: {brut}")

def generer_mdp(length: int = 16) -> str:
    """
    Génère un mot de passe aléatoire sécurisé de la longueur fournie.
    Ne stocke rien, retourne la chaîne générée.
    """
    if length <= 0:
        raise ValueError("length must be positive")
    alphabet = string.ascii_letters + string.digits + string.punctuation
    alphabet = alphabet.replace(" ", "")
    return "".join(secrets.choice(alphabet) for _ in range(length))

def supprimer_mdp(nom: str, mdp_master: str, label: str):
    ligne_user = _get_utilisateur(nom)
    
    # erreur si existe pas
    if not ligne_user:
        print(f"[ERREUR] l'utilisateur '{nom}' n'existe pas.")
        return
    
    # check de mdp master
    if not _verifier_mdp_master(ligne_user, mdp_master):
        print("[ERREUR] Master password invalide")
        return
    
    # besions de id
    user_id, _, _, _, _ = ligne_user
    
    conn = get_connexion()
    cur = conn.cursor()
    
    # vérifier que le label existe
    cur.execute("""
        SELECT id FROM passwords
        WHERE user_id = ? AND label = ?;
    """, (user_id, label))
    row = cur.fetchone()
    
    if not row:
        print(f"[ERREUR] Pas de mots de passe pour la label: '{label}'.")
        conn.close()
        return
    
    # demander confirmation
    confirmation = input(f"Êtes-vous sûr de vouloir supprimer '{label}' ? (o/n): ").strip().lower()
    
    if confirmation != 'o':
        print("[INFO] Suppression annulée.")
        conn.close()
        return
    
    # supprimer
    try:
        cur.execute("""
            DELETE FROM passwords
            WHERE user_id = ? AND label = ?;
        """, (user_id, label))
        conn.commit()
        print(f"[INFO] Mots de passe '{label}' supprimé pour '{nom}'.")
    finally:
        conn.close()

def lister_mdp(nom: str, mdp_master: str):
    ligne_user = _get_utilisateur(nom)
    
    # erreur si existe pas
    if not ligne_user:
        print(f"[ERREUR] l'utilisateur '{nom}' n'existe pas.")
        return
    
    # check de mdp master
    if not _verifier_mdp_master(ligne_user, mdp_master):
        print("[ERREUR] Master password invalide")
        return
    
    # besions de id
    user_id, _, _, _, _ = ligne_user
    
    conn = get_connexion()
    cur = conn.cursor()
    
    # récupérer tous les labels
    cur.execute("""
        SELECT label FROM passwords
        WHERE user_id = ?
        ORDER BY label;
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    
    if not rows:
        print(f"[INFO] Aucun mot de passe enregistré pour '{nom}'.")
        return
    
    print(f"[INFO] Labels pour '{nom}':")
    for row in rows:
        label = row[0]
        print(f"  - {label}")

def generer_mdp_afficher(length: int = 16):
    """
    Génère et affiche une seule fois le mot de passe.
    Usage CLI : déclencher cette fonction puis quitter.
    """
    pwd = generer_mdp(length)
    print(f"[INFO] Mot de passe généré ({length}): {pwd}")
    return pwd