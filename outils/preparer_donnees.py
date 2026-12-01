"""Préparation des données du projet LiquidityPilot à partir des fichiers officiels de la Banque centrale européenne.

Source : portail de données de la BCE (ECB Data Portal), API SDMX publique https://data-api.ecb.europa.eu, format csvdata.
Sept extractions, de janvier 2019 à la dernière publication :
    BCE_ILM_hebdo_eurosysteme.csv          ILM/W.U2.C...           situation financière hebdomadaire consolidée de l'Eurosystème
    BCE_ILM_quotidien_liquidite.csv        ILM/D.U2.C...           liquidité quotidienne (excédent de liquidité, comptes courants...)
    BCE_ILM_periodes_constitution.csv      ILM/M.U2.C...           moyennes par période de constitution des réserves
    BCE_ILM_mensuel_banques_centrales.csv  ILM/M..N...             bilans mensuels des banques centrales nationales
    BCE_ILM_mensuel_bce.csv                ILM/M.4F.E...           bilan mensuel de la BCE
    BCE_FM_taux_directeurs.csv             FM/D.U2.EUR.4F.KR..LEV  taux directeurs de la BCE
    BCE_EST_estr.csv                       EST/B.EU000A2X2A25.WT   taux à court terme de l'euro (€STR)

Le script délimite la population de la section 2 du programme et écrit un fichier unique, avec des libellés français.
Aucune valeur n'est corrigée : les écarts restent dans le fichier, car les trouver fait partie de l'audit.

Utilisation, depuis la racine du dépôt :
    python outils/preparer_donnees.py donnees/bce
"""
import os
import sys

import pandas as pd

FICHIERS = {
    "hebdo": "BCE_ILM_hebdo_eurosysteme.csv",
    "quotidien": "BCE_ILM_quotidien_liquidite.csv",
    "periode": "BCE_ILM_periodes_constitution.csv",
    "bcn": "BCE_ILM_mensuel_banques_centrales.csv",
    "bce": "BCE_ILM_mensuel_bce.csv",
    "taux": "BCE_FM_taux_directeurs.csv",
    "estr": "BCE_EST_estr.csv",
}

LIBELLES = {
    "A010000": "Or et créances en or",
    "A020000": "Créances en devises sur des non-résidents de la zone euro",
    "A020100": "Créances sur le FMI",
    "A020200": "Avoirs auprès de banques, titres, prêts et autres actifs extérieurs",
    "A030000": "Créances en devises sur des résidents de la zone euro",
    "A040000": "Créances en euros sur des non-résidents de la zone euro",
    "A040100": "Avoirs auprès de banques, titres et prêts",
    "A040200": "Créances au titre de la facilité de crédit du MCE II",
    "A050000": "Prêts aux établissements de crédit liés à la politique monétaire",
    "A050100": "Opérations principales de refinancement",
    "A050200": "Opérations de refinancement à plus long terme",
    "A050300": "Cessions temporaires de réglage fin",
    "A050400": "Cessions temporaires à des fins structurelles",
    "A050500": "Facilité de prêt marginal",
    "A050600": "Appels de marge versés",
    "A060000": "Autres créances en euros sur des établissements de crédit",
    "A070000": "Titres en euros émis par des résidents de la zone euro",
    "A070100": "Titres détenus à des fins de politique monétaire",
    "A070200": "Autres titres",
    "A080000": "Créances en euros sur des administrations publiques",
    "A090000": "Créances intra-Eurosystème",
    "A090100": "Participation au capital de la BCE",
    "A090200": "Créances au titre du transfert de réserves de change",
    "A090300": "Autres créances intra-Eurosystème",
    "A090400": "Créances TARGET",
    "A090500": "Créances nettes liées à la répartition des billets",
    "A110000": "Autres actifs",
    "L010000": "Billets en circulation",
    "L020000": "Engagements envers les établissements de crédit liés à la politique monétaire",
    "L020100": "Comptes courants des établissements de crédit",
    "L020200": "Facilité de dépôt",
    "L020300": "Reprises de liquidité en blanc",
    "L020400": "Cessions temporaires de réglage fin (passif)",
    "L020500": "Appels de marge reçus",
    "L030000": "Autres engagements en euros envers des établissements de crédit",
    "L040000": "Certificats de dette émis",
    "L050000": "Engagements en euros envers d'autres résidents de la zone euro",
    "L050100": "Dépôts des administrations publiques",
    "L050200": "Autres engagements en euros",
    "L060000": "Engagements en euros envers des non-résidents de la zone euro",
    "L070000": "Engagements en devises envers des résidents de la zone euro",
    "L080000": "Engagements en devises envers des non-résidents de la zone euro",
    "L080100": "Dépôts, avoirs et autres engagements",
    "L080200": "Engagements au titre de la facilité de crédit du MCE II",
    "L090000": "Contrepartie des droits de tirage spéciaux alloués par le FMI",
    "L100000": "Engagements intra-Eurosystème",
    "L100100": "Engagements au titre du transfert de réserves de change",
    "L100200": "Autres engagements intra-Eurosystème",
    "L100300": "Engagements TARGET",
    "L100400": "Engagements nets liés à la répartition des billets",
    "L120000": "Autres passifs",
    "L140000": "Comptes de réévaluation",
    "L150000": "Capital et réserves",
    "T000000": "Total du bilan",
    "EXLIQ": "Excédent de liquidité",
    "MRR": "Réserves obligatoires",
    "NLIQ": "Effet net des facteurs autonomes et des portefeuilles de politique monétaire",
    "TOMO": "Opérations d'open market hors portefeuilles de politique monétaire",
    "A050100MP": "Opérations principales de refinancement, moyenne de la période",
    "A050200MP": "Opérations de refinancement à plus long terme, moyenne de la période",
    "A050500MP": "Facilité de prêt marginal, moyenne de la période",
    "A050A00MP": "Autres opérations d'apport de liquidité, moyenne de la période",
    "A070100MP": "Titres détenus à des fins de politique monétaire, moyenne de la période",
    "AN00001MP": "Avoirs extérieurs nets, moyenne de la période",
    "AN00002MP": "Autres facteurs d'absorption nets, moyenne de la période",
    "L010000MP": "Billets en circulation, moyenne de la période",
    "L020100MP": "Comptes courants, moyenne de la période",
    "L020200MP": "Facilité de dépôt, moyenne de la période",
    "L050100MP": "Dépôts des administrations publiques, moyenne de la période",
    "LT00001MP": "Base monétaire, moyenne de la période",
    "LT00002MP": "Autres absorptions de liquidité, moyenne de la période",
    "NADIEMP": "Actifs nets en euros, moyenne de la période",
    "DFR": "Taux de la facilité de dépôt",
    "MRR_FR": "Taux des opérations principales de refinancement",
    "MLFR": "Taux de la facilité de prêt marginal",
    "ESTR": "Taux à court terme de l'euro (€STR)",
}
HORS_CHAMP_QUOTIDIEN = {"BMK1", "FAAF1", "FAAF2"}   # montant de référence et prévisions, séries arrêtées


def semaine_vers_date(periode):
    """2026-W47 devient le vendredi de cette semaine ISO, date de la situation hebdomadaire."""
    return pd.Timestamp.fromisocalendar(int(periode[:4]), int(periode[6:]), 5).strftime("%Y-%m-%d")


def lire(dossier, cle):
    return pd.read_csv(os.path.join(dossier, FICHIERS[cle]), dtype=str, keep_default_na=False)


def preparer(dossier, cible="donnees/liquidite_bce_2019_2026.zip"):
    pont, blocs = {}, []
    brut = {k: lire(dossier, k) for k in FICHIERS}
    pont["observations_source"] = sum(len(d) for d in brut.values())

    def bloc(d, source, frequence, zone, poste, periode, date, commentaire=""):
        return pd.DataFrame({"source": source, "frequence": frequence, "zone": zone, "poste": poste,
                             "libelle": poste.map(LIBELLES), "periode": periode, "date": date,
                             "valeur": pd.to_numeric(d.OBS_VALUE), "statut": d.OBS_STATUS,
                             "commentaire": commentaire})

    h = brut["hebdo"]
    blocs.append(bloc(h, "hebdo", "W", h.REF_AREA, h.BS_ITEM, h.TIME_PERIOD, h.TIME_PERIOD.map(semaine_vers_date)))

    q = brut["quotidien"]
    pont["series_quotidiennes_hors_champ"] = int(q.BS_ITEM.isin(HORS_CHAMP_QUOTIDIEN).sum())
    q = q[~q.BS_ITEM.isin(HORS_CHAMP_QUOTIDIEN)]
    blocs.append(bloc(q, "quotidien", "D", q.REF_AREA, q.BS_ITEM, q.TIME_PERIOD, q.TIME_PERIOD))

    m = brut["periode"]
    blocs.append(bloc(m, "periode", "M", m.REF_AREA, m.BS_ITEM, m.TIME_PERIOD, m.TIME_PERIOD, m.OBS_COM))

    # bilans mensuels : on garde les bilans complets, c'est-à-dire ceux dont le total est publié
    bc = pd.concat([brut["bcn"], brut["bce"]])
    complets = set(map(tuple, bc.loc[bc.BS_ITEM == "T000000", ["REF_AREA", "TIME_PERIOD"]].values))
    garde = [(a, p) in complets for a, p in zip(bc.REF_AREA, bc.TIME_PERIOD)]
    pont["observations_bilans_incomplets"] = int(len(bc) - sum(garde))
    bc = bc[garde]
    blocs.append(bloc(bc, "bilan", "M", bc.REF_AREA, bc.BS_ITEM, bc.TIME_PERIOD, bc.TIME_PERIOD))

    t = brut["taux"]
    pont["taux_en_double"] = int((t.PROVIDER_FM_ID == "MRR_RT").sum())   # copie exacte de MRR_FR
    t = t[t.PROVIDER_FM_ID != "MRR_RT"]
    blocs.append(bloc(t, "taux", "D", t.REF_AREA, t.PROVIDER_FM_ID, t.TIME_PERIOD, t.TIME_PERIOD))

    e = brut["estr"]
    blocs.append(bloc(e, "estr", "B", pd.Series("U2", index=e.index), pd.Series("ESTR", index=e.index),
                      e.TIME_PERIOD, e.TIME_PERIOD))

    sortie = pd.concat(blocs, ignore_index=True).sort_values(["source", "zone", "poste", "date"])
    pont["observations_retenues"] = len(sortie)
    sortie.to_csv(cible, index=False, float_format="%.6f",
                  compression={"method": "zip", "archive_name": "liquidite_bce_2019_2026.csv"})
    print(f"{cible} : " + " · ".join(f"{k} {v}" for k, v in pont.items()))


if __name__ == "__main__":
    preparer(sys.argv[1] if len(sys.argv) > 1 else "donnees/bce")
