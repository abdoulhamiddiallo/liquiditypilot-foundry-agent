"""Contrôle indépendant du moteur LiquidityPilot.

Recalcule les indicateurs clés par un second chemin de calcul, écrit sans pandas : lecture ligne à ligne des sept fichiers
bruts de la BCE avec le module csv et des dictionnaires, puis comparaison avec les résultats du moteur, qui lit le fichier
préparé. Le tableau de passage de la section 2 est recompté depuis les fichiers bruts.

Utilisation, depuis la racine du dépôt :
    python outils/verifier_liquidite.py
    python outils/verifier_liquidite.py chemin/vers/le/dossier/des/fichiers/bce
"""
import csv
import datetime as dt
import os
import sys
from collections import defaultdict

REMONTEE = 10.0
ACTIF_H = ["A010000", "A020000", "A030000", "A040000", "A050000", "A060000", "A070000", "A080000", "A110000"]
PASSIF_H = ["L010000", "L020000", "L030000", "L040000", "L050000", "L060000", "L070000", "L080000", "L090000",
            "L120000", "L140000", "L150000"]
ACTIF_B = ACTIF_H[:8] + ["A090000", "A110000"]
PASSIF_B = PASSIF_H[:9] + ["L100000"] + PASSIF_H[9:]
SOUS = {"A020000": ["A020100", "A020200"], "A040000": ["A040100", "A040200"],
        "A050000": ["A050100", "A050200", "A050300", "A050400", "A050500", "A050600"], "A070000": ["A070100", "A070200"],
        "L020000": ["L020100", "L020200", "L020300", "L020400", "L020500"], "L050000": ["L050100", "L050200"],
        "L080000": ["L080100", "L080200"]}
SOUS_B = dict(SOUS, A090000=["A090100", "A090200", "A090300", "A090400", "A090500"],
              L100000=["L100100", "L100200", "L100300", "L100400"])


def lire(dossier, nom):
    with open(os.path.join(dossier, nom), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table(lignes, cle_date=lambda l: l["TIME_PERIOD"], cle_zone=None):
    t = defaultdict(dict)
    for l in lignes:
        if l["OBS_VALUE"] == "":
            continue
        k = (cle_zone(l), cle_date(l)) if cle_zone else cle_date(l)
        t[k][l["BS_ITEM"]] = float(l["OBS_VALUE"])
    return t


def ecart_total(postes, composantes, total):
    if total not in postes or not any(c in postes for c in composantes):
        return None
    return sum(postes.get(c, 0.0) for c in composantes) - postes[total]


def vendredi(s):
    return dt.date.fromisocalendar(int(s[:4]), int(s[6:]), 5).isoformat()


def controle(dossier="donnees/bce"):
    brut = {k: lire(dossier, f"BCE_{k}.csv") for k in ("ILM_hebdo_eurosysteme", "ILM_quotidien_liquidite", "ILM_periodes_constitution",
                                                        "ILM_mensuel_banques_centrales", "ILM_mensuel_bce", "FM_taux_directeurs", "EST_estr")}
    res = {}
    # Section 2 : tableau de passage
    res["observations_source"] = sum(len(v) for v in brut.values())
    q = brut["ILM_quotidien_liquidite"]
    res["hors_champ_quotidien"] = sum(1 for l in q if l["BS_ITEM"] in ("BMK1", "FAAF1", "FAAF2"))
    bilans = brut["ILM_mensuel_banques_centrales"] + brut["ILM_mensuel_bce"]
    complets = {(l["REF_AREA"], l["TIME_PERIOD"]) for l in bilans if l["BS_ITEM"] == "T000000"}
    res["bilans_incomplets"] = sum(1 for l in bilans if (l["REF_AREA"], l["TIME_PERIOD"]) not in complets)
    res["taux_en_double"] = sum(1 for l in brut["FM_taux_directeurs"] if l["PROVIDER_FM_ID"] == "MRR_RT")
    res["observations_retenues"] = res["observations_source"] - res["hors_champ_quotidien"] - res["bilans_incomplets"] - res["taux_en_double"]

    # Test 1
    W = table(brut["ILM_hebdo_eurosysteme"], cle_date=lambda l: vendredi(l["TIME_PERIOD"]))
    e1 = []
    for p in W.values():
        e1 += [ecart_total(p, ACTIF_H, "T000000"), ecart_total(p, PASSIF_H, "T000000")]
        e1 += [ecart_total(p, c, t) for t, c in SOUS.items()]
    e1 = [abs(x) for x in e1 if x is not None]
    res["t1_controles"], res["t1_max"] = len(e1), max(e1)

    # Test 2
    B = table([l for l in bilans if (l["REF_AREA"], l["TIME_PERIOD"]) in complets], cle_zone=lambda l: l["REF_AREA"])
    e2 = []
    for p in B.values():
        e2 += [ecart_total(p, ACTIF_B, "T000000"), ecart_total(p, PASSIF_B, "T000000")]
        e2 += [ecart_total(p, c, t) for t, c in SOUS_B.items()]
    e2 = [abs(x) for x in e2 if x is not None]
    res["t2_controles"], res["t2_ecarts"], res["t2_max"] = len(e2), sum(x > REMONTEE for x in e2), max(e2)

    # Test 3
    Q = table([l for l in q if l["BS_ITEM"] not in ("BMK1", "FAAF1", "FAAF2")])
    e3 = []
    for p in Q.values():
        if "EXLIQ" not in p:
            continue
        if all(k in p for k in ("L020100", "L020200", "MRR", "A050500")):
            e3.append(p["L020100"] + p["L020200"] - p["MRR"] - p["A050500"] - p["EXLIQ"])
        if all(k in p for k in ("TOMO", "NLIQ", "MRR")):
            e3.append(p["TOMO"] - p["NLIQ"] - p["MRR"] - p["EXLIQ"])
    res["t3_controles"], res["t3_ecarts"], res["t3_max"] = len(e3), sum(abs(x) > REMONTEE for x in e3), max(abs(x) for x in e3)

    # Test 4
    e4 = [W[d][k] - Q[d][k] for d in W if d in Q for k in ("L020100", "L020200", "A050500") if k in W[d] and k in Q[d]]
    res["t4_controles"], res["t4_ecarts"], res["t4_max"] = len(e4), sum(abs(x) > REMONTEE for x in e4), max(abs(x) for x in e4)

    # Test 5
    M = table(brut["ILM_periodes_constitution"])
    e5 = []
    for p in M.values():
        apport = p["A050100MP"] + p["A050200MP"] + p["A050500MP"] + p["A050A00MP"] + p["A070100MP"]
        autonomes = p["L010000MP"] + p["L050100MP"] + p["AN00002MP"] - p["AN00001MP"] - p["NADIEMP"]
        e5 += [apport - autonomes - p["L020100MP"] - p["L020200MP"], p["L010000MP"] + p["L020100MP"] + p["L020200MP"] - p["LT00001MP"]]
    res["t5_ecarts"], res["t5_max"] = sum(abs(x) > REMONTEE for x in e5), max(abs(x) for x in e5)

    # Test 6
    mois = defaultdict(lambda: [0.0, 0.0])
    for (z, m), p in B.items():
        mois[m][0] += p.get("A090400", 0.0) - p.get("L100300", 0.0)
        mois[m][1] += p.get("A090000", 0.0) - p.get("A090100", 0.0) - p.get("L100000", 0.0)
    e6 = [x for v in mois.values() for x in v]
    res["t6_mois"], res["t6_ecarts"], res["t6_max"] = len(mois), sum(abs(x) > REMONTEE for x in e6), max(abs(x) for x in e6)

    # Test 7
    taux = defaultdict(dict)
    for l in brut["FM_taux_directeurs"]:
        if l["PROVIDER_FM_ID"] == "DFR" and l["OBS_VALUE"] != "":
            taux[l["TIME_PERIOD"]] = float(l["OBS_VALUE"])
    dates = sorted(taux)
    hors, n, dernier = 0, 0, None
    estr = sorted((l["TIME_PERIOD"], float(l["OBS_VALUE"])) for l in brut["EST_estr"])
    i = 0
    for d, v in estr:
        while i < len(dates) and dates[i] <= d:
            dernier = taux[dates[i]]
            i += 1
        n += 1
        hors += not (dernier - 0.15 - 1e-9 <= v <= dernier + 1e-9)
    res["t7_jours"], res["t7_hors"] = n, hors
    res["registre"] = res["t2_ecarts"] + res["t3_ecarts"] + res["t4_ecarts"] + res["t5_ecarts"] + res["t6_ecarts"] + sum(x > REMONTEE for x in e1)
    return res


def moteur():
    sys.path.insert(0, "agent")
    import moteur_liquidite as m
    r = m.calculer()
    t, ts = r["totaux"], r["tests"].set_index("code")
    reg = r["registre"]
    pont = dict(zip(["observations_source", "hors_champ_quotidien", "bilans_incomplets", "taux_en_double", "observations_retenues"],
                    [abs(n) for _, n in m.PONT]))
    out = dict(pont)
    out["observations_auditees_moteur"] = t["observations"]
    for k in ("t1", "t2", "t3", "t4", "t5", "t6"):
        rt = r["ecarts"][r["ecarts"].test == k]
        out[f"{k}_max"] = float(rt.ecart.abs().max())
        out[f"{k}_ecarts"] = int((reg.test == k).sum())
    out["t1_controles"], out["t2_controles"], out["t3_controles"], out["t4_controles"] = (int(ts.loc[k, "controles"]) for k in ("t1", "t2", "t3", "t4"))
    out["t6_mois"], out["t7_jours"], out["t7_hors"], out["registre"] = t["mois"], t["jours_estr"], t["jours_hors_corridor"], t["registre_n"]
    return out


def fmt(x):
    if isinstance(x, float):
        return f"{x:,.4f}".replace(",", " ").replace(".", ",")
    return f"{x:,}".replace(",", " ")


if __name__ == "__main__":
    c = controle(sys.argv[1] if len(sys.argv) > 1 else "donnees/bce")
    m = moteur()
    c["observations_auditees_moteur"] = c["observations_retenues"]
    cles = ["observations_source", "hors_champ_quotidien", "bilans_incomplets", "taux_en_double", "observations_retenues",
            "observations_auditees_moteur", "t1_controles", "t1_max", "t2_controles", "t2_ecarts", "t2_max", "t3_controles", "t3_ecarts",
            "t3_max", "t4_controles", "t4_ecarts", "t4_max", "t5_ecarts", "t5_max", "t6_mois", "t6_ecarts", "t6_max", "t7_jours", "t7_hors", "registre"]
    ok = 0
    for k in cles:
        a, b = m[k], c[k]
        egal = abs(a - b) < 0.01 if isinstance(a, float) or isinstance(b, float) else a == b
        ok += egal
        print(f"{'✓' if egal else '✗'} {k:<30} moteur {fmt(a):<22} contrôle {fmt(b)}")
    print(f"\n{ok} indicateurs sur {len(cles)} identiques.")
