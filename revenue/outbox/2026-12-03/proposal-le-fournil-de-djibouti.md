# Proposition automatisation – Le Fournil de Djibouti

**Statut : BROUILLON – rien n'a été envoyé. Hamza envoie seulement après validation.**

| | |
|---|---|
| Établissement | Le Fournil de Djibouti – boulangerie-pâtisserie française |
| Secteur | Boulangerie / pâtisserie / commandes pour événements |
| Adresse publique | Boulevard de Gaulle, Djibouti (source : Petit Futé) |
| Profil public | Petit Futé : https://www.petitfute.com/v51482-djibouti/c650-produits-gourmands-vins/c1107-pains-gateaux-chocolats-glaces/c667-boulangerie/2112077-le-fournil-de-djibouti.html |
| Réseaux sociaux | Non trouvés par la recherche (Facebook/Instagram à vérifier par Hamza) |
| Téléphone public | Non trouvé – à récupérer sur place ou sur leur page |

## Problème observé (source)
- Petit Futé décrit une boulangerie-pâtisserie tenue par un Bordelais installé depuis 2006, qui propose ses produits « sur place ou **sur commande pour tous types d'événements** » (extrait de recherche, 2026-12-03).
- Une commande d'événement (anniversaire, mariage, plateau) demande beaucoup d'allers-retours : nombre de parts, parfum, texte sur le gâteau, date et heure, retrait ou livraison. Ces infos arrivent par téléphone ou WhatsApp, en français, arabe ou somali, et sont recopiées à la main – risque d'oubli et d'erreur de date.
- Note : la page n'a pas pu être ouverte directement (accès réseau bloqué) ; constat basé sur l'extrait de recherche. Établissement en activité depuis 2006 → capacité de paiement probable.

## L'automatisation (zéro coût)
Scénario Make : **DEMO – Le Fournil de Djibouti – Commandes gâteaux & événements** · **ID 8949990** · dossier `Client demos` · **inactif** · planification « à la demande » (aucun horaire).

```
[Message de commande (texte libre FR/AR/SO)]
        │  (démo : champs d'entrée du scénario ; en prod : formulaire Tally gratuit → webhook)
        ▼
[1. OpenRouter – modèles gratuits] extrait : produit, parts, parfum, texte, date, heure, retrait/livraison, infos manquantes
        │                           + rédige un message de confirmation dans la langue du client
        ▼
[2. Variable] lit le JSON
        ▼
[3. Google Sheets] ajoute une ligne dans « Fournil_Commandes » (= planning de production)
        ▼
[4. Gmail] envoie le récap au gérant + le message prêt à copier dans WhatsApp
```
- 4 opérations par commande → ~250 commandes/mois dans le forfait gratuit Make (1 000 op./mois).
- L'IA n'invente ni prix ni disponibilité ; elle liste les infos manquantes et la boutique confirme prix et acompte.
- Pas d'API WhatsApp Business (payante) : le client remplit un formulaire Tally (lien dans le statut/bio WhatsApp), ou le personnel colle le message reçu dans le formulaire. La réponse est copiée-collée dans WhatsApp par la boutique.
- Feuille de démo (données de test) : https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os/edit
- Blueprint : `blueprint-le-fournil-de-djibouti.json` (sans secret).

## Test
**Non exécuté.** `scenarios_run` refuse un scénario inactif, et l'activation est bloquée : le forfait gratuit Make de Hamza autorise 2 scénarios actifs et les 2 places sont prises (« Telegram Admin Assistant (OpenRouter) » et « [02/10] Quincaillerie… »). Erreur Make : *Maximum number of active scenarios has been exceeded*. Je n'ai rien désactivé chez Hamza.
- Modules validés : Google Sheets addRow (validation Make OK) ; OpenRouter/Gmail identiques au scénario [02/10] déjà exécuté avec succès.
- **Pour tester (Hamza, 1 min)** : ouvrir le scénario dans Make → « Run once » (fonctionne sans activer) → saisir :
  - Nom : `TEST Amina (fictive)` · Téléphone : `+253 77 00 00 00`
  - Message : `Salam, je veux un gâteau anniversaire chocolat pour 20 personnes, écrire 'Joyeux anniversaire Sami 10 ans', pour samedi 12 décembre vers 16h, je passe le récupérer.`
  - Résultat attendu : une ligne dans l'onglet Fournil_Commandes + un email « [DEMO Fournil] » à Hamza.

## Prix (estimation, validée par délégation)
- Mise en place : **45 000 DJF** (scénario standard : 4 modules, 1 formulaire, 1 feuille).
- Maintenance : **5 000 DJF / mois**.
- Frais tiers éventuels en plus, payés par le client : forfait Make payant si le volume dépasse le gratuit, API WhatsApp Business si un jour souhaitée.

## Message (WhatsApp / DM) – à envoyer par Hamza
> Bonjour,
> Je m'appelle Hamza, je mets en place de petites automatisations pour les commerces de Djibouti. Pour les commandes de gâteaux et d'événements, je peux vous installer un formulaire simple : le client indique parts, parfum, texte, date et heure ; tout arrive automatiquement dans un tableau (votre planning de production) et vous recevez un récapitulatif avec un message de confirmation déjà rédigé dans sa langue (français, arabe ou somali).
> Estimation : environ 2 à 3 heures gagnées par semaine sur les appels et la recopie, et moins d'oublis de dates (estimation, selon votre volume).
> Mise en place 45 000 DJF, puis 5 000 DJF/mois de suivi. Les éventuels frais d'outils payants (par ex. API WhatsApp Business ou forfait Make supérieur si le volume augmente) restent à votre charge.
> Je peux vous faire une démonstration de 10 minutes quand cela vous arrange. Bonne journée !

## À vérifier par Hamza
- Trouver le téléphone / la page Facebook ou Instagram actuels et confirmer que la boutique est toujours ouverte.
- Faire le « Run once » de test avant d'envoyer le message.
