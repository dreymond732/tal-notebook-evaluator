# Contrôle S3 de révision d’un manuel traduit

## Matrice de couverture avant intégration

L’enseignant a validé le sujet `S3_Controle_durees_Etudiant.ipynb` du 5 décembre 2026 et son correcteur autonome `S3_Controle_durees_Correcteur_enseignant.ipynb`. La référence de l’intégration est leur version `S3-DUREES-FREN-2`. La première version, qui demandait une lecture manuelle de deux traductions, reste prise en charge par le correcteur enseignant pour les anciens JSON. Le contrôle révisé est individuel et dure une heure.

Les cinq exercices sont obligatoires. Les acquis mobilisés sont la normalisation d’une chaîne et la lecture de listes (R0, TD0), la sélection dans un dictionnaire et la comparaison de résultats (R2), ainsi que la reconnaissance d’expressions par une règle spaCy (TD1.c). Les fonctions de découpage et de reconnaissance bilingue sont fournies.

| Exercice source et cible | Travail de l’étudiant | Résultat et vérification | Points | Couverture |
|---|---|---|---:|---|
| 1. Prévoir le classement | Lire les trois versions de trois cas. Appliquer les deux comparaisons successives. | Un code par cas. Les prévisions sont reprises à l’exercice 3. | 3 | Conservé |
| 2. Reconnaître les durées | Adapter la casse, le traitement des sauts de ligne et les équivalences des unités. | Douze résultats d’extraction. L’ordre, les répétitions et la distinction entre durée et numéro sont vérifiés. | 6 | Conservé |
| 3. Comparer les éditions | Rectifier une variable dans une fonction fournie, puis vérifier les trois prévisions. | Huit classements sur des listes fournies indépendamment de l’extraction. | 2 | Conservé |
| 4. Contrôler le manuel | Exécuter le traitement des 300 rubriques et choisir un exemple dans le corpus. | Total des révisions, identifiants en alerte et preuve composée des trois listes d’une même rubrique. | 3 | Conservé |
| 5. Repérer un seuil inversé | Adapter la sélection des rubriques, lancer le repérage spaCy et relever une inversion. | Filtre pour chacun des trois statuts, effectif examiné, identifiant, expressions et étiquettes FR2 et EN2. | 6 | Conservé |

Le sujet se trouve dans `Notebooks contrôles finaux/S3/`. L’étudiant dépose son notebook exécuté, dont la cellule d’enregistrement conserve la sortie JSON. Il peut aussi garder le fichier JSON de secours. La distribution injecte l’adresse de dépôt et le tuteur applique le profil commun des contrôles. Le correcteur autonome dans `Corrigés modèles/Contrôles finaux/controle-durees-s3/` reste réservé à l’enseignant et permet la correction par lot.

## Adaptation du 16 décembre 2026

| Source intégrée (#88) | Cible validée par l’enseignant | Vérification |
|---|---|---|
| Mission de relecture | Deux questions sur les valeurs et le sens des consignes | Même périmètre des exercices 1 à 4 puis 5 |
| Manuel incorporé | Dépôt de `manuel_audio.csv` dans Colab, lecture fournie et non notée | 300 rubriques dans le même ordre, textes et sauts de ligne conservés |
| Exercices 1 à 5 et restitution | Matrice ci-dessus inchangée | Même barème, même contrat JSON et mêmes correcteurs |

Distribuer le CSV avec le notebook du même dossier. Seul le notebook exécuté est à remettre.
