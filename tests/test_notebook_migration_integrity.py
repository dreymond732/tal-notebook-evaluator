"""Frozen pre-migration proof: only metadata.tal may change in subjects.

The fixture was computed from Git revision 2a367529963f66a186dff1658b5951d0dbc27642,
never from the migrated working tree. Updating it requires a separately reviewed
pedagogical change; normal CI does not regenerate it. New subjects are listed
explicitly below. Pedagogically reviewed revisions keep the original baseline
fixture intact and are checked against their new contract separately.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from notebook_contract import load_catalog, resolve_notebook, validate_cell_metadata
from presentation_order_evidence import current_path as presentation_path, s1_current_path, before_title_move, parent_raw, archive_current_path, archive_legacy_path
import routes
from prepare_student_notebooks import submission_cell


# Reviewed S3 v2 revisions are explicit. The historical fixture stays frozen;
# unrevised originals retain their complete field/byte integrity assertions.
# The fifteen later revisions also retain a separate pre-change cell baseline.
R012_REVISED_SUBJECTS = {
    "Notebooks TD/S3/R0_S3_python_texte.ipynb": "td-r0-s3",
    "Notebooks TD/S3/R1_S3_doc_spacy.ipynb": "td-r1-s3",
    "Notebooks TD/S3/R2_S3_frequences_reutilisables.ipynb": "td-r2-s3",
}
S3_REVISED_SUBJECTS = {
    "Notebooks TD/S3/TD0_S3_diagnostic_texte.ipynb": "td0-s3",
    "Notebooks TD/S3/TD1_S3_fondations_spacy.ipynb": "td1-s3",
    "Notebooks TD/S3/TD2_S3_analyse_corpus.ipynb": "td2-s3",
    "Notebooks TD/S3/TD3_S3_concordances_citations.ipynb": "td3-s3",
    "Notebooks TD/S3/TD4_S3_cooccurrences.ipynb": "td4-s3",
    "Notebooks TD/S3/TD5_S3_associations.ipynb": "td5-s3",
    "Notebooks TD/S3/TD6_S3_visualisations.ipynb": "td6-s3",
    "Notebooks TD/S3/TD7_S3_audit_llm.ipynb": "td7-s3",
    **{f"Notebooks contrôles finaux/S3/Controle_TD{n}_S3.ipynb":
       f"controle-td{n}-s3" for n in range(1, 8)},
}
S1_REVISED_SUBJECTS = {f"Notebooks TD/S1/TD{n}_S1_python_texte.ipynb": f"td{n}-s1" for n in range(1, 8)}
S2_RENAMED_SUBJECTS = {
    "Notebooks TD/TD3_S2.ipynb": "Notebooks TD/S2/TD3_S2_algorithmique_structures.ipynb",
    "Notebooks TD/TD5_S2.ipynb": "Notebooks TD/S2/TD5_S2_algorithmes_texte.ipynb",
    "Notebooks TD/TD6_S2.ipynb": "Notebooks TD/S2/TD6_S2_fichiers_ressources.ipynb",
    "Notebooks TD/TD2 - S2.ipynb": "Notebooks contrôles finaux/S2/Controle_TD2_S2_algorithmique.ipynb",
    "Notebooks TD/TD4_S2.ipynb": "Notebooks contrôles finaux/S2/Controle_TD4_S2_ensembles.ipynb",
    "Notebooks TD/devoirMaisonS2.ipynb": "Notebooks contrôles finaux/S2/Devoir_maison_S2_approfondissement.ipynb",
    "Notebooks contrôles finaux/ControleFinalS2.ipynb": "Notebooks contrôles finaux/S2/Controle_final_S2_algorithmique_fichiers.ipynb",
}
S2_REVISED_SUBJECTS = dict(zip(list(S2_RENAMED_SUBJECTS)[:6],
    ("td3-S2", "td5-S2", "td6-S2", "td2-S2", "td4-S2", "ControleDevoirMaisonS2")))
# Explicitly approved final S1 v2 revision; the original fixture stays frozen.
S1_FINAL_REVISED_SUBJECTS = {"Notebooks contrôles finaux/DevoirS1.ipynb": "Controletilt-s1"}
REVISED_SUBJECTS = (R012_REVISED_SUBJECTS | S3_REVISED_SUBJECTS | S1_REVISED_SUBJECTS
                    | S2_REVISED_SUBJECTS | S1_FINAL_REVISED_SUBJECTS)
ADDED_ACTIVE_SUBJECTS = {
    "Notebooks contrôles finaux/S3/S3_Controle_durees_Etudiant.ipynb",
    "Notebooks TD/S3/TD1B_S3_entites_similarite_regles.ipynb",
    "Notebooks contrôles finaux/S1/DM_intermediaire_S1.ipynb",
}
ADDED_EXCLUDED_NOTEBOOKS = {
    "Corrigés modèles/Contrôles finaux/controle-durees-s3/S3_Controle_durees_Correcteur_enseignant.ipynb",
    "Corrigés modèles/Contrôles finaux/dm-intermediaire-s1/DM_intermediaire_S1_corrige_non_execute.ipynb",
    "Corrigés modèles/Contrôles finaux/controle-s1-v2/Controle_S1_v2_corrige_non_execute.ipynb",
}


SWINNEN_SUBJECTS = {
    'Notebooks TD/S1/TD3-bis_S1_tuples.ipynb',
    'Notebooks TD/S1/TD3-one_S1_listes.ipynb',
    'Notebooks TD/S1/TD3-ter_S1_dictionnaires_ensembles.ipynb',
    'Notebooks TD/S1/TD4-one_S1_conditions_filtres.ipynb',
    'Notebooks TD/S1/TD4-bis_S1_bornes_repetitions.ipynb',
    'Notebooks TD/S1/TD4-ter_S1_comptages_comprehensions.ipynb',
    'Notebooks TD/S1/TD5-bis_S1_parametres_portee.ipynb',
    'Notebooks TD/S1/TD5-one_S1_fonctions.ipynb',
    'Notebooks TD/S1/TD5-ter_S1_composition_texte.ipynb',
    'Notebooks TD/S1/TD6-bis_S1_donnees_delimitees.ipynb',
    'Notebooks TD/S1/TD6-one_S1_fichiers_texte.ipynb',
    'Notebooks TD/S1/TD6-ter_S1_csv.ipynb',
}
SWINNEN_SUBJECTS = {s1_current_path(path) for path in SWINNEN_SUBJECTS}
ADDED_EXCLUDED_NOTEBOOKS |= {
    'Corrigés modèles/TD/td4-swinnen/TD4-one_S1_conditions_filtres_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/td4-swinnen/TD4-bis_S1_bornes_repetitions_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/td4-swinnen/TD4-ter_S1_comptages_comprehensions_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD3-bis_S1_tuples_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD3-one_S1_listes_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD3-ter_S1_dictionnaires_ensembles_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD5-bis_S1_parametres_portee_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD5-one_S1_fonctions_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD5-ter_S1_composition_texte_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD6-bis_S1_donnees_delimitees_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD6-one_S1_fichiers_texte_corrige_non_execute.ipynb',
    'Corrigés modèles/TD/s1-swinnen/TD6-ter_S1_csv_corrige_non_execute.ipynb',
}


# The PR19 rename remains independently checked against the historical fixture.
# The seven newly revised subjects are separately checked against PR19 below.
S1_RENAMED_SUBJECTS = {
    f"Notebooks TD/S1/TD{n}_S1_python_texte.ipynb": f"Notebooks TD/S1/TD{n}_S1_{topic}.ipynb"
    for n, topic in enumerate((
        "variables_types", "chaines_sequences", "collections",
        "boucles_conditions_comptages", "fonctions_reutilisation",
        "fichiers_csv", "expressions_regulieres_pipeline"), 1)
}


def original_s1_content(notebook):
    """Remove only the exact canonical final addition; reject any hidden edit."""
    original = copy.deepcopy(notebook)
    if not original["cells"] or original["cells"][-1] != submission_cell():
        raise AssertionError("The S1 source must end with the canonical URL placeholder")
    original["cells"].pop()
    evaluator = original["metadata"]["tal"]["id"]
    number = int(evaluator.split("-")[0][2:])
    old_path = f"Notebooks TD/S1/TD{number}_S1_python_texte.ipynb"
    session = original["metadata"]["tal_tutor"]["session"]
    if session["notebook"] not in {S1_RENAMED_SUBJECTS[old_path],
                                   archive_legacy_path(s1_current_path(S1_RENAMED_SUBJECTS[old_path]))}:
        raise AssertionError("The tutor session must point to the renamed subject")
    session["notebook"] = old_path
    # At the frozen revision only the first tutor cell already had an ID.
    # Verify the exact reviewed ID scheme before removing newly added IDs.
    if original["cells"][0].get("id") != "tal-tutor-instructions":
        raise AssertionError("The existing tutor ID must remain unchanged")
    for cell in original["cells"][1:]:
        contract = cell["metadata"]["tal"]
        expected = f'{evaluator}-{contract["role"]}-{contract["question"]}'.lower()
        if cell.pop("id", None) != expected:
            raise AssertionError("Missing or modified reviewed S1 cell ID")
    return original


def without_routing_metadata(notebook):
    stripped = copy.deepcopy(notebook)
    stripped.get("metadata", {}).pop("tal", None)
    for cell in stripped["cells"]:
        cell.get("metadata", {}).pop("tal", None)
    return stripped


def canonical_hash(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class MigrationIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = json.loads((ROOT / "tests/fixtures/notebook_migration_baseline.json").read_text())
        cls.catalog = load_catalog()
        cls.tutors = json.loads((ROOT / "docs/pedagogy/tutor_sessions.json").read_text())

    def test_unrevised_subjects_preserve_every_field_except_routing_metadata(self):
        self.assertEqual(len(self.baseline["active"]), 32)
        self.assertEqual(len(set(self.baseline["active"]) - set(REVISED_SUBJECTS)), 0)
        self.assertTrue(set(REVISED_SUBJECTS) <= set(self.baseline["active"]))
        for path, expected in self.baseline["active"].items():
            if path in REVISED_SUBJECTS:
                continue
            with self.subTest(notebook=path):
                current_path = s1_current_path(S1_RENAMED_SUBJECTS.get(path, path))
                notebook = before_title_move(json.loads((ROOT / current_path).read_text()), current_path)
                original = original_s1_content(notebook) if path in S1_RENAMED_SUBJECTS else notebook
                self.assertEqual(canonical_hash(without_routing_metadata(original)), expected,
                                 "Content, outputs, cell order, IDs and tutor policy must be unchanged")
                entry = resolve_notebook(notebook)
                self.assertEqual(entry["notebook"], current_path)
                validate_cell_metadata(notebook)

    def test_pr19_frozen_s1_baseline_retains_original_migration_proof(self):
        baseline = json.loads((ROOT / "tests/fixtures/s1_progression_v2_source_baseline.json").read_text())
        self.assertEqual(baseline["source_commit"], "322abf53b4a1ff96c1652acfa21b4d27185bfa1a")
        self.assertEqual(set(baseline["subjects"]), set(S1_RENAMED_SUBJECTS.values()))
        for old_path, current_path in S1_RENAMED_SUBJECTS.items():
            with self.subTest(notebook=current_path):
                original = original_s1_content(baseline["subjects"][current_path])
                self.assertEqual(canonical_hash(without_routing_metadata(original)),
                                 self.baseline["active"][old_path])

    def test_reviewed_revisions_have_explicit_version_two_contracts(self):
        self.assertEqual(len(REVISED_SUBJECTS), 32)
        for path, evaluator in (R012_REVISED_SUBJECTS | S3_REVISED_SUBJECTS).items():
            with self.subTest(notebook=path):
                notebook = json.loads((ROOT / presentation_path(path)).read_text())
                self.assertEqual(notebook["metadata"]["tal"], {
                    "id": evaluator, "evaluator": evaluator, "version": 2})
                entry = resolve_notebook(notebook)
                self.assertEqual(entry["notebook"], presentation_path(path))
                self.assertEqual((entry["semester"], entry["mode"], entry["version"]),
                                 ("S3", "controle" if evaluator.startswith("controle-") else "td", 2))
                indexed = validate_cell_metadata(notebook)
                self.assertEqual({q for q, role in indexed if role == "answer"},
                                 {f"Q{q}" for q in range(1, (4 if path in R012_REVISED_SUBJECTS else 6 if evaluator == "td1-s3" else 7) + 1)})
                self.assertIn(("identity", "identification"), indexed)
                if path in S3_REVISED_SUBJECTS and evaluator.startswith("controle-"):
                    self.assertNotIn(("submission", "submission"), indexed)
                else:
                    self.assertIn(("submission", "submission"), indexed)
                    self.assertEqual(notebook["cells"][-1], submission_cell())
                for cell in notebook["cells"]:
                    if cell["cell_type"] == "code":
                        self.assertEqual(cell.get("outputs", []), [])
                        self.assertIsNone(cell.get("execution_count"))

    def test_fifteen_revisions_preserve_frozen_cells_and_only_append_declared_text(self):
        # Captured from the parent merge commit, never regenerated from revisions.
        baseline = json.loads((ROOT / "tests/fixtures/s3_complete_v2_source_baseline.json").read_text())
        self.assertEqual(baseline["source_commit"], "02f435dc770834b21e242592804d231e0836a4b7")
        self.assertEqual(set(baseline["subjects"]), set(S3_REVISED_SUBJECTS))
        # Chain the older reviewed proof through the frozen parent of this
        # additive TD review. Controls retain the exact raw parent proof; the dedicated presentation
        # test compares current controls against it with only the H1 move.
        parent = json.loads((ROOT / "tests/fixtures/s3_progression_review_source_baseline.json").read_text())
        self.assertEqual(parent["source_commit"], "933b0df6565fbd7d64f02db941eda5e8358eb16e")
        prefixes, reviews = 0, 0
        for path, expected in baseline["subjects"].items():
            notebook = copy.deepcopy(parent["subjects"][path]) if path in parent["subjects"] else json.loads(parent_raw(path))
            cells = notebook.pop("cells")
            with self.subTest(notebook=path):
                self.assertEqual(canonical_hash(notebook), expected["notebook_without_cells_sha256"])
                self.assertEqual(len(cells), len(expected["cells"]))
            for number, (cell, previous) in enumerate(zip(cells, expected["cells"])):
                with self.subTest(notebook=path, cell=number):
                    self.assertEqual(cell.get("id"), previous["id"])
                    if "review_question" in previous:
                        self.assertEqual(cell["metadata"].pop("tal_review"),
                                         {"question": previous["review_question"]})
                        reviews += 1
                    if "source_prefix" in previous:
                        self.assertTrue("".join(cell.pop("source")).startswith(previous["source_prefix"]),
                                        "The original instructions and identity code must remain an exact prefix")
                        self.assertEqual(canonical_hash(cell), previous["other_fields_sha256"])
                        prefixes += 1
                    else:
                        self.assertEqual(canonical_hash(cell), previous["sha256"],
                                         "Undeclared changes to content, examples, figures or tutor policy")
        self.assertEqual(prefixes, 37)  # two common cells per subject + seven named prompts
        self.assertEqual(reviews, 49)

    def test_s2_frozen_parent_retains_original_migration_proof(self):
        parent = json.loads((ROOT / "tests/fixtures/s2_complete_review_source_baseline.json").read_text())
        self.assertEqual(parent["source_commit"], "b7650e3d035846a67014b94e463a08cd43b67fb5")
        self.assertEqual(set(parent["subjects"]), set(S2_RENAMED_SUBJECTS))
        for path in S2_REVISED_SUBJECTS:
            with self.subTest(notebook=path):
                self.assertEqual(canonical_hash(without_routing_metadata(parent["subjects"][path])),
                                 self.baseline["active"][path])
        final = "Notebooks contrôles finaux/ControleFinalS2.ipynb"
        # The inactive original is preserved in full in the new independent fixture.
        raw = parent["inactive_source_raw"].encode("utf-8")
        self.assertEqual(json.loads(raw), parent["subjects"][final])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), self.baseline["unchanged"][final])

    def test_nine_excluded_notebooks_are_byte_identical(self):
        self.assertEqual(len(self.baseline["unchanged"]), 10)
        for path, expected in self.baseline["unchanged"].items():
            if path in S2_RENAMED_SUBJECTS:
                continue
            with self.subTest(notebook=path):
                self.assertEqual(hashlib.sha256((ROOT / archive_current_path(path)).read_bytes()).hexdigest(), expected)

    def test_baseline_catalog_tutors_and_registry_cover_the_same_assessments(self):
        active = [entry for entry in self.catalog if entry["active"]]
        inactive = [entry for entry in self.catalog if not entry["active"]]
        self.assertTrue(ADDED_ACTIVE_SUBJECTS.isdisjoint(self.baseline["active"]))
        self.assertTrue(ADDED_EXCLUDED_NOTEBOOKS.isdisjoint(self.baseline["unchanged"]))
        current_original_paths = {s1_current_path(S2_RENAMED_SUBJECTS.get(path, S1_RENAMED_SUBJECTS.get(path, path))) for path in self.baseline["active"]}
        self.assertEqual({presentation_path(p) for p in current_original_paths | ADDED_ACTIVE_SUBJECTS | SWINNEN_SUBJECTS},
                         {e["notebook"] for e in active})
        archived = [entry for entry in self.catalog if entry.get("archived", False)]
        self.assertEqual({entry["id"] for entry in archived},
                         {f"td{number}-s1" for number in (3, 4, 5, 6)})
        self.assertTrue(all(entry["active"] for entry in archived))
        self.assertEqual({archive_current_path(S2_RENAMED_SUBJECTS.get(path, path))
                          for path in self.baseline["unchanged"]} | ADDED_EXCLUDED_NOTEBOOKS
                         | {entry["notebook"] for entry in archived},
                         {e["notebook"] for e in inactive} |
                         {e["notebook"] for e in self.tutors["excluded_notebooks"]})
        # A separately authorized revision edition reuses the original DM's
        # assessment contract; it adds tutoring, not a second evaluator.
        revision_path = "Notebooks contrôles finaux/S1/devoir_S1_tuteur.ipynb"
        self.assertEqual({e["notebook"] for e in self.catalog if not e.get("archived", False)} | {revision_path},
                         {e["notebook"] for e in self.tutors["sessions"]})
        sessions = {e["id"]: e for e in self.tutors["sessions"]}
        self.assertEqual(sessions["devoir_S1_tuteur"]["notebook"], revision_path)
        self.assertEqual(sessions["devoir_S1_tuteur"]["tutor_profile"], "devoir_S1_tuteur")
        for entry in self.catalog:
            with self.subTest(subject=entry["id"]):
                if entry.get("archived", False):
                    # Archived source contexts remain byte-identical, excluded
                    # from synchronization while their grader stays registered.
                    self.assertNotIn(entry["tutor_session"], sessions)
                    self.assertIn(entry["notebook"],
                                  {e["notebook"] for e in self.tutors["excluded_notebooks"]})
                    continue
                tutor = sessions[entry["tutor_session"]]
                self.assertEqual(entry["notebook"], tutor["notebook"])
                self.assertEqual(entry["semester"], f'S{tutor["semester"]}')
                self.assertEqual(entry["mode"], tutor["activity"])
                if entry["active"] and entry["evaluator"] is not None:
                    self.assertEqual(entry["mode"], routes.EVALUATOR_MODES[entry["evaluator"]])
                    self.assertEqual(entry["semester"], routes.EVALUATOR_SEMESTERS[entry["evaluator"]])

    def test_new_subject_is_resolvable_and_model_is_explicitly_excluded(self):
        for path in ADDED_ACTIVE_SUBJECTS:
            with self.subTest(notebook=path):
                notebook = json.loads((ROOT / presentation_path(path)).read_text())
                entry = resolve_notebook(notebook)
                self.assertEqual(entry["notebook"], presentation_path(path))
                attendu = {"td1b-s3": ("S3", "td"), "dm-intermediaire-s1": ("S1", "controle"),
                           "controle-durees-s3": ("S3", "controle")}
                self.assertEqual((entry["semester"], entry["mode"]), attendu[entry["id"]])
                validate_cell_metadata(notebook)
        exclusions = {e["notebook"]: e for e in self.tutors["excluded_notebooks"]}
        for path in ADDED_EXCLUDED_NOTEBOOKS:
            with self.subTest(notebook=path):
                self.assertTrue((ROOT / path).is_file())
                self.assertTrue(exclusions[path]["reason"].strip())
                self.assertNotIn(path, {e["notebook"] for e in self.catalog})


if __name__ == "__main__":
    unittest.main()
