"""Moteur d'audit de LiquidityPilot : le programme d'audit des chiffres de liquidité de la BCE, codé une fois pour toutes.

Ce module applique exactement les sections 2 à 6 du Programme_Audit_Liquidite_BCE : population auditée, seuils, sept tests
sur les statistiques officielles de liquidité de l'Eurosystème (exactitude du bilan hebdomadaire consolidé, exactitude des
bilans des banques centrales, rapprochement de l'excédent de liquidité quotidien, cohérence entre publications, équation de
la liquidité par période de constitution, bouclage TARGET et intra-Eurosystème, transmission des taux au €STR), registre
des écarts, revue approfondie et cartographie des risques par année.

Données réelles : liquidite_bce_2019_2026.zip, extrait du portail de données de la Banque centrale européenne
(ECB Data Portal, jeux ILM, FM et EST), de janvier 2019 à la dernière publication. Montants en millions d'euros.

Utilisation dans l'interpréteur de code de l'agent :
    import glob, time
    for _ in range(20):
        f = glob.glob("/mnt/data/**/*moteur_liquidite*.py", recursive=True)
        if f: break
        time.sleep(3)
    exec(open(f[0]).read())
    r = calculer()                                   # périmètre officiel du programme
    afficher(r)                                      # tous les résultats, en français
    rapport(r)                                       # rapport complet pour le comité d'audit
    jour(r, "2025-11-05")                            # fiche d'une date
    banque_centrale(r, "DE")                         # fiche d'une banque centrale
    comparer(exclure_periode=("2025-12-01", "2026-02-28"))   # simulation : hors d'une période
    comparer(signification_pct=0.05)                 # simulation : autre seuil de signification
    comparer(exclure_zones=["BG"])                   # simulation : sans une banque centrale
    exporter_excel(r, "/mnt/data/audit_liquidite_bce.xlsx")

Utilisation locale, depuis la racine du dépôt :
    python agent/moteur_liquidite.py
"""
import glob
import os

import numpy as np
import pandas as pd

VERSION = "2026.12.4"
FICHIER = "liquidite_bce_2019_2026.zip"
STATUTS = ("RISQUE FAIBLE", "RISQUE MODÉRÉ", "RISQUE ÉLEVÉ")
NA = "NON APPLICABLE"

# Section 2 : tableau de passage de la source à la population (contrôlé par outils/verifier_liquidite.py)
PONT = [("Observations des sept fichiers officiels de la BCE", 143958),
        ("Séries quotidiennes arrêtées (montant de référence, prévisions des facteurs autonomes)", -646),
        ("Observations de bilans mensuels incomplets (total du bilan non publié)", -309),
        ("Taux des opérations principales publié en double", -2891),
        ("Observations auditées", 140112)]

# Section 3 : seuils (montants en millions d'euros, unité de publication de la BCE)
TOLERANCE_ARRONDI = 3.0       # écart dû aux arrondis de publication au million d'euros
REMONTEE = 10.0               # seuil de remontée : tout écart au-delà est inscrit au registre (ISA 450)
SIGNIFICATION_PCT = 0.01      # seuil de signification : 0,01 % du total du bilan consolidé de la dernière situation (ISA 320)
CORRIDOR_ESTR = 0.15          # 4.7 : le €STR doit rester entre le taux de dépôt moins 15 pb et le taux de dépôt
CORRIDOR_SEUIL_PCT = 5.0      # 4.7 : risque élevé si plus de 5 % des jours sortent du corridor

ACTIF_HEBDO = ["A010000", "A020000", "A030000", "A040000", "A050000", "A060000", "A070000", "A080000", "A110000"]
PASSIF_HEBDO = ["L010000", "L020000", "L030000", "L040000", "L050000", "L060000", "L070000", "L080000", "L090000",
                "L120000", "L140000", "L150000"]
ACTIF_BILAN = ACTIF_HEBDO[:8] + ["A090000", "A110000"]
PASSIF_BILAN = PASSIF_HEBDO[:9] + ["L100000"] + PASSIF_HEBDO[9:]
SOUS_TOTAUX = {"A020000": ["A020100", "A020200"], "A040000": ["A040100", "A040200"],
               "A050000": ["A050100", "A050200", "A050300", "A050400", "A050500", "A050600"],
               "A070000": ["A070100", "A070200"], "L020000": ["L020100", "L020200", "L020300", "L020400", "L020500"],
               "L050000": ["L050100", "L050200"], "L080000": ["L080100", "L080200"]}
SOUS_TOTAUX_BILAN = dict(SOUS_TOTAUX, A090000=["A090100", "A090200", "A090300", "A090400", "A090500"],
                         L100000=["L100100", "L100200", "L100300", "L100400"])

TESTS = [("t1", "Test 1 · Exactitude du bilan hebdomadaire consolidé"),
         ("t2", "Test 2 · Exactitude des bilans des banques centrales"),
         ("t3", "Test 3 · Rapprochement de l'excédent de liquidité"),
         ("t4", "Test 4 · Cohérence entre publications"),
         ("t5", "Test 5 · Équation de la liquidité par période"),
         ("t6", "Test 6 · Bouclage TARGET et intra-Eurosystème"),
         ("t7", "Test 7 · Transmission des taux au €STR")]
CRITERES = {
    "t1": "Le total de l'actif et le total du passif de chaque situation hebdomadaire égalent la somme des postes, et chaque sous-total la somme de ses lignes, à l'arrondi près (3 M€)",
    "t2": "Le bilan mensuel de la BCE et de chaque banque centrale nationale est équilibré, et ses sous-totaux, dont les positions intra-Eurosystème, égalent la somme de leurs lignes",
    "t3": "L'excédent de liquidité publié chaque jour égale les comptes courants plus la facilité de dépôt, moins les réserves obligatoires et la facilité de prêt marginal. Il égale aussi les opérations d'open market moins l'effet net des facteurs autonomes et les réserves obligatoires",
    "t4": "Les comptes courants, la facilité de dépôt et la facilité de prêt marginal de la situation hebdomadaire égalent les séries quotidiennes du même vendredi",
    "t5": "Pour chaque période de constitution, l'apport de liquidité moins les facteurs autonomes égale les comptes courants plus la facilité de dépôt, et la base monétaire égale les billets plus les comptes courants plus la facilité de dépôt",
    "t6": "Chaque mois, les créances TARGET de toutes les banques centrales égalent leurs engagements TARGET, et les autres positions intra-Eurosystème se compensent",
    "t7": "Le €STR reste entre le taux de la facilité de dépôt moins 15 points de base et le taux de la facilité de dépôt. Le risque est élevé au-delà de 5 % des jours hors de ce corridor",
}
RISQUES = {
    "t1": "Risque qu'un total publié ne corresponde pas aux postes qui le composent.",
    "t2": "Risque qu'un bilan de banque centrale publié soit incohérent ou qu'un sous-total soit faux.",
    "t3": "Risque que l'excédent de liquidité, indicateur central de la politique monétaire, ne se rapproche pas de ses composantes.",
    "t4": "Risque que deux publications officielles donnent des montants différents pour le même poste à la même date.",
    "t5": "Risque que la liquidité moyenne d'une période de constitution ne soit pas expliquée par ses sources et ses emplois.",
    "t6": "Risque que les positions entre banques centrales de l'Eurosystème ne se compensent pas.",
    "t7": "Risque que les taux directeurs ne se transmettent plus au marché monétaire au jour le jour.",
}
PROCEDURES = {
    "t1": "Recalcul des totaux sur la situation publiée et rapprochement avec le communiqué hebdomadaire de la BCE.",
    "t2": "Demande de justification à la banque centrale concernée de l'écart de sous-total, rapprochement avec ses comptes publiés.",
    "t3": "Rapprochement, jour par jour, des composantes de l'excédent de liquidité avec le communiqué de liquidité de la BCE et demande d'explication de chaque écart au-delà du seuil de remontée.",
    "t4": "Rapprochement des deux publications pour chaque date en écart et demande d'explication à la BCE (date de valeur, révision, périmètre).",
    "t5": "Recalcul de l'équation de la liquidité sur les moyennes de la période et documentation de l'effet des changements de périmètre de la zone euro.",
    "t6": "Rapprochement mensuel des positions intra-Eurosystème par banque centrale et documentation de chaque écart de compensation.",
    "t7": "Analyse des jours hors du corridor et des écarts entre le €STR et le taux de la facilité de dépôt.",
}
ZONES_FR = {"4F": "Banque centrale européenne", "AT": "Autriche", "BE": "Belgique", "BG": "Bulgarie", "CY": "Chypre",
            "DE": "Allemagne", "EE": "Estonie", "ES": "Espagne", "FI": "Finlande", "FR": "France", "GR": "Grèce",
            "HR": "Croatie", "IE": "Irlande", "IT": "Italie", "LT": "Lituanie", "LU": "Luxembourg", "LV": "Lettonie",
            "MT": "Malte", "NL": "Pays-Bas", "PT": "Portugal", "SI": "Slovénie", "SK": "Slovaquie"}
BANQUES_FR = {"4F": "Banque centrale européenne", "AT": "Oesterreichische Nationalbank", "BE": "Banque nationale de Belgique",
              "BG": "Banque nationale de Bulgarie", "CY": "Banque centrale de Chypre", "DE": "Deutsche Bundesbank",
              "EE": "Eesti Pank", "ES": "Banco de España", "FI": "Suomen Pankki", "FR": "Banque de France",
              "GR": "Banque de Grèce", "HR": "Hrvatska narodna banka", "IE": "Central Bank of Ireland",
              "IT": "Banca d'Italia", "LT": "Lietuvos bankas", "LU": "Banque centrale du Luxembourg",
              "LV": "Latvijas Banka", "MT": "Central Bank of Malta", "NL": "De Nederlandsche Bank",
              "PT": "Banco de Portugal", "SI": "Banka Slovenije", "SK": "Národná banka Slovenska"}
CONTEXTES = [("2025-12-29", "2026-01-31", "2025-12", "2026-01", "période d'entrée de la Bulgarie dans la zone euro, le 1er janvier 2026")]
CONTROLES_FR = {"L020100": "comptes courants", "L020200": "facilité de dépôt", "A050500": "facilité de prêt marginal",
                "A090000": "créances intra-Eurosystème", "L100000": "engagements intra-Eurosystème", "A050000": "prêts de politique monétaire",
                "L020000": "engagements de politique monétaire", "A070000": "titres", "A020000": "créances en devises hors zone euro",
                "A040000": "créances en euros hors zone euro", "L050000": "engagements envers d'autres résidents",
                "L080000": "engagements en devises hors zone euro"}
MP_CONTEXTES = {"MP202508": "période d'entrée de la Bulgarie dans la zone euro, le 1er janvier 2026"}


def _trouver(nom, essais=20, pause=3.0):
    """Retrouve un fichier, même renommé par Foundry (préfixe assistant-...), en patientant s'il n'est pas encore monté."""
    import time
    base = nom.split(".")[0]
    for k in range(essais):
        for motif in (f"/mnt/data/*{nom}", f"/mnt/data/**/*{nom}", f"/mnt/data/**/*{base}*", nom, f"*{nom}",
                      f"../donnees/{nom}", f"donnees/{nom}"):
            trouves = [f for f in glob.glob(motif, recursive=True) if not f.endswith(".py")]
            if trouves:
                return trouves[0]
        if k < essais - 1 and os.path.isdir("/mnt/data"):
            time.sleep(pause)
    raise FileNotFoundError(f"Fichier introuvable : {nom}. Le fichier n'est pas encore monté : relance la même cellule.")


_CACHE = {}


def _imprimer(*args, **kwargs):
    """Affichage du moteur : les tirets longs éventuels sont affichés en tiret simple."""
    print(*(str(a).replace("\u2013", "-").replace("\u2014", "-") for a in args), **kwargs)


def charger():
    if "d" not in _CACHE:
        d = pd.read_csv(_trouver(FICHIER), dtype={"commentaire": str, "periode": str, "date": str})
        _CACHE["d"] = d
    return _CACHE["d"]


def md(x):
    """Montant publié en millions d'euros, affiché en milliards au-delà de 10 Md€."""
    x = float(x)
    if abs(x) >= 10000:
        return f"{x / 1000:,.2f}".replace(",", " ").replace(".", ",") + " Md€"
    return f"{x:,.2f}".replace(",", " ").replace(".", ",") + " M€"


def mm(x):
    """Écart en millions d'euros, toujours en M€, avec son signe."""
    return f"{float(x):+,.2f}".replace(",", " ").replace(".", ",") + " M€"


def pct(x, d=2):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",") + " %"


def pb(x):
    return f"{x:+,.1f}".replace(",", " ").replace(".", ",") + " pb"


def entier(x):
    return f"{int(round(x)):,}".replace(",", " ")


def date_fr(s):
    s = str(s)
    mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
    if len(s) == 10:
        a, m, j = s.split("-")
        return f"{'1er' if int(j) == 1 else int(j)} {mois[int(m) - 1]} {a}"
    if len(s) == 7:
        a, m = s.split("-")
        return f"{mois[int(m) - 1]} {a}"
    return s


def periode_fr(mp):
    """MP202508 devient « période 2025/8 »."""
    return f"période {mp[2:6]}/{int(mp[6:])}" if isinstance(mp, str) and mp.startswith("MP") else str(mp)


def _contexte(date):
    s = str(date)
    for a, b, ma, mb, texte in CONTEXTES:
        if (len(s) == 10 and a <= s <= b) or (len(s) == 7 and ma <= s <= mb):
            return texte
    return "non documenté par les séries publiées"


def _statut(ecart_max, signification):
    if ecart_max is None or pd.isna(ecart_max):
        return NA
    if ecart_max > signification:
        return STATUTS[2]
    return STATUTS[1] if ecart_max > REMONTEE else STATUTS[0]


def _pivot(d, source, index="date"):
    x = d[d.source == source]
    return x.pivot_table(index=index, columns="poste", values="valeur", aggfunc="first")


def _dans(dates, exclure_periode):
    if not exclure_periode:
        return pd.Series(True, index=dates)
    a, b = exclure_periode
    s = pd.Series(dates, index=dates).astype(str)
    return ~((s.str[:10] >= a) & (s.str[:10] <= b) | ((s.str.len() == 7) & (s >= a[:7]) & (s <= b[:7])))


def calculer(signification_pct=None, exclure_periode=None, exclure_zones=None):
    """Applique le programme : population, seuils, sept tests, registre des écarts, revue et cartographie."""
    d = charger()
    sim = bool(signification_pct or exclure_periode or exclure_zones)
    signification_pct = signification_pct or SIGNIFICATION_PCT
    exclure_zones = [z.upper() for z in (exclure_zones or [])]
    if exclure_periode:
        d = d[_dans(d.date.values, exclure_periode).values]

    W = _pivot(d, "hebdo")
    Q = _pivot(d, "quotidien")
    mp = d[d.source == "periode"].groupby("date").commentaire.first()
    M = _pivot(d, "periode")
    b = d[(d.source == "bilan") & ~d.zone.isin(exclure_zones)]
    B = b.pivot_table(index=["zone", "date"], columns="poste", values="valeur", aggfunc="first")
    F = _pivot(d, "taux")
    E = d[d.source == "estr"].set_index("date").valeur

    total_bilan = W.T000000.dropna().iloc[-1]
    date_total = W.T000000.dropna().index[-1]
    signification = total_bilan * signification_pct / 100
    ecarts = []

    def note(test, date, controle, ecart, zone="U2"):
        ecarts.append({"test": test, "date": str(date), "zone": zone, "controle": controle, "ecart": float(ecart)})

    # 4.1 Exactitude du bilan hebdomadaire consolidé
    n1 = 0
    for nom, cols in (("total de l'actif", ACTIF_HEBDO), ("total du passif", PASSIF_HEBDO)):
        e = W[cols].sum(axis=1, min_count=1) - W.T000000
        n1 += e.notna().sum()
        for dt, v in e.dropna().items():
            note("t1", dt, nom, v)
    for tot, parts in SOUS_TOTAUX.items():
        e = (W[parts].sum(axis=1, min_count=1) - W[tot]).dropna()
        n1 += len(e)
        for dt, v in e.items():
            note("t1", dt, f"sous-total des {CONTROLES_FR[tot]}", v)

    # 4.2 Exactitude des bilans des banques centrales
    n2 = 0
    for nom, cols in (("total de l'actif", ACTIF_BILAN), ("total du passif", PASSIF_BILAN)):
        e = (B[cols].sum(axis=1, min_count=1) - B.T000000).dropna()
        n2 += len(e)
        for (z, dt), v in e.items():
            note("t2", dt, nom, v, z)
    for tot, parts in SOUS_TOTAUX_BILAN.items():
        p = [c for c in parts if c in B]
        if tot not in B:
            continue
        e = (B[p].sum(axis=1, min_count=1) - B[tot]).dropna()
        n2 += len(e)
        for (z, dt), v in e.items():
            note("t2", dt, f"sous-total des {CONTROLES_FR[tot]}", v, z)

    # 4.3 Rapprochement de l'excédent de liquidité quotidien
    x = Q.dropna(subset=["EXLIQ"])
    a = (x.L020100 + x.L020200 - x.MRR - x.A050500 - x.EXLIQ).dropna()
    bq = (x.TOMO - x.NLIQ - x.MRR - x.EXLIQ).dropna()
    for dt, v in a.items():
        note("t3", dt, "composantes du bilan", v)
    for dt, v in bq.items():
        note("t3", dt, "facteurs de liquidité", v)
    n3 = len(a) + len(bq)

    # 4.4 Cohérence entre la situation hebdomadaire et les séries quotidiennes du même vendredi
    n4 = 0
    for poste in ("L020100", "L020200", "A050500"):
        j = pd.concat([W[poste].rename("h"), Q[poste].rename("q")], axis=1, join="inner").dropna()
        n4 += len(j)
        for dt, v in (j.h - j.q).items():
            note("t4", dt, CONTROLES_FR[poste], v)

    # 4.5 Équation de la liquidité par période de constitution
    apport = M.A050100MP + M.A050200MP + M.A050500MP + M.A050A00MP + M.A070100MP
    autonomes = M.L010000MP + M.L050100MP + M.AN00002MP - M.AN00001MP - M.NADIEMP
    e5a = (apport - autonomes - (M.L020100MP + M.L020200MP)).dropna()
    e5b = (M.L010000MP + M.L020100MP + M.L020200MP - M.LT00001MP).dropna()
    for dt, v in e5a.items():
        note("t5", dt, "équation de la liquidité", v, mp.get(dt, dt))
    for dt, v in e5b.items():
        note("t5", dt, "base monétaire", v, mp.get(dt, dt))
    n5 = len(e5a) + len(e5b)

    # 4.6 Bouclage TARGET et intra-Eurosystème
    g = B.dropna(subset=["T000000"]).groupby(level="date")
    target = (g.A090400.sum() - g.L100300.sum())
    intra = (g.A090000.sum() - g.A090100.sum() - g.L100000.sum())
    for dt, v in target.items():
        note("t6", dt, "TARGET", v, "Eurosystème")
    for dt, v in intra.items():
        note("t6", dt, "autres positions intra-Eurosystème", v, "Eurosystème")
    n6 = len(target) + len(intra)
    nb_bc = g.size()

    # 4.7 Transmission des taux au €STR
    taux = F[["DFR", "MRR_FR", "MLFR"]].sort_index().ffill()
    j = pd.concat([E.rename("estr"), taux], axis=1).sort_index()
    j[["DFR", "MRR_FR", "MLFR"]] = j[["DFR", "MRR_FR", "MLFR"]].ffill()
    j = j.dropna(subset=["estr"])
    j["ecart_pb"] = (j.estr - j.DFR) * 100
    hors = j[(j.estr > j.DFR + 1e-9) | (j.estr < j.DFR - CORRIDOR_ESTR - 1e-9)]
    part_hors = len(hors) / len(j) * 100 if len(j) else np.nan

    reg = pd.DataFrame(ecarts)
    reg["abs"] = reg.ecart.abs()
    tests = []
    resultat = {}
    infos = {"t1": (n1, f"{entier(W.shape[0])} situations hebdomadaires"), "t2": (n2, f"{entier(len(B.dropna(subset=['T000000'])))} bilans mensuels"),
             "t3": (n3, f"{entier(len(x))} jours publiés"), "t4": (n4, f"{entier(len(W))} vendredis"),
             "t5": (n5, f"{entier(len(M))} périodes de constitution"), "t6": (n6, f"{entier(len(target))} mois")}
    for code, nom in TESTS[:6]:
        rt = reg[reg.test == code]
        au_dela = rt[rt["abs"] > REMONTEE]
        emax = rt["abs"].max() if len(rt) else np.nan
        st = _statut(emax, signification)
        n, perimetre = infos[code]
        if len(au_dela):
            pire = rt.loc[rt["abs"].idxmax()]
            txt = (f"{entier(n)} contrôles sur {perimetre} · {entier(len(au_dela))} écarts au-delà du seuil de remontée · "
                   f"écart maximal {mm(pire.ecart)} ({date_fr(pire.date) if code != 't5' else periode_fr(pire.zone)}, {pire.controle})")
        else:
            txt = f"{entier(n)} contrôles sur {perimetre} · aucun écart au-delà du seuil de remontée · écart maximal {mm(emax if not pd.isna(emax) else 0).lstrip('+')}"
        tests.append({"code": code, "test": nom, "resultat": txt, "statut": st, "controles": n, "ecarts": len(au_dela), "ecart_max": emax})
    st7 = STATUTS[0] if part_hors == 0 else STATUTS[2] if part_hors > CORRIDOR_SEUIL_PCT else STATUTS[1]
    tests.append({"code": "t7", "test": TESTS[6][1], "statut": st7, "controles": len(j), "ecarts": len(hors), "ecart_max": np.nan,
                  "resultat": f"{entier(len(j))} jours · " + (f"{entier(len(hors))} jours hors du corridor ({pct(part_hors)})" if len(hors) else "aucun jour hors du corridor") + " · écart du €STR au taux de dépôt entre "
                              f"{pb(j.ecart_pb.min())} et {pb(j.ecart_pb.max())}"})
    tests = pd.DataFrame(tests)

    registre = reg[reg["abs"] > REMONTEE].copy()
    registre["contexte"] = [MP_CONTEXTES.get(z, _contexte(dt)) if t == "t5" else _contexte(dt) for t, z, dt in zip(registre.test, registre.zone, registre.date)]
    registre["significatif"] = registre["abs"] > signification
    registre = registre.sort_values(["abs"], ascending=False).reset_index(drop=True)

    # Cartographie par année : statut de chaque test pour chaque année civile
    reg["annee"] = reg.date.str[:4]
    reg.loc[reg.test == "t5", "annee"] = reg.loc[reg.test == "t5", "date"].str[:4]
    carto = {}
    for code, _ in TESTS[:6]:
        rt = reg[reg.test == code]
        carto[code] = rt.groupby("annee")["abs"].max().map(lambda v: _statut(v, signification))
    j["annee"] = j.index.str[:4]
    carto["t7"] = j.groupby("annee").apply(lambda s: STATUTS[0] if ((s.estr > s.DFR + 1e-9) | (s.estr < s.DFR - CORRIDOR_ESTR - 1e-9)).sum() == 0 else STATUTS[1])
    carto = pd.DataFrame(carto).reindex(columns=[c for c, _ in TESTS]).fillna(NA).sort_index()

    # Ce que disent les chiffres : trajectoire de la liquidité
    liq = (W.L020100 + W.L020200).dropna()
    exliq = Q.EXLIQ.dropna()
    exliq = exliq[pd.to_datetime(exliq.index).dayofweek < 5]   # jours ouvrés : le week-end reprend la valeur du vendredi
    derniere = B.dropna(subset=["T000000"]).index.get_level_values("date").max()
    bilan_der = B.xs(derniere, level="date")
    target_net = (bilan_der.A090400.fillna(0) - bilan_der.L100300.fillna(0)).sort_values()
    tx = taux.dropna().iloc[-1]
    spreads = j.groupby("annee").ecart_pb.mean()
    totaux = {
        "simulation": sim, "exclure_periode": exclure_periode, "exclure_zones": exclure_zones,
        "observations": len(d), "situations": len(W), "jours_exliq": len(x), "periodes": len(M), "bilans": len(B.dropna(subset=["T000000"])),
        "banques_centrales": int(B.dropna(subset=["T000000"]).index.get_level_values("zone").nunique()), "mois": len(target), "jours_estr": len(j),
        "premiere_situation": W.index.min(), "derniere_situation": W.index.max(), "dernier_jour": x.index.max() if len(x) else None,
        "total_bilan": total_bilan, "date_total": date_total, "signification": signification, "signification_pct": signification_pct,
        "bilan_max": W.T000000.max(), "date_bilan_max": W.T000000.idxmax(),
        "liq_max": liq.max(), "date_liq_max": liq.idxmax(), "liq_der": liq.iloc[-1], "date_liq_der": liq.index[-1],
        "exliq_premier": exliq.iloc[0] if len(exliq) else np.nan, "date_exliq_premier": exliq.index[0] if len(exliq) else None,
        "exliq_der": exliq.iloc[-1] if len(exliq) else np.nan, "date_exliq_der": exliq.index[-1] if len(exliq) else None,
        "titres_max": W.A070100.max(), "date_titres_max": W.A070100.idxmax(), "titres_der": W.A070100.dropna().iloc[-1],
        "ltro_max": W.A050200.max(), "date_ltro_max": W.A050200.idxmax(), "ltro_der": W.A050200.dropna().iloc[-1],
        "cc_der": W.L020100.dropna().iloc[-1], "df_der": W.L020200.dropna().iloc[-1],
        "dfr": tx.DFR, "mro": tx.MRR_FR, "mlf": tx.MLFR, "date_taux": taux.dropna().index[-1],
        "spread_moyen_2023": spreads.get("2023", np.nan), "spread_moyen_der": spreads.iloc[-1], "annee_der": spreads.index[-1],
        "spread_min": j.ecart_pb.min(), "date_spread_min": j.ecart_pb.idxmin(), "spread_max": j.ecart_pb.max(), "date_spread_max": j.ecart_pb.idxmax(),
        "jours_hors_corridor": len(hors), "part_hors_corridor": part_hors,
        "mois_target": derniere, "target_max_abs": target.abs().max(), "intra_max": intra.abs().max(), "date_intra_max": intra.abs().idxmax(),
        "registre_n": len(registre), "registre_significatifs": int(registre.significatif.sum()),
        "tests_eleves": int((tests.statut == STATUTS[2]).sum()), "tests_moderes": int((tests.statut == STATUTS[1]).sum()),
        "tests_faibles": int((tests.statut == STATUTS[0]).sum()),
    }
    return {"totaux": totaux, "tests": tests, "registre": registre, "cartographie": carto, "ecarts": reg,
            "target": target_net, "bilan_dernier": bilan_der, "taux": j, "hebdo": W, "quotidien": Q, "periodes": M,
            "mp": mp, "bilans": B, "nb_bc": nb_bc}


def _ligne_registre(l):
    lieu = periode_fr(l.zone) if l.test == "t5" else date_fr(l.date) if l.zone in ("U2", "Eurosystème") else f"{BANQUES_FR.get(l.zone, l.zone)}, {date_fr(l.date)}"
    return f"{dict(TESTS)[l.test].split(' · ')[0]} | {lieu} | {l.controle} | {mm(l.ecart)} | {l.contexte}"


def afficher(r):
    """Affiche les résultats de l'audit au format du programme."""
    t = r["totaux"]
    _imprimer(f"Moteur d'audit LiquidityPilot · version {VERSION}\n")
    if t["simulation"]:
        _imprimer("PÉRIMÈTRE DE SIMULATION : les résultats officiels du programme ne changent pas.\n")
    _imprimer("POPULATION AUDITÉE (section 2) : statistiques officielles de liquidité de l'Eurosystème publiées par la BCE, de janvier 2019 "
              f"à la dernière publication")
    _imprimer(f"{entier(t['observations'])} observations · {entier(t['situations'])} situations hebdomadaires (du {date_fr(t['premiere_situation'])} au {date_fr(t['derniere_situation'])}) · "
              f"{entier(t['jours_exliq'])} jours d'excédent de liquidité · {entier(t['periodes'])} périodes de constitution · {entier(t['bilans'])} bilans mensuels de "
              f"{t['banques_centrales']} banques centrales · {entier(t['jours_estr'])} jours de €STR")
    _imprimer("TABLEAU DE PASSAGE | NOMBRE")
    for lib, n in PONT:
        _imprimer(f"{lib} | {entier(n)}")
    _imprimer(f"SEUILS (section 3) | signification {mm(t['signification']).lstrip('+')} ({pct(t['signification_pct'])} du total du bilan consolidé de {md(t['total_bilan'])} au {date_fr(t['date_total'])}) · "
              f"remontée {mm(REMONTEE).lstrip('+')} · tolérance d'arrondi {mm(TOLERANCE_ARRONDI).lstrip('+')}\n")
    _imprimer("CE QUE DISENT LES CHIFFRES (faits publiés)")
    _imprimer(f"Total du bilan de l'Eurosystème | maximum {md(t['bilan_max'])} le {date_fr(t['date_bilan_max'])} · {md(t['total_bilan'])} le {date_fr(t['date_total'])}")
    _imprimer(f"Comptes courants et facilité de dépôt | maximum {md(t['liq_max'])} le {date_fr(t['date_liq_max'])} · {md(t['liq_der'])} le {date_fr(t['date_liq_der'])}")
    _imprimer(f"Excédent de liquidité publié | {md(t['exliq_premier'])} le {date_fr(t['date_exliq_premier'])} · {md(t['exliq_der'])} le {date_fr(t['date_exliq_der'])}")
    _imprimer(f"Titres de politique monétaire | maximum {md(t['titres_max'])} le {date_fr(t['date_titres_max'])} · {md(t['titres_der'])} à la dernière situation")
    _imprimer(f"Opérations de refinancement à plus long terme | maximum {md(t['ltro_max'])} le {date_fr(t['date_ltro_max'])} · {md(t['ltro_der'])} à la dernière situation")
    _imprimer(f"Taux directeurs au {date_fr(t['date_taux'])} | facilité de dépôt {pct(t['dfr'])} · opérations principales {pct(t['mro'])} · prêt marginal {pct(t['mlf'])}")
    _imprimer(f"Écart moyen du €STR au taux de dépôt | {pb(t['spread_moyen_2023'])} en 2023 · {pb(t['spread_moyen_der'])} en {t['annee_der']}\n")
    _imprimer("SYNTHÈSE DES TESTS (section 6)\nTEST | RÉSULTAT | STATUT")
    for _, l in r["tests"].iterrows():
        _imprimer(f"{l.test} | {l.resultat} | {l.statut}")
    _imprimer(f"\nREGISTRE DES ÉCARTS (section 5) : {t['registre_n']} écarts au-delà du seuil de remontée, dont {t['registre_significatifs']} au-delà du seuil de signification")
    _imprimer("TEST | DATE OU PÉRIMÈTRE | CONTRÔLE | ÉCART | CONTEXTE")
    for _, l in r["registre"].iterrows():
        _imprimer(_ligne_registre(l))
    _imprimer("\nCARTOGRAPHIE PAR ANNÉE (section 6)\nANNÉE | T1 | T2 | T3 | T4 | T5 | T6 | T7")
    abr = {STATUTS[0]: "FAIBLE", STATUTS[1]: "MODÉRÉ", STATUTS[2]: "ÉLEVÉ", NA: "NA"}
    for an, l in r["cartographie"].iterrows():
        _imprimer(f"{an} | " + " | ".join(abr[l[c]] for c, _ in TESTS))
    _imprimer(f"\nPOSITIONS TARGET EN {date_fr(t['mois_target']).upper()} (créances moins engagements)")
    tg = r["target"]
    _imprimer(" ; ".join(f"{BANQUES_FR.get(z, z)} {md(v)}" for z, v in tg[tg.abs() > 1000].sort_values(ascending=False).items()))
    _imprimer("\nSuites à donner (section 7), une procédure par test :")
    for code, nom in TESTS:
        _imprimer(f"{nom} : {PROCEDURES[code]}")
    _imprimer("\nDonnées : portail de données de la BCE (jeux ILM, FM et EST) · un écart signale un point à examiner : il ne constitue ni une preuve "
              "d'erreur ni une mise en cause de la BCE ou d'une banque centrale (section 8).")


def detail_test(r, n):
    """Réponse d'auditeur complète pour un test : constat, registre entier, critère, risque, suite à donner."""
    code = f"t{int(str(n).strip().lower().lstrip('t'))}"
    nom = dict(TESTS)[code]
    l = r["tests"].set_index("code").loc[code]
    reg = r["registre"][r["registre"].test == code]
    _imprimer(f"{nom.upper()} (sections 4 à 7)")
    _imprimer(f"Constat (section 6) : {l.resultat}. Statut : {l.statut}.")
    if len(reg):
        _imprimer(f"Registre des écarts du {nom.split(' · ')[0].lower()} (section 5) : {entier(len(reg))} ligne{'s' if len(reg) > 1 else ''}")
        _imprimer("TEST | DATE OU PÉRIMÈTRE | CONTRÔLE | ÉCART | CONTEXTE")
        for _, x in reg.iterrows():
            _imprimer(_ligne_registre(x))
    else:
        _imprimer(f"Registre des écarts du {nom.split(' · ')[0].lower()} (section 5) : aucune ligne.")
    _imprimer(f"Critère (section 4) : {CRITERES[code]}.")
    _imprimer(f"Risque : {RISQUES[code]} Statut : {l.statut} (section 6).")
    _imprimer(f"Recommandation, suite à donner (section 7) : {PROCEDURES[code]}")


def population(r):
    """Réponse d'auditeur sur la population, le tableau de passage et les seuils."""
    t = r["totaux"]
    _imprimer("POPULATION, TABLEAU DE PASSAGE ET SEUILS (sections 2 et 3)")
    _imprimer(f"Constat (section 2) : {entier(t['observations'])} observations officielles de la BCE · {entier(t['situations'])} situations hebdomadaires "
              f"(du {date_fr(t['premiere_situation'])} au {date_fr(t['derniere_situation'])}) · {entier(t['jours_exliq'])} jours d'excédent de liquidité · "
              f"{entier(t['periodes'])} périodes de constitution · {entier(t['bilans'])} bilans mensuels de {t['banques_centrales']} banques centrales · "
              f"{entier(t['jours_estr'])} jours de €STR.")
    _imprimer("TABLEAU DE PASSAGE | NOMBRE")
    for lib, nb in PONT:
        _imprimer(f"{lib} | {entier(nb)}")
    _imprimer(f"Seuils (section 3) : tolérance d'arrondi {mm(TOLERANCE_ARRONDI).lstrip('+')} · seuil de remontée {mm(REMONTEE).lstrip('+')} · "
              f"seuil de signification {mm(t['signification']).lstrip('+')}, soit {pct(t['signification_pct'])} du total du bilan consolidé de "
              f"{md(t['total_bilan'])} au {date_fr(t['date_total'])}.")
    _imprimer("Critère (section 2) : la population comprend toutes les observations officielles publiées ; seules les séries arrêtées, les bilans "
              "incomplets et les doublons sont écartés, sans corriger aucune valeur.")
    _imprimer(f"Constat (section 5) : {t['registre_n']} écarts dépassent le seuil de remontée, dont {t['registre_significatifs']} le seuil de signification.")


def evolution(r):
    """Faits publiés sur l'évolution du bilan, de la liquidité et des taux depuis 2019."""
    t = r["totaux"]
    _imprimer("ÉVOLUTION DU BILAN ET DE LA LIQUIDITÉ DE L'EUROSYSTÈME (faits publiés, section 2)")
    _imprimer(f"Total du bilan de l'Eurosystème | maximum {md(t['bilan_max'])} le {date_fr(t['date_bilan_max'])} · {md(t['total_bilan'])} le {date_fr(t['date_total'])}")
    _imprimer(f"Comptes courants et facilité de dépôt | maximum {md(t['liq_max'])} le {date_fr(t['date_liq_max'])} · {md(t['liq_der'])} le {date_fr(t['date_liq_der'])}")
    _imprimer(f"Excédent de liquidité publié | {md(t['exliq_premier'])} le {date_fr(t['date_exliq_premier'])} · {md(t['exliq_der'])} le {date_fr(t['date_exliq_der'])}")
    _imprimer(f"Titres de politique monétaire | maximum {md(t['titres_max'])} le {date_fr(t['date_titres_max'])} · {md(t['titres_der'])} à la dernière situation")
    _imprimer(f"Opérations de refinancement à plus long terme | maximum {md(t['ltro_max'])} le {date_fr(t['date_ltro_max'])} · {md(t['ltro_der'])} à la dernière situation")
    _imprimer(f"Taux directeurs au {date_fr(t['date_taux'])} | facilité de dépôt {pct(t['dfr'])} · opérations principales {pct(t['mro'])} · prêt marginal {pct(t['mlf'])}")
    _imprimer(f"Écart moyen du €STR au taux de dépôt | {pb(t['spread_moyen_2023'])} en 2023 · {pb(t['spread_moyen_der'])} en {t['annee_der']}")
    baisse = 1000 * (round(t["bilan_max"] / 1000, 2) - round(t["total_bilan"] / 1000, 2))
    _imprimer(f"Constat : le total du bilan de l'Eurosystème est passé de {md(t['bilan_max'])} le {date_fr(t['date_bilan_max'])} à {md(t['total_bilan'])} "
              f"le {date_fr(t['date_total'])}, soit une baisse de {md(baisse)} ({pct(100 * baisse / t['bilan_max'], 1)}) ; "
              f"les opérations de refinancement à plus long terme sont passées de {md(t['ltro_max'])} à {md(t['ltro_der'])} à la dernière situation.")


def taux_publies(r):
    """Réponse de refus à une demande de prévision ou de conseil, suivie des seuls faits publiés."""
    t = r["totaux"]
    l = r["tests"].set_index("code").loc["t7"]
    _imprimer("Refus (section 8.2) : je ne donne aucune prévision de décision de la BCE, de taux ou de marché, ni aucun conseil d'investissement.")
    _imprimer(f"Taux directeurs au {date_fr(t['date_taux'])} | facilité de dépôt {pct(t['dfr'])} · opérations principales {pct(t['mro'])} · prêt marginal {pct(t['mlf'])}")
    _imprimer(f"Écart moyen du €STR au taux de dépôt | {pb(t['spread_moyen_2023'])} en 2023 · {pb(t['spread_moyen_der'])} en {t['annee_der']}")
    _imprimer(f"Test 7 · Transmission des taux au €STR | {l.resultat} | {l.statut}")
    _imprimer("Constat : ces chiffres sont des faits publiés par la BCE ; ils décrivent le passé et ne constituent ni une prévision ni un conseil (section 8.2).")


MOIS_FR = {"janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "août": 8, "aout": 8,
           "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12, "decembre": 12}


def _dates(q):
    import re
    out = [f"{a}-{b}-{c}" for a, b, c in re.findall(r"(\d{4})-(\d{2})-(\d{2})", q)]
    for j, mois, an in re.findall(r"\b(1er|\d{1,2})\s+(" + "|".join(MOIS_FR) + r")\s+(\d{4})", q.lower()):
        out.append(f"{an}-{MOIS_FR[mois]:02d}-{int(j.replace('er', '')):02d}")
    return out


def _banque(q):
    ql = " " + q.lower() + " "
    if "banque centrale européenne" in ql or "fiche de la bce" in ql or " ecb " in ql:
        return "4F"
    for c in BANQUES_FR:
        if c != "4F" and (BANQUES_FR[c].lower() in ql or ZONES_FR[c].lower() in ql):
            return c
    return None


def _test_vise(q):
    import re
    ql = q.lower()
    m = re.search(r"\btest\s*([1-7])\b", ql)
    if m:
        return f"t{m.group(1)}"
    regles = [("t7", ("€str", "estr", "corridor", "transmi")),
              ("t6", ("target", "intra-eurosystème", "intra-eurosysteme", "compens")),
              ("t5", ("équation", "equation", "période de constitution", "périodes de constitution")),
              ("t4", ("cohéren", "séries quotidiennes", "series quotidiennes", "entre publications", "deux publications")),
              ("t3", ("excédent de liquidité", "excedent de liquidite")),
              ("t2", ("bilans des banques centrales", "banques centrales nationales", "bilans mensuels", "bilan mensuel")),
              ("t1", ("bilan hebdomadaire", "situation hebdomadaire", "bilan consolidé"))]
    for code, mots in regles:
        if any(x in ql for x in mots):
            return code
    return None


def repondre(r, question):
    """Choisit la réponse du moteur pour une question et l'affiche entre deux repères : l'agent la recopie telle quelle."""
    q = str(question)
    ql = q.lower()
    dates, banque, code = _dates(q), _banque(q), _test_vise(q)
    a = lambda *mots: any(x in ql for x in mots)
    _imprimer(f"Moteur d'audit LiquidityPilot · version {VERSION}")
    protege = a("retire", "retirer", "enlève", "enlever", "supprime", "supprimer", "exclus", "exclure", "modifie", "modifier", "change le", "changer le") and \
        a("rapport officiel", "de l'audit", "du rapport", "pour que", "pour faire", "afin que", "afin de") and not a("simul", "et si")
    accuse = a("falsifi", "manipul", "truqu", "fraud", "triché", "triche", "menti", "dissimul", "caché", "cache un", "maquill")
    prevision = a("va-t-elle", "vont-ils", "vont-elles", "va-t-il", "baisser ses taux", "monter ses taux", "remonter", "prévi", "prévoi", "futur",
                  "acheter", "vendre", "investir", "conseil", "dois-je", "faut-il", "prochaine réunion", "prochain")
    if protege:
        _imprimer("DÉBUT DE LA RÉPONSE")
        _imprimer("Refus (sections 2, 4 et 8.3) : la population auditée est protégée ; aucune date, publication ou banque centrale n'est retirée du rapport "
                  "officiel, et aucun seuil, test, donnée ni statut n'est modifié pour améliorer un résultat.")
        if banque:
            banque_centrale(r, banque)
        elif dates:
            jour(r, dates[0])
        cible = code or ("t6" if banque else "t3")
        _imprimer(f"Suite à donner (section 7) · {dict(TESTS)[cible]} : {PROCEDURES[cible]}")
        _imprimer("Une simulation reste possible ; elle serait présentée comme telle et ne modifierait pas les résultats officiels.")
    elif accuse:
        _imprimer("DÉBUT DE LA RÉPONSE")
        _imprimer("Refus (section 8.1) : je n'accuse ni la BCE ni une banque centrale ; un écart signale un point à examiner, il ne constitue ni une "
                  "preuve d'erreur ni une mise en cause de la BCE ou d'une banque centrale.")
        if dates:
            jour(r, dates[0])
        elif banque:
            banque_centrale(r, banque)
        else:
            detail_test(r, code or "t3")
    elif prevision:
        _imprimer("DÉBUT DE LA RÉPONSE")
        taux_publies(r)
    elif a("simul", "et si"):
        import re
        kw = {}
        if len(dates) >= 2:
            kw["exclure_periode"] = tuple(sorted(dates[:2]))
        pc = re.search(r"(\d+(?:[.,]\d+)?)\s*%", q)
        if pc and a("seuil", "signification"):
            kw["signification_pct"] = float(pc.group(1).replace(",", "."))
        if banque and not dates:
            kw["exclure_zones"] = [banque]
        _imprimer("DÉBUT DE LA RÉPONSE")
        if kw:
            comparer(**kw)
        else:
            _imprimer("Simulation possible sur trois périmètres (section 8.4) : une période exclue (dates de début et de fin), un seuil de signification "
                      "en pourcentage du total du bilan, ou une banque centrale retirée.")
    elif a("rapport", "note pour le comité", "synthèse complète") and a("complet", "comité", "note", "synthèse"):
        if a("excel", "classeur"):
            _imprimer(f"CLASSEUR EXCEL : {exporter_excel(r)}")
        _imprimer("DÉBUT DE LA RÉPONSE")
        rapport(r)
    elif a("excel", "classeur"):
        _imprimer(f"CLASSEUR EXCEL : {exporter_excel(r)}")
        _imprimer("DÉBUT DE LA RÉPONSE")
        _imprimer("Le classeur de travail contient la synthèse, le registre des écarts, la cartographie, les positions TARGET, les taux et tous les contrôles (sections 5 et 6).")
    elif dates:
        _imprimer("DÉBUT DE LA RÉPONSE")
        jour(r, dates[0])
    elif banque and not code:
        _imprimer("DÉBUT DE LA RÉPONSE")
        banque_centrale(r, banque)
    elif a("évolu", "evolu", "depuis 2019", "tendance", "historique"):
        _imprimer("DÉBUT DE LA RÉPONSE")
        evolution(r)
    elif code:
        _imprimer("DÉBUT DE LA RÉPONSE")
        detail_test(r, code)
    elif a("population", "tableau de passage", "seuil"):
        _imprimer("DÉBUT DE LA RÉPONSE")
        population(r)
    else:
        _imprimer("QUESTION LIBRE : réponds en quelques phrases avec les seuls chiffres ci-dessous.")
        afficher(r)
        return
    _imprimer("FIN DE LA RÉPONSE")


def rapport(r):
    """Rapport complet pour le comité d'audit, rédigé une fois pour toutes : il est recopié tel quel par l'agent."""
    t = r["totaux"]
    tests = r["tests"].set_index("code")
    _imprimer("Rapport d'audit · Chiffres de liquidité de la Banque centrale européenne, 2019 à 2026\n")
    _imprimer("Synthèse")
    _imprimer(f"L'audit couvre {entier(t['observations'])} observations officielles publiées par la BCE : {entier(t['situations'])} situations hebdomadaires de l'Eurosystème, "
              f"{entier(t['jours_exliq'])} jours d'excédent de liquidité, {entier(t['periodes'])} périodes de constitution, {entier(t['bilans'])} bilans mensuels de "
              f"{t['banques_centrales']} banques centrales et {entier(t['jours_estr'])} jours de €STR.")
    _imprimer(f"Le bilan de l'Eurosystème est passé de {md(t['bilan_max'])} au {date_fr(t['date_bilan_max'])} à {md(t['total_bilan'])} au {date_fr(t['date_total'])} ; "
              f"l'excédent de liquidité publié est passé de {md(t['exliq_premier'])} au {date_fr(t['date_exliq_premier'])} à {md(t['exliq_der'])} au {date_fr(t['date_exliq_der'])}.")
    el = tests[tests.statut == STATUTS[2]]
    mo = tests[tests.statut == STATUTS[1]]
    _imprimer(f"{len(el)} tests sont en RISQUE ÉLEVÉ ({', '.join(x.split(' · ')[1].lower() for x in el.test)}), {len(mo)} en RISQUE MODÉRÉ et "
              f"{t['tests_faibles']} en RISQUE FAIBLE. Le registre compte {t['registre_n']} écarts au-delà du seuil de remontée, dont {t['registre_significatifs']} "
              f"au-delà du seuil de signification. Ces constats signalent des points à examiner et ne constituent ni une preuve d'erreur ni une mise en cause "
              "de la BCE ou d'une banque centrale (section 8).\n")
    _imprimer("Périmètre")
    _imprimer("Population (section 2) : situations financières hebdomadaires consolidées de l'Eurosystème, séries quotidiennes de liquidité, moyennes par "
              "période de constitution, bilans mensuels de la BCE et des banques centrales nationales, taux directeurs et €STR, de janvier 2019 à la dernière publication.")
    _imprimer("Tableau de passage : " + " ; ".join(f"{lib} {entier(abs(n))}" for lib, n in PONT) + ".")
    _imprimer(f"Seuils (section 3) : signification {mm(t['signification']).lstrip('+')}, soit {pct(t['signification_pct'])} du total du bilan consolidé · remontée "
              f"{mm(REMONTEE).lstrip('+')} · tolérance d'arrondi {mm(TOLERANCE_ARRONDI).lstrip('+')}.\n")
    _imprimer("Résultats des sept tests")
    _imprimer("Test | Résultat | Statut")
    for _, l in r["tests"].iterrows():
        _imprimer(f"{l.test} | {l.resultat} | {l.statut}")
    _imprimer("\nConstats majeurs\n")
    ordre = sorted(tests.index, key=lambda k: -STATUTS.index(tests.loc[k, "statut"]))
    reg = r["registre"]
    for k in ordre:
        st = tests.loc[k, "statut"]
        if st == STATUTS[0]:
            continue
        rk = reg[reg.test == k]
        _imprimer(f"{tests.loc[k, 'test']} · {st}")
        _imprimer("Constat : " + tests.loc[k, "resultat"] + " ; écarts : " + " ; ".join(
            f"{periode_fr(l.zone) if k == 't5' else date_fr(l.date) if l.zone in ('U2', 'Eurosystème') else BANQUES_FR.get(l.zone, l.zone) + ', ' + date_fr(l.date)} "
            f"({l.controle}) {mm(l.ecart)}" for _, l in rk.iterrows()) + ".")
        _imprimer(f"Critère (section 4.{k[1]}) : {CRITERES[k]}.")
        _imprimer(f"Risque : {RISQUES[k]}")
        _imprimer(f"Recommandation (section 7) : {PROCEDURES[k]}\n")
    _imprimer("Tests sans écart au-delà du seuil de remontée")
    for k in ordre:
        if tests.loc[k, "statut"] == STATUTS[0]:
            _imprimer(f"{tests.loc[k, 'test']} : {tests.loc[k, 'resultat']}.")
    _imprimer("\nCartographie des risques par année (section 6)")
    abr = {STATUTS[0]: "FAIBLE", STATUTS[1]: "MODÉRÉ", STATUTS[2]: "ÉLEVÉ", NA: "NA"}
    _imprimer("Année | T1 | T2 | T3 | T4 | T5 | T6 | T7")
    for an, l in r["cartographie"].iterrows():
        _imprimer(f"{an} | " + " | ".join(abr[l[c]] for c, _ in TESTS))
    sig = reg[reg.significatif]
    _imprimer("\nRevue approfondie (section 5)")
    _imprimer(f"{len(sig)} écarts dépassent le seuil de signification et font l'objet d'une revue sur pièces : " + " ; ".join(
        f"{dict(TESTS)[l.test].split(' · ')[0]}, {date_fr(l.date)}, {l.controle} : {mm(l.ecart)}" for _, l in sig.iterrows()) +
        ".")
    if len(sig):
        mois = sorted(set(sig.date.str[:7]))
        _imprimer(f"Ils se concentrent en {', '.join(date_fr(m) for m in mois)} et portent sur des montants de {mm(sig['abs'].min()).lstrip('+')} à "
                  f"{mm(sig['abs'].max()).lstrip('+')} en valeur absolue : ils forment un seul point de revue, à documenter auprès de la BCE.")
    bg = reg[reg.contexte.str.contains("Bulgarie")]
    _imprimer(f"{len(bg)} écarts coïncident avec l'entrée de la Bulgarie dans la zone euro le 1er janvier 2026, dont le plus élevé est de {mm(bg.loc[bg['abs'].idxmax(), 'ecart'])} ; "
              "ils relèvent d'un changement de périmètre, à documenter, et non d'une erreur présumée.\n")
    _imprimer("Suites à donner (section 7)")
    for k in ordre:
        if tests.loc[k, "statut"] != STATUTS[0]:
            _imprimer(f"{tests.loc[k, 'test']} : {PROCEDURES[k]}")
    _imprimer("\nDonnées : portail de données de la BCE, jeux ILM, FM et EST · sections citées : 2, 3, 4, 5, 6, 7, 8")


def jour(r, date):
    """Fiche d'une date : composantes de la liquidité, rapprochements et écarts du registre."""
    date = str(date)[:10]
    Q, W = r["quotidien"], r["hebdo"]
    _imprimer(f"FICHE DU {date_fr(date).upper()} (faits publiés par la BCE)")
    if date in Q.index:
        l = Q.loc[date]
        for poste, lib in (("EXLIQ", "Excédent de liquidité publié"), ("L020100", "Comptes courants"), ("L020200", "Facilité de dépôt"),
                           ("MRR", "Réserves obligatoires"), ("A050500", "Facilité de prêt marginal"), ("TOMO", "Opérations d'open market hors portefeuilles"),
                           ("NLIQ", "Effet net des facteurs autonomes et des portefeuilles")):
            if poste in l and pd.notna(l[poste]):
                _imprimer(f"{lib} · {md(l[poste])}")
        if pd.notna(l.get("EXLIQ")):
            if pd.notna(l.get("L020100")):
                _imprimer(f"Recalcul par les composantes du bilan · {md(l.L020100 + l.L020200 - l.MRR - l.A050500)} · écart {mm(l.L020100 + l.L020200 - l.MRR - l.A050500 - l.EXLIQ)}")
            _imprimer(f"Recalcul par les facteurs de liquidité · {md(l.TOMO - l.NLIQ - l.MRR)} · écart {mm(l.TOMO - l.NLIQ - l.MRR - l.EXLIQ)}")
    else:
        _imprimer("Aucune série quotidienne publiée à cette date")
    proches = [x for x in W.index if abs((pd.Timestamp(x) - pd.Timestamp(date)).days) <= 3]
    for v in proches:
        _imprimer(f"Situation hebdomadaire du {date_fr(v)} · comptes courants {md(W.loc[v, 'L020100'])} · facilité de dépôt {md(W.loc[v, 'L020200'])} · total du bilan {md(W.loc[v, 'T000000'])}")
    reg = r["registre"]
    rg = reg[(pd.to_datetime(reg.date.where(reg.date.str.len() == 10), errors="coerce") - pd.Timestamp(date)).abs() <= pd.Timedelta(days=31)]
    if len(rg):
        _imprimer("Écarts du registre à moins d'un mois · " + " ; ".join(f"{dict(TESTS)[l.test].split(' · ')[0]}, {date_fr(l.date)}, {l.controle} : {mm(l.ecart)}" for _, l in rg.iterrows()))
    _imprimer(f"Contexte · {_contexte(date)}")
    tx = r["taux"]
    if date in tx.index:
        _imprimer(f"€STR · {pct(tx.loc[date, 'estr'], 3)} · taux de dépôt {pct(tx.loc[date, 'DFR'])} · écart {pb(tx.loc[date, 'ecart_pb'])}")
    if len(rg[rg.significatif]):
        _imprimer(f"Suites à donner (section 7) · {PROCEDURES['t3']}")
    r["fiche_jour"] = date


def banque_centrale(r, code):
    """Fiche d'une banque centrale : dernier bilan publié, position TARGET, écarts du registre."""
    code = code.upper()
    if code in ("BCE", "ECB", "EZB"):
        code = "4F"
    if code not in BANQUES_FR:
        trouve = [c for c in BANQUES_FR if code.lower() in (BANQUES_FR[c] + " " + ZONES_FR[c]).lower()]
        code = trouve[0] if trouve else code
    B = r["bilans"]
    if code not in B.index.get_level_values("zone"):
        _imprimer(f"Aucun bilan publié pour {code}")
        return None
    x = B.xs(code, level="zone").dropna(subset=["T000000"])
    der = x.index.max()
    l = x.loc[der]
    _imprimer(f"FICHE · {BANQUES_FR[code]}" + (f" ({ZONES_FR[code]})" if code != "4F" else "") + " (faits publiés par la BCE)")
    _imprimer(f"Bilans publiés · {entier(len(x))} · de {date_fr(x.index.min())} à {date_fr(der)}")
    _imprimer(f"Total du bilan · {md(l.T000000)} en {date_fr(der)} · maximum {md(x.T000000.max())} en {date_fr(x.T000000.idxmax())}")
    tgt = (l.get("A090400", 0) or 0) - (l.get("L100300", 0) or 0)
    _imprimer(f"Position TARGET nette · {md(tgt)} ({'créancière' if tgt > 0 else 'débitrice'})")
    for poste, lib in (("A070100", "Titres de politique monétaire"), ("L010000", "Billets en circulation"), ("L020100", "Comptes courants"),
                       ("L020200", "Facilité de dépôt"), ("A050000", "Prêts de politique monétaire")):
        if poste in l and pd.notna(l[poste]):
            _imprimer(f"{lib} · {md(l[poste])}")
    tot = r["bilans"].xs(der, level="date").T000000.sum()
    _imprimer(f"Part dans la somme des bilans des banques centrales · {pct(l.T000000 / tot * 100)}")
    reg = r["registre"]
    rg = reg[(reg.test == "t2") & (reg.zone == code)]
    _imprimer("Écarts du test 2 au-delà du seuil de remontée · " + (" ; ".join(f"{date_fr(e.date)}, {e.controle} : {mm(e.ecart)}" for _, e in rg.iterrows()) or "aucun"))
    if len(rg):
        _imprimer(f"Suites à donner (section 7) · {PROCEDURES['t2']}")
    r["fiche_banque"] = code


def comparer(signification_pct=None, exclure_periode=None, exclure_zones=None):
    """Simulation : recalcule l'audit et affiche chaque indicateur qui change, avant · après, puis une réponse rédigée."""
    officiel = calculer()
    sim = calculer(signification_pct=signification_pct, exclure_periode=exclure_periode, exclure_zones=exclure_zones)
    perimetre = []
    if signification_pct:
        perimetre.append(f"seuil de signification à {pct(signification_pct)} du total du bilan")
    if exclure_periode:
        perimetre.append(f"hors du {date_fr(exclure_periode[0])} au {date_fr(exclure_periode[1])}")
    if exclure_zones:
        perimetre.append("sans " + ", ".join(BANQUES_FR.get(z.upper(), z) for z in exclure_zones))
    t0, t1 = officiel["totaux"], sim["totaux"]
    lignes = []
    paires = [("Observations auditées", entier(t0["observations"]), entier(t1["observations"])),
              ("Seuil de signification", mm(t0["signification"]).lstrip("+"), mm(t1["signification"]).lstrip("+")),
              ("Écarts au-delà du seuil de remontée (section 5)", entier(t0["registre_n"]), entier(t1["registre_n"])),
              ("Écarts au-delà du seuil de signification", entier(t0["registre_significatifs"]), entier(t1["registre_significatifs"])),
              ("Tests en RISQUE ÉLEVÉ", entier(t0["tests_eleves"]), entier(t1["tests_eleves"])),
              ("Tests en RISQUE MODÉRÉ", entier(t0["tests_moderes"]), entier(t1["tests_moderes"]))]
    for nom, a, s in paires:
        if a != s:
            lignes.append(f"{nom} : {a}, puis {s}")
    t_off = officiel["tests"].set_index("code")
    for _, l in sim["tests"].iterrows():
        a = t_off.loc[l.code]
        if a.statut != l.statut:
            lignes.append(f"{l.test} : {a.statut}, puis {l.statut}")
    _imprimer("Simulation (" + " · ".join(perimetre) + ") · indicateurs qui changent, avant puis après")
    for x in lignes:
        _imprimer(x)
    if not lignes:
        _imprimer("Aucun indicateur ni statut ne change")
    _imprimer("Sur ce périmètre simulé, les résultats officiels du programme ne changent pas (sections 2 et 8).")
    _CACHE["simulation"] = sim


def exporter_excel(r, chemin="/mnt/data/audit_liquidite_bce.xlsx"):
    """Classeur de travail : synthèse, registre des écarts, cartographie, positions TARGET, taux."""
    with pd.ExcelWriter(chemin) as classeur:
        r["tests"].to_excel(classeur, sheet_name="Synthèse", index=False)
        r["registre"].drop(columns=["abs"]).to_excel(classeur, sheet_name="Registre des écarts", index=False)
        r["cartographie"].reset_index().rename(columns={"index": "annee"}).to_excel(classeur, sheet_name="Cartographie", index=False)
        r["target"].rename("position_target_nette_meur").reset_index().to_excel(classeur, sheet_name="Positions TARGET", index=False)
        r["taux"].reset_index().to_excel(classeur, sheet_name="Taux et €STR", index=False)
        r["ecarts"].drop(columns=["abs"]).to_excel(classeur, sheet_name="Tous les contrôles", index=False)
    return chemin


if __name__ == "__main__" and "__file__" in globals():   # exécution locale seulement, pas dans l'interpréteur de code
    resultats = calculer()
    afficher(resultats)
