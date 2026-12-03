# Proposition automatisation – A.C. Ries (location de véhicules)

**Statut : BROUILLON – rien n'a été envoyé. Hamza envoie seulement après validation.**

| | |
|---|---|
| Établissement | A.C. Ries – location de véhicules avec ou sans chauffeur |
| Secteur | Location de voitures (particuliers, expatriés, ONG, entreprises) |
| Adresse publique | Boulevard Nelson Mandela, rue de l'aéroport, BP 2106, Djibouti |
| Téléphone public | +253 21 35 26 56 |
| Profils publics | https://acries.com/location-de-voitures-a-djibouti/ (article « Top 5 des agences de location à Djibouti ») · annuaire : https://www.goafricaonline.com/dj/annuaire/location-voitures |
| Canal conseillé | Appel ou visite (pas de WhatsApp public trouvé) |

## Problème observé (source)
- Les fiches indiquent « véhicules loués avec ou sans chauffeur » (extrait de recherche, 2026-12-03). Les demandes arrivent par téléphone : il faut noter catégorie, dates, chauffeur ou non, lieu de prise en charge, usage (ville / intérieur du pays), calculer la durée et rappeler les documents à fournir, souvent en plusieurs langues (clientèle locale + expatriés/ONG).
- Ces informations sont faciles à perdre entre deux appels, et les rappels de documents sont répétitifs.
- Notes : la fiche date d'environ 18 mois et les numéros diffèrent selon les sources ; pages non ouvertes directement (accès réseau bloqué), constat basé sur extraits de recherche. À vérifier.

## L'automatisation (zéro coût)
Scénario Make : **DEMO – A.C. Ries Location – Demandes de réservation véhicule** · **ID 8950001** · dossier `Client demos` · **inactif** · « à la demande ».

```
[Demande de réservation (texte libre FR/AR/SO/EN) – formulaire Tally]
        ▼
[1. OpenRouter – modèles gratuits] extrait catégorie, chauffeur oui/non, dates, calcule le nb de jours,
        │                           lieu, usage, documents à demander, infos manquantes
        │                           + rédige la réponse au client dans sa langue
        ▼
[2. Variable] lit le JSON
        ▼
[3. Google Sheets] ligne dans « ACRies_Reservations » (registre des demandes)
        ▼
[4. Gmail] récap au gérant + réponse prête à envoyer
```
- 4 opérations par demande → ~250 demandes/mois dans le forfait gratuit Make.
- Aucun tarif ni disponibilité inventés ; l'agence confirme.
- Pas d'API WhatsApp Business : formulaire Tally gratuit (lien sur leur site, carte de visite, statut WhatsApp) + email.
- Feuille de démo : https://docs.google.com/spreadsheets/d/14n45hsh-wC_omuwy1PnqswivMNB-NGlWlua7w8eo8Os/edit
- Blueprint : `blueprint-ac-ries-location.json` (sans secret).

## Test
**Non exécuté** – même blocage : activation refusée par Make (*Maximum number of active scenarios has been exceeded*, forfait gratuit 2/2). Rien n'a été désactivé.
- **Pour tester (Hamza)** : Make → scénario 8950001 → « Run once » → saisir :
  - Nom : `TEST John (fictif, ONG)` · Téléphone : `+253 77 00 00 02`
  - Message : `Hello, we need a 4x4 with driver from 15 to 19 December 2026 for a field trip to Tadjourah, pick-up at the Kempinski hotel at 7am.`
  - Attendu : ligne avec 4x4 / chauffeur oui / 5 jours + email « [DEMO A.C. Ries] » ; réponse rédigée en anglais.

## Prix (estimation)
- Mise en place : **45 000 DJF** · Maintenance : **5 000 DJF / mois**.
- Frais tiers éventuels en plus, à la charge du client (forfait Make payant si gros volume, API WhatsApp Business si souhaitée).

## Message (WhatsApp / email) – à envoyer par Hamza
> Bonjour,
> Je m'appelle Hamza, j'installe des automatisations simples pour les entreprises de Djibouti. Pour vos demandes de location (avec ou sans chauffeur), je peux mettre en place un formulaire de réservation : le client indique dates, type de véhicule, lieu et usage ; la durée est calculée automatiquement, la demande est rangée dans un tableau, et vous recevez un récapitulatif avec une réponse déjà rédigée dans la langue du client (français, anglais, arabe ou somali), avec la liste des documents à prévoir.
> Estimation : environ 2 heures gagnées par semaine au téléphone et moins de demandes perdues (estimation, selon votre volume).
> Mise en place 45 000 DJF, puis 5 000 DJF/mois de suivi. Les éventuels frais d'outils payants (forfait Make supérieur, API WhatsApp Business) restent à votre charge.
> Je peux passer vous montrer une démo de 10 minutes. Cordialement,
> Hamza

## À vérifier par Hamza
- Que l'agence est toujours active et le bon numéro (sources anciennes, numéros variables).
- Si acries.com est bien leur site, regarder s'ils ont déjà un formulaire de réservation (adapter le pitch : brancher ce formulaire au lieu d'un Tally).
- Faire le « Run once » de test avant d'envoyer.
