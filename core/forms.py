from django import forms

from .models import Absence, AnneeScolaire, Classe, Eleve, Enseignant, Matiere, Note, Paiement


class BootstrapModelForm(forms.ModelForm):
    date_fields = {"date_debut", "date_fin", "date_naissance", "date_paiement", "date"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({"class": "form-check-input"})
            elif isinstance(field.widget, forms.SelectMultiple):
                field.widget.attrs.update({"class": "form-select", "size": "6"})
            else:
                field.widget.attrs.update({"class": "form-control"})
            if name in self.date_fields:
                field.widget.input_type = "date"


class AnneeScolaireForm(BootstrapModelForm):
    class Meta:
        model = AnneeScolaire
        fields = "__all__"


class ClasseForm(BootstrapModelForm):
    class Meta:
        model = Classe
        fields = "__all__"


class MatiereForm(BootstrapModelForm):
    class Meta:
        model = Matiere
        fields = "__all__"


class EnseignantForm(BootstrapModelForm):
    class Meta:
        model = Enseignant
        fields = "__all__"


class EleveForm(BootstrapModelForm):
    class Meta:
        model = Eleve
        fields = "__all__"


class NoteForm(BootstrapModelForm):
    class Meta:
        model = Note
        fields = "__all__"


class PaiementForm(BootstrapModelForm):
    class Meta:
        model = Paiement
        fields = "__all__"


class AbsenceForm(BootstrapModelForm):
    class Meta:
        model = Absence
        fields = "__all__"
