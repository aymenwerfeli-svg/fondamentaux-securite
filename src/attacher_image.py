"""
attacher_image.py — Outil d'attache de configuration dans une image JPEG (Étape c)
-----------------------------------------------------------------------------------
Ce script :
  1. Crée une image JPEG de démonstration si aucune image source n'est fournie.
  2. Vérifie que l'image source contient bien le marqueur de fin JPEG (FF D9).
  3. Attache les paramètres de simulation (JSON encodé en Base64) APRÈS le marqueur FF D9.
  4. Vérifie avec Pillow que l'image résultante reste 100 % valide et ouvrable.
  5. Permet d'inspecter l'image générée (--inspecter) pour la démonstration technique.
"""

import argparse
import base64
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

MARQUEUR_DEBUT = b"===DEMO_CONFIG_START==="
MARQUEUR_FIN = b"===DEMO_CONFIG_END==="
JPEG_EOI = b"\xff\xd9"

RACINE = Path(__file__).resolve().parent.parent
IMAGE_DEFAUT = RACINE / "assets" / "photo_originale.jpg"
SORTIE_DEFAUT = RACINE / "dist" / "photo_piegee.jpg"


def creer_image_exemple(chemin: Path) -> None:
    """Génère une image JPEG propre de démonstration avec Pillow."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    largeur, hauteur = 800, 480
    img = Image.new("RGB", (largeur, hauteur), color=(24, 54, 96))
    dessin = ImageDraw.Draw(img)

    # Dégradé simple horizontal et cadre visuel
    for y in range(hauteur):
        teinte = int(35 + (y / hauteur) * 70)
        dessin.line([(0, y), (largeur, y)], fill=(20, teinte, 110))

    dessin.rectangle([40, 40, largeur - 40, hauteur - 40], outline=(230, 240, 255), width=4)
    dessin.text((70, 120), "SOUVENIR DE CONFÉRENCE 2026", fill=(255, 255, 255))
    dessin.text((70, 175), "Document visuel légitime - Module Fondamentaux de la sécurité", fill=(200, 225, 255))
    dessin.text((70, 230), "Cette image reste 100% ouvrable dans toute visionneuse.", fill=(180, 255, 200))
    dessin.text((70, 285), "Démonstration pédagogique : données attachées après FF D9.", fill=(255, 230, 160))

    img.save(chemin, format="JPEG", quality=92)
    print(f"[OK] Image de démonstration créée : {chemin}")


def attacher_config(
    image_source: Path,
    image_sortie: Path,
    host: str,
    port: int,
    id_demo: str,
) -> None:
    """Attache la configuration JSON encodée en Base64 après le marqueur FF D9."""
    if not image_source.exists():
        creer_image_exemple(image_source)

    octets_img = image_source.read_bytes()
    pos_eoi = octets_img.rfind(JPEG_EOI)
    if pos_eoi == -1:
        raise ValueError(f"Le fichier '{image_source}' ne contient pas de marqueur JPEG FF D9.")

    # On garde uniquement les octets jusqu'au marqueur FF D9 inclus
    jpeg_propre = octets_img[: pos_eoi + len(JPEG_EOI)]

    config = {
        "mode": "simulation_pedagogique",
        "host": host,
        "port": port,
        "id_demo": id_demo,
        "ethique": "inoffensif_sans_alteration",
    }
    bloc_b64 = base64.b64encode(json.dumps(config, ensure_ascii=False).encode("utf-8"))

    image_sortie.parent.mkdir(parents=True, exist_ok=True)
    contenu_final = jpeg_propre + b"\n" + MARQUEUR_DEBUT + bloc_b64 + MARQUEUR_FIN + b"\n"
    image_sortie.write_bytes(contenu_final)

    # Vérification de l'intégrité visuelle de l'image JPEG générée
    with Image.open(image_sortie) as verif:
        verif.verify()
    with Image.open(image_sortie) as info:
        dimensions = info.size
        format_img = info.format

    print("=" * 60)
    print("  ATTACHE À L'IMAGE RÉUSSIE (ÉTAPE c)")
    print("=" * 60)
    print(f"  Image source        : {image_source} ({len(jpeg_propre)} octets)")
    print(f"  Image générée       : {image_sortie} ({len(contenu_final)} octets)")
    print(f"  Surcoût ajouté      : {len(contenu_final) - len(jpeg_propre)} octets après FF D9")
    print(f"  Validité JPEG       : OK ({format_img}, {dimensions[0]}x{dimensions[1]} px)")
    print(f"  Cible configurée    : {host}:{port} (ID: {id_demo})")
    print("=" * 60)


def inspecter_image(chemin: Path) -> None:
    """Affiche une analyse technique de l'image (avant/après marqueur FF D9)."""
    if not chemin.exists():
        raise FileNotFoundError(f"Image introuvable : {chemin}")

    contenu = chemin.read_bytes()
    pos_eoi = contenu.rfind(JPEG_EOI)
    print(f"\n[INSPECTION] Fichier : {chemin}")
    print(f"  Taille totale          : {len(contenu)} octets")
    print(f"  Position marqueur FFD9 : {pos_eoi} (fin officielle de l'image à {pos_eoi + 2})")
    print(f"  Octets après FF D9     : {len(contenu) - (pos_eoi + 2)} octets")

    idx_debut = contenu.find(MARQUEUR_DEBUT)
    idx_fin = contenu.find(MARQUEUR_FIN)
    if idx_debut != -1 and idx_fin != -1:
        b64 = contenu[idx_debut + len(MARQUEUR_DEBUT) : idx_fin].strip()
        decode = base64.b64decode(b64).decode("utf-8")
        print(f"  Bloc Base64 détecté    : {b64.decode('ascii')}")
        print(f"  Contenu JSON décodé    : {decode}")
    else:
        print("  Aucun bloc de démonstration détecté après FF D9.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Attache une config de démo à une image JPEG.")
    parser.add_argument("--source", type=Path, default=IMAGE_DEFAUT, help="Image JPEG source")
    parser.add_argument("--sortie", type=Path, default=SORTIE_DEFAUT, help="Image JPEG générée")
    parser.add_argument("--host", default="127.0.0.1", help="Adresse IP du PC 1 (défaut: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=5555, help="Port TCP du PC 1 (défaut: 5555)")
    parser.add_argument("--id-demo", default="GROUPE-SECU-01", help="Identifiant de démonstration")
    parser.add_argument(
        "--inspecter",
        action="store_true",
        help="Inspecte l'image générée pour montrer les données après FF D9",
    )
    args = parser.parse_args()

    try:
        if args.inspecter:
            inspecter_image(args.sortie)
        else:
            attacher_config(args.source, args.sortie, args.host, args.port, args.id_demo)
        return 0
    except Exception as exc:
        print(f"[ERREUR] {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
