# 📖 Dictionnaire des données

## Le fichier préparé

`liquidite_bce_2019_2026.zip` contient un seul fichier, `liquidite_bce_2019_2026.csv` : **140 112 observations officielles** de la Banque centrale européenne, une par ligne, et **10 colonnes**. Il pèse 1,1 Mo compressé et 13 Mo décompressé. Le moteur d'audit le lit directement dans l'archive : il n'y a rien à décompresser.

| Colonne | Contenu | Valeurs |
|---|---|---|
| `source` | publication de la BCE dont vient l'observation | `hebdo` situation hebdomadaire consolidée · `quotidien` liquidité quotidienne · `periode` moyennes par période de constitution · `bilan` bilans mensuels des banques centrales · `taux` taux directeurs · `estr` €STR |
| `frequence` | fréquence de la série, code de la BCE | `W` hebdomadaire · `D` quotidienne · `M` mensuelle · `B` jours ouvrés |
| `zone` | qui publie l'observation | `U2` Eurosystème consolidé · `4F` Banque centrale européenne · code ISO à deux lettres de chaque banque centrale nationale (21 pays, Bulgarie comprise) |
| `poste` | code du poste, repris de la BCE | par exemple `L020200` facilité de dépôt, `EXLIQ` excédent de liquidité, `A090400` créances TARGET |
| `libelle` | intitulé du poste, traduit en français | texte |
| `periode` | période publiée par la BCE | `AAAA-MM`, `AAAA-MM-JJ` ou semaine ISO convertie |
| `date` | date de l'observation | `AAAA-MM-JJ` ; une semaine ISO devient son **vendredi**, jour de la situation hebdomadaire |
| `valeur` | montant ou taux publié | millions d'euros pour les montants, pour cent pour les taux, **jamais corrigé** |
| `statut` | statut de l'observation publié par la BCE (champ `OBS_STATUS`), repris tel quel | `A` pour 138 791 observations · `E` pour 819 moyennes de période · `R` pour 502 observations quotidiennes |
| `commentaire` | période de constitution d'une moyenne | `MP` suivi de l'année et du numéro de la période, par exemple `MP202508` |

## Les sept fichiers sources

Ils sont dans [`bce/`](bce), tels que téléchargés depuis le portail de données de la BCE (data.ecb.europa.eu), au format `csvdata` de son API SDMX publique.

| Fichier | Clé de la série | Contenu | Période |
|---|---|---|---|
| `BCE_ILM_hebdo_eurosysteme.csv` | `ILM/W.U2.C…` | actif et passif de la situation financière hebdomadaire consolidée de l'Eurosystème | 11 janvier 2019 au 20 novembre 2026 |
| `BCE_ILM_quotidien_liquidite.csv` | `ILM/D.U2.C…` | comptes courants, facilité de dépôt, prêt marginal, réserves, excédent de liquidité | janvier 2019 à novembre 2026 |
| `BCE_ILM_periodes_constitution.csv` | `ILM/M.U2.C…` | moyennes de chaque période de constitution des réserves | 63 périodes |
| `BCE_ILM_mensuel_banques_centrales.csv` | `ILM/M..N…` | bilans mensuels des banques centrales nationales | janvier 2019 à septembre 2026 |
| `BCE_ILM_mensuel_bce.csv` | `ILM/M.4F.E…` | bilan mensuel de la Banque centrale européenne | janvier 2019 à septembre 2026 |
| `BCE_FM_taux_directeurs.csv` | `FM/D.U2.EUR.4F.KR..LEV` | taux de la facilité de dépôt, des opérations principales et du prêt marginal | janvier 2019 au 30 novembre 2026 |
| `BCE_EST_estr.csv` | `EST/B.EU000A2X2A25.WT` | €STR, taux à court terme de l'euro | 1er octobre 2019 au 27 novembre 2026 |

## La population : des fichiers sources au fichier préparé

Le script [`outils/preparer_donnees.py`](../outils/preparer_donnees.py) délimite la population de la section 2 du programme d'audit. Aucune valeur n'est corrigée : un écart publié reste un écart, car le trouver fait partie de l'audit.

| Étape | Observations |
|---|---:|
| Observations des sept fichiers officiels de la BCE | 143 958 |
| Séries quotidiennes arrêtées par la BCE (montant de référence, prévisions des facteurs autonomes) | -646 |
| Observations de bilans mensuels incomplets (total du bilan non publié) | -309 |
| Taux des opérations principales publié en double, sous un second code | -2 891 |
| **Observations auditées** | **140 112** |

| Source | Observations |
|---|---:|
| Bilans mensuels de 22 banques centrales | 104 585 |
| Situations hebdomadaires de l'Eurosystème | 14 769 |
| Liquidité quotidienne | 9 368 |
| Taux directeurs | 8 673 |
| €STR | 1 835 |
| Moyennes par période de constitution | 882 |

## Les postes les plus utilisés par l'audit

| Poste | Intitulé | Test |
|---|---|---|
| `T000000` | Total du bilan | 1, 2, seuil de signification |
| `L020100` · `L020200` | Comptes courants · facilité de dépôt | 3, 4, 5 |
| `MRR` · `A050500` | Réserves obligatoires · facilité de prêt marginal | 3 |
| `EXLIQ` | Excédent de liquidité publié | 3 |
| `TOMO` · `NLIQ` | Opérations d'open market · effet net des facteurs autonomes | 3 |
| `LT00001MP` | Base monétaire, moyenne de la période | 5 |
| `A090400` · `L100300` | Créances TARGET · engagements TARGET | 6 |
| `A090000` · `L100000` | Créances · engagements intra-Eurosystème | 2, 6 |
| `DFR` · `ESTR` | Taux de la facilité de dépôt · €STR | 7 |

## Reconstruire le fichier

Depuis la racine du dépôt :

```bash
pip install -r outils/requirements.txt
python outils/preparer_donnees.py donnees/bce
```

Le fichier reconstruit est identique, octet pour octet dans son contenu, à celui du dépôt.

## Source et licence

Banque centrale européenne, portail de données (ECB Data Portal), jeux **ILM** (*Internal Liquidity Management*), **FM** (*Financial Markets*) et **EST** (*Euro Short-Term Rate*). Statistiques publiques, réutilisables avec mention de la source. Montants publiés arrondis au million d'euros ; l'excédent de liquidité quotidien n'est publié dans le jeu ILM que depuis le 27 septembre 2024.
