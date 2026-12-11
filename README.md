# Fondamentaux de la sécurité — Simulation pédagogique (Option B)

**Établissement :** Institut Supérieur de Gestion de Bizerte (ISGB) — Systèmes d’Information  
**Année universitaire :** 2026 – 2027  
**Encadrant / Enseignant :** Wafa Akkari  
**Réalisé par :** Touaiti Ahmed Yassine · Werfeli Aymen · Jaouabi Raslene  

---

## Cadre éthique

Ce projet simule le principe d'une attaque de type Cheval de Troie avec dissimulation de paramètres dans une image JPEG, dans un cadre **strictement académique et non destructif** :
- Aucune suppression ou altération de fichiers,
- Aucune modification du système ou des logiciels,
- Aucune persistance,
- Liste blanche stricte de 4 actions inoffensives (`PING`, `INFO`, `ALERTE`, `QUITTER`).

---

## Structure du projet

- `docs/` : Spécification de l'architecture et guide de mise en place sur 2 PCs ([etape_a_architecture_scenario.md](docs/etape_a_architecture_scenario.md), [etapes_d_e_guide_2pcs_validation.md](docs/etapes_d_e_guide_2pcs_validation.md))
- `src/` :
  - `attacher_image.py` : Attache les paramètres JSON (Base64) après le marqueur JPEG `FF D9` sans altérer l'image
  - `moniteur_serveur.py` : Moniteur de démonstration sur **PC 1** (TCP port `5555`)
  - `simulateur_client.py` : Simulateur bénin sur **PC 2** (ouverture visuelle de l'image + liste blanche)
  - `generer_rapport.py` : Génère automatiquement le schéma PNG, le rapport Word (`.docx`) et le rapport PDF (`.pdf`)
- `PC2_Client/` : Dossier autonome prêt à copier sur **PC 2**
- `assets/` : Image source, schéma d'architecture et captures d'écran de validation
- `rapport/` : Rapport final (`Rapport_Simulation_Attaque.pdf` et `Rapport_Simulation_Attaque.docx`)
- `tests/` : Tests unitaires et d'intégration (`python -m unittest discover -s tests -v`)

---

## Lancement rapide (2 PCs)

1. Sur **PC 1**, connaître son IP Wi-Fi (`ipconfig`) et préparer l'image :
   ```cmd
   python src\attacher_image.py --host <IP_PC1> --port 5555 --sortie PC2_Client\dist\photo_piegee.jpg
   ```
2. Sur **PC 1**, démarrer le moniteur :
   ```cmd
   python src\moniteur_serveur.py --port 5555
   ```
3. Sur **PC 2**, copier le dossier `PC2_Client/` et lancer `lancer_pc2_client.bat`.
