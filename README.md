# MyGit

Un petit clone de Git écrit en Python, pour comprendre comment Git stocke réellement ses données en interne. Le projet recrée à la main le dossier `.git` et la base d'objets (`blob`, `tree`, `commit`) en reprenant le format réel de Git : en-tête `type taille\0`, hash SHA-1 et compression `zlib`.

## Fonctionnalités

- Initialisation d'un dépôt
- Ajout de fichiers à l'index
- Stockage et lecture d'un objet
- Décodage d'un objet `tree`
- Écriture et lecture du fichier `.git/index`
- Création d'un `tree` et d'un `commit` (historique linéaire sur `master`)

## Lancer le projet

Python 3.9 ou plus récent (aucune dépendance externe, uniquement la bibliothèque standard).

```bash
python3 mygit.py <commande>
```

| Commande          | Description                                            |
|-------------------|--------------------------------------------------------|
| `init`            | Crée un dépôt dans le dossier courant                  |
| `add <fichiers>`  | Ajoute des fichiers à l'index (`.` pour tout ajouter)  |
| `ls-files`        | Liste les fichiers présents dans l'index               |
| `status`          | Compare l'index au disque (créés, supprimés, modifiés) |
| `commit -m "msg"` | Crée un commit à partir de l'index                     |

## Exemple

```
$ python3 mygit.py init
dépôt initialisé avec succès
$ python3 mygit.py add hello.txt
$ python3 mygit.py commit -m "premier commit"
Commit créé : ada1da8
$ git log --oneline
ada1da8 premier commit
```

Les objets créés sont compatibles avec Git : `git log`, `git cat-file -p` et `git fsck` peuvent les relire.

## Structure du projet

```
mygit.py     # point d'entrée en ligne de commande (init, add, status, ls-files, commit)
objects.py   # base d'objets (hash_object, read_object)
tree.py      # objets tree (write_tree, read_tree)
index.py     # fichier .git/index (write_index, read_index)
helper.py    # lecture/écriture de fichiers binaires
```

## Comment ça marche

1. `hash_object` construit le contenu `type taille\0données`, puis calcule son empreinte avec `sha1`.
2. L'objet est compressé avec `zlib` et écrit dans `.git/objects/xx/yyyy...` : les 2 premiers caractères du hash forment le nom du dossier, les 38 suivants celui du fichier.
3. `read_object` retrouve le fichier à partir d'un préfixe de hash, le décompresse et renvoie `(type, contenu)`.
4. `read_tree` / `write_tree` lisent et écrivent un `tree` : chaque entrée est `mode nom\0` suivi de 20 octets de SHA-1 brut.
5. `index.py` sérialise `.git/index` : en-tête `DIRC` (version 2, nombre d'entrées), entrées de 62 octets suivies du chemin en UTF-8 terminé par `\0` avec bourrage sur 8 octets, et checksum SHA-1 sur les 20 derniers octets.
6. `add` crée les blobs, relève les métadonnées (`os.stat`) et met à jour l'index.
7. `status` compare les chemins de l'index à ceux du disque, puis leurs hashes.
8. `commit` écrit un tree depuis l'index, puis un objet commit (avec son parent s'il existe), et met à jour `.git/refs/heads/master` avec le hash en texte.

## Limites connues

Pas de `diff`, `log`, `branch`, `checkout` ni `push`. Les objets ne sont pas empaquetés (pas de `packfile`).