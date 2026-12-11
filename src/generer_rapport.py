"""
generer_rapport.py — Génère le schéma PNG et le rapport Word (.docx) complet (Étape f)
"""

import io
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

RACINE = Path(__file__).resolve().parent.parent
SCHEMA_PATH = RACINE / "assets" / "schema_architecture.png"
DOCX_PATH = RACINE / "rapport" / "Rapport_Simulation_Attaque.docx"
PDF_PATH = RACINE / "rapport" / "Rapport_Simulation_Attaque.pdf"


def generer_schema() -> None:
    """Crée un diagramme clair de l'architecture sur 2 PCs avec matplotlib."""
    SCHEMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=180)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    # Titre
    ax.text(
        5.5,
        4.85,
        "Architecture de la Simulation Pédagogique sur 2 PCs (Inoffensive)",
        ha="center",
        va="center",
        fontsize=13,
        fontweight="bold",
        color="#14325A",
    )

    # Boite PC 1
    pc1 = mpatches.FancyBboxPatch(
        (0.4, 0.9),
        3.6,
        3.4,
        boxstyle="round,pad=0.12",
        facecolor="#EAF2FB",
        edgecolor="#1F4E79",
        linewidth=2,
    )
    ax.add_patch(pc1)
    ax.text(2.2, 4.0, "PC 1 : Poste de Contrôle", ha="center", fontweight="bold", fontsize=11, color="#1F4E79")
    ax.text(
        2.2,
        2.5,
        "• Script : moniteur_serveur.py\n"
        "• Écoute TCP : 0.0.0.0:5555\n"
        "• Prépare photo_piegee.jpg\n"
        "  (config JSON après FF D9)\n"
        "• Actions autorisées :\n"
        "  PING / INFO / ALERTE / QUITTER\n"
        "• Journal : session_demo.log",
        ha="center",
        va="center",
        fontsize=9.2,
        color="#1E293B",
        linespacing=1.45,
    )

    # Boite PC 2
    pc2 = mpatches.FancyBboxPatch(
        (7.0, 0.9),
        3.6,
        3.4,
        boxstyle="round,pad=0.12",
        facecolor="#F0FDF4",
        edgecolor="#166534",
        linewidth=2,
    )
    ax.add_patch(pc2)
    ax.text(8.8, 4.0, "PC 2 : Poste Cible Simulé", ha="center", fontweight="bold", fontsize=11, color="#166534")
    ax.text(
        8.8,
        2.5,
        "• Reçoit : photo_piegee.jpg\n"
        "• Lanceur : simulateur_client.py\n"
        "• Effet 1 : Ouvre la photo\n"
        "  normalement (leurre visuel)\n"
        "• Effet 2 : Lit la config JSON\n"
        "  et se connecte à PC 1\n"
        "• Effet 3 : Fenêtre Tkinter bénigne",
        ha="center",
        va="center",
        fontsize=9.2,
        color="#1E293B",
        linespacing=1.45,
    )

    # Flèches réseau
    ax.annotate(
        "",
        xy=(4.15, 3.15),
        xytext=(6.85, 3.15),
        arrowprops={"arrowstyle": "->", "lw": 2.2, "color": "#B91C1C"},
    )
    ax.text(
        5.5,
        3.45,
        "1. Connexion sortante TCP :5555\n+ Métadonnées de démo (INFO)",
        ha="center",
        va="center",
        fontsize=8.8,
        fontweight="bold",
        color="#991B1B",
    )

    ax.annotate(
        "",
        xy=(6.85, 2.05),
        xytext=(4.15, 2.05),
        arrowprops={"arrowstyle": "->", "lw": 2.2, "color": "#1D4ED8"},
    )
    ax.text(
        5.5,
        1.65,
        "2. Actions liste blanche uniquement\n(ALERTE visuelle / PING / QUITTER)",
        ha="center",
        va="center",
        fontsize=8.8,
        fontweight="bold",
        color="#1E40AF",
    )

    # Pied de schéma
    ax.text(
        5.5,
        0.35,
        "Garantie éthique : aucune suppression de fichiers, aucune altération système, aucune persistance.",
        ha="center",
        va="center",
        fontsize=9,
        style="italic",
        color="#475569",
    )

    plt.tight_layout()
    plt.savefig(SCHEMA_PATH, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Schéma généré : {SCHEMA_PATH}")


def ajouter_bloc_code(doc: Document, titre: str, chemin_fichier: Path) -> None:
    """Insère un titre et le contenu d'un script Python formaté en monospace."""
    doc.add_heading(titre, level=2)
    contenu = chemin_fichier.read_text(encoding="utf-8")
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    run = p.add_run(contenu)
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(30, 41, 59)


def ajouter_encadre_capture(doc: Document, numero: str, description: str, chemin_image: Path | None = None) -> None:
    """Insère la capture réelle si disponible, sinon crée un encadré à compléter."""
    doc.add_heading(f"Imprime-écran {numero}", level=2)
    if chemin_image and chemin_image.exists():
        tampon_png = io.BytesIO()
        with Image.open(chemin_image) as img:
            img.convert("RGB").save(tampon_png, format="PNG")
        tampon_png.seek(0)
        doc.add_picture(tampon_png, width=Inches(6.1))
        legende = doc.add_paragraph(description)
        legende.alignment = WD_ALIGN_PARAGRAPH.CENTER
        legende.runs[0].italic = True
        doc.add_paragraph()
        return

    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"\n[INSÉRER LA CAPTURE D'ÉCRAN N°{numero} ICI]\n\n{description}\n")
    run.bold = True
    run.font.color.rgb = RGBColor(100, 116, 139)
    doc.add_paragraph()


def generer_docx() -> None:
    """Construit le rapport Word complet prêt à être complété avec les captures."""
    DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()

    # Page de garde
    ecole = doc.add_paragraph("Institut Supérieur de Gestion de Bizerte (ISGB)")
    ecole.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ecole.runs[0].bold = True
    ecole.runs[0].font.size = Pt(13)

    filiere = doc.add_paragraph("Filière : Systèmes d’Information — Année universitaire 2026 – 2027")
    filiere.alignment = WD_ALIGN_PARAGRAPH.CENTER
    filiere.runs[0].font.size = Pt(11)

    doc.add_paragraph()

    titre = doc.add_heading("RAPPORT DE PROJET", level=0)
    titre.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sous_titre = doc.add_paragraph("Module : Fondamentaux de la sécurité")
    sous_titre.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sous_titre.runs[0].bold = True
    sous_titre.runs[0].font.size = Pt(14)

    sujet = doc.add_paragraph(
        "Option B : Simulation d'une attaque pédagogique par dissimulation dans une image JPEG "
        "et démonstration réseau sur deux postes"
    )
    sujet.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sujet.runs[0].font.size = Pt(12)

    doc.add_paragraph("\n")
    meta = doc.add_table(rows=5, cols=2)
    meta.style = "Table Grid"
    lignes = [
        ("Présenté par", "Touaiti Ahmed Yassine & Werfeli Aymen & Jaouabi Raslene"),
        ("Filière / Établissement", "Systèmes d’Information · Institut supérieur de gestion de Bizerte"),
        ("Année universitaire", "2026 – 2027"),
        ("Encadrant / Enseignant", "Wafa Akkari"),
        ("Date de démonstration (2 PCs)", "11 Décembre 2026"),
    ]
    for idx, (cle, val) in enumerate(lignes):
        meta.cell(idx, 0).text = cle
        meta.cell(idx, 1).text = val

    doc.add_page_break()

    # Section 1 : Ethique et Architecture (a)
    doc.add_heading("1. Architecture et scénario d'attaque (Étape a)", level=1)
    doc.add_paragraph(
        "Conformément aux exigences du sujet, cette simulation reproduit le principe d'une attaque par "
        "cheval de Troie dissimulé dans une image tout en garantissant l'intégrité totale des machines : "
        "aucune suppression de données, aucune altération logicielle, aucune persistance et une liste "
        "blanche stricte de 4 actions inoffensives."
    )
    if SCHEMA_PATH.exists():
        doc.add_picture(str(SCHEMA_PATH), width=Inches(6.3))
        legende = doc.add_paragraph("Figure 1 : Architecture globale de la démonstration entre PC 1 et PC 2.")
        legende.alignment = WD_ALIGN_PARAGRAPH.CENTER
        legende.runs[0].italic = True

    doc.add_heading("Déroulement du scénario", level=2)
    etapes = [
        "Phase 1 — Préparation (PC 1) : Création de photo_piegee.jpg en ajoutant les paramètres réseau (IP, port) encodés en Base64 après le marqueur JPEG de fin d'image (FF D9).",
        "Phase 2 — Mise en écoute (PC 1) : Démarrage du moniteur réseau (moniteur_serveur.py) sur le port TCP 5555.",
        "Phase 3 — Déclenchement (PC 2) : Exécution du lanceur de démonstration (simulateur_client.py). L'image s'ouvre normalement dans Windows pendant que le simulateur extrait la configuration après FF D9 et établit la connexion TCP vers PC 1.",
        "Phase 4 — Preuve et clôture : PC 1 récupère les métadonnées non sensibles (INFO), affiche une alerte pédagogique sur PC 2 (ALERTE), puis ferme proprement la session (QUITTER).",
    ]
    for e in etapes:
        doc.add_paragraph(e, style="List Bullet")

    # Section 2 : Attache à l'image (c)
    doc.add_heading("2. Technique d'attache à une image JPEG (Étape c)", level=1)
    doc.add_paragraph(
        "Le format JPEG se termine obligatoirement par la séquence d'octets FF D9 (End Of Image). "
        "Les visionneuses d'images s'arrêtent à ce marqueur et ignorent les données situées au-delà. "
        "Le script attacher_image.py exploite cette propriété pour joindre un bloc JSON encodé en Base64 "
        "sans altérer l'affichage visuel de la photo."
    )
    doc.add_paragraph(
        "Sur l'image de test (800x480 px), l'image originale pèse 32 401 octets et l'image générée "
        "32 635 octets (+234 octets après FF D9). La vérification avec la bibliothèque Pillow confirme "
        "que le fichier reste un JPEG 100 % valide."
    )

    # Section 3 : Codage (b)
    doc.add_heading("3. Code source développé (Étape b)", level=1)
    ajouter_bloc_code(doc, "3.1. Script d'attache à l'image : src/attacher_image.py", RACINE / "src" / "attacher_image.py")
    ajouter_bloc_code(doc, "3.2. Moniteur de contrôle PC 1 : src/moniteur_serveur.py", RACINE / "src" / "moniteur_serveur.py")
    ajouter_bloc_code(doc, "3.3. Simulateur client PC 2 : src/simulateur_client.py", RACINE / "src" / "simulateur_client.py")

    # Section 4 : Mise en place et captures (d, e, f)
    doc.add_heading("4. Déploiement sur 2 PCs et Imprime-écrans (Étapes d, e, f)", level=1)
    doc.add_paragraph(
        "La démonstration a été déployée avec succès le 11 décembre 2026 sur deux ordinateurs reliés au même "
        "réseau local Wi-Fi (PC 1 : 192.168.1.218 sur port TCP 5555 ; PC 2 : 192.168.1.200 / machine DESKTOP-4668MVH). "
        "Les quatre actions pédagogiques (INFO, ALERTE, PING, QUITTER) ont été exécutées sans aucune altération du poste cible."
    )
    trace_p = doc.add_paragraph()
    trace_p.paragraph_format.left_indent = Inches(0.2)
    trace_run = trace_p.add_run(
        "[2026-12-11 14:24:32] Écoute sur 0.0.0.0:5555 — En attente du PC 2...\n"
        "[2026-12-11 14:30:45] Connexion établie depuis PC 2 : 192.168.1.200:12735\n"
        "[2026-12-11 14:31:17] Réponse INFO : nom_machine=DESKTOP-4668MVH, systeme=Windows 10, utilisateur=Asus\n"
        "[2026-12-11 14:31:29] Réponse ALERTE : Fenêtre graphique d'alerte affichée et validée sur PC 2.\n"
        "[2026-12-11 14:31:34] Réponse PING : PONG — Client de démonstration actif.\n"
        "[2026-12-11 14:31:40] Fermeture : Déconnexion propre effectuée."
    )
    trace_run.font.name = "Consolas"
    trace_run.font.size = Pt(8.5)
    trace_run.font.color.rgb = RGBColor(30, 41, 59)

    captures_dir = RACINE / "assets" / "captures"
    ajouter_encadre_capture(
        doc,
        "1",
        "Figure 2a : Exécution de 'python src/attacher_image.py --inspecter' montrant les 238 octets ajoutés après FF D9.",
        captures_dir / "capture_1_inspecter_image.png",
    )
    ajouter_encadre_capture(
        doc,
        "2",
        "Figure 2 : Ouverture normale de 'photo_piegee.jpg' (800x480 px, 31.9 KB) dans Windows Photos sur PC 2.",
        captures_dir / "capture_2_photo_pc2.jpg",
    )
    ajouter_encadre_capture(
        doc,
        "3a",
        "Figure 3a : Console de PC 1 (192.168.1.218) affichant la connexion de PC 2 (192.168.1.200) et le retour de INFO.",
        captures_dir / "capture_3a_pc1_connexion_info.jpg",
    )
    ajouter_encadre_capture(
        doc,
        "3b",
        "Figure 3b : Console de PC 1 affichant l'envoi de ALERTE et la fermeture propre par QUITTER.",
        captures_dir / "capture_3b_pc1_alerte_quitter.jpg",
    )
    ajouter_encadre_capture(
        doc,
        "4",
        "Figure 4 : Fenêtre graphique d'alerte pédagogique affichée sur le poste cible.",
        captures_dir / "capture_4_alerte_popup.png",
    )
    ajouter_encadre_capture(
        doc,
        "5",
        "Figure 5 : Journal de session 'logs/session_demo.log' montrant l'historique complet de la démonstration sur 2 PCs.",
        captures_dir / "capture_5_journal_log.jpg",
    )

    # Section 5 : Contre-mesures
    doc.add_heading("5. Contre-mesures et moyens de défense", level=1)
    defenses = [
        "Content Disarm & Reconstruction (CDR) : Ré-encoder systématiquement les images reçues par messagerie afin de supprimer toute donnée ajoutée après le marqueur FF D9.",
        "Filtrage réseau sortant (Egress Filtering) : Contrôler et restreindre les connexions TCP sortantes vers des ports inhabituels depuis les postes utilisateurs.",
        "Sensibilisation et affichage des extensions : Former les utilisateurs à ne pas exécuter de scripts ou raccourcis déguisés en pièces jointes.",
        "Principe du moindre privilège et surveillance EDR : Détecter les processus légitimes ou scripts lançant des connexions réseau inattendues.",
    ]
    for d in defenses:
        doc.add_paragraph(d, style="List Bullet")

    doc.save(DOCX_PATH)
    print(f"[OK] Rapport Word généré : {DOCX_PATH}")


class ConstructeurPagesPDF:
    """Construit des pages A4 haute netteté (150 DPI) et les exporte en PDF via Pillow."""

    LARGEUR = 1240
    HAUTEUR = 1754
    MARGE_X = 90
    MARGE_HAUT = 95
    MARGE_BAS = 110

    def __init__(self) -> None:
        fonts_dir = Path("C:/Windows/Fonts")
        self.f_titre = ImageFont.truetype(str(fonts_dir / "arialbd.ttf"), 42)
        self.f_h1 = ImageFont.truetype(str(fonts_dir / "arialbd.ttf"), 27)
        self.f_h2 = ImageFont.truetype(str(fonts_dir / "arialbd.ttf"), 22)
        self.f_corps = ImageFont.truetype(str(fonts_dir / "arial.ttf"), 20)
        self.f_gras = ImageFont.truetype(str(fonts_dir / "arialbd.ttf"), 20)
        self.f_ital = ImageFont.truetype(str(fonts_dir / "ariali.ttf"), 18)
        self.f_code = ImageFont.truetype(str(fonts_dir / "consola.ttf"), 15)
        self.pages: list[Image.Image] = []
        self.page_courante: Image.Image | None = None
        self.draw: ImageDraw.ImageDraw | None = None
        self.y = self.MARGE_HAUT

    def nouvelle_page(self) -> None:
        self.page_courante = Image.new("RGB", (self.LARGEUR, self.HAUTEUR), (255, 255, 255))
        self.draw = ImageDraw.Draw(self.page_courante)
        self.pages.append(self.page_courante)
        self.y = self.MARGE_HAUT

    def verifier_espace(self, hauteur_requise: int) -> None:
        if self.page_courante is None or self.y + hauteur_requise > self.HAUTEUR - self.MARGE_BAS:
            self.nouvelle_page()

    def _decouper_texte(self, texte: str, font: ImageFont.FreeTypeFont, largeur_max: int) -> list[str]:
        assert self.draw is not None
        lignes: list[str] = []
        for paragraphe in texte.split("\n"):
            if not paragraphe.strip():
                lignes.append("")
                continue
            mots = paragraphe.split(" ")
            courant = ""
            for mot in mots:
                candidat = f"{courant} {mot}".strip()
                bbox = self.draw.textbbox((0, 0), candidat, font=font)
                if bbox[2] - bbox[0] <= largeur_max:
                    courant = candidat
                else:
                    if courant:
                        lignes.append(courant)
                    courant = mot
            if courant:
                lignes.append(courant)
        return lignes

    def ajouter_titre_h1(self, texte: str) -> None:
        self.verifier_espace(90)
        assert self.draw is not None
        self.y += 10
        self.draw.text((self.MARGE_X, self.y), texte, fill=(31, 78, 121), font=self.f_h1)
        self.y += 38
        self.draw.line([(self.MARGE_X, self.y), (self.LARGEUR - self.MARGE_X, self.y)], fill=(31, 78, 121), width=3)
        self.y += 18

    def ajouter_titre_h2(self, texte: str) -> None:
        self.verifier_espace(60)
        assert self.draw is not None
        self.y += 8
        self.draw.text((self.MARGE_X, self.y), texte, fill=(22, 101, 52), font=self.f_h2)
        self.y += 34

    def ajouter_paragraphe(self, texte: str, font: ImageFont.FreeTypeFont | None = None, align_center: bool = False) -> None:
        if self.page_courante is None:
            self.nouvelle_page()
        assert self.draw is not None
        police = font or self.f_corps
        largeur_max = self.LARGEUR - 2 * self.MARGE_X
        lignes = self._decouper_texte(texte, police, largeur_max)
        for ligne in lignes:
            self.verifier_espace(32)
            if align_center:
                bbox = self.draw.textbbox((0, 0), ligne, font=police)
                x = (self.LARGEUR - (bbox[2] - bbox[0])) // 2
            else:
                x = self.MARGE_X
            self.draw.text((x, self.y), ligne, fill=(30, 41, 59), font=police)
            self.y += 28
        self.y += 8

    def ajouter_bloc_code(self, titre: str, contenu: str) -> None:
        self.ajouter_titre_h2(titre)
        lignes_brutes = contenu.splitlines()
        lignes_enveloppees: list[str] = []
        for lg in lignes_brutes:
            if not lg:
                lignes_enveloppees.append("")
            else:
                lignes_enveloppees.extend(textwrap.wrap(lg, width=108, replace_whitespace=False, drop_whitespace=False))

        pas = 21
        i = 0
        while i < len(lignes_enveloppees):
            if self.y + 80 > self.HAUTEUR - self.MARGE_BAS:
                self.nouvelle_page()
            assert self.draw is not None
            espace_dispo = self.HAUTEUR - self.MARGE_BAS - self.y - 20
            nb_lignes = max(1, min(len(lignes_enveloppees) - i, espace_dispo // pas))
            tranche = lignes_enveloppees[i : i + nb_lignes]
            hauteur_boite = len(tranche) * pas + 18
            self.draw.rectangle(
                [self.MARGE_X, self.y, self.LARGEUR - self.MARGE_X, self.y + hauteur_boite],
                fill=(245, 247, 250),
                outline=(203, 213, 225),
                width=2,
            )
            yy = self.y + 10
            for ln in tranche:
                self.draw.text((self.MARGE_X + 12, yy), ln, fill=(30, 41, 59), font=self.f_code)
                yy += pas
            self.y += hauteur_boite + 14
            i += nb_lignes

    def ajouter_image(self, chemin: Path, legende: str, largeur_cible: int = 1040) -> None:
        if not chemin.exists():
            return
        with Image.open(chemin) as im_src:
            im = im_src.convert("RGB")
            ratio = largeur_cible / im.width
            nouv_h = int(im.height * ratio)
            if nouv_h > 640:
                ratio = 640 / im.height
                nouv_w = int(im.width * ratio)
                nouv_h = 640
            else:
                nouv_w = largeur_cible
            im_redim = im.resize((nouv_w, nouv_h), Image.Resampling.LANCZOS)

        self.verifier_espace(nouv_h + 65)
        assert self.page_courante is not None and self.draw is not None
        x_img = (self.LARGEUR - nouv_w) // 2
        self.page_courante.paste(im_redim, (x_img, self.y))
        self.draw.rectangle([x_img, self.y, x_img + nouv_w, self.y + nouv_h], outline=(203, 213, 225), width=2)
        self.y += nouv_h + 10
        self.ajouter_paragraphe(legende, font=self.f_ital, align_center=True)

    def construire_page_garde(self) -> None:
        self.nouvelle_page()
        assert self.draw is not None
        self.y = 220
        self.ajouter_paragraphe("Institut Supérieur de Gestion de Bizerte (ISGB)", font=self.f_h1, align_center=True)
        self.ajouter_paragraphe("Filière : Systèmes d’Information — Année universitaire 2026 – 2027", font=self.f_corps, align_center=True)
        self.y += 140
        bbox = self.draw.textbbox((0, 0), "RAPPORT DE PROJET", font=self.f_titre)
        self.draw.text(((self.LARGEUR - (bbox[2] - bbox[0])) // 2, self.y), "RAPPORT DE PROJET", fill=(20, 50, 90), font=self.f_titre)
        self.y += 75
        self.ajouter_paragraphe("Module : Fondamentaux de la sécurité", font=self.f_h1, align_center=True)
        self.y += 20
        self.ajouter_paragraphe(
            "Option B : Simulation d'une attaque pédagogique par dissimulation dans une image JPEG "
            "et démonstration réseau sur deux postes",
            font=self.f_corps,
            align_center=True,
        )
        self.y += 110
        lignes_meta = [
            ("Présenté par", "Touaiti Ahmed Yassine & Werfeli Aymen & Jaouabi Raslene"),
            ("Établissement", "Institut supérieur de gestion de Bizerte (Systèmes d’Information)"),
            ("Année universitaire", "2026 – 2027"),
            ("Encadrant / Enseignant", "Wafa Akkari"),
            ("Date de démonstration (2 PCs)", "11 Décembre 2026"),
        ]
        x1, x2, x3 = self.MARGE_X, self.MARGE_X + 350, self.LARGEUR - self.MARGE_X
        for cle, val in lignes_meta:
            self.draw.rectangle([x1, self.y, x2, self.y + 52], fill=(234, 242, 251), outline=(180, 198, 220), width=2)
            self.draw.rectangle([x2, self.y, x3, self.y + 52], fill=(255, 255, 255), outline=(180, 198, 220), width=2)
            self.draw.text((x1 + 14, self.y + 14), cle, fill=(31, 78, 121), font=self.f_gras)
            self.draw.text((x2 + 14, self.y + 14), val, fill=(30, 41, 59), font=self.f_corps)
            self.y += 52

    def sauvegarder(self, chemin_pdf: Path) -> None:
        total = len(self.pages)
        for idx, page in enumerate(self.pages, start=1):
            if idx == 1:
                continue
            d = ImageDraw.Draw(page)
            pied = f"ISGB · Fondamentaux de la sécurité — Page {idx} / {total}"
            bbox = d.textbbox((0, 0), pied, font=self.f_ital)
            d.text(((self.LARGEUR - (bbox[2] - bbox[0])) // 2, self.HAUTEUR - 65), pied, fill=(100, 116, 139), font=self.f_ital)
        chemin_pdf.parent.mkdir(parents=True, exist_ok=True)
        self.pages[0].save(chemin_pdf, "PDF", resolution=150.0, save_all=True, append_images=self.pages[1:])


def generer_pdf() -> None:
    """Génère le rapport PDF complet avec schéma, code source et imprime-écrans."""
    temp_html = RACINE / "rapport" / "_rapport_temp.html"
    if temp_html.exists():
        temp_html.unlink()

    doc = ConstructeurPagesPDF()
    doc.construire_page_garde()

    # Section 1 & 2
    doc.nouvelle_page()
    doc.ajouter_titre_h1("1. Architecture et scénario d'attaque (Étape a)")
    doc.ajouter_paragraphe(
        "Conformément aux exigences du sujet, cette simulation reproduit le principe d'une attaque par "
        "cheval de Troie dissimulé dans une image tout en garantissant l'intégrité totale des machines : "
        "aucune suppression de données, aucune altération logicielle, aucune persistance et une liste "
        "blanche stricte de 4 actions inoffensives."
    )
    doc.ajouter_image(SCHEMA_PATH, "Figure 1 : Architecture globale de la démonstration entre PC 1 et PC 2.")
    doc.ajouter_titre_h2("Déroulement du scénario")
    for etape in [
        "• Phase 1 — Préparation (PC 1) : Création de photo_piegee.jpg en ajoutant les paramètres réseau (IP, port) encodés en Base64 après le marqueur JPEG de fin d'image (FF D9).",
        "• Phase 2 — Mise en écoute (PC 1) : Démarrage du moniteur réseau (moniteur_serveur.py) sur le port TCP 5555.",
        "• Phase 3 — Déclenchement (PC 2) : Exécution du lanceur de démonstration (simulateur_client.py). L'image s'ouvre normalement dans Windows pendant que le simulateur extrait la configuration après FF D9 et établit la connexion TCP vers PC 1.",
        "• Phase 4 — Preuve et clôture : PC 1 récupère les métadonnées non sensibles (INFO), affiche une alerte pédagogique sur PC 2 (ALERTE), puis ferme proprement la session (QUITTER).",
    ]:
        doc.ajouter_paragraphe(etape)

    doc.ajouter_titre_h1("2. Technique d'attache à une image JPEG (Étape c)")
    doc.ajouter_paragraphe(
        "Le format JPEG se termine obligatoirement par la séquence d'octets FF D9 (End Of Image). "
        "Les visionneuses d'images s'arrêtent à ce marqueur et ignorent les données situées au-delà. "
        "Le script attacher_image.py exploite cette propriété pour joindre un bloc JSON encodé en Base64 "
        "sans altérer l'affichage visuel de la photo. Sur l'image de test (800x480 px), l'image originale "
        "pèse 32 401 octets et l'image générée 32 639 octets (+238 octets après FF D9)."
    )

    # Section 3 : Code source
    doc.nouvelle_page()
    doc.ajouter_titre_h1("3. Code source développé (Étape b)")
    doc.ajouter_bloc_code("3.1. Script d'attache à l'image : src/attacher_image.py", (RACINE / "src" / "attacher_image.py").read_text(encoding="utf-8"))
    doc.ajouter_bloc_code("3.2. Moniteur de contrôle PC 1 : src/moniteur_serveur.py", (RACINE / "src" / "moniteur_serveur.py").read_text(encoding="utf-8"))
    doc.ajouter_bloc_code("3.3. Simulateur client PC 2 : src/simulateur_client.py", (RACINE / "src" / "simulateur_client.py").read_text(encoding="utf-8"))

    # Section 4 : Deploiement & Imprime-ecrans
    doc.nouvelle_page()
    doc.ajouter_titre_h1("4. Déploiement sur 2 PCs et Imprime-écrans (Étapes d, e, f)")
    doc.ajouter_paragraphe(
        "La démonstration a été déployée avec succès le 11 décembre 2026 sur deux ordinateurs reliés au même "
        "réseau local Wi-Fi (PC 1 : 192.168.1.218 sur port TCP 5555 ; PC 2 : 192.168.1.200 / machine DESKTOP-4668MVH). "
        "Les quatre actions pédagogiques (INFO, ALERTE, PING, QUITTER) ont été exécutées sans aucune altération du poste cible."
    )
    doc.ajouter_bloc_code(
        "Trace d'exécution observée (11 Décembre 2026)",
        "[2026-12-11 14:24:32] Écoute sur 0.0.0.0:5555 — En attente du PC 2...\n"
        "[2026-12-11 14:30:45] Connexion établie depuis PC 2 : 192.168.1.200:12735\n"
        "[2026-12-11 14:31:17] Réponse INFO : nom_machine=DESKTOP-4668MVH, systeme=Windows 10, utilisateur=Asus\n"
        "[2026-12-11 14:31:29] Réponse ALERTE : Fenêtre graphique d'alerte affichée et validée sur PC 2.\n"
        "[2026-12-11 14:31:34] Réponse PING : PONG — Client de démonstration actif.\n"
        "[2026-12-11 14:31:40] Fermeture : Déconnexion propre effectuée.",
    )

    captures_dir = RACINE / "assets" / "captures"
    liste_captures = [
        ("Imprime-écran 1", "Figure 2a : Exécution de 'python src/attacher_image.py --inspecter' (238 octets après FF D9).", captures_dir / "capture_1_inspecter_image.png"),
        ("Imprime-écran 2", "Figure 2b : Ouverture normale de 'photo_piegee.jpg' (800x480 px, 31.9 KB) sur PC 2.", captures_dir / "capture_2_photo_pc2.jpg"),
        ("Imprime-écran 3a", "Figure 3a : Console de PC 1 (192.168.1.218) montrant la connexion de PC 2 et la réponse INFO.", captures_dir / "capture_3a_pc1_connexion_info.jpg"),
        ("Imprime-écran 3b", "Figure 3b : Console de PC 1 montrant l'envoi de ALERTE et la fermeture par QUITTER.", captures_dir / "capture_3b_pc1_alerte_quitter.jpg"),
        ("Imprime-écran 4", "Figure 4 : Fenêtre graphique d'alerte pédagogique affichée sur le poste cible.", captures_dir / "capture_4_alerte_popup.png"),
        ("Imprime-écran 5", "Figure 5 : Journal de session 'logs/session_demo.log' de la démonstration sur 2 PCs.", captures_dir / "capture_5_journal_log.jpg"),
    ]
    for titre_cap, legende_cap, img_path in liste_captures:
        if img_path.exists():
            doc.ajouter_titre_h2(titre_cap)
            doc.ajouter_image(img_path, legende_cap)

    # Section 5 : Contre-mesures
    doc.ajouter_titre_h1("5. Contre-mesures et moyens de défense")
    for d in [
        "• Content Disarm & Reconstruction (CDR) : Ré-encoder systématiquement les images reçues par messagerie afin de supprimer toute donnée ajoutée après le marqueur FF D9.",
        "• Filtrage réseau sortant (Egress Filtering) : Contrôler et restreindre les connexions TCP sortantes vers des ports inhabituels depuis les postes utilisateurs.",
        "• Sensibilisation et affichage des extensions : Former les utilisateurs à ne pas exécuter de scripts ou raccourcis déguisés en pièces jointes.",
        "• Principe du moindre privilège et surveillance EDR : Détecter les processus légitimes ou scripts lançant des connexions réseau inattendues.",
    ]:
        doc.ajouter_paragraphe(d)

    doc.sauvegarder(PDF_PATH)
    print(f"[OK] Rapport PDF généré : {PDF_PATH} ({len(doc.pages)} pages)")


if __name__ == "__main__":
    generer_schema()
    generer_docx()
    generer_pdf()
