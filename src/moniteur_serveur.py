"""
moniteur_serveur.py — Poste de contrôle pédagogique (PC 1)
---------------------------------------------------------
Ce script s'exécute sur le PC 1 lors de la démonstration sur 2 machines.
Il écoute les connexions TCP de démonstration sur le réseau local et permet
d'envoyer uniquement des actions visuelles et inoffensives (liste blanche).
"""

import argparse
import datetime
import json
import os
import socket
import sys
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE = LOG_DIR / "session_demo.log"


def obtenir_ips_locales() -> list[str]:
    """Retourne les adresses IPv4 locales probables de cette machine."""
    ips = set()
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127."):
                ips.add(ip)
    except OSError:
        pass

    # Astuce fiable pour trouver l'IP de l'interface par défaut sans trafic réel
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ips.add(s.getsockname()[0])
    except OSError:
        pass

    return sorted(ips) if ips else ["127.0.0.1"]


def journaliser(message: str) -> None:
    """Affiche un message horodaté et l'enregistre dans le fichier de log."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    horodatage = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ligne = f"[{horodatage}] {message}"
    print(ligne)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(ligne + "\n")


def envoyer_action(conn: socket.socket, action: str, texte: str = "") -> dict:
    """Envoie une action JSON délimitée par un saut de ligne et lit la réponse."""
    requete = json.dumps({"action": action, "texte": texte}, ensure_ascii=False) + "\n"
    conn.sendall(requete.encode("utf-8"))

    tampon = b""
    while not tampon.endswith(b"\n"):
        morceau = conn.recv(4096)
        if not morceau:
            raise ConnectionResetError("Connexion fermée par le poste client.")
        tampon += morceau

    return json.loads(tampon.decode("utf-8").strip())


def afficher_menu() -> None:
    """Affiche le menu des actions pédagogiques autorisées."""
    print("\n" + "=" * 60)
    print("  CONSOLE DE DÉMONSTRATION PÉDAGOGIQUE (PC 1)")
    print("=" * 60)
    print("  [1] INFO    -> Afficher les infos de session du PC 2")
    print("  [2] ALERTE  -> Afficher la fenêtre de preuve sur PC 2")
    print("  [3] PING    -> Vérifier que la connexion est active")
    print("  [4] QUITTER -> Fermer proprement la démonstration")
    print("=" * 60)


def executer_serveur(host: str, port: int, auto_demo: bool = False) -> None:
    """Démarre le serveur TCP et gère une session de démonstration."""
    ips = obtenir_ips_locales()
    journaliser("=== Démarrage du moniteur pédagogique (PC 1) ===")
    journaliser(f"Adresses IP locales détectées : {', '.join(ips)}")
    journaliser(f"Écoute sur {host}:{port} — En attente du PC 2...")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((host, port))
        srv.listen(1)

        conn, addr = srv.accept()
        with conn:
            journaliser(f"Connexion établie depuis PC 2 : {addr[0]}:{addr[1]}")

            if auto_demo:
                for action, texte in [
                    ("PING", ""),
                    ("INFO", ""),
                    ("ALERTE", "Simulation pédagogique validée sur PC 2 (aucun dommage)."),
                    ("QUITTER", ""),
                ]:
                    reponse = envoyer_action(conn, action, texte)
                    journaliser(f"Commande {action} -> Réponse : {json.dumps(reponse, ensure_ascii=False)}")
                return

            while True:
                afficher_menu()
                try:
                    choix = input("Votre choix (1-4 ou nom d'action) : ").strip()
                except EOFError:
                    choix = "4"

                if choix in ("1", "INFO", "info"):
                    rep = envoyer_action(conn, "INFO")
                    journaliser(f"Réponse INFO : {json.dumps(rep, indent=2, ensure_ascii=False)}")
                elif choix in ("2", "ALERTE", "alerte") or choix.lower().startswith("alerte "):
                    msg = choix[7:].strip() if choix.lower().startswith("alerte ") else ""
                    if not msg:
                        msg = (
                            "Simulation pédagogique réussie !\n"
                            "Cette démonstration prouve l'ouverture de la pièce jointe.\n"
                            "Aucune donnée ni logiciel n'a été altéré."
                        )
                    print("[PC 1] Envoi de l'alerte à PC 2 (cliquez OK sur la fenêtre de PC 2)...")
                    rep = envoyer_action(conn, "ALERTE", msg)
                    journaliser(f"Réponse ALERTE : {rep.get('message', rep)}")
                elif choix in ("3", "PING", "ping"):
                    rep = envoyer_action(conn, "PING")
                    journaliser(f"Réponse PING : {rep.get('message', rep)}")
                elif choix in ("4", "QUITTER", "quitter", "exit"):
                    rep = envoyer_action(conn, "QUITTER")
                    journaliser(f"Fermeture : {rep.get('message', rep)}")
                    break
                else:
                    print("Choix invalide. Utilisez 1, 2, 3 ou 4.")

    journaliser("=== Fin de la session de démonstration ===")


def main() -> int:
    parser = argparse.ArgumentParser(description="Moniteur pédagogique (PC 1)")
    parser.add_argument("--host", default="0.0.0.0", help="Adresse d'écoute (défaut: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=5555, help="Port TCP d'écoute (défaut: 5555)")
    parser.add_argument(
        "--auto-demo",
        action="store_true",
        help="Exécute automatiquement PING, INFO, ALERTE puis QUITTER (pour test automatisé).",
    )
    args = parser.parse_args()

    try:
        executer_serveur(args.host, args.port, auto_demo=args.auto_demo)
        return 0
    except KeyboardInterrupt:
        journaliser("Arrêt manuel par l'utilisateur.")
        return 0
    except OSError as exc:
        journaliser(f"Erreur réseau : {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
