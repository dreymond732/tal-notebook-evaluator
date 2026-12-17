# Correcteur automatique de notebooks Jupyter (Bases TAL)

Une plateforme web légère et conteneurisée pour l'évaluation automatique de travaux pratiques et examens en Python (Notebooks Jupyter `.ipynb`). Conçue pour simplifier la correction dans un contexte pédagogique (TD et Contrôles).

---

## 1. Fonctionnalités clés

* **Navigation par semestre** : accueil → S1, S2 ou S3 → correcteurs du semestre. Les liens directs des notebooks restent valables.
* **Correction instantanée** : Les étudiants reçoivent un feedback immédiat (note + détails) pour les TD (mode formatif).
* **Mode examen** : Pour les contrôles, le feedback est masqué (mode sommatif).
* **Analyse sans exécution** : lecture des sorties déjà enregistrées et analyse statique du code (AST). Le serveur ne lance jamais le code des copies ; les scores techniques restent provisoires.
* **Centralisation** : Toutes les copies, rapports de correction et notes sont archivés automatiquement sur le serveur.
* **Architecture modulaire** : Ajout facile de nouveaux sujets sans toucher au cœur de l'application.

---

## 2. Architecture technique

L'application suit une architecture micro-service simple basée sur **Flask** et **Docker**. Elle sépare la logique de correction (moteur) de l'interface web.

![Schéma Architecture](./app/static/schema_architecture.png)

*Le schéma ci-dessus illustre le flux de données depuis le dépôt de l'étudiant jusqu'à l'archivage des notes.*

---

## Diaporamas d’organisation des semestres

- [Organisation et progression du S1](Notebooks%20TD/S1/Organisation_progression_S1.html)
- [Organisation et progression du S2](Notebooks%20TD/S2/Organisation_progression_S2.html)
- [Organisation et progression du S3](Notebooks%20TD/S3/Organisation_progression_S3.html)

Télécharger le fichier HTML puis l’ouvrir dans un navigateur. Chaque diaporama est autonome : navigation au clavier, sommaire cliquable, plein écran et impression. Il présente la progression, la portée des correcteurs automatiques et les traces à conserver. Les notebooks restent les supports d’exercice.

Le [cadrage du projet tuteuré](app/static/PT_LLMvsPy_cadrage_projet_tutore.html) reprend les compétences travaillées du TD1 au TD7. Les quatre cahiers sur Faguet permettent de préciser un protocole, de contrôler un calcul et d’étayer une lecture. L’équipe du projet réunit les contributions en janvier et février.

Le S3 utilise le lien Drive fourni par l’enseignant. Les dossiers Drive S1/S2 n’ayant pas été fournis, leurs titres ne contiennent pas de lien. Ces HTML sont distribués séparément des notebooks générés par `prepare_student_notebooks.py`.

## Dossier unique de distribution

Après `bash deploy.sh`, choisissez les fichiers à communiquer aux étudiants dans
`dist/`. Les TD courants et **tous les sujets de contrôle courants du catalogue** y sont
préparés, y compris le contrôle final S2 dont le correcteur n'est pas activé.

| Contenu | Emplacement dans `dist/` |
|---|---|
| TD par semestre | `Notebooks TD/S1/`, `Notebooks TD/S2/`, `Notebooks TD/S3/` |
| DM et contrôle final S1 | `Notebooks contrôles finaux/S1/` |
| Contrôles et DM S2 | `Notebooks contrôles finaux/S2/` |
| Contrôles S3 | `Notebooks contrôles finaux/S3/` |

Le contrôle final S1 s'appelle `Controle_final_S1_python.ipynb`.
Les corrigés modèles courants restent dans `Corrigés modèles/`, hors de la distribution
étudiante. Les versions remplacées et anciens corrigés sont rangés dans
[`historique/`](historique/README.md), avec leurs fichiers conservés à l’identique.
Les dossiers de semestre et `dist/` ne contiennent que la progression courante
(**44 notebooks**, dont 15 TD S1). Les quatre correcteurs des anciennes synthèses
restent accessibles par leur route directe pour les copies déjà commencées ;
ils ne figurent plus dans le menu courant. Les notes déjà enregistrées restent
consultables et ne sont pas recalculées. Un sujet dont le dépôt n'est pas activé est exporté avec une consigne
de sauvegarde et de remise par l'enseignant, sans lien de dépôt serveur. Sa présence
dans `dist/` n'active aucun correcteur. La génération reste atomique et retire les
anciens chemins gérés, dont `dist/Notebooks contrôles finaux/DevoirS1.ipynb`.

### Tester le contrôle S3 sur les durées

Avec la branche à tester installée sur le serveur, utilisez la procédure habituelle `bash deploy.sh` pour générer la distribution avec votre `TAL_PUBLIC_URL` et relancer l’application. Ouvrez **`dist/Notebooks contrôles finaux/S3/S3_Controle_durees_Etudiant.ipynb`**. Déposez le fichier **`manuel_audio.csv`** du même dossier dans le volet Fichiers de Colab. Renseignez une identité de test, exécutez le cahier jusqu’à **Enregistrer les réponses**, puis téléchargez le notebook avec ses sorties. Le lien de la dernière cellule ouvre le formulaire de dépôt. Le serveur reconnaît l’épreuve dans le fichier, même renommé.

Le déposant reçoit une confirmation. La note sur 20, le rapport par critère et la copie se trouvent dans `soumissions/controle_durees_S3/` (journal CSV, `rapport/` et `nb/`). Le JSON de secours peut être lu avec le notebook de correction enseignant rangé dans `Corrigés modèles/Contrôles finaux/controle-durees-s3/`.

## Supports et distribution S2

Les [TD S2](Notebooks%20TD/S2/) et les [contrôles S2](Notebooks%20contr%C3%B4les%20finaux/S2/) sont regroupés par semestre. La [revue S2](docs/s2_complete_review.md) précise la progression, le contrat v2 et les six supports à redistribuer. Le correcteur du contrôle final reste inactif, mais son sujet est inclus dans `dist/`. Générer les copies étudiantes avec `bash deploy.sh`, ou avec les commandes `render` et `verify` documentées ; l’adresse définie par `TAL_PUBLIC_URL` est injectée uniquement dans `dist/`.

## 3. Organisation des dossiers

Voici la structure du projet pour vous repérer rapidement :

```text
bases-tal/
├── app/                            # Code source de l'application
│   ├── app.py                      # Point d'entrée Flask
│   ├── routes.py                   # Définition des URL et du routeur
│   ├── engine.py                   # Moteur de correction générique (Cœur du système)
│   ├── outils.py                   # Fonctions utilitaires (logs, extraction)
│   ├── app_correction_*.py         # Modules de correction (un par devoir)
│   ├── templates/                  # Templates HTML (Jinja2)
│   │   ├── selector_template.html  # Page d'accueil
│   │   └── corrector_template.html # Rapport de correction
│   └── static/                     # Fichiers CSS/JS/Images
├── soumissions/                    # (Généré) Stockage des données
│   ├── Notes.csv                   # Tableau récapitulatif des notes
│   └── [id-devoir]/                # Un dossier par devoir
│       ├── NOM_Prenom_Copie.ipynb  # Copie originale
│       └── NOM_Prenom_Rapport.html # Rapport de correction
├── Dockerfile                      # Configuration de l'image Docker
├── docker-compose.yml              # Orchestration du conteneur
├── requirements.txt                # Dépendances Python
└── README.md                       # Ce fichier
```
## 4. Mode opératoire de déploiement
Sécurité et variables d'environnement

L'application utilise des variables d'environnement pour isoler les paramètres critiques du code source. Cela permet de sécuriser l'infrastructure, notamment lors d'un déploiement via Docker.

- FLASK_SECRET_KEY : Utilisée par Flask pour signer les sessions. Si elle n'est pas définie dans l'environnement, une clé par défaut est utilisée (cle_secrete_bases_tal_2026).

- EVALUATION_URL : Utilisée par le script batch_submitter.py pour cibler le serveur d'évaluation.
 
- Configuration proxy : L'application utilise ProxyFix pour gérer correctement les adresses IP derrière un reverse-proxy (Nginx, Traefik), configuré pour faire confiance à un niveau de headers X-Forwarded-*.

### Pré-requis
* **Docker** et **Docker Compose** installés sur la machine hôte.

### Installation et lancement

1.  **Cloner le dépôt** :
    ```bash
    git clone <votre_depot_git>
    cd bases-tal
    ```

2.  **Lancer le service** (construction et démarrage en arrière-plan) :
    ```bash
    docker compose up -d --build
    ```

3.  **Accès** :
    L'application est accessible via votre navigateur à l'adresse : `http://localhost:2025` (ou l'IP de votre serveur).

4.  **Arrêt / maintenance** :
    Pour arrêter le service :
    ```bash
    docker compose down
    ```
    Pour voir les logs en temps réel (utile pour déboguer) :
    ```bash
    docker compose logs -f
    ```

---

## 5. Guide enseignant : ajouter un nouveau devoir

Pour ajouter un nouveau TD ou contrôle, suivez ces 3 étapes simples :

Tout nouveau sujet doit aussi suivre la [politique de tutorat](docs/pedagogy/TUTORING_POLICY.md) : consignes adaptées à la séance, dans les métadonnées **et dans une cellule Markdown dédiée placée en première position**. Les TD guident sans fournir la solution ; les contrôles refusent toute assistance. Au S1, le tuteur ne fournit aucun code ; à partir du S2, seul un exemple minimal distinct peut être proposé après échange, dans les notions autorisées.

Déclarer le sujet et son mode explicite dans `docs/pedagogy/tutor_sessions.json`, puis appliquer la [procédure de génération et de vérification](docs/TUTOR_METADATA.md). Le contrôle d'inventaire signale un nouveau notebook non classé ; les corrigés enseignants doivent être exclus explicitement avec leur justification. Les deux copies des consignes sont générées ensemble : ne pas les maintenir séparément.

### Étape A : créer le fichier de correction
Dupliquez un fichier existant (ex: `app/app_correction_TD6_S2.py`) et nommez-le pour votre nouveau devoir (ex: `app/app_correction_TD7_S2.py`).

Ouvrez ce fichier et modifiez uniquement les constantes de configuration en haut :

```python
EVAL_ID = "td7-s2"          # Identifiant unique (minuscules, sans espaces)
MAX_SCORE_TOTAL = 20.0      # Note maximale
```

# Réponses attendues (exactes, approchées et différents types listes, dicts...)
CORRECT_ANSWERS = {
    'Q1': 42,
    'Q2': ['chat', 'chien'],
    'Q3': {'a': 1, 'b': 2}
}

# Barème par question
POINTS_BREAKDOWN = {
    'Q1': 2.0,
    'Q2': 3.0,
    'Q3': 15.0
}
### Étape B : enregistrer l'évaluateur
Ouvrez le fichier `app/routes.py`. Cherchez le dictionnaire `EVALUATORS` et ajoutez votre nouvelle entrée :

```python
EVALUATORS = {
    # ... autres évaluations ...
    'td7-s2': ('TD7 - Analyse de corpus', 'app_correction_TD7_S2'),
}
```
Le premier élément est le titre affiché dans la liste du semestre, le second est le nom du module Python (sans `.py`). Déclarez également le mode dans `EVALUATOR_MODES` (`td` ou `controle`) et le semestre dans `EVALUATOR_SEMESTERS` (`S1`, `S2` ou `S3`). Un semestre absent ou invalide bloque le démarrage pour éviter un correcteur invisible. Voir l'[inventaire et le parcours étudiant](docs/SEMESTER_NAVIGATION.md).

### Étape C : mise à jour
Pour que les modifications soient prises en compte, relancez le conteneur :
```bash
docker compose up -d --build
```
## 6. Récupération des notes et archivage

Les résultats restent persistants sous soumissions/, dans le volume Docker.
Chaque évaluateur possède un répertoire **unique**, indépendant du nom
de classe saisi et de la version du cahier.

Exemple pour TD2 S1 :

    soumissions/S1_TD2/
      notes_S1_TD2.csv
      nb/NOM_Prenom_Numero_Reception_Copie.ipynb
      rapport/NOM_Prenom_Numero_Reception_td2-s1.html

Le CSV conserve le nom de classe en colonne informative, la version du contrat
et la provenance des anciennes lignes. Chaque dépôt conserve un fichier
distinct grâce à son identifiant de réception.

Le suivi semestriel privé est rangé dans soumissions/suivi/.
La migration non destructive des anciens sous-dossiers de classe est décrite
dans [MIGRATION_STOCKAGE_EVALUATIONS.md](docs/MIGRATION_STOCKAGE_EVALUATIONS.md).
Effectuer cette migration avant de remplacer l'application en production.

### Migration des répertoires S1 après la nouvelle nomenclature

Pour les 15 cahiers courants et les 4 anciennes synthèses du S1, les dossiers physiques suivent désormais les cahiers renommés (`S1_TD1`, `S1_TD4_A`, etc.). Avant le démarrage du nouveau service, sauvegarder les soumissions et exécuter la migration non destructive, en simulation puis avec validation explicite : [procédure de migration v2](docs/MIGRATION_PHYSIQUE_S1_V2.md). L'ancien migrateur de classes/version `migrate_storage.py` est obsolète.

## Espace enseignant — suivi de progression

Le correcteur propose un espace enseignant distinct du portail étudiant, avec authentification par code email temporaire, sélection S1/S2/S3, liste des étudiants, fiches individuelles TD/DM/contrôles et export CSV privé. Définir `TAL_TEACHER_EMAIL` dans `.env` en réutilisant le SMTP existant. Consulter [TABLEAU_BORD_ENSEIGNANT.md](docs/TABLEAU_BORD_ENSEIGNANT.md) pour la configuration et les contrôles d'accès.

### Vérification globale du suivi S1/S2/S3

L'outil `app/audit_progressions.py` contrôle les 34 TD, compare
leurs journaux et les relevés individuels sans afficher d'identité
étudiante ni écrire dans les archives. Voir
[docs/AUDIT_PROGRESSIONS_TOUS_TD.md](docs/AUDIT_PROGRESSIONS_TOUS_TD.md).
