# Proposition automatisation – Dalab Online

**Statut : BROUILLON – rien n'a été envoyé. Hamza envoie seulement après validation.**

| | |
|---|---|
| Établissement | Dalab Online – boutique de mode en ligne, Djibouti |
| Secteur | E-commerce vêtements / mode, vente sur WhatsApp + livraison |
| Profil public | Chaîne WhatsApp : https://whatsapp.com/channel/0029Vb8OGOF3bbV5DcntWB3G (~1,6 k abonnés) |
| Contact public | +253 77 57 92 95 (affiché sur la chaîne) |
| Site web | Aucun trouvé |
| Canal conseillé | WhatsApp au numéro public |

## Problème observé (source)
- La chaîne WhatsApp se présente comme « votre nouvelle destination mode à Djibouti » avec « achats en ligne simples et livraison rapide » ; les commandes passent donc par messages WhatsApp (extraits de recherche, 2026-12-03).
- Avec ~1,6 k abonnés, chaque publication génère des messages du type « la robe de la photo 3 en M, livrée à Balbala ». Il faut tout relire, demander taille/couleur/adresse, noter la commande, puis relancer le jour de la livraison – à la main, client par client.
- Note : la chaîne n'a pas pu être ouverte directement (accès réseau bloqué) ; constat basé sur les extraits de recherche.

## L'automatisation (zéro coût)
Scénario Make : **DEMO – Dalab Online – Commandes WhatsApp & suivi livraison** · **ID 8950000** · dossier `Client demos` · **inactif** · « à la demande ».

```
[Message WhatsApp de commande collé / formulaire Tally]
        ▼
[1. OpenRouter – modèles gratuits] extrait articles (réf., taille, couleur, qté), quartier, créneau, paiement
        │                           (espèces / Waafi / D-Money), infos manquantes
        │                           + rédige la réponse au client ET le message du jour de livraison
        ▼
[2. Variable] lit le JSON
        ▼
[3. Google Sheets] ligne dans « Dalab_Commandes » avec statut « Nouvelle » (suivi des livraisons)
        ▼
[4. Gmail] récap au gérant + 2 messages prêts à copier dans WhatsApp
```
- 4 opérations par commande → ~250 commandes/mois dans le forfait gratuit Make.
- Aucun prix ni stock inventé ; la boutique confirme prix, disponibilité et frais de livraison.
- Pas d'API WhatsApp Business (payante, et nécessite un compte Meta vérifié) : le client remplit un formulaire Tally depuis le lien de la chaîne, ou le vendeur colle le message dans le formulaire. Les réponses sont envoyées par le vendeur depuis son WhatsApp.
- Évolution possible (non construite) : récapitulatif quotidien des livraisons du jour.
- Feuille de démo : https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os/edit
- Blueprint : `blueprint-dalab-online.json` (sans secret).

## Test
**Non exécuté** – même blocage : scénario inactif, activation refusée (*Maximum number of active scenarios has been exceeded*, 2/2 scénarios actifs du forfait gratuit déjà utilisés par Hamza). Rien n'a été désactivé.
- **Pour tester (Hamza)** : Make → scénario 8950000 → « Run once » → saisir :
  - Nom : `TEST Hodan (fictive)` · Téléphone : `+253 77 00 00 01`
  - Message : `Salam, je veux la robe abaya noire de la photo 2 taille L et le foulard beige x2. Livraison à Balbala près de la mosquée, demain après 17h. Je paie en D-Money.`
  - Attendu : ligne dans Dalab_Commandes (statut Nouvelle) + email « [DEMO Dalab] ».

## Prix (estimation)
- Mise en place : **45 000 DJF** · Maintenance : **5 000 DJF / mois**.
- Frais tiers éventuels en plus, à la charge du client (API WhatsApp Business, forfait Make payant si le volume augmente).

## Message (WhatsApp) – à envoyer par Hamza
> Bonjour Dalab Online,
> Je m'appelle Hamza, j'installe des automatisations simples pour les commerces de Djibouti. J'ai vu votre chaîne WhatsApp : je peux vous mettre en place un petit système qui lit les commandes de vos clientes (article, taille, couleur, quartier, paiement Waafi/D-Money/espèces), les range automatiquement dans un tableau de suivi des livraisons, et vous prépare la réponse et le message de rappel du jour de livraison, en français, arabe ou somali.
> Estimation : 2 à 3 heures gagnées par semaine et moins de commandes oubliées (estimation, selon votre volume).
> Mise en place 45 000 DJF, puis 5 000 DJF/mois de suivi. Les éventuels frais d'outils payants (API WhatsApp Business, forfait Make supérieur) restent à votre charge.
> Je peux vous montrer une démo en 10 minutes. Merci et bonne journée !

## À vérifier par Hamza
- Que la chaîne et le numéro sont toujours actifs ; nom du/de la responsable.
- Petite boutique : capacité de paiement à confirmer (proposer éventuellement la maintenance seule après 3 mois).
- Faire le « Run once » de test avant d'envoyer.
