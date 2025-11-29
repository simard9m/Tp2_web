# Travail Pratique #2 – Password Manager


## Auteurs
- SIME09050100 – Simard, Émile  
- BOIX19050400 – Boivin-Thibeault, Xavier


---
## Notes importante
j'ai changé le titre du dossier **src** demandé dans l'arborescense de base, pour **passwordmanager** afin que mes commandes soit appelées passwordmanager


## 1. Installation de l'environnement


Le projet a été réalisé avec un environnement **conda**, mais il est aussi possible d'installer les dépendances avec **pip**, peu importe si l'utilisateur choisit un environnement virtuel ou un autre gestionnaire d'environnements Python.


### 1.1. Installation avec conda


1. Se placer dans le dossier `install` du projet.
2. Créer l'environnement à partir du fichier `environment.yml` :


   ```bash
   conda env create -f environment.yml
3. Activer l'environnement :


   ```bash
   conda activate tp2_Emile_xavier
L'environnement est maintenant prêt à être utilisé.


### 1.2. Installation avec pip


1. Créer et activer un environnement virtuel (venv, conda, etc.).
2. Se placer dans le dossier `install`.
3. Installer les dépendances :


   ```bash
   pip install -r requirements.txt
   ```


Le projet est alors prêt à être utilisé.


---


## 2. Configuration du fichier `.env`


Avant de pouvoir utiliser l'application, il faut configurer le **mot de passe de la base de données** dans le fichier `.env`.


1. Partir du fichier modèle **`.env.example`**.
2. Modifier la valeur de la variable `DB_PASSWORD` avec un mot de passe fort.
3. Renommer le fichier en **`.env`**.


> Important :
> * Si le fichier `.env` est manquant **ou** si la variable `DB_PASSWORD` n'est pas définie,
>   l'application affichera un message d'erreur et arrêtera son exécution.
> * Si le `.env` est modifié après la création de la base, l'accès sera également bloqué (voir section "Réinitialisation de la base de données").


Une fois le `.env` correctement configuré, on peut commencer à utiliser l'application.


---


## 3. Fonctionnement de l'application


le programme se lance avec :


```bash
python -m passwordmanager [options]
```


Il est recommandé de se placer à la racine du projet (par exemple : `.../password-manager`) avant d'exécuter les commandes.


> Si, pour une raison quelconque, `python -m passwordmanager` ne fonctionne pas dans votre environnement,
> il est possible d'appeler directement le module principal avec :
>
> ```bash
> python -m src.main [options]
> ```
>
> (les options restent les mêmes).


---


## 4. Fonctionnalités de base et utilisation


Toutes les fonctionnalités de base demandées dans l'énoncé sont implémentées et fonctionnelles :


* Enregistrer un nouvel utilisateur.
* Ajouter un mot de passe pour un utilisateur enregistré.
* Afficher un mot de passe pour un utilisateur.


### 4.1. Enregistrer un nouvel utilisateur


Commande :


```bash
python -m passwordmanager -r <username>
```


Exemple :


```bash
python -m passwordmanager -r emile
```


Comportement :


* L'application affiche un prompt qui demande le **master password** de l'utilisateur.
* Si le nom d'utilisateur existe déjà dans la base, un message d'erreur est affiché.
* Sinon, l'utilisateur est créé et un message de confirmation est affiché.


### 4.2. Ajouter un nouveau mot de passe pour un utilisateur enregistré


Commande :


```bash
python -m passwordmanager -u <username> -a <label>
```


Exemple :


```bash
python -m passwordmanager -u emile -a gmail
```


Comportement :


* L'application demande d'entrer le mot de passe (soit manuellement, soit généré).
* L'application demande le **master password** de l'utilisateur.
* Si le master password est correct :


  * le mot de passe est chiffré et enregistré ;
  * si un mot de passe existe déjà pour ce label, il est **mis à jour**.
* En cas de mauvaise entrée du master password, un message d'erreur est affiché.


### 4.3. Afficher un mot de passe pour un utilisateur


Commande :


```bash
python -m passwordmanager -u <username> -s <label>
```


Exemple :


```bash
python -m passwordmanager -u emile -s gmail
```


Comportement :


* L'application demande le **master password** de l'utilisateur.
* Si tout est valide, le mot de passe correspondant au label est déchiffré et affiché :


  ```text
  --> Mots de passe pour gmail est: MonSuperMotDePasse123
  ```
* En cas d'erreur (master password incorrect, label inexistant, problème de déchiffrement), un message d'erreur est affiché.


---


## 5. Spécifications sur le fonctionnement et fonctionnalités ajoutées


Dans cette section, on détaille le rôle de certains composants de l'application et quelques fonctionnalités supplémentaires qui ont été ajoutées pour renforcer la sécurité.


### 5.1. Rôle du `.env` et de `DB_PASSWORD`


Le fichier `.env` est utilisé pour stocker le mot de passe de la base (`DB_PASSWORD`).
Ce mot de passe sert à deux choses :


1. **Vérification de cohérence au démarrage**


   Lors de l'initialisation de la base (`init_db`), un hash SHA-256 de `DB_PASSWORD` est calculé et stocké dans la table `meta`.


   * Si c'est la première exécution, le hash est simplement enregistré.
   * Aux exécutions suivantes, le hash calculé est comparé à celui stocké.
   * Si le hash ne correspond pas (c'est-à-dire que le `.env` a été modifié), l'accès au programme est **coupé**, car les données chiffrées existantes ne sont plus déchiffrables avec le nouveau mot de passe.


2. **Chiffrement des mots de passe**


   Le `DB_PASSWORD` est également utilisé comme partie du matériau de dérivation de la clé de chiffrement, en plus du **master password** de l'utilisateur.
   Cela ajoute une couche de sécurité supplémentaire : même si quelqu'un connaît uniquement le master password ou uniquement le contenu de la base SQLite, il ne peut pas déchiffrer les mots de passe sans le `.env`.


### 5.2. Réinitialisation de la base de données


Si le mot de passe de base `DB_PASSWORD` doit être modifié, il faut :


1. **Supprimer la base existante** :


   ```bash
   del db\data.sqlite   # sous Windows
   ```


2. Modifier la valeur de `DB_PASSWORD` dans `.env`.


3. Relancer une commande, par exemple :


   ```bash
   python -m passwordmanager -r nouvel_user
   ```


Une nouvelle base `data.sqlite` sera alors créée avec le nouveau hash du `DB_PASSWORD` dans la table `meta`.


### 5.3. Fonctionnalités extra


#### 5.3.1 Génération sécurisée de mots de passe (`-g` / `--generate`)

**Commande :**

```bash
python -m passwordmanager -u <username> -a <label> -g
```

**Exemple :**

```bash
python -m passwordmanager -u emile -a github -g
```

**Comportement :**

* L'application demande la **longueur** du mot de passe (minimum 5 caractères).
* Un mot de passe aléatoire sécurisé est généré en utilisant `secrets` (cryptographiquement sûr).
* Le mot de passe généré est **affiché une seule fois** dans le terminal :

  ```text
  Entrez la longueur du mot de passe (minimum 5): 16
  [INFO] Mot de passe généré (16): aB3$xK9#mL2@pQ5z
  ```

* Le mot de passe est ensuite enregistré de manière chiffrée dans la base de données.
* Une validation garantit que la longueur est >= 5 et que l'entrée est numérique.

**Avantages sécuritaires :**
- Utilise `secrets` module pour la génération cryptographiquement sûre
- Les mots de passe incluent majuscules, minuscules, chiffres et caractères spéciaux
- Affichage unique : aucun historique laissé après fermeture du terminal


#### 5.3.2 Suppression de mots de passe (`-d` / `--delete`)

**Commande :**

```bash
python -m passwordmanager -u <username> -d <label>
```

**Exemple :**

```bash
python -m passwordmanager -u emile -d gmail
```

**Comportement :**

* L'application demande le **master password** de l'utilisateur.
* Après vérification, une **confirmation** est requise avant la suppression :

  ```text
  Êtes-vous sûr de vouloir supprimer 'gmail' ? (o/n): o
  [INFO] Mots de passe 'gmail' supprimé pour 'emile'.
  ```

* Si l'utilisateur répond `n`, la suppression est annulée.
* Le mot de passe et ses données de chiffrement sont complètement supprimés de la base de données.
* Des messages d'erreur appropriés s'affichent si :
  - L'utilisateur n'existe pas
  - Le master password est incorrect
  - Le label n'existe pas

**Avantages sécuritaires :**
- Confirmation requise pour éviter les suppressions accidentelles
- Vérification du master password obligatoire
- Suppression définitive et complète de la base


#### 5.3.3 Listage des labels (`-ls` / `--list`)

**Commande :**

```bash
python -m passwordmanager -u <username> -ls
```

**Exemple :**

```bash
python -m passwordmanager -u emile -ls
```

**Comportement :**

* L'application demande le **master password** de l'utilisateur.
* Après vérification, la liste de tous les labels pour cet utilisateur est affichée en ordre alphabétique :

  ```text
  [INFO] Labels pour 'emile':
    - facebook
    - github
    - gmail
    - instagram
  ```

* Si l'utilisateur n'a aucun mot de passe enregistré :

  ```text
  [INFO] Aucun mot de passe enregistré pour 'emile'.
  ```

* Des messages d'erreur s'affichent si :
  - L'utilisateur n'existe pas
  - Le master password est incorrect

**Avantages sécuritaires :**
- Affiche **uniquement les labels**, jamais les mots de passe
- Tri alphabétique pour une navigation facile
- Master password requis pour accéder à la liste
- Utile pour naviguer dans sa vault sans révéler les mots de passe


### 5.4. Tableau résumé des fonctionnalités

| Fonctionnalité | Commande | Sécurité | Status |
|----------------|----------|----------|--------|
| Enregistrement utilisateur | `-r` | Master password | ✅ |
| Ajouter mot de passe | `-u` `-a` | Master password + chiffrement AES-256 | ✅ |
| Afficher mot de passe | `-u` `-s` | Master password + déchiffrement | ✅ |
| **[BONUS] Générer mot de passe** | `-u` `-a` `-g` | Secrets cryptographique | ✅ |
| **[BONUS] Supprimer mot de passe** | `-u` `-d` | Master password + confirmation | ✅ |
| **[BONUS] Lister labels** | `-u` `-ls` | Master password (labels seulement) | ✅ |


---


## 6. Remarque sur l'exécution alternative


En cas de problème avec :


```bash
python -m passwordmanager ...
```


il est toujours possible d'utiliser directement :


```bash
python -m src.main ...
```


Les options (`-r`, `-u`, `-a`, `-s`, `-g`, `-d`, `-ls`) restent exactement les mêmes.
