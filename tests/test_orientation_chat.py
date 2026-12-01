import unittest

from apps.api.routes.pluto import ask
from packages.pluto.guardrails.input import QuestionIn
from packages.pluto.scoring.fg_officiel import SERIES, calculer_fg
from packages.pluto.tools.orientation_catalog import champs_pour, programmes, score_pour


class OrientationChatTest(unittest.TestCase):
    def setUp(self):
        self.etat = None

    def envoyer(self, question):
        resultat = ask(QuestionIn(question=question, etat=self.etat))
        self.etat = resultat.etat
        return resultat

    def test_formules_des_sept_sections(self):
        self.assertEqual(len(SERIES), 7)
        for bac, (_, _, champs) in SERIES.items():
            with self.subTest(bac=bac):
                self.assertEqual(calculer_fg(bac, {champ: 14 for champ in champs}), 140)
        notes = {"MG": 12, "M": 18, "SP": 14, "SVT": 10, "F": 11, "ANG": 16}
        self.assertEqual(calculer_fg("math", notes), 137)
        self.assertEqual(calculer_fg("sciences", notes), 129)

    def test_parcours_score_choix_campus_roadmap(self):
        choix_bac = self.envoyer("Calcule mon score")
        self.assertEqual(len(choix_bac.actions), 7)
        self.envoyer("Bac Sciences de l’informatique")
        fg = self.envoyer("MG 16, maths 17, algo 17, physique 16, STI 16, français 14, anglais 18")
        self.assertIn("FG calculé est de 163", fg.reponse)
        self.assertIn("Filières à explorer", fg.reponse)
        self.assertIn("repère 2025", fg.reponse)
        choix = self.envoyer("informatique à Tunis")
        self.assertIn("Tunis", choix.reponse)
        self.assertTrue(any(action.message == "Voir la filière #311" for action in choix.actions))
        self.assertIn("#10520", self.envoyer("Voir la filière #520").reponse)
        fiche = self.envoyer("Choisir #10520")
        self.assertIn("179,667", fiche.reponse)
        self.assertIn("192,18", fiche.reponse)
        self.assertIn("Université de Carthage", fiche.reponse)
        self.assertIn("ACM INSAT", self.envoyer("clubs").reponse)
        self.assertTrue(any("événements" in link.label for link in self.envoyer("événements").links))
        plan = self.envoyer("Roadmap sur 6 semaines à 3 h par semaine, objectif data")
        self.assertIn("6 semaines · 3 h", plan.reponse)
        self.assertIn("Java", plan.reponse)
        self.assertIn("objectif · data", plan.reponse)
        self.assertIn("2 semaines · 3 h", self.envoyer("en 2 semaines").reponse)

    def test_fg_fourni_et_note_specifique(self):
        self.envoyer("FG 130")
        self.assertIn("FG saisi est de 130", self.envoyer("bac lettres").reponse)
        self.assertIn("psychologie", self.envoyer("psychologie").reponse)
        self.assertIn("note à compléter", self.envoyer("Choisir #10121").reponse.lower())
        self.assertIn("philosophie", self.envoyer("Compléter le score T").reponse)
        self.assertIn("Score T 144", self.envoyer("14").reponse)
        self.assertEqual(self.etat["fg_saisi"], 130)
        self.assertIn("Score T 146", self.envoyer("Correction : philo 16").reponse)

    def test_controle_interruption_et_note_invalide(self):
        self.envoyer("Bac sciences techniques")
        self.envoyer("Session de contrôle")
        self.assertIn("entre 0 et 20", self.envoyer("-2").reponse)
        self.envoyer("12/15")
        self.assertEqual(self.etat["notes"]["MG"], 13)
        self.assertIn("ACM INSAT", self.envoyer("Clubs de l’INSAT").reponse)
        self.assertIn("technologie", self.envoyer("Continuer mes notes").reponse)
        self.assertIn("FG calculé est de 130", self.envoyer("TE 13, M 13, SP 13, F 13, ANG 13").reponse)

    def test_nouveau_calcul_ne_reutilise_pas_le_score_termine(self):
        self.envoyer("Bac informatique")
        resultat = self.envoyer("MG 16, maths 17, algo 17, physique 16, STI 16, français 14, anglais 18")
        self.assertIn("Nouveau calcul", [action.label for action in resultat.actions])
        self.envoyer("informatique à Tunis")
        self.assertIn("163", self.envoyer("Quel est mon score ?").reponse)

        nouveau = self.envoyer("je veux calculer mon score")
        self.assertIn("Quelle est ta section du bac tunisien ?", nouveau.reponse)
        self.assertEqual(len(nouveau.actions), 7)
        self.assertFalse(self.etat["notes"])
        self.assertFalse(self.etat["region"])
        self.assertIsNone(self.etat["fg_saisi"])
        self.assertIn("moyenne générale", self.envoyer("Bac informatique").reponse)

    def test_reprendre_ou_recommencer_un_calcul_en_cours(self):
        self.envoyer("Bac math")
        self.envoyer("MG 14")
        self.assertIn("mathématiques", self.envoyer("Je veux calculer mon score").reponse)
        self.assertEqual(self.etat["notes"], {"MG": 14})
        resultat = self.envoyer("Nouveau calcul bac sport MG 15")
        self.assertIn("sciences biologiques", resultat.reponse)
        self.assertEqual(self.etat["notes"], {"MG": 15})

    def test_ancien_etat_et_etat_invalide(self):
        self.etat = {"type": "score", "etape": "notes", "bac": "math", "notes": {"MG": 14}, "index": 99, "fg": 190}
        reponse = self.envoyer("Continuer mes notes")
        self.assertIn("mathématiques", reponse.reponse)
        self.assertIsNone(self.etat["fg_saisi"])
        self.etat = {"type": "orientation", "bac": {"inconnu": True}}
        self.assertEqual(self.envoyer("Calcule mon score").cas, "score")

    def test_chaque_formule_du_catalogue_est_calculable(self):
        choix = programmes()
        self.assertEqual(len(choix), 718)
        formules = {regle["formule"] for choix in choix.values() for regle in choix["sections"].values()}
        for formule in formules:
            with self.subTest(formule=formule):
                self.assertGreaterEqual(score_pour(formule, 140, {champ: 15 for champ in champs_pour(formule)}), 140)
        self.assertEqual(score_pour("FG+Max(Ang-15,0)+Max(M-12,0)", 140, {"ANG": 18, "M": 14}), 145)


if __name__ == "__main__":
    unittest.main()
