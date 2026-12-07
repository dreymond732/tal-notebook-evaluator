"""Contrôle des durées : mêmes notes sur le serveur et avec le correcteur enseignant."""
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app'))
from app import create_app
import app_correction_controle_durees_S3 as correcteur
import outils

SUJET = ROOT / 'Notebooks contrôles finaux/S3/S3_Controle_durees_Etudiant.ipynb'
ENSEIGNANT = (ROOT / 'Corrigés modèles/Contrôles finaux/controle-durees-s3'
              / 'S3_Controle_durees_Correcteur_enseignant.ipynb')
REFERENCE = ROOT / 'tests/fixtures/controle_durees_s3_export.json'
DIRECT = '/eval/controle-durees-s3'


def copie(export, texte_seul=False):
    sujet = json.loads(SUJET.read_bytes())
    for cellule in sujet['cells']:
        role = cellule['metadata'].get('tal', {})
        if role.get('role') == 'identification':
            cellule['source'] = 'nom="Test"\nprenom="Camille"\nclasse="S3"\nnumero_etudiant="000732"'
        if role.get('question') == 'export':
            texte = 'COPIE_S3_JSON ' + json.dumps(export)
            donnees = {'text/plain': [texte]} if texte_seul else {'application/json': export, 'text/plain': texte}
            cellule['outputs'] = [{'output_type': 'display_data', 'metadata': {}, 'data': donnees}]
    return sujet


def note_enseignant(export):
    # Seules les cellules du corrigé versionné font office de référence pour ce test.
    fonctions = {}
    for cellule in json.loads(ENSEIGNANT.read_bytes())['cells']:
        if cellule['id'] in ('cle', 'correction'):
            exec(compile(''.join(cellule['source']), str(ENSEIGNANT), 'exec'), fonctions)
    return sum(ligne['points'] for ligne in fonctions['corriger'](export))


class ControleDureesTests(unittest.TestCase):
    def setUp(self):
        self.export = json.loads(REFERENCE.read_bytes())

    def verifier_note(self, export, attendu):
        note, details, maximum, identite, erreur = correcteur.check_notebook(
            json.dumps(copie(export)), 'copie_renommee.ipynb')
        self.assertIsNone(erreur)
        self.assertEqual(maximum, 20)
        self.assertEqual(identite['numero_etudiant'], '000732')
        self.assertAlmostEqual(note, attendu, places=2)
        self.assertAlmostEqual(note, note_enseignant(export), places=2)
        self.assertAlmostEqual(sum(d['max_points'] for d in details), 20, places=2)

    def test_reference_vide_et_filtre_limite(self):
        self.verifier_note(self.export, 20)
        self.verifier_note({'epreuve': 'S3-DUREES-FREN-2', 'numero': '000732'}, 0)
        self.export['seuils'].update(selection_temoin=['B'], nombre_calcule=70, nombre_releve=70)
        self.verifier_note(self.export, 18)

    def test_points_partiels_pour_alertes_et_preuve(self):
        self.export['alertes'] = self.export['alertes'][:-1] + ['R001']
        self.export['preuve']['listes'][1] = []
        self.verifier_note(self.export, 18 + 23/25 + 2/3)

    def test_depot_reel_sur_les_deux_routes(self):
        with tempfile.TemporaryDirectory() as temporaire, patch.object(outils, 'BASE_DIR', temporaire):
            client = create_app().test_client()
            prefixe = {'X-Forwarded-Prefix': '/universite/tal'}
            self.assertIn('/universite/tal' + DIRECT,
                          client.get('/semestre/S3', headers=prefixe).get_data(as_text=True))
            self.assertIn('action="/universite/tal' + DIRECT + '"',
                          client.get(DIRECT, headers=prefixe).get_data(as_text=True))
            for route in ('/submit', DIRECT):
                if route == DIRECT:
                    self.export['seuils'].update(selection_temoin=['B'], nombre_calcule=70, nombre_releve=70)
                nb = copie(self.export, texte_seul=(route == DIRECT))
                raw = json.dumps(nb).encode()
                reponse = client.post(route, headers=prefixe, data={'file': (io.BytesIO(raw), 'mon_controle.ipynb')})
                recu = reponse.get_data(as_text=True)
                self.assertEqual(reponse.status_code, 200)
                self.assertIn('Copie reçue et enregistrée', recu)
                for prive in ('20.00', '18.00', 'R074', 'up to', 'Attendu en cas d’écart'):
                    self.assertNotIn(prive, recu)
            dossier = Path(temporaire) / 'controle_durees_S3'
            self.assertEqual(len(list((dossier / 'nb').glob('*.ipynb'))), 2)
            rapports = list((dossier / 'rapport').glob('*.html'))
            self.assertEqual(len(rapports), 2)
            contenus = [BeautifulSoup(rapport.read_text(), 'html.parser') for rapport in rapports]
            partiel = next(page for page in contenus if '18.00' in page.select_one('.final-score').text)
            self.assertIn('Attendu en cas d’écart', partiel.select_one('thead').text)
            controle_effectif = next(ligne for ligne in partiel.select('tbody tr')
                                     if 'Rubriques examinées' in ligne.text)
            self.assertIn('[70, 70]', controle_effectif.text)
            self.assertIn('[276, 276]', controle_effectif.text)
            with (dossier / 'notes_controle_durees_S3.csv').open(encoding='utf-8-sig', newline='') as fichier:
                notes = list(csv.DictReader(fichier, delimiter=';'))
            self.assertEqual([(n['Numéro étudiant'], n['Score']) for n in notes],
                             [('000732', '20,00'), ('000732', '18,00')])

    def test_remise_incomplete_et_incoherente_refusee_avant_enregistrement(self):
        with tempfile.TemporaryDirectory() as temporaire, patch.object(outils, 'BASE_DIR', temporaire):
            client = create_app().test_client()
            for probleme in ('export absent', 'identité absente', 'numéros différents', 'version antérieure'):
                with self.subTest(probleme=probleme):
                    export = dict(self.export)
                    if probleme == 'numéros différents':
                        export['numero'] = '732'
                    if probleme == 'version antérieure':
                        export['epreuve'] = 'S3-DUREES-FREN-1'
                    nb = copie(export)
                    for cellule in nb['cells']:
                        tal = cellule['metadata'].get('tal', {})
                        if probleme == 'export absent' and tal.get('question') == 'export':
                            cellule['outputs'] = []
                        if probleme == 'identité absente' and tal.get('role') == 'identification':
                            cellule['source'] = 'nom=""'
                    reponse = client.post('/submit', data={'file': (io.BytesIO(json.dumps(nb).encode()), 'copie.ipynb')})
                    html = reponse.get_data(as_text=True)
                    self.assertNotIn('Copie reçue et enregistrée', html)
                    self.assertIsNotNone(BeautifulSoup(html, 'html.parser').select_one('[role="alert"].error'))
            self.assertFalse((Path(temporaire) / 'controle_durees_S3').exists())


if __name__ == '__main__':
    unittest.main()
