# Étape a — Architecture et Scénario d'Attaque Pédagogique

> **Cadre éthique et académique :** Ce projet s'inscrit strictement dans le cadre du module *Fondamentaux de la sécurité*. La simulation est **100 % inoffensive** : aucune suppression de fichiers, aucune altération de logiciels, aucune persistance dans le système et aucune collecte de données sensibles.

---

## 1. Objectif de la simulation

Démontrer le fonctionnement complet d'une attaque de type **Cheval de Troie (Trojan) combinée à une dissimulation dans une image** :
1. Dissimuler une charge utile (*payload*) bénigne à l'intérieur d'un fichier image JPEG tout en conservant l'image visuellement intacte et ouvrable.
2. Simuler l'ouverture de la pièce par une victime (PC 2) : l'image s'affiche normalement pendant que la charge utile établit une connexion réseau vers le poste de contrôle (PC 1).
3. Prouver le contrôle à distance de manière visuelle et non destructive (affichage d'informations publiques de session et d'une fenêtre d'alerte pédagogique).

---

## 2. Architecture globale (2 PCs)

```text
+-----------------------------------+          Réseau Local (LAN / Wi-Fi)          +-----------------------------------+
|      PC 1 : ATTAQUANT (C2)        | <==========================================> |       PC 2 : VICTIME SIMULÉE      |
|-----------------------------------|                 TCP Port 5555                |-----------------------------------|
| - Script : serveur_controle.py    |                                              | - Image : photo_piegee.jpg        |
| - Rôle :                          |   1. Connexion sortante (Reverse TCP)        |   (Image JPEG + payload Base64    |
|   * Écoute sur 0.0.0.0:5555       | <------------------------------------------- |    après le marqueur FF D9)        |
|   * Reçoit l'identification démo  |                                              | - Lanceur : lanceur_demo.py       |
|   * Envoie des commandes          |   2. Commandes bénignes (PING/INFO/ALERTE)   | - Effet visible :                 |
|     strictement autorisées        | -------------------------------------------> |   * Ouvre la photo normalement    |
|   * Journalise la démonstration   |                                              |   * Affiche l'alerte pédagogique  |
+-----------------------------------+                                              +-----------------------------------+
```

### Choix techniques justifiés
- **Connexion sortante (Reverse TCP)** : C'est PC 2 (victime) qui initie la connexion vers PC 1 (attaquant). En pratique, cela illustre pourquoi un attaquant contourne plus facilement les pare-feu entrants côté victime.
- **Dissimulation après marqueur `FF D9` (JPEG EOI)** : Un fichier JPEG se termine officiellement par les octets `FF D9` (*End Of Image*). Les visionneuses d'images s'arrêtent à ce marqueur et ignorent les données ajoutées ensuite, ce qui permet de joindre une charge utile sans corrompre la photo.
- **Sécurité par conception (Allowlist)** : Contrairement à un vrai logiciel malveillant, la charge utile n'exécute aucune commande système arbitraire. Seules 4 actions prédéfinies et inoffensives sont acceptées (`PING`, `INFO`, `ALERTE`, `QUITTER`).

---

## 3. Scénario d'attaque étape par étape

### Phase 1 — Préparation (sur PC 1)
1. L'attaquant part d'une image légitime (`photo_originale.jpg`).
2. Il exécute `attacher_image.py` en précisant l'adresse IP de PC 1.
3. Le script génère `photo_piegee.jpg` contenant :
   - Les octets originaux de l'image JPEG (jusqu'à `FF D9`),
   - Un marqueur de début/fin contenant la charge utile encodée en Base64.

### Phase 2 — Mise en écoute (sur PC 1)
1. L'attaquant lance `serveur_controle.py` sur PC 1.
2. Le serveur écoute sur le port TCP `5555` et attend la connexion de la victime.

### Phase 3 — Vecteur de livraison & exécution (sur PC 2)
1. Le fichier `photo_piegee.jpg` (et le lanceur de démonstration simulant le vecteur d'ouverture — équivalent pédagogique d'un raccourci piégé ou d'une double extension `photo.jpg.exe`) est placé sur PC 2.
2. Lors de l'ouverture :
   - **Action visible :** Windows ouvre `photo_piegee.jpg` normalement, ne laissant paraître aucune anomalie.
   - **Action en arrière-plan :** Le lanceur extrait la charge utile située après `FF D9`, la décode et établit une connexion TCP vers PC 1.

### Phase 4 — Exploitation bénigne & preuve (PC 1 ↔ PC 2)
1. PC 1 reçoit la notification de connexion de PC 2.
2. L'attaquant exécute la commande `INFO` : PC 2 renvoie uniquement des métadonnées non sensibles (nom du PC, OS, utilisateur, heure).
3. L'attaquant exécute la commande `ALERTE` : une fenêtre graphique apparaît sur l'écran de PC 2 avec le message *"Simulation pédagogique réussie — Votre système n'a pas été endommagé"*.
4. L'attaquant envoie `QUITTER` : la connexion se ferme proprement sans laisser aucune trace résiduelle dans le système.
