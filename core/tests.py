from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import AnneeScolaire, Classe, Eleve, Matiere, Note
from .services import generer_bulletins, moyenne_eleve, observation


class BulletinServiceTests(TestCase):
    def setUp(self):
        self.annee = AnneeScolaire.objects.create(
            libelle="2025-2026",
            date_debut=date(2025, 10, 1),
            date_fin=date(2026, 7, 31),
            active=True,
        )
        self.classe = Classe.objects.create(nom="6e A", niveau="6e", frais_scolaires=Decimal("150000"))
        self.maths = Matiere.objects.create(nom="Mathematiques", coefficient=4)
        self.francais = Matiere.objects.create(nom="Francais", coefficient=2)
        self.eleve_1 = self.create_eleve("ELV001", "Diallo", "Aminata")
        self.eleve_2 = self.create_eleve("ELV002", "Traore", "Moussa")

    def create_eleve(self, matricule, nom, prenom):
        return Eleve.objects.create(
            matricule=matricule,
            nom=nom,
            prenom=prenom,
            sexe="F",
            date_naissance=date(2013, 5, 12),
            lieu_naissance="Bamako",
            classe=self.classe,
            nom_parent="Parent",
            telephone_parent="70000000",
        )

    def test_moyenne_eleve_uses_weighted_coefficients(self):
        Note.objects.create(eleve=self.eleve_1, matiere=self.maths, annee_scolaire=self.annee, trimestre=1, note=Decimal("15"))
        Note.objects.create(eleve=self.eleve_1, matiere=self.francais, annee_scolaire=self.annee, trimestre=1, note=Decimal("12"))

        self.assertEqual(moyenne_eleve(self.eleve_1, self.annee, 1), Decimal("14.00"))

    def test_observation_matches_average_band(self):
        self.assertEqual(observation(Decimal("16")), "Tres bien")
        self.assertEqual(observation(Decimal("14")), "Bien")
        self.assertEqual(observation(Decimal("12")), "Assez bien")
        self.assertEqual(observation(Decimal("10")), "Passable")
        self.assertEqual(observation(Decimal("9.99")), "Insuffisant")

    def test_generer_bulletins_orders_students_by_average(self):
        Note.objects.create(eleve=self.eleve_1, matiere=self.maths, annee_scolaire=self.annee, trimestre=1, note=Decimal("10"))
        Note.objects.create(eleve=self.eleve_2, matiere=self.maths, annee_scolaire=self.annee, trimestre=1, note=Decimal("16"))

        bulletins = generer_bulletins(self.classe, self.annee, 1)

        self.assertEqual([bulletin.eleve for bulletin in bulletins], [self.eleve_2, self.eleve_1])
        self.assertEqual([bulletin.rang for bulletin in bulletins], [1, 2])
        self.assertEqual(bulletins[0].observation, "Tres bien")


class DashboardAccessTests(TestCase):
    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_dashboard_is_available_to_authenticated_user(self):
        User.objects.create_user(username="admin", password="admin123")
        self.client.login(username="admin", password="admin123")

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tableau de bord")
