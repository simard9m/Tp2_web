# src/main.py

import argparse
from getpass import getpass
import sys

from .db import init_db
from .models import enregistrer_user, ajouter_mdp, show_mdp, generer_mdp_afficher, supprimer_mdp, lister_mdp


def main():
    # init la bd et verifie si y'a un mdp dans le env
    init_db()
    
    parser = argparse.ArgumentParser(prog="passmanager")
    parser.add_argument("-r", "--register", metavar="USERNAME")
    parser.add_argument("-u", "--user", metavar="USERNAME")

    group = parser.add_mutually_exclusive_group()
    group.add_argument("-a", "--add", metavar="LABEL", help="Label pour le mot de passe")
    group.add_argument("-s", "--show", metavar="LABEL")
    group.add_argument("-d", "--delete", metavar="LABEL", help="Supprimer un mot de passe")
    group.add_argument("-ls", "--list", action="store_true", help="Lister tous les labels")
    
    parser.add_argument("-g", "--generate", action="store_true", help="Générer un mot de passe aléatoire (à utiliser avec -a)")

    args = parser.parse_args()
    
    # enregister un utilisatuer
    if args.register:
        nom = args.register
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        enregistrer_user(nom, master_mdp)
        return
    
    # enregister un mots de passe avec génération optionnelle
    if args.user and args.add:
        nom = args.user
        label = args.add
        
        if args.generate:
            # Demander la longueur du mot de passe généré
            while True:
                try:
                    length_input = input("Entrez la longueur du mot de passe (minimum 5): ")
                    length = int(length_input)
                    if length < 5:
                        print("[ERREUR] La longueur doit être au minimum 5 caractères.", file=sys.stderr)
                        continue
                    break
                except ValueError:
                    print("[ERREUR] Veuillez entrer un nombre valide.", file=sys.stderr)
            
            # Générer le mot de passe
            try:
                mdp = generer_mdp_afficher(length)
            except ValueError as e:
                print(f"[ERREUR] {e}", file=sys.stderr)
                sys.exit(1)
        else:
            # Demander le mot de passe manuellement
            mdp = getpass("Entrez le mot de passe: ")
        
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        ajouter_mdp(nom, master_mdp, label, mdp)
        return
    
    # montrer un mots de passes
    if args.user and args.show:
        nom = args.user
        label = args.show
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        show_mdp(nom, master_mdp, label)
        return
    
    # supprimer un mots de passes
    if args.user and args.delete:
        nom = args.user
        label = args.delete
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        supprimer_mdp(nom, master_mdp, label)
        return
    
    # lister les labels
    if args.user and args.list:
        nom = args.user
        master_mdp = getpass(f"Entrez le Master password de {nom} :")
        lister_mdp(nom, master_mdp)
        return
    
    # Si combinaison invalide
    parser.print_help()
    

if __name__ == "__main__":
    main()