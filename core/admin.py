from django.contrib import admin

from .models import Absence, AnneeScolaire, Bulletin, Classe, Eleve, Enseignant, Matiere, Note, Paiement


@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "prenom", "classe", "telephone_parent", "actif")
    list_filter = ("classe", "sexe", "actif")
    search_fields = ("matricule", "nom", "prenom", "nom_parent")


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ("nom", "niveau", "frais_scolaires", "effectif")
    search_fields = ("nom", "niveau")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("eleve", "matiere", "annee_scolaire", "trimestre", "note")
    list_filter = ("annee_scolaire", "trimestre", "matiere")
    search_fields = ("eleve__matricule", "eleve__nom", "eleve__prenom")


admin.site.register(AnneeScolaire)
admin.site.register(Matiere)
admin.site.register(Enseignant)
admin.site.register(Paiement)
admin.site.register(Absence)
admin.site.register(Bulletin)

# Register your models here.
