from decimal import Decimal

from django.db.models import Sum

from .models import Bulletin, Eleve, Note


def moyenne_eleve(eleve, annee_scolaire, trimestre):
    notes = Note.objects.filter(eleve=eleve, annee_scolaire=annee_scolaire, trimestre=trimestre).select_related("matiere")
    total_points = sum((note.points for note in notes), Decimal("0"))
    total_coefficients = sum((note.matiere.coefficient for note in notes), 0)
    if total_coefficients == 0:
        return Decimal("0.00")
    return (total_points / total_coefficients).quantize(Decimal("0.01"))


def generer_bulletins(classe, annee_scolaire, trimestre):
    resultats = []
    for eleve in Eleve.objects.filter(classe=classe, actif=True):
        moyenne = moyenne_eleve(eleve, annee_scolaire, trimestre)
        bulletin, _ = Bulletin.objects.update_or_create(
            eleve=eleve,
            annee_scolaire=annee_scolaire,
            trimestre=trimestre,
            defaults={"moyenne": moyenne, "observation": observation(moyenne)},
        )
        resultats.append(bulletin)

    resultats.sort(key=lambda bulletin: bulletin.moyenne, reverse=True)
    for rang, bulletin in enumerate(resultats, start=1):
        bulletin.rang = rang
        bulletin.save(update_fields=["rang"])
    return resultats


def observation(moyenne):
    if moyenne >= 16:
        return "Tres bien"
    if moyenne >= 14:
        return "Bien"
    if moyenne >= 12:
        return "Assez bien"
    if moyenne >= 10:
        return "Passable"
    return "Insuffisant"


def total_paye(eleve, annee_scolaire):
    return eleve.paiements.filter(annee_scolaire=annee_scolaire).aggregate(total=Sum("montant"))["total"] or Decimal("0")
