# -*- coding: utf-8 -*-
import os
from lib import Doc

P1 = "Pack Métré du bâtiment"
P1D = "Étude de prix — Métré"
P2 = "Pack Organisation de chantier"
P2D = "Organisation et préparation de chantier"


def d1(kind, title, sub, short, student=False):
    return Doc(P1, P1D, kind, title, sub, short, student_fields=student)


def d2(kind, title, sub, short, student=False):
    return Doc(P2, P2D, kind, title, sub, short, student_fields=student)


def td_consignes(doc, extra=None):
    lines = ["- Calculatrice autorisée. Le cours et sa fiche de synthèse peuvent être utilisés.",
             "- Pour chaque calcul : **formule → application numérique → résultat avec unité**.",
             "- Dimensions en mètres, quantités arrondies à **2 chiffres après la virgule**.",
             "- Niveau de difficulté : ★ facile — ★★ moyen — ★★★ plus difficile."]
    if extra:
        lines += extra
    doc.box("consigne", lines)


def corr_intro(doc, td_name):
    doc.box("info", [f"Ce document contient le corrigé détaillé du **{td_name}**. Chaque réponse suit la même démarche : "
                     "**formule → application numérique → résultat avec unité**.",
                     "Conseil à l'élève : refaire l'exercice seul, puis comparer étape par étape. "
                     "Un écart de 0,01 sur un résultat vient en général d'un arrondi : ce n'est pas une erreur de méthode."],
            title="ℹ — Mode d'emploi du corrigé")


def avant_projet_note(doc):
    doc.p("*Les prix unitaires et ratios de ce document sont des valeurs indicatives à but pédagogique. "
          "Sur un vrai chantier, utiliser le CCTP, le mode de métré du marché et les prix du moment.*",
          size=9, color="555555")
