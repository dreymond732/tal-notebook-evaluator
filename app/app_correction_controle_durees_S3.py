"""Contrôle du manuel traduit : correction de la copie v2 enregistrée par l'étudiant."""
import json
import re
import unicodedata
from math import fsum

from notebook_contract import ContractError, strict_contract_identity, validate_cell_metadata
from s3_audit import read_notebook, same, text


EVAL_ID = "controle-durees-s3"
EPREUVE = "S3-DUREES-FREN-2"
MAX_SCORE_TOTAL = 20.0
MARQUEUR = "COPIE_S3_JSON "
ENREGISTRER = "Réexécutez « Enregistrer les réponses », enregistrez le notebook avec ses sorties et déposez-le à nouveau."

EXTRACTION = {
    "fr": [[1], [17]], "en": [[1], [13]], "casse": [[8], [12]],
    "lignes": [[2], [9]], "compact": [[8], [11]], "ordre": [[7, 3], [2, 2, 6]],
}
CLASSEMENT = {
    "hors": ["HORS", "HORS"], "accord": ["ACCORD", "ACCORD"],
    "ancienne": ["ALERTE", "ALERTE"], "autre": ["ALERTE", "ALERTE"],
}
# Durées FR1, FR2, EN2 pour chacune des preuves recevables du manuel.
ALERTES = {
    "R015": [[8], [13], [8]], "R026": [[12], [13], [12]],
    "R035": [[45], [46], [45]], "R048": [[45], [50], [45]],
    "R050": [[20], [21], [20]], "R054": [[45], [46], [45]],
    "R055": [[45], [46], [45]], "R057": [[15], [16], [15]],
    "R098": [[60], [61], [60]], "R105": [[3], [5], [3]],
    "R126": [[40], [41], [40]], "R134": [[8], [10], [8]],
    "R150": [[25], [26], [25]], "R171": [[2], [8], []],
    "R196": [[4, 7], [7, 4], [4, 7]], "R198": [[12], [14], [12]],
    "R208": [[45], [46], [45]], "R215": [[8], [10], [8]],
    "R221": [[40], [45], [40]], "R222": [[4], [6], [4]],
    "R237": [[25], [27], [25]], "R255": [[45], [50], [45]],
    "R260": [[45, 15], [45, 16], [45, 15]], "R298": [[15], [17], [15]],
}


def _objet_sans_doublon(paires):
    objet = {}
    for cle, valeur in paires:
        if cle in objet:
            raise ValueError("Clé JSON dupliquée.")
        objet[cle] = valeur
    return objet


def _lire_export(notebook):
    cellules = validate_cell_metadata(notebook)
    cellule = cellules.get(("export", "infrastructure"))
    if (cellule is None or cellule.get("cell_type") != "code"
            or any(c is not cellule and c.get("id") == "export" for c in notebook["cells"])):
        raise ContractError("Cellule d’enregistrement absente ou ambiguë. Utilisez le sujet distribué.")
    copies = []
    for sortie in cellule.get("outputs", []):
        if sortie.get("output_type") not in {"display_data", "execute_result"}:
            continue
        data = sortie.get("data")
        if not isinstance(data, dict):
            raise ContractError("Sortie d’enregistrement illisible. " + ENREGISTRER)
        texte = text(data.get("text/plain", ""))
        mime = "application/json" in data
        if not mime and not texte.startswith(MARQUEUR):
            continue
        copie = data.get("application/json")
        if texte.startswith(MARQUEUR):
            copie_texte = json.loads(texte[len(MARQUEUR):], object_pairs_hook=_objet_sans_doublon)
            # Une sortie peut conserver les deux représentations de la même copie.
            if mime and json.dumps(copie, sort_keys=True) != json.dumps(copie_texte, sort_keys=True):
                raise ContractError("Les deux représentations des réponses divergent. " + ENREGISTRER)
            copie = copie_texte
        if not isinstance(copie, dict) or copie.get("epreuve") != EPREUVE:
            raise ContractError("Version des réponses incompatible. Utilisez le sujet distribué et relancez l’enregistrement.")
        copies.append(copie)
    if not copies:
        raise ContractError("Réponses enregistrées absentes. " + ENREGISTRER)
    if len(copies) != 1:
        raise ContractError("Plusieurs exports figurent dans la cellule d’enregistrement. " + ENREGISTRER)
    return copies[0]


def _champ(objet, cle):
    return objet.get(cle) if isinstance(objet, dict) else None


def _indice(liste, position):
    return liste[position] if isinstance(liste, list) and position < len(liste) else None


def _mots(valeur):
    if not isinstance(valeur, str):
        return ""
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", valeur).casefold()))


def _code(valeur):
    return "".join(c for c in unicodedata.normalize("NFD", _mots(valeur)) if c.isalnum())


def _noter_manuel(copie, noter):
    total = copie.get("revisions")
    noter(4, "Rubriques révisées", total, 94, same(total, 94), 1)
    alertes = copie.get("alertes")
    ids = {x.strip().upper() for x in alertes if isinstance(x, str)} if isinstance(alertes, list) else set()
    exacts = set(ALERTES)
    score = len(ids & exacts) / len(ids | exacts)
    noter(4, "Liste des alertes", sorted(ids), sorted(exacts), score, 1)
    preuve = copie.get("preuve")
    ref = _champ(preuve, "id")
    ref = ref.strip().upper() if isinstance(ref, str) else ""
    for i, langue in enumerate(("FR1", "FR2", "EN2")):
        trouve = _indice(_champ(preuve, "listes"), i)
        attendu = ALERTES[ref][i] if ref in ALERTES else "Choisir une rubrique en alerte"
        juste = ref in ALERTES and same(trouve, attendu)
        noter(4, f"Preuve {ref or 'sans identifiant'} · {langue}", trouve, attendu, juste / 3, 1 / 3)


def _noter_seuils(seuils, noter):
    selection = _champ(seuils, "selection_temoin")
    temoin_valide = (isinstance(selection, list)
                     and all(x in ("A", "B", "C") for x in selection)
                     and len(selection) == len(set(selection)))
    for ref, statut, garder in (("A", "HORS", True), ("B", "ACCORD", True), ("C", "ALERTE", False)):
        retenu = ref in selection if temoin_valide else None
        trouve = ("gardé" if retenu else "écarté") if temoin_valide else selection
        noter(5, "Filtre · " + statut, trouve, "gardé" if garder else "écarté",
              temoin_valide and retenu == garder, 1)
    effectifs = [_champ(seuils, "nombre_calcule"), _champ(seuils, "nombre_releve")]
    noter(5, "Rubriques examinées (calcul, relevé)", effectifs, [276, 276], same(effectifs, [276, 276]), 1)
    ref = _champ(seuils, "id")
    id_juste = _code(ref) == "r074"
    noter(5, "Rubrique au seuil inversé", ref, "R074", id_juste, 1)
    indices = (("expression_fr", "Expression FR2", "au moins"), ("etiquette_fr", "Étiquette FR2", "minimum"),
               ("expression_en", "Expression EN2", "up to"), ("etiquette_en", "Étiquette EN2", "maximum"))
    for cle, libelle, attendu in indices:
        trouve = _champ(seuils, cle)
        juste = id_juste and _mots(trouve) == _mots(attendu)
        noter(5, libelle, trouve, attendu, 0.25 * juste, 0.25)


def _corriger(copie):
    details = []

    def noter(partie, critere, trouve, attendu, points, maximum):
        details.append({
            "check": f"Q{partie} · {critere}", "student_answer": trouve if trouve is not None else "Non renseigné",
            "correct_answer": attendu, "points": float(points), "max_points": float(maximum),
            "status": "✅" if points == maximum else "❌",
        })

    for cas, attendu in {"A": "HORS", "B": "ACCORD", "C": "ALERTE"}.items():
        trouve = _champ(copie.get("decisions"), cas)
        noter(1, "Cas " + cas, trouve, attendu, _code(trouve) == _code(attendu), 1)
    for partie, cle, valeurs, poids in ((2, "extraction", EXTRACTION, 0.5), (3, "classification", CLASSEMENT, 0.25)):
        for groupe, attendus in valeurs.items():
            essais = _champ(copie.get(cle), groupe)
            for i, attendu in enumerate(attendus):
                trouve = _indice(essais, i)
                juste = same(trouve, attendu) if partie == 2 else _code(trouve) == _code(attendu)
                noter(partie, f"{groupe} · essai {i + 1}", trouve, attendu, poids * juste, poids)
    _noter_manuel(copie, noter)
    _noter_seuils(copie.get("seuils"), noter)
    return details


def check_notebook(content_str, filename):
    """Lire les réponses de l'export v2 et calculer la note privée sur vingt."""
    try:
        notebook = read_notebook(content_str)
        identite = strict_contract_identity(notebook, EVAL_ID)
        copie = _lire_export(notebook)
        numero = copie.get("numero")
        if not isinstance(numero, str) or re.fullmatch(r"[0-9]+", numero) is None:
            raise ContractError("Numéro étudiant absent ou invalide dans les réponses. " + ENREGISTRER)
        if numero != identite["numero_etudiant"]:
            raise ContractError("Le numéro de l’export diffère de celui de la cellule d’identité. " + ENREGISTRER)
        details = _corriger(copie)
    except ContractError as erreur:
        return 0.0, [], MAX_SCORE_TOTAL, {}, str(erreur)
    except (ValueError, TypeError, RecursionError, OverflowError):
        return 0.0, [], MAX_SCORE_TOTAL, {}, "Notebook ou réponses illisibles. " + ENREGISTRER

    score = fsum(ligne["points"] for ligne in details)
    identite.update(score_brut=round(score, 2), score_max=MAX_SCORE_TOTAL)
    return score, details, MAX_SCORE_TOTAL, identite, None
