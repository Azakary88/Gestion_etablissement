# Logiciel de gestion d'etablissement scolaire

Application Django en francais pour gerer les inscriptions, classes, enseignants, matieres, notes, bulletins, absences, paiements et documents PDF.

## Demarrage

```powershell
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Ouvrir ensuite `http://127.0.0.1:8000/`.

Compte de demarrage cree dans cette installation locale :

- Utilisateur : `admin`
- Mot de passe : `admin123`

## Base de donnees

Par defaut, SQLite est stocke hors du dossier OneDrive pour eviter les erreurs disque des dossiers synchronises :

`%LOCALAPPDATA%\gestion-etablissement-scolaire\db.sqlite3`

Pour utiliser un autre emplacement :

```powershell
$env:SQLITE_PATH = "C:\chemin\vers\db.sqlite3"
python manage.py migrate
```

## Modules disponibles

- Administration des annees scolaires
- Gestion des eleves avec photo, parent et affectation de classe
- Gestion des classes, matieres et enseignants
- Saisie des notes, calcul des moyennes et classement
- Generation des bulletins PDF
- Gestion des paiements et recus PDF
- Gestion des absences et justificatifs
- Certificat de scolarite PDF depuis la fiche eleve

## Notes d'exploitation

L'application fonctionne sans internet : l'interface utilise uniquement les fichiers locaux du projet. Pour un deploiement reel, changer le mot de passe administrateur et definir une cle secrete Django propre a l'etablissement.
