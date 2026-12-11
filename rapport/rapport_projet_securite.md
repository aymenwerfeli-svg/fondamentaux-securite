# Rapport de Projet — Fondamentaux de la Sécurité

**Sujet (Option B) :** Simulation d'une attaque pédagogique inoffensive par dissimulation de paramètres dans une image JPEG et communication réseau sur 2 PCs.  
**Présenté par :** Touaiti Ahmed Yassine & Werfeli Aymen & Jaouabi Raslene  
**Filière / Établissement :** Systèmes d’Information · Institut supérieur de gestion de Bizerte  
**Encadrant / Enseignant :** Wafa Akkari  
**Année universitaire :** 2026 – 2027  
**Date de démonstration (2 PCs) :** 11 Décembre 2026

---

## 1. Engagement éthique et cadre de la simulation

Conformément aux consignes du module, cette simulation est **strictement bénigne et non destructive** :
- Aucune suppression ou chiffrement de fichiers,
- Aucune modification du système d'exploitation, du registre ou des applications,
- Aucune persistance après fermeture,
- Aucune exécution arbitraire de commandes système (liste blanche stricte limitée à `PING`, `INFO`, `ALERTE`, `QUITTER`).

---

## 2. Architecture et scénario d'attaque (Étape a)

Voir le schéma généré : `assets/schema_architecture.png` et la spécification complète dans [etape_a_architecture_scenario.md](file:///c:/Users/yassi/OneDrive/Desktop/Fondamentaux%20de%20la%20s%C3%A9curit%C3%A9/docs/etape_a_architecture_scenario.md).

1. **Phase 1 — Préparation (PC 1)** : Injection des métadonnées réseau (`host`, `port`, `id_demo`) encodées en Base64 après le marqueur JPEG de fin d'image (`FF D9`) dans `photo_piegee.jpg`.
2. **Phase 2 — Mise en écoute (PC 1)** : Lancement de `moniteur_serveur.py` sur le port TCP `5555`.
3. **Phase 3 — Déclenchement (PC 2)** : Exécution de `simulateur_client.py` sur l'image `photo_piegee.jpg` : la photo s'ouvre normalement dans Windows tandis que le simulateur extrait la configuration après `FF D9` et initie une connexion TCP vers PC 1.
4. **Phase 4 — Preuve visuelle & arrêt** : PC 1 interroge PC 2 (`INFO`) et déclenche une fenêtre d'alerte pédagogique (`ALERTE`), puis clôture la session (`QUITTER`).

---

## 3. Code développé (Étape b)

Les trois modules Python développés sont situés dans `src/` :
- `src/attacher_image.py` — Génération de l'image, injection après `FF D9`, validation Pillow et inspection technique.
- `src/moniteur_serveur.py` — Console de contrôle sur PC 1 avec détection d'IP locale et journalisation (`logs/session_demo.log`).
- `src/simulateur_client.py` — Simulateur cible bénin sur PC 2 appliquant une liste blanche stricte.

*(Le code source complet est intégré automatiquement dans le document Word `rapport/Rapport_Simulation_Attaque.docx`.)*

---

## 4. Attache à une image JPEG (Étape c)

Un fichier JPEG se termine par le marqueur `FF D9` (*End Of Image*). Tout octet ajouté après ce marqueur est ignoré par les visionneuses d'images classiques.
- Taille image originale (`assets/photo_originale.jpg`) : **32 401 octets**
- Taille image générée (`dist/photo_piegee.jpg`) : **32 635 octets** (+234 octets après `FF D9`)
- Vérification d'intégrité JPEG (`PIL.Image.verify()`) : **Valide (800×480 px)**

> **Note d'analyse sécuritaire :** Une image `.jpg` seule ne s'exécute pas automatiquement lorsqu'on l'ouvre dans une visionneuse saine. En situation réelle, un attaquant associe ce type de dissimulation à un vecteur de déclenchement (ingénierie sociale : double extension, raccourci `.lnk`, macro bureautique) ou à une faille de parseur d'image. Dans notre TP, `simulateur_client.py` joue ce rôle de déclencheur contrôlé.

---

## 5. Mise en place sur 2 PCs & Validation (Étapes d & e)

Protocole détaillé dans [etapes_d_e_guide_2pcs_validation.md](file:///c:/Users/yassi/OneDrive/Desktop/Fondamentaux%20de%20la%20s%C3%A9curit%C3%A9/docs/etapes_d_e_guide_2pcs_validation.md).

---

## 6. Imprime-écrans de l'exécution (Étape f)

1. `[CAPTURE 1]` Résultat de `python src/attacher_image.py --inspecter`
2. `[CAPTURE 2]` Ouverture de `dist/photo_piegee.jpg` dans la visionneuse Windows
3. `[CAPTURE 3]` Terminal de **PC 1** montrant la connexion reçue et le retour de `INFO`
4. `[CAPTURE 4]` Écran de **PC 2** affichant la fenêtre d'alerte pédagogique
5. `[CAPTURE 5]` Journal `logs/session_demo.log` après la commande `QUITTER`

---

## 7. Contre-mesures et bonnes pratiques de défense

- **Filtrage réseau sortant (Egress Filtering)** : Bloquer les connexions TCP sortantes non justifiées depuis les postes clients.
- **Analyse de contenu (CDR — Content Disarm & Reconstruction)** : Ré-encoder les images entrantes côté passerelle/messagerie pour supprimer toute donnée après `FF D9` ou dans les métadonnées EXIF.
- **Affichage des extensions de fichiers & sensibilisation** : Prévenir l'ingénierie sociale (doubles extensions, raccourcis déguisés).
- **Moindre privilège & EDR/Antivirus** : Limiter les droits d'exécution et surveiller les connexions réseau initiées par des processus inattendus.
