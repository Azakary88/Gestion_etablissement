from io import BytesIO

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Sum
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from .forms import AbsenceForm, AnneeScolaireForm, ClasseForm, EleveForm, EnseignantForm, MatiereForm, NoteForm, PaiementForm
from .models import Absence, AnneeScolaire, Bulletin, Classe, Eleve, Enseignant, Matiere, Note, Paiement
from .services import generer_bulletins, total_paye


@login_required
def dashboard(request):
    annee = AnneeScolaire.objects.filter(active=True).first()
    context = {
        "annee": annee,
        "total_eleves": Eleve.objects.filter(actif=True).count(),
        "total_classes": Classe.objects.count(),
        "total_enseignants": Enseignant.objects.count(),
        "paiements": Paiement.objects.aggregate(total=Sum("montant"))["total"] or 0,
        "absences_recentes": Absence.objects.select_related("eleve")[:5],
    }
    return render(request, "core/dashboard.html", context)


class AppListView(LoginRequiredMixin, ListView):
    paginate_by = 15
    template_name = "core/object_list.html"
    title = ""
    create_url_name = ""
    columns = []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"title": self.title, "create_url_name": self.create_url_name, "columns": self.columns})
        return context


class AppCreateView(LoginRequiredMixin, CreateView):
    template_name = "core/form.html"
    success_url = None
    title = ""

    def get_success_url(self):
        return self.success_url

    def form_valid(self, form):
        messages.success(self.request, "Enregistrement effectue avec succes.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context


class AppUpdateView(AppCreateView, UpdateView):
    def form_valid(self, form):
        messages.success(self.request, "Modification enregistree.")
        return super().form_valid(form)


class AppDeleteView(LoginRequiredMixin, DeleteView):
    template_name = "core/confirm_delete.html"
    success_url = None
    title = "Confirmer la suppression"

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Suppression effectuee.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context


class AnneeListView(AppListView):
    model = AnneeScolaire
    title = "Annees scolaires"
    create_url_name = "annee_create"
    columns = ["libelle", "date_debut", "date_fin", "active"]


class AnneeCreateView(AppCreateView):
    model = AnneeScolaire
    form_class = AnneeScolaireForm
    success_url = reverse_lazy("annee_list")
    title = "Nouvelle annee scolaire"


class AnneeUpdateView(AppUpdateView):
    model = AnneeScolaire
    form_class = AnneeScolaireForm
    success_url = reverse_lazy("annee_list")
    title = "Modifier l'annee scolaire"


class AnneeDeleteView(AppDeleteView):
    model = AnneeScolaire
    success_url = reverse_lazy("annee_list")


class ClasseListView(AppListView):
    model = Classe
    title = "Classes"
    create_url_name = "classe_create"
    columns = ["nom", "niveau", "frais_scolaires", "effectif"]


class ClasseCreateView(AppCreateView):
    model = Classe
    form_class = ClasseForm
    success_url = reverse_lazy("classe_list")
    title = "Nouvelle classe"


class ClasseUpdateView(AppUpdateView):
    model = Classe
    form_class = ClasseForm
    success_url = reverse_lazy("classe_list")
    title = "Modifier la classe"


class ClasseDeleteView(AppDeleteView):
    model = Classe
    success_url = reverse_lazy("classe_list")


class MatiereListView(AppListView):
    model = Matiere
    title = "Matieres"
    create_url_name = "matiere_create"
    columns = ["nom", "coefficient"]


class MatiereCreateView(AppCreateView):
    model = Matiere
    form_class = MatiereForm
    success_url = reverse_lazy("matiere_list")
    title = "Nouvelle matiere"


class MatiereUpdateView(AppUpdateView):
    model = Matiere
    form_class = MatiereForm
    success_url = reverse_lazy("matiere_list")
    title = "Modifier la matiere"


class MatiereDeleteView(AppDeleteView):
    model = Matiere
    success_url = reverse_lazy("matiere_list")


class EnseignantListView(AppListView):
    model = Enseignant
    title = "Enseignants"
    create_url_name = "enseignant_create"
    columns = ["nom", "prenom", "telephone", "email"]


class EnseignantCreateView(AppCreateView):
    model = Enseignant
    form_class = EnseignantForm
    success_url = reverse_lazy("enseignant_list")
    title = "Nouvel enseignant"


class EnseignantUpdateView(AppUpdateView):
    model = Enseignant
    form_class = EnseignantForm
    success_url = reverse_lazy("enseignant_list")
    title = "Modifier l'enseignant"


class EnseignantDeleteView(AppDeleteView):
    model = Enseignant
    success_url = reverse_lazy("enseignant_list")


class EleveListView(AppListView):
    model = Eleve
    title = "Eleves"
    create_url_name = "eleve_create"
    columns = ["matricule", "nom", "prenom", "classe", "telephone_parent", "actif"]

    def get_queryset(self):
        queryset = Eleve.objects.select_related("classe")
        query = self.request.GET.get("q")
        if query:
            queryset = queryset.filter(Q(matricule__icontains=query) | Q(nom__icontains=query) | Q(prenom__icontains=query))
        return queryset


class EleveCreateView(AppCreateView):
    model = Eleve
    form_class = EleveForm
    success_url = reverse_lazy("eleve_list")
    title = "Nouvel eleve"


class EleveUpdateView(AppUpdateView):
    model = Eleve
    form_class = EleveForm
    success_url = reverse_lazy("eleve_list")
    title = "Modifier l'eleve"


class EleveDeleteView(AppDeleteView):
    model = Eleve
    success_url = reverse_lazy("eleve_list")


class EleveDetailView(LoginRequiredMixin, DetailView):
    model = Eleve
    template_name = "core/eleve_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        annee = AnneeScolaire.objects.filter(active=True).first()
        context["annee"] = annee
        context["total_paye"] = total_paye(self.object, annee) if annee else 0
        return context


class NoteListView(AppListView):
    model = Note
    title = "Notes"
    create_url_name = "note_create"
    columns = ["eleve", "matiere", "annee_scolaire", "trimestre", "note"]

    def get_queryset(self):
        return Note.objects.select_related("eleve", "matiere", "annee_scolaire")


class NoteCreateView(AppCreateView):
    model = Note
    form_class = NoteForm
    success_url = reverse_lazy("note_list")
    title = "Nouvelle note"


class NoteUpdateView(AppUpdateView):
    model = Note
    form_class = NoteForm
    success_url = reverse_lazy("note_list")
    title = "Modifier la note"


class NoteDeleteView(AppDeleteView):
    model = Note
    success_url = reverse_lazy("note_list")


class PaiementListView(AppListView):
    model = Paiement
    title = "Paiements"
    create_url_name = "paiement_create"
    columns = ["reference", "eleve", "montant", "motif", "date_paiement"]

    def get_queryset(self):
        return Paiement.objects.select_related("eleve", "annee_scolaire")


class PaiementCreateView(AppCreateView):
    model = Paiement
    form_class = PaiementForm
    success_url = reverse_lazy("paiement_list")
    title = "Nouveau paiement"


class PaiementUpdateView(AppUpdateView):
    model = Paiement
    form_class = PaiementForm
    success_url = reverse_lazy("paiement_list")
    title = "Modifier le paiement"


class PaiementDeleteView(AppDeleteView):
    model = Paiement
    success_url = reverse_lazy("paiement_list")


class AbsenceListView(AppListView):
    model = Absence
    title = "Absences"
    create_url_name = "absence_create"
    columns = ["eleve", "date", "motif", "justifiee"]

    def get_queryset(self):
        return Absence.objects.select_related("eleve")


class AbsenceCreateView(AppCreateView):
    model = Absence
    form_class = AbsenceForm
    success_url = reverse_lazy("absence_list")
    title = "Nouvelle absence"


class AbsenceUpdateView(AppUpdateView):
    model = Absence
    form_class = AbsenceForm
    success_url = reverse_lazy("absence_list")
    title = "Modifier l'absence"


class AbsenceDeleteView(AppDeleteView):
    model = Absence
    success_url = reverse_lazy("absence_list")


@login_required
def bulletin_generate(request):
    bulletins = []
    if request.method == "POST":
        classe = get_object_or_404(Classe, pk=request.POST.get("classe"))
        annee = get_object_or_404(AnneeScolaire, pk=request.POST.get("annee_scolaire"))
        trimestre = int(request.POST.get("trimestre"))
        bulletins = generer_bulletins(classe, annee, trimestre)
        messages.success(request, f"{len(bulletins)} bulletin(s) genere(s).")
    return render(
        request,
        "core/bulletin_generate.html",
        {"classes": Classe.objects.all(), "annees": AnneeScolaire.objects.all(), "trimestres": Note.TRIMESTRES, "bulletins": bulletins},
    )


def pdf_response(filename):
    buffer = BytesIO()
    return buffer, canvas.Canvas(buffer, pagesize=A4), filename


@login_required
def bulletin_pdf(request, pk):
    bulletin = get_object_or_404(Bulletin.objects.select_related("eleve", "annee_scolaire"), pk=pk)
    notes = Note.objects.filter(eleve=bulletin.eleve, annee_scolaire=bulletin.annee_scolaire, trimestre=bulletin.trimestre).select_related("matiere")
    buffer, pdf, filename = pdf_response(f"bulletin-{bulletin.eleve.matricule}.pdf")
    y = 800
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(60, y, "Bulletin de notes")
    pdf.setFont("Helvetica", 11)
    for line in [
        f"Eleve: {bulletin.eleve.prenom} {bulletin.eleve.nom}",
        f"Matricule: {bulletin.eleve.matricule}",
        f"Classe: {bulletin.eleve.classe}",
        f"Annee scolaire: {bulletin.annee_scolaire}",
        f"Trimestre: {bulletin.get_trimestre_display()}",
    ]:
        y -= 24
        pdf.drawString(60, y, line)
    y -= 35
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(60, y, "Matiere")
    pdf.drawString(270, y, "Coef.")
    pdf.drawString(340, y, "Note")
    pdf.drawString(420, y, "Points")
    pdf.setFont("Helvetica", 10)
    for note in notes:
        y -= 22
        pdf.drawString(60, y, note.matiere.nom)
        pdf.drawString(280, y, str(note.matiere.coefficient))
        pdf.drawString(340, y, str(note.note))
        pdf.drawString(420, y, str(note.points))
    y -= 40
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(60, y, f"Moyenne: {bulletin.moyenne}/20")
    pdf.drawString(240, y, f"Rang: {bulletin.rang or '-'}")
    pdf.drawString(360, y, f"Observation: {bulletin.observation}")
    pdf.drawString(360, 120, "Signature du directeur")
    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=filename)


@login_required
def recu_pdf(request, pk):
    paiement = get_object_or_404(Paiement.objects.select_related("eleve", "annee_scolaire"), pk=pk)
    buffer, pdf, filename = pdf_response(f"recu-{paiement.reference}.pdf")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(60, 800, "Recu de paiement")
    pdf.setFont("Helvetica", 12)
    lignes = [
        f"Reference: {paiement.reference}",
        f"Eleve: {paiement.eleve.prenom} {paiement.eleve.nom}",
        f"Classe: {paiement.eleve.classe}",
        f"Annee scolaire: {paiement.annee_scolaire}",
        f"Motif: {paiement.motif}",
        f"Montant: {paiement.montant} FCFA",
        f"Date: {paiement.date_paiement}",
    ]
    y = 750
    for ligne in lignes:
        pdf.drawString(60, y, ligne)
        y -= 28
    pdf.drawString(360, 140, "Cachet et signature")
    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=filename)


@login_required
def certificat_pdf(request, pk):
    eleve = get_object_or_404(Eleve.objects.select_related("classe"), pk=pk)
    annee = AnneeScolaire.objects.filter(active=True).first()
    buffer, pdf, filename = pdf_response(f"certificat-{eleve.matricule}.pdf")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawCentredString(300, 780, "Certificat de scolarite")
    pdf.setFont("Helvetica", 12)
    texte = (
        f"Nous certifions que l'eleve {eleve.prenom} {eleve.nom}, matricule {eleve.matricule}, "
        f"est regulierement inscrit(e) en classe de {eleve.classe} "
        f"pour l'annee scolaire {annee or ''}."
    )
    pdf.drawString(70, 690, texte[:90])
    pdf.drawString(70, 670, texte[90:])
    pdf.drawString(360, 560, "Le Directeur")
    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=filename)

# Create your views here.
