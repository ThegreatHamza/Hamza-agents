"""Product 5 — pack-documents-chantier : 5 editable Word site documents (FR)."""
import sys, os
from docxkit import *

OUT = sys.argv[1]
FOOT = "The Thinking Shelf — modèle de document de chantier (à adapter à votre contrat)"
os.makedirs(OUT, exist_ok=True)


def journal():
    d = new_doc("JOURNAL DE CHANTIER", "Une page par jour — à conserver sur le chantier", FOOT, ref_label="Page journal n° :")
    fields(d, ["Chantier :", "Date :", "Maître d'ouvrage :", "Jour n° (depuis OS) :",
               "Entreprise :", "Conducteur de travaux :"])
    d.add_heading("1. Conditions du jour", level=1)
    checks(d, "Météo :", ["Ensoleillé", "Nuageux", "Vent fort", "Pluie", "Tempête de sable", "Forte chaleur"])
    fields(d, ["Température max (°C) :", "Heures de travail :", "Arrêt intempéries (h) :", "Accès / circulation :"])
    d.add_heading("2. Effectifs présents", level=1)
    grid(d, ["Entreprise / corps d'état", "Encadrement", "Ouvriers qualifiés", "Manœuvres", "Total", "Observations"],
         6, [5.0, 2.2, 2.4, 2.2, 1.6, 4.0])
    d.add_heading("3. Matériel sur site", level=1)
    grid(d, ["Matériel / engin", "Nombre", "Heures de marche", "En panne / immobilisé", "Observations"],
         4, [5.2, 1.8, 2.8, 3.2, 4.4])
    d.add_heading("4. Travaux réalisés", level=1)
    grid(d, ["Zone / niveau", "Ouvrage / tâche", "Quantité réalisée", "Unité", "Avancement (%)"],
         7, [3.0, 7.0, 2.8, 1.6, 3.0])
    d.add_heading("5. Approvisionnements et livraisons", level=1)
    grid(d, ["Fournisseur", "Matériau", "Quantité", "N° bon de livraison", "Contrôle à réception"],
         4, [3.6, 4.4, 2.2, 3.4, 3.8])
    d.add_heading("6. Visites, instructions et essais", level=1)
    grid(d, ["Heure", "Visiteur / organisme", "Objet (visite, instruction, essai, prélèvement)", "Suite à donner"],
         4, [1.6, 4.4, 7.0, 4.4])
    d.add_heading("7. Sécurité et incidents", level=1)
    checks(d, "Incident / presqu'accident aujourd'hui :", ["Non", "Oui (voir registre des incidents)"])
    lines(d, 2)
    d.add_heading("8. Observations, difficultés, réserves", level=1)
    lines(d, 4)
    signatures(d, ["Le conducteur de travaux", "Le chef de chantier", "Visa maître d'œuvre"], height=2.0)
    return d


def compte_rendu():
    d = new_doc("COMPTE RENDU DE RÉUNION DE CHANTIER", "À diffuser sous 48 h à tous les participants", FOOT, ref_label="CR n° :")
    fields(d, ["Chantier :", "Réunion n° :", "Date et heure :", "Lieu :", "Rédacteur :", "Prochaine réunion :"])
    d.add_heading("1. Participants et diffusion", level=1)
    grid(d, ["Organisme / lot", "Nom", "Fonction", "Présent", "Absent / excusé", "Diffusion"],
         8, [3.6, 3.4, 3.2, 1.8, 2.4, 3.0])
    note(d, "Cochez ☐ Présent, ☐ Absent ou ☐ Excusé. Les absents sont réputés avoir pris connaissance du compte rendu.")
    d.add_heading("2. Approbation du compte rendu précédent", level=1)
    checks(d, "", ["Approuvé sans observation", "Approuvé avec observations ci-dessous"])
    lines(d, 2)
    d.add_heading("3. Avancement par lot", level=1)
    grid(d, ["Lot", "Entreprise", "Avancement prévu (%)", "Avancement réel (%)", "Écart / commentaire"],
         8, [3.0, 3.6, 2.8, 2.8, 5.2])
    d.add_heading("4. Planning et délais", level=1)
    checks(d, "Situation générale :", ["Dans les délais", "Retard à rattraper", "Retard critique"])
    lines(d, 2)
    d.add_heading("5. Qualité, sécurité, environnement", level=1)
    lines(d, 3)
    d.add_heading("6. Décisions et actions à mener", level=1)
    grid(d, ["N°", "Action / décision", "Responsable", "Échéance", "Statut"],
         10, [1.0, 8.4, 3.0, 2.4, 2.6], numbered=True)
    note(d, "Statut : À faire / En cours / Fait / Reporté. Reprendre les actions non soldées dans le compte rendu suivant.")
    d.add_heading("7. Points divers", level=1)
    lines(d, 3)
    signatures(d, ["Le rédacteur", "Le maître d'œuvre"], height=2.0)
    return d


def ordre_service():
    d = new_doc("ORDRE DE SERVICE", "Document contractuel — à notifier contre accusé de réception", FOOT, ref_label="OS n° :")
    fields(d, ["Marché / contrat n° :", "Date de notification :", "Maître d'ouvrage :", "Maître d'œuvre :",
               "Entreprise destinataire :", "Lot :", "Objet du marché :", "Montant du marché HT :"])
    d.add_heading("1. Nature de l'ordre de service", level=1)
    for opt in ["Démarrage des travaux (fixe le point de départ du délai d'exécution)",
                "Arrêt / suspension des travaux",
                "Reprise des travaux",
                "Exécution de travaux modificatifs ou supplémentaires",
                "Modification du planning / des délais",
                "Mise en demeure",
                "Autre : ..............................................................."]:
        checks(d, "", [opt])
    d.add_heading("2. Prescriptions", level=1)
    note(d, "Décrivez précisément ce qui est ordonné : ouvrages, localisation, références aux plans et pièces du marché, date d'effet.",
         size=8.5)
    lines(d, 5)
    d.add_heading("3. Incidences", level=1)
    grid(d, ["Incidence", "Sans incidence", "Avec incidence", "Montant / durée estimé(e)", "Justificatif / devis joint"],
         2, [3.4, 2.4, 2.4, 4.4, 4.8], prefill=[["Financière (HT)"], ["Délai (jours)"]], height=0.9)
    fields(d, ["Date d'effet :", "Délai d'exécution :"])
    signatures(d, ["Émis par le maître d'œuvre", "Visa du maître d'ouvrage"], height=2.0)
    d.add_heading("4. Accusé de réception de l'entreprise", level=1)
    note(d, "L'entreprise reconnaît avoir reçu le présent ordre de service. Les réserves éventuelles doivent être formulées par écrit dans le délai prévu au contrat.",
         size=8.5, italic=False)
    checks(d, "", ["Reçu sans réserve", "Reçu avec réserves (jointes)"])
    signatures(d, ["Pour l'entreprise : nom, date, signature, cachet"], height=2.2)
    return d


def pv_reception():
    d = new_doc("PROCÈS-VERBAL DE RÉCEPTION DES TRAVAUX", None, FOOT, ref_label="PV n° :")
    checks(d, "Type de réception :", ["PROVISOIRE", "DÉFINITIVE", "Partielle (lot / zone) : ......................"], size=11)
    fields(d, ["Marché / contrat n° :", "Date de la visite :", "Maître d'ouvrage :", "Maître d'œuvre :",
               "Entreprise(s) :", "Lot(s) concerné(s) :", "Ouvrage / adresse :", "Date d'achèvement déclarée :"])
    d.add_heading("1. Personnes présentes", level=1)
    grid(d, ["Nom", "Organisme", "Qualité", "Signature"], 5, [4.4, 4.4, 4.0, 4.6])
    d.add_heading("2. Opérations préalables à la réception", level=1)
    grid(d, ["Vérification", "Conforme", "Non conforme", "Sans objet", "Observations"],
         9, [6.6, 1.8, 2.0, 1.8, 5.2], prefill=[
             ["Exécution des ouvrages prévus au marché"], ["Essais et épreuves (réseaux, étanchéité, électricité)"],
             ["Conformité aux plans et prescriptions"], ["Repliement des installations de chantier"],
             ["Nettoyage et remise en état des lieux"], ["Remise des plans de récolement / DOE"],
             ["Remise des notices, garanties fabricants, clés"], ["Levée des réserves de la réception provisoire (si définitive)"],
             ["Autre :"]])
    d.add_heading("3. Liste des réserves", level=1)
    grid(d, ["N°", "Localisation", "Description de la réserve", "Lot / entreprise", "Délai de levée", "Levée le (visa)"],
         12, [1.0, 2.8, 6.4, 2.6, 2.2, 2.4], numbered=True)
    d.add_heading("4. Décision", level=1)
    for opt in ["La réception est prononcée SANS RÉSERVE.",
                "La réception est prononcée AVEC RÉSERVES (liste ci-dessus), à lever dans le délai indiqué.",
                "La réception est REFUSÉE pour les motifs suivants : ......................................................"]:
        checks(d, "", [opt])
    fields(d, ["Date d'effet de la réception :", "Début du délai de garantie :",
               "Retenue de garantie / caution :", "Pénalités éventuelles :"])
    note(d, "La date d'effet de la réception fait courir les délais de garantie prévus au contrat et par la réglementation applicable. "
            "Vérifiez les clauses de votre contrat (CCAG/CCAP, FIDIC ou contrat privé).", size=8)
    signatures(d, ["Le maître d'ouvrage", "Le maître d'œuvre", "L'entreprise"], height=2.4)
    return d


def non_conformite():
    d = new_doc("FICHE DE NON-CONFORMITÉ (FNC)", "Détection → traitement → vérification → clôture", FOOT, ref_label="FNC n° :")
    fields(d, ["Chantier :", "Date de détection :", "Émetteur :", "Lot / entreprise :", "Localisation (zone, niveau, axe) :", "Ouvrage concerné :"])
    d.add_heading("1. Description de la non-conformité", level=1)
    checks(d, "Origine :", ["Autocontrôle", "Contrôle maître d'œuvre", "Bureau de contrôle", "Laboratoire / essai", "Client"])
    checks(d, "Type :", ["Matériau", "Exécution", "Dimension / implantation", "Documentation", "Sécurité / environnement"])
    lines(d, 4)
    fields(d, ["Exigence non respectée (plan, CCTP, norme) :", "Photos / pièces jointes :"], cols=1)
    d.add_heading("2. Gravité", level=1)
    checks(d, "", ["Mineure (sans effet sur la solidité ni l'usage)", "Majeure (reprise nécessaire)", "Critique (arrêt / sécurité)"])
    d.add_heading("3. Analyse des causes", level=1)
    checks(d, "Cause principale :", ["Main-d'œuvre", "Méthode", "Matériau", "Matériel", "Milieu / conditions", "Études / plans"])
    lines(d, 3)
    d.add_heading("4. Traitement", level=1)
    checks(d, "Décision :", ["Reprise / démolition", "Réparation", "Acceptation en l'état (dérogation)", "Déclassement"])
    grid(d, ["Action curative (immédiate) / corrective (éviter la récidive)", "Type", "Responsable", "Échéance", "Réalisée le"],
         5, [7.4, 2.0, 3.0, 2.4, 2.6])
    d.add_heading("5. Vérification et clôture", level=1)
    fields(d, ["Vérifié par :", "Date :", "Résultat :", "Efficacité de l'action :"])
    checks(d, "Statut :", ["Ouverte", "En cours", "Clôturée"])
    signatures(d, ["L'entreprise", "Le maître d'œuvre / contrôle"], height=2.0)
    return d


DOCS = [("01-Journal-de-chantier", journal), ("02-Compte-rendu-reunion-chantier", compte_rendu),
        ("03-Ordre-de-service", ordre_service), ("04-PV-reception-provisoire-definitive", pv_reception),
        ("05-Fiche-de-non-conformite", non_conformite)]

if __name__ == "__main__":
    for nm, fn in DOCS:
        p = os.path.join(OUT, nm + ".docx")
        fn().save(p)
        print("saved", p)
