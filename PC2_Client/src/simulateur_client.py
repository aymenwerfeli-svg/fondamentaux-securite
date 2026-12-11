"""
simulateur_client.py — Simulateur de poste cible bénin (PC 2)
-------------------------------------------------------------
Ce script simule l'ouverture d'une image contenant des paramètres de
démonstration cachés après le marqueur de fin JPEG (FF D9) :
  1. Il ouvre l'image légitime avec la visionneuse par défaut.
  2. Il extrait uniquement la configuration JSON (host, port, id_demo).
  3. Il se connecte au moniteur (PC 1) et n'accepte qu'une liste blanche
     stricte de 4 actions inoffensives (PING, INFO, ALERTE, QUITTER).

Aucune commande système n'est exécutée, aucun fichier n'est modifié ou supprimé.
"""

import argparse
import base64
import datetime
import getpass
import json
import os
import platform
import socket
import sys
from pathlib import Path

MARQUEUR_DEBUT = b"===DEMO_CONFIG_START==="
MARQUEUR_FIN = b"===DEMO_CONFIG_END==="


def extraire_config_image(chemin_image: Path) -> dict | None:
    """Lit les métadonnées JSON encodées en Base64 situées après le marqueur JPEG."""
    contenu = chemin_image.read_bytes()
    idx_debut = contenu.find(MARQUEUR_DEBUT)
    idx_fin = contenu.find(MARQUEUR_FIN)
    if idx_debut == -1 or idx_fin == -1 or idx_fin <= idx_debut:
        return None

    bloc_b64 = contenu[idx_debut + len(MARQUEUR_DEBUT) : idx_fin].strip()
    donnees_json = base64.b64decode(bloc_b64).decode("utf-8")
    config = json.loads(donnees_json)
    if not isinstance(config, dict):
        raise ValueError("La configuration extraite n'est pas un objet JSON valide.")
    return config


def ouvrir_image_visuellement(chemin_image: Path) -> None:
    """Ouvre l'image avec l'application par défaut sous Windows (mode non bloquant)."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(chemin_image))  # noqa: S606 - ouverture d'image locale pour démo
        else:
            print(f"[INFO] Ouverture simulée de l'image : {chemin_image}")
    except OSError as exc:
        print(f"[INFO] Impossible d'ouvrir la visionneuse ({exc}), poursuite de la démo.")


def afficher_alerte_visuelle(texte: str, sans_gui: bool = False) -> str:
    """Affiche une fenêtre d'information inoffensive (ou un message console si sans_gui)."""
    if sans_gui:
        print(f"\n[ALERTE PÉDAGOGIQUE PC 2]\n{texte}\n")
        return "Alerte affichée en mode console."

    try:
        import tkinter as tk
        from tkinter import messagebox

        racine = tk.Tk()
        racine.withdraw()
        racine.attributes("-topmost", True)
        messagebox.showinfo("Fondamentaux de la sécurité — Simulation", texte)
        racine.destroy()
        return "Fenêtre graphique d'alerte affichée et validée sur PC 2."
    except Exception as exc:
        print(f"\n[ALERTE PÉDAGOGIQUE PC 2 - fallback console ({exc})]\n{texte}\n")
        return "Alerte affichée en console (interface graphique indisponible)."


def collecter_infos_demo(id_demo: str) -> dict:
    """Collecte uniquement des métadonnées non sensibles pour la preuve de connexion."""
    return {
        "id_demo": id_demo,
        "nom_machine": socket.gethostname(),
        "systeme": f"{platform.system()} {platform.release()}",
        "utilisateur": getpass.getuser(),
        "heure_locale": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "integrite": "Aucun fichier modifié, aucune donnée supprimée.",
    }


def traiter_action(requete: dict, id_demo: str, sans_gui: bool) -> tuple[dict, bool]:
    """Applique la liste blanche stricte des actions autorisées."""
    action = str(requete.get("action", "")).upper()
    texte = str(requete.get("texte", ""))

    if action == "PING":
        return {"status": "ok", "message": "PONG — Client de démonstration actif."}, True

    if action == "INFO":
        return {"status": "ok", "donnees": collecter_infos_demo(id_demo)}, True

    if action == "ALERTE":
        msg = texte or "Simulation pédagogique réussie — Aucun dommage."
        detail = afficher_alerte_visuelle(msg, sans_gui=sans_gui)
        return {"status": "ok", "message": detail}, True

    if action == "QUITTER":
        return {"status": "ok", "message": "Déconnexion propre effectuée."}, False

    return {
        "status": "refuse",
        "message": f"Action '{action}' bloquée : hors liste blanche pédagogique.",
    }, True


def executer_client(host: str, port: int, id_demo: str, sans_gui: bool = False) -> None:
    """Établit la connexion vers PC 1 et attend les actions de démonstration."""
    print(f"[PC 2] Connexion au moniteur pédagogique {host}:{port}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
        cli.settimeout(10.0)
        cli.connect((host, port))
        cli.settimeout(None)
        print("[PC 2] Connecté à PC 1. En attente des actions de démonstration...")

        tampon = b""
        continuer = True
        while continuer:
            morceau = cli.recv(4096)
            if not morceau:
                break
            tampon += morceau
            while b"\n" in tampon:
                ligne, tampon = tampon.split(b"\n", 1)
                if not ligne.strip():
                    continue
                requete = json.loads(ligne.decode("utf-8"))
                reponse, continuer = traiter_action(requete, id_demo, sans_gui)
                cli.sendall((json.dumps(reponse, ensure_ascii=False) + "\n").encode("utf-8"))
                if not continuer:
                    break

    print("[PC 2] Fin propre de la simulation.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulateur client bénin (PC 2)")
    parser.add_argument(
        "--image",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "dist" / "photo_piegee.jpg",
        help="Chemin de l'image contenant la configuration de démonstration",
    )
    parser.add_argument("--host", default=None, help="Surcharge manuelle de l'IP du PC 1")
    parser.add_argument("--port", type=int, default=None, help="Surcharge manuelle du port TCP")
    parser.add_argument(
        "--sans-ouverture-image",
        action="store_true",
        help="Ne lance pas la visionneuse d'images (utile pour test automatisé)",
    )
    parser.add_argument(
        "--sans-gui",
        action="store_true",
        help="Affiche l'alerte dans le terminal au lieu d'une fenêtre Tkinter",
    )
    args = parser.parse_args()

    host = args.host
    port = args.port
    id_demo = "DEMO-SECURITE"

    if args.image.exists():
        if not args.sans_ouverture_image:
            ouvrir_image_visuellement(args.image)
        config = extraire_config_image(args.image)
        if config:
            host = host or str(config.get("host", "127.0.0.1"))
            port = port or int(config.get("port", 5555))
            id_demo = str(config.get("id_demo", id_demo))
            print(f"[PC 2] Configuration extraite de l'image '{args.image.name}' -> {host}:{port}")
        else:
            print(f"[PC 2] Aucune configuration cachée dans '{args.image.name}'.")
    else:
        print(f"[PC 2] Image '{args.image}' introuvable, utilisation des paramètres directs.")

    host = host or "127.0.0.1"
    port = port or 5555

    try:
        executer_client(host, port, id_demo, sans_gui=args.sans_gui)
        return 0
    except ConnectionRefusedError:
        print(f"[ERREUR] Impossible de joindre PC 1 ({host}:{port}). Vérifiez que moniteur_serveur.py tourne.")
        return 1
    except OSError as exc:
        print(f"[ERREUR] Erreur réseau : {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
