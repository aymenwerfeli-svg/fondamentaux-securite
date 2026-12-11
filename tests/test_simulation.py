"""Tests automatisés pour vérifier la sécurité (liste blanche) et le bon fonctionnement."""

import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
import unittest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

import attacher_image
import simulateur_client


class TestSimulationPedagogique(unittest.TestCase):
    def test_liste_blanche_bloque_action_non_autorisee(self):
        rep, continuer = simulateur_client.traiter_action(
            {"action": "SUPPRIMER_FICHIERS", "texte": "test"},
            id_demo="TEST",
            sans_gui=True,
        )
        self.assertEqual(rep["status"], "refuse")
        self.assertTrue(continuer)

    def test_actions_autorisees(self):
        rep_ping, cont_ping = simulateur_client.traiter_action(
            {"action": "PING"}, id_demo="TEST", sans_gui=True
        )
        self.assertEqual(rep_ping["status"], "ok")
        self.assertTrue(cont_ping)

        rep_info, cont_info = simulateur_client.traiter_action(
            {"action": "INFO"}, id_demo="TEST-ID", sans_gui=True
        )
        self.assertEqual(rep_info["status"], "ok")
        self.assertEqual(rep_info["donnees"]["id_demo"], "TEST-ID")
        self.assertTrue(cont_info)

        rep_alerte, cont_alerte = simulateur_client.traiter_action(
            {"action": "ALERTE", "texte": "Message test"}, id_demo="TEST", sans_gui=True
        )
        self.assertEqual(rep_alerte["status"], "ok")
        self.assertTrue(cont_alerte)

        rep_quit, cont_quit = simulateur_client.traiter_action(
            {"action": "QUITTER"}, id_demo="TEST", sans_gui=True
        )
        self.assertEqual(rep_quit["status"], "ok")
        self.assertFalse(cont_quit)

    def test_attache_et_extraction_image(self):
        sortie = RACINE / "dist" / "test_unitaire_image.jpg"
        try:
            attacher_image.attacher_config(
                attacher_image.IMAGE_DEFAUT,
                sortie,
                host="127.0.0.1",
                port=5599,
                id_demo="UNIT-01",
            )
            cfg = simulateur_client.extraire_config_image(sortie)
            self.assertIsNotNone(cfg)
            self.assertEqual(cfg["host"], "127.0.0.1")
            self.assertEqual(cfg["port"], 5599)
            self.assertEqual(cfg["id_demo"], "UNIT-01")
        finally:
            if sortie.exists():
                sortie.unlink()

    def test_bout_en_bout_reseau_local(self):
        # Trouve un port libre
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            port_libre = s.getsockname()[1]

        srv_proc = subprocess.Popen(
            [
                sys.executable,
                str(RACINE / "src" / "moniteur_serveur.py"),
                "--host",
                "127.0.0.1",
                "--port",
                str(port_libre),
                "--auto-demo",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            time.sleep(0.7)
            cli_proc = subprocess.run(
                [
                    sys.executable,
                    str(RACINE / "src" / "simulateur_client.py"),
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(port_libre),
                    "--sans-ouverture-image",
                    "--sans-gui",
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            srv_out, srv_err = srv_proc.communicate(timeout=10)
            self.assertEqual(cli_proc.returncode, 0, msg=cli_proc.stderr)
            self.assertEqual(srv_proc.returncode, 0, msg=srv_err)
            self.assertIn("Connexion établie depuis PC 2", srv_out)
            self.assertIn("Commande INFO", srv_out)
            self.assertIn("Commande ALERTE", srv_out)
            self.assertIn("Fin propre de la simulation", cli_proc.stdout)
        finally:
            if srv_proc.poll() is None:
                srv_proc.kill()


if __name__ == "__main__":
    unittest.main(verbosity=2)
