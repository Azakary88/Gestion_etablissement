from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class AnneeScolaire(models.Model):
    libelle = models.CharField(max_length=20, unique=True)
    date_debut = models.DateField()
    date_fin = models.DateField()
    active = models.BooleanField(default=False)

    class Meta:
        verbose_name = "annee scolaire"
        verbose_name_plural = "annees scolaires"
        ordering = ["-date_debut"]

    def __str__(self):
        return self.libelle


class Classe(models.Model):
    nom = models.CharField(max_length=80, unique=True)
    niveau = models.CharField(max_length=80)
    frais_scolaires = models.DecimalField(max_digits=10, decimal_places=0, default=0)

    class Meta:
        ordering = ["niveau", "nom"]

    def __str__(self):
        return self.nom

    @property
    def effectif(self):
        return self.eleves.count()


class Matiere(models.Model):
    nom = models.CharField(max_length=120, unique=True)
    coefficient = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return f"{self.nom} (coef. {self.coefficient})"


class Enseignant(models.Model):
    nom = models.CharField(max_length=120)
    prenom = models.CharField(max_length=120, blank=True)
    telephone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    matieres = models.ManyToManyField(Matiere, blank=True)
    classes = models.ManyToManyField(Classe, blank=True)

    class Meta:
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.prenom} {self.nom}".strip()


class Eleve(models.Model):
    SEXES = [("M", "Masculin"), ("F", "Feminin")]

    matricule = models.CharField(max_length=30, unique=True)
    nom = models.CharField(max_length=120)
    prenom = models.CharField(max_length=120)
    sexe = models.CharField(max_length=1, choices=SEXES)
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=120)
    classe = models.ForeignKey(Classe, on_delete=models.PROTECT, related_name="eleves")
    nom_parent = models.CharField(max_length=160)
    telephone_parent = models.CharField(max_length=30)
    adresse = models.CharField(max_length=200, blank=True)
    photo = models.ImageField(upload_to="eleves/", blank=True)
    date_inscription = models.DateField(auto_now_add=True)
    actif = models.BooleanField(default=True)

    class Meta:
        ordering = ["classe__nom", "nom", "prenom"]

    def __str__(self):
        return f"{self.matricule} - {self.prenom} {self.nom}"

    def get_absolute_url(self):
        return reverse("eleve_detail", args=[self.pk])


class Note(models.Model):
    TRIMESTRES = [(1, "1er trimestre"), (2, "2e trimestre"), (3, "3e trimestre")]

    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="notes")
    matiere = models.ForeignKey(Matiere, on_delete=models.PROTECT)
    annee_scolaire = models.ForeignKey(AnneeScolaire, on_delete=models.PROTECT)
    trimestre = models.PositiveSmallIntegerField(choices=TRIMESTRES, default=1)
    note = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("20"))],
    )
    appreciation = models.CharField(max_length=160, blank=True)

    class Meta:
        unique_together = ("eleve", "matiere", "annee_scolaire", "trimestre")
        ordering = ["eleve", "matiere"]

    def __str__(self):
        return f"{self.eleve} - {self.matiere}: {self.note}/20"

    @property
    def points(self):
        return self.note * self.matiere.coefficient


class Paiement(models.Model):
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="paiements")
    annee_scolaire = models.ForeignKey(AnneeScolaire, on_delete=models.PROTECT)
    montant = models.DecimalField(max_digits=10, decimal_places=0)
    motif = models.CharField(max_length=120, default="Frais scolaires")
    date_paiement = models.DateField()
    reference = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["-date_paiement"]

    def __str__(self):
        return f"{self.reference} - {self.eleve}"


class Absence(models.Model):
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="absences")
    date = models.DateField()
    motif = models.CharField(max_length=200, blank=True)
    justifiee = models.BooleanField(default=False)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.eleve} - {self.date}"


class Bulletin(models.Model):
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="bulletins")
    annee_scolaire = models.ForeignKey(AnneeScolaire, on_delete=models.PROTECT)
    trimestre = models.PositiveSmallIntegerField(choices=Note.TRIMESTRES)
    moyenne = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    rang = models.PositiveIntegerField(null=True, blank=True)
    observation = models.CharField(max_length=200, blank=True)
    date_generation = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("eleve", "annee_scolaire", "trimestre")
        ordering = ["eleve__classe", "rang"]

    def __str__(self):
        return f"Bulletin {self.eleve} - T{self.trimestre}"
