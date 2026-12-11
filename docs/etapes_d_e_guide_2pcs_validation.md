# Étapes d & e — Mise en place sur 2 PCs et Validation en présentiel

---

## 1. Prérequis matériels et réseau (Étape d)

- **2 ordinateurs Windows** (PC 1 = Poste de contrôle / Attaquant simulé, PC 2 = Poste cible / Victime simulée) avec **Python 3.10+** et **Pillow** (`pip install pillow`) installés.
- **Même réseau local** :
  - *Conseil pour la salle de cours :* Utilisez un **partage de connexion Wi-Fi d'un smartphone** pour relier PC 1 et PC 2. Les réseaux Wi-Fi universitaires bloquent souvent les communications directes entre deux étudiants (*AP / Client Isolation*).

---

## 2. Préparation pas à pas avant la présentation

### Sur le PC 1 (Poste de contrôle)
1. Copiez le dossier `Fondamentaux de la sécurité` sur PC 1.
2. Ouvrez un terminal PowerShell dans le dossier et lancez le serveur pour voir votre IP locale :
   ```powershell
   python src\moniteur_serveur.py --port 5555
   ```
   Notez l'adresse IP affichée (exemple : `192.168.43.10`).
3. **Autoriser temporairement le port TCP 5555 dans le pare-feu Windows (PC 1 uniquement)** :
   - Si Windows affiche une fenêtre *"Pare-feu Windows Defender"*, cochez les deux cases et cliquez sur **Autoriser l'accès**.
   - Ou en PowerShell (Administrateur) :
     ```powershell
     New-NetFirewallRule -DisplayName "Demo_Securite_5555" -Direction Inbound -Protocol TCP -LocalPort 5555 -Action Allow
     ```
     *(Après la validation en présentiel, supprimez cette règle avec : `Remove-NetFirewallRule -DisplayName "Demo_Securite_5555"`)*
4. Dans un second terminal sur PC 1, préparez l'image avec l'IP réelle de PC 1 :
   ```powershell
   python src\attacher_image.py --host 192.168.43.10 --port 5555 --id-demo GROUPE-SECU-01
   ```
5. Vérifiez l'injection technique :
   ```powershell
   python src\attacher_image.py --inspecter
   ```

### Sur le PC 2 (Poste cible simulé)
1. Copiez le dossier complet (avec le nouveau fichier `dist\photo_piegee.jpg` généré à l'étape précédente) sur PC 2 via clé USB ou réseau.
2. Vérifiez que l'image `dist\photo_piegee.jpg` s'ouvre normalement dans l'application **Photos** de Windows (double-clic).

---

## 3. Déroulé de la validation en présentiel (Étape e — ~3 minutes)

1. **Montrer l'architecture et le code (30 s)** : Présenter brièvement les fichiers `attacher_image.py`, `moniteur_serveur.py` et `simulateur_client.py` en soulignant le caractère **100 % non destructif** (liste blanche de 4 actions uniquement).
2. **Montrer l'étape c sur PC 1 (30 s)** : Exécuter `python src\attacher_image.py --inspecter` pour montrer à l'enseignant les 234 octets cachés après le marqueur `FF D9`, puis ouvrir `dist\photo_piegee.jpg` pour prouver qu'elle reste une image valide.
3. **Démarrer l'écoute sur PC 1 (15 s)** : Double-cliquer sur `lancer_pc1_serveur.bat` (ou `python src\moniteur_serveur.py`).
4. **Exécuter le scénario sur PC 2 (30 s)** : Double-cliquer sur `lancer_pc2_client.bat`.
   - L'image `photo_piegee.jpg` s'ouvre à l'écran de PC 2.
   - Simultanément, sur PC 1, le message `Connexion établie depuis PC 2` s'affiche.
5. **Preuve d'interaction (45 s)** :
   - Sur PC 1, taper `1` (`INFO`) → afficher les métadonnées de session de PC 2.
   - Sur PC 1, taper `2` (`ALERTE`) → une fenêtre graphique apparaît immédiatement sur l'écran de PC 2.
   - Sur PC 1, taper `4` (`QUITTER`) → fermeture propre sans aucune trace résiduelle.

---

## 4. Liste des 5 imprime-écrans à capturer pour le rapport (Étape f)

1. **Capture 1** : Exécution de `attacher_image.py` et `--inspecter` montrant l'ajout après `FF D9`.
2. **Capture 2** : Ouverture normale de `dist\photo_piegee.jpg` dans la visionneuse Windows (preuve visuelle).
3. **Capture 3** : Console de **PC 1** affichant la connexion reçue de **PC 2** et le résultat de la commande `INFO`.
4. **Capture 4** : Écran de **PC 2** affichant la fenêtre graphique d'alerte pédagogique déclenchée par **PC 1**.
5. **Capture 5** : Contenu du fichier `logs\session_demo.log` généré sur PC 1 après la fermeture propre (`QUITTER`).
