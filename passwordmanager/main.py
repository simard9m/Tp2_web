# src/main.py

import argparse
from getpass import getpass

from .db import init_db
from .models import enregistrer_user, ajouter_mdp,show_mdp

def main():
    #init la bd et verifie si y'a un mdp dans le env
    init_db()
    
    parser = argparse.ArgumentParser(prog="passmanager")
    parser.add_argument("-r", "--register", metavar="USERNAME")
    parser.add_argument("-u", "--user", metavar="USERNAME")

    group = parser.add_mutually_exclusive_group()
    group.add_argument("-a", "--add", nargs=2, metavar=("LABEL", "PASSWORD"))
    group.add_argument("-s", "--show", metavar="LABEL")

    args = parser.parse_args()
    
    #enregister un utilisatuer
    if args.register:
        nom = args.register
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        enregistrer_user(nom,master_mdp)
        return
    
    #enregister un mots de passe
    if args.user and args.add:
        nom = args.user
        label,mdp = args.add
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        ajouter_mdp(nom,master_mdp,label,mdp)
        return
    
    #montrer un mots de passes
    if args.user and args.show:
        nom = args.user
        label = args.show
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        show_mdp(nom,master_mdp,label)
        return
    
    #Si combinaison invalide
    parser.print_help()
    
if __name__ == "__main__":
    main()