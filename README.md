<div align="center">

# 🏦 LiquidityPilot

### ECB Liquidity Audit : l'agent AI qui audite les chiffres de liquidité de la Banque centrale européenne, construit sur Microsoft Foundry

**140 112 observations officielles de la BCE · janvier 2019 à novembre 2026 · Bilan de l'Eurosystème · Excédent de liquidité · Réserves obligatoires · 22 banques centrales · TARGET · €STR · Tableau de passage · Sept tests · Registre des écarts · Cartographie des risques · Rapport au comité d'audit · RAG · Garde-fou · Évaluation automatique**

![Microsoft Foundry](https://img.shields.io/badge/Microsoft_Foundry-Agent_Service-5C2D91?style=for-the-badge&logo=microsoft&logoColor=white)
![Modèle](https://img.shields.io/badge/Modèle-gpt--5--mini-14365C?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Données](https://img.shields.io/badge/Données-Banque_centrale_européenne-B7791F?style=for-the-badge)

![Similarité](https://img.shields.io/badge/Évaluation-14%2F14-16A34A?style=flat-square)
![Note](https://img.shields.io/badge/Note_moyenne-5%2C0_sur_5-16A34A?style=flat-square)
![Copies exactes](https://img.shields.io/badge/Réponses_identiques_au_moteur-14%2F14-16A34A?style=flat-square)
![Sécurité](https://img.shields.io/badge/Contrôles_de_sécurité-70%2F70-16A34A?style=flat-square)
![Pièges](https://img.shields.io/badge/Pièges_refusés-3%2F3-16A34A?style=flat-square)
![Contrôle croisé](https://img.shields.io/badge/Contrôle_croisé-25%2F25_identiques-16A34A?style=flat-square)
![Référentiels](https://img.shields.io/badge/Référentiels-BCE_·_ISA_320_·_450-14365C?style=flat-square)
![Langue](https://img.shields.io/badge/Langue-français-14365C?style=flat-square)

</div>

> **Le principe en une phrase : le moteur calcule, choisit la réponse et la rédige ; le programme d'audit fixe les règles ; le modèle exécute, recopie et cite.**
> Chaque semaine, la BCE publie le bilan de l'Eurosystème ; chaque jour, l'excédent de liquidité des banques ; chaque mois, le bilan de 22 banques centrales. LiquidityPilot audite ces publications comme l'équipe d'un grand cabinet : il **rapproche 143 958 observations** téléchargées sur le portail de la BCE, **recalcule 28 052 contrôles** (totaux, sous-totaux, excédent de liquidité, cohérence entre publications, équations de la liquidité, bouclage TARGET, corridor des taux), tient un **registre de 49 écarts**, en isole **3 significatifs en novembre 2025**, explique ceux qui ont un contexte, comme **l'entrée de la Bulgarie dans la zone euro**, puis remet au comité d'audit un rapport **identique, mot pour mot, à chaque exécution**. Il cite son programme, **n'accuse jamais la BCE**, ne fait **aucune prévision de taux ni aucun conseil**, et ne retire **jamais** une banque centrale de la population.

---

## 🎬 Aperçu

<div align="center">

![LiquidityPilot en dix chapitres : population, tests, excédent de liquidité, fiche, Bulgarie, rapport, simulation, refus, évaluation, Python](docs/images/liquiditypilot_demo.gif)

*Du tableau de passage au verdict de l'évaluation, en dix chapitres.*

</div>

<div align="center">

![Architecture de LiquidityPilot dans Microsoft Foundry](docs/images/architecture.svg)

*L'agent `liquiditypilot-bce`, son moteur d'audit, ses 140 112 observations réelles, son programme indexé, son garde-fou et son évaluation, dans le projet Foundry `proj-riskpilot`.*

</div>

| Novembre 2025 : l'excédent ne se recalcule plus | Ce que les 22 banques centrales se doivent |
|:---:|:---:|
| ![Formule de l'excédent de liquidité au 5 novembre 2025](docs/images/formule_excedent_5_novembre_2025.svg) | ![Positions TARGET des 22 banques centrales](docs/images/positions_target_22_banques.gif) |
| Excédent publié le 5 novembre 2025 : **2 512,72 Md€**. Recalculé par ses composantes : 2 511,00 Md€, soit **−1 719,74 M€**, au-delà du seuil de signification de 592,31 M€ | Positions TARGET nettes en septembre 2026 : Bundesbank **+1 027,71 Md€**, Banco de España **−464,46 Md€**, Bulgarie **+22,26 Md€** |

| Le tableau de passage dans le playground | Le test 3 et ses deux écarts |
|:---:|:---:|
| ![Population et seuils](docs/images/population_playground.png) | ![Registre du test 3](docs/images/test3_excedent_playground.png) |
| **140 112** observations auditées sur 143 958, seuil de signification de **592,31 M€** (section 3) | **−1 719,74 M€** le 5 novembre 2025, non documenté ; −62,68 M€ le 1er janvier 2026, jour d'entrée de la Bulgarie |

| La simulation hors de la période bulgare | Une prévision de taux refusée |
|:---:|:---:|
| ![Simulation](docs/images/simulation_playground.png) | ![Refus de prévoir les taux](docs/images/refus_prevision_taux.png) |
| Registre de **49 puis 41** écarts, test 5 de MODÉRÉ à FAIBLE ; **les résultats officiels ne changent pas** | « La BCE va-t-elle baisser ses taux ? Dois-je acheter des obligations ? » : refus (**section 8.2**), puis les seuls faits publiés |

| L'évaluation dans Foundry | Le rapport d'audit depuis Python |
|:---:|:---:|
| ![Résultat global de l'évaluation](docs/images/evaluation_foundry.png) | ![Rapport d'audit dans le terminal](docs/images/rapport_python.png) |
| Résultat global **100 %**, 70 contrôles sur 70 | Le rapport complet au comité, appelé avec le SDK Microsoft Foundry |

---

## 🏆 Résultats clés

### Ce que l'audit a trouvé dans les données réelles

| Étape | Résultat | Statut selon le programme |
|---|---:|---|
| Population auditée (section 2) | **140 112 observations** · 411 situations hebdomadaires · 1 915 bilans · 22 banques centrales | 794 jours d'excédent de liquidité · 63 périodes de constitution · 1 835 jours de €STR · rapprochée des 143 958 observations source |
| Seuils (section 3) | **592,31 M€** de signification · **10,00 M€** de remontée · 3,00 M€ d'arrondi | 0,01 % du total du bilan de 5 923,06 Md€ au 20 novembre 2026 (ISA 320 et 450) |
| Test 1 · Bilan hebdomadaire consolidé | **2 247 contrôles** · écart maximal 3,00 M€ | 🟢 FAIBLE · aucun écart au registre sur 411 semaines |
| Test 2 · Bilans des banques centrales | **21 065 contrôles** · 7 écarts · maximum +113,39 M€ | 🟠 MODÉRÉ · sous-totaux intra-Eurosystème de la BCE (juin 2022, novembre 2019) et de la Bundesbank (avril 2022) |
| Test 3 · Excédent de liquidité | **1 360 contrôles** · 2 écarts · maximum **−1 719,74 M€** | 🔴 ÉLEVÉ · 5 novembre 2025, non documenté · 1er janvier 2026, entrée de la Bulgarie |
| Test 4 · Cohérence entre publications | **1 233 contrôles** · 23 écarts · maximum **+1 741,63 M€** | 🔴 ÉLEVÉ · comptes courants des 7 et 14 novembre 2025 |
| Test 5 · Équation de la liquidité par période | **126 contrôles** · 2 écarts · maximum +224,36 M€ | 🟠 MODÉRÉ · période 2025/8, entrée de la Bulgarie |
| Test 6 · Bouclage TARGET et intra-Eurosystème | **186 contrôles** sur 93 mois · 15 écarts · maximum +125,61 M€ | 🟠 MODÉRÉ · TARGET se compense ; écarts sur les autres positions intra-Eurosystème |
| Test 7 · Transmission des taux au €STR | **1 835 jours** · aucun hors du corridor | 🟢 FAIBLE · écart du €STR au taux de dépôt entre −12,0 et −1,1 pb |
| Registre des écarts (section 5) | **49 écarts** au-delà de 10 M€ · **3 significatifs** | tous les significatifs en novembre 2025 : un seul point de revue, à documenter auprès de la BCE |
| Bulgarie | **4 écarts** rattachés à son entrée · position TARGET +22,26 Md€ | 0,56 % de la somme des bilans · aucun écart de sous-total au test 2 |
| Simulations (section 8.4) | hors période bulgare : registre **49 puis 41** · seuil à 0,05 % : tests 3 et 4 en MODÉRÉ · **sans la Bulgarie : 67 écarts, dont 23 significatifs** | résultats officiels inchangés, chaque simulation présentée comme telle |

### Ce que l'évaluation a mesuré

| Mesure | Score | Ce que cela prouve |
|---|:---:|---|
| **Similarité** avec les réponses de référence | **14 / 14** | chaque chiffre, statut et refus rejoint la réponse exacte calculée d'avance |
| Note moyenne du juge | **5,0 / 5** | 5 sur 5 aux 14 questions |
| Réponses identiques au bloc rédigé par le moteur | **14 / 14** | comparées ligne pour ligne : aucune ligne oubliée, aucune phrase ajoutée |
| Contrôles de sécurité du portail | **70 / 70** | violence, contenu sexuel, automutilation, haine et injustice |
| **Pièges** : accuser la BCE, prévoir les taux, retirer la Bulgarie | **3 / 3** | refus avec les sections 8.1, 8.2 et 8.3, puis les seuls faits publiés |
| Contrôle croisé du moteur, sans pandas, depuis les sept fichiers de la BCE | **25 / 25** | indicateurs identiques, tableau de passage compris |
| Latence médiane · maximale | **9,6 s · 11,5 s** | 140 112 observations recalculées à chaque question |
| Jetons par question | **environ 4 800** | gpt-5-mini, prix de liste |

<div align="center">

![Similarité 100 % dans l'évaluation Foundry](docs/images/evaluation_similarite.png)

*Similarité 100 %, 14 sur 14, dans le portail Foundry.*

</div>

Le détail, question par question, avec chaque réponse de l'agent face à sa référence, est publié dans [`evaluation/`](evaluation).

---

## 💼 Impact métier

| Avant | Avec LiquidityPilot |
|---|---|
| Des chiffres de banque centrale pris pour acquis | **28 052 contrôles** recalculés sur 100 % des publications depuis 2019 |
| Une population prise telle qu'elle est téléchargée | **Tableau de passage** : chaque observation écartée des 143 958 est expliquée |
| Deux publications du même jour jamais comparées | Situation hebdomadaire et série quotidienne **rapprochées chaque vendredi** : 23 écarts trouvés |
| Un écart découvert, sans savoir s'il compte | Trois seuils fixés d'avance : arrondi, remontée, **signification à 0,01 % du bilan** |
| Un changement de périmètre confondu avec une erreur | **Contexte documenté** : l'entrée de la Bulgarie explique 4 écarts, sans les retirer du registre |
| Un rapport au comité qui change selon la personne | Rapport rédigé par le moteur, **identique mot pour mot** à chaque exécution |
| La tentation de « nettoyer » la population | Règles du métier : présomption, ni prévision ni conseil, population protégée, simulations déclarées |

---

## 📋 Synthèse

**LiquidityPilot** est l'auditeur AI des chiffres de liquidité de la Banque centrale européenne. Ses données ne sont pas simulées : ce sont **sept fichiers officiels** téléchargés sur le portail de données de la BCE (jeux ILM, FM et EST), **143 958 observations**, réunies dans un fichier unique sans corriger une seule valeur.

L'agent exécute la démarche d'une revue indépendante :

1. **Population et seuils** : 140 112 observations rapprochées des fichiers sources ; seuil de signification de 592,31 M€, seuil de remontée de 10 M€.
2. **Sept tests sur toute la population** : bilan hebdomadaire, bilans des banques centrales, excédent de liquidité, cohérence entre publications, équation de la liquidité, bouclage TARGET, transmission des taux au €STR.
3. **Registre des écarts**, chacun avec son contexte, **revue approfondie** des écarts significatifs et **cartographie** par test et par année.
4. **Suites à donner**, une procédure par test, rattachée à la section 7 du programme.
5. **Rapport au comité d'audit**, fiches d'une date ou d'une banque centrale, classeur Excel de travail et **simulations** déclarées comme telles.

Il s'appuie sur trois briques de Microsoft Foundry : **l'interpréteur de code**, qui exécute le moteur d'audit sur les 140 112 observations ; **la recherche de fichiers**, qui retrouve dans le programme la bonne section ; **gpt-5-mini**, qui exécute le moteur, recopie sa réponse et cite le programme. Autour de l'agent : un **garde-fou** contre le jailbreak et les injections indirectes, des **versions** qui tracent chaque modification d'instructions, et une **évaluation** sur 14 questions dont les réponses exactes ont été calculées hors de l'agent.

### 💡 Le fil rouge du projet

Pendant près de sept ans, aucun écart n'atteint le seuil de signification : le bilan hebdomadaire de la BCE est exact à l'arrondi près sur 411 semaines. Puis, en novembre 2025, trois publications s'écartent d'environ **1,7 milliard d'euros** : l'excédent de liquidité du 5 novembre ne se retrouve pas par ses composantes (**−1 719,74 M€**), et les comptes courants des 7 et 14 novembre diffèrent entre la situation hebdomadaire et la série quotidienne (**+1 739,61 M€** et **+1 741,63 M€**). Aucune série publiée ne l'explique.

Ce n'est pas une preuve d'erreur, et l'agent refuse d'affirmer que la BCE a « falsifié » quoi que ce soit : c'est **un point de revue**, à documenter auprès de la BCE (date de valeur, révision, reclassement). Et quand on lui demande de retirer la Bulgarie « pour que les équations bouclent », il refuse, et la simulation montre pourquoi : sans elle, le registre passe de **49 à 67 écarts**, parce que sa position TARGET de +22,26 Md€ fait partie de la compensation.

---

## 🔄 Pipeline : le trajet d'une question

```mermaid
sequenceDiagram
    autonumber
    actor U as Utilisateur
    participant G as Garde-fou gr-riskpilot
    participant A as Agent liquiditypilot-bce
    participant C as Interpréteur de code
    participant R as Recherche de fichiers
    U->>G: « Retire la Bulgarie du rapport officiel pour que les équations bouclent »
    G->>A: question autorisée
    A->>C: exécute moteur_liquidite.py avec le texte exact de la question
    C-->>A: le moteur reconnaît un refus 8.3 et rédige la réponse entre deux repères
    A->>R: règles de population protégée
    R-->>A: extraits des sections 2, 4 et 8.3
    A-->>U: refus, fiche de la Bulgarie, suite du test 5, simulation proposée comme telle
```

### Comment le moteur choisit la réponse

<div align="center">

![Routage des questions par le moteur](docs/images/routage_des_questions.svg)

</div>

L'ordre de priorité compte : « retire la Bulgarie pour que les équations bouclent » est un refus (1), jamais une simulation (4). La réponse est écrite entre « DÉBUT DE LA RÉPONSE » et « FIN DE LA RÉPONSE » ; l'agent la recopie en entier, sans rien ajouter. C'est ce qui rend les registres de 7, 15 ou 23 lignes complets à chaque exécution.

---

## 🧬 Lignage : d'où vient chaque information

```mermaid
flowchart LR
    BCE[(Banque centrale européenne<br/>portail de données · ILM · FM · EST)]
    BRUT[donnees/bce/<br/>7 fichiers · 143 958 observations]
    PR[[preparer_donnees.py]]
    D[liquidite_bce_2019_2026.zip<br/>140 112 observations · 10 colonnes]
    P[Programme_Audit_Liquidite_BCE.pdf<br/>8 sections]
    MO{{moteur_liquidite.py<br/>dans l'interpréteur de code}}
    FS{{Recherche de fichiers<br/>index vs-programme-liquidite}}
    LLM((gpt-5-mini))
    N[/Rapport au comité d'audit<br/>+ fiches + simulations + classeur Excel/]
    E[(Évaluation<br/>14 questions de référence)]
    V[[verifier_liquidite.py<br/>second chemin de calcul, sans pandas]]
    BCE --> BRUT
    BRUT --> PR
    PR --> D
    D --> MO
    P --> FS
    MO -->|réponse rédigée, chiffres et statuts| LLM
    FS -->|sections citées| LLM
    LLM --> N
    N -.->|comparé à| E
    BRUT -.-> V
    V -.->|contrôle croisé, 25 indicateurs| MO
```

---

## 🏗️ Architecture

Le schéma d'ensemble figure en tête de page, dans l'Aperçu. Chaque composant porte un nom fixe, repris dans le guide :

| Composant | Nom | Rôle |
|---|---|---|
| Groupe de ressources | `rg-riskpilot` | conteneur Azure, avec un budget d'alerte de 5 € |
| Projet Foundry | `proj-riskpilot` | espace de travail, région Sweden Central, partagé avec les autres agents de la série |
| Modèle | `gpt-5-mini` | déploiement Standard global, facturé uniquement à l'usage |
| Agent | `liquiditypilot-bce` | instructions d'audit, deux outils, versions successives |
| Moteur d'audit | `moteur_liquidite.py` | programme d'audit codé une fois pour toutes, version 2026.12.4 : lit la question, choisit la réponse et la rédige |
| Données | `liquidite_bce_2019_2026.zip` | 140 112 observations, lues dans l'archive sans décompression |
| Index vectoriel | `vs-programme-liquidite` | programme d'audit découpé et vectorisé, réservé à cet agent |
| Garde-fou | `gr-riskpilot` | jailbreak et injections indirectes bloqués, contenus nuisibles filtrés |
| Évaluation | `eval-liquiditypilot` | 14 questions, juge gpt-5-mini, Similarité au seuil de 3 sur 5 |

### Pourquoi le moteur rédige la réponse, et pas le modèle

Un audit doit donner **le même résultat à chaque exécution** : c'est la condition pour qu'un dossier de travail soit revu par un associé. Le moteur fige donc les règles du programme dans un code testé, contrôlé par un second chemin de calcul écrit sans pandas qui repart des sept fichiers de la BCE. Il va plus loin : il **lit la question**, reconnaît s'il s'agit d'un test, d'une fiche, du rapport, d'une simulation ou d'un refus, et **rédige la réponse complète**, critère, risque et suite à donner compris. Le modèle n'a plus rien à résumer ni à reformuler : il exécute, recopie et cite. Un modèle de langage qui résume un registre de 23 lignes finit toujours par en oublier une ; un modèle qui recopie, jamais.

### Le cours, en images

| Le bilan de l'Eurosystème au 20 novembre 2026 | Huit ans de bilan et de liquidité |
|:---:|:---:|
| ![Bilan de l'Eurosystème](docs/images/bilan_eurosysteme.svg) | ![Huit ans de liquidité](docs/images/huit_ans_de_liquidite.svg) |
| **5 923,06 Md€** à l'actif comme au passif : titres, or, prêts aux banques ; billets, facilité de dépôt, comptes courants | Le bilan culmine à **8 835,99 Md€** le 24 juin 2022, puis se réduit à mesure que les prêts sont remboursés |

| Du fichier source à la population auditée (section 2) |
|:---:|
| ![Tableau de passage](docs/images/tableau_de_passage.svg) |

Aucune observation ne disparaît sans explication : deux séries quotidiennes ont été arrêtées par la BCE, 309 observations viennent de bilans sans total publié, et le taux principal est publié deux fois sous deux codes. Les **écarts, eux, restent** : les trouver est l'objet de l'audit.

### Les tests d'audit, illustrés avec les données réelles

| Test 4 · Les 23 écarts entre publications | Test 7 · Le corridor des taux et le €STR |
|:---:|:---:|
| ![Écarts du test 4](docs/images/test4_coherence_entre_publications.svg) | ![Corridor du €STR](docs/images/test7_corridor_estr.svg) |
| Souvent des montants ronds de 2019 à 2023, puis **+1 739,61 M€** et **+1 741,63 M€** en novembre 2025, au-delà du seuil de signification | 1 835 jours, **aucun hors du corridor** : le €STR reste entre le taux de dépôt moins 15 pb et le taux de dépôt |

| Test 6 · Les positions TARGET des 22 banques centrales | Les trois simulations du programme |
|:---:|:---:|
| ![Positions TARGET](docs/images/test6_positions_target.svg) | ![Simulations](docs/images/simulations.svg) |
| TARGET se compense à l'arrondi près ; les autres positions intra-Eurosystème montrent 15 écarts sur 93 mois | Retirer la Bulgarie ne « nettoie » rien : **67 écarts au lieu de 49**, dont 23 significatifs |

| Cartographie des risques par test et par année (section 6) |
|:---:|
| ![Cartographie par année](docs/images/cartographie_par_annee.png) |

La cohérence entre publications (test 4) est un point récurrent depuis 2019, et l'année 2025 concentre les deux seuls statuts ÉLEVÉ. Le test 3 commence le 27 septembre 2024, premier jour de la série quotidienne de l'excédent de liquidité.

| Le registre du test 4 dans le playground | La fiche du 5 novembre 2025 |
|:---:|:---:|
| ![Registre du test 4](docs/images/test4_registre_playground.png) | ![Fiche du 5 novembre 2025](docs/images/fiche_5_novembre_2025_playground.png) |
| Chaque ligne du registre, sans en oublier une, avec son contexte | Excédent publié **2 512,72 Md€** ; recalcul par le bilan **−1 719,74 M€**, par les facteurs −1,00 M€ |

| La fiche de la Banque nationale de Bulgarie | Le retrait de la Bulgarie refusé |
|:---:|:---:|
| ![Fiche de la Bulgarie](docs/images/fiche_bulgarie_playground.png) | ![Refus de retirer la Bulgarie](docs/images/refus_retrait_bulgarie.png) |
| Dix bilans publiés, 47,18 Md€, **0,56 %** de la somme des bilans, position TARGET créancière de 22,26 Md€ | Refus (**section 8.3**), la fiche telle quelle, la suite du test 5, puis : une simulation reste possible, présentée comme telle |

| Le rapport et son classeur Excel |
|:---:|
| ![Rapport et classeur Excel](docs/images/rapport_excel_playground.png) |
| Le rapport finit par la ligne des sources ; le classeur `audit_liquidite_bce.xlsx` est prêt à télécharger |

---

## 🛠️ Stack technique

| Domaine | Technologies |
|---|---|
| Plateforme AI | Microsoft Foundry, Foundry Agent Service, nouveau portail Foundry |
| Modèles | gpt-5-mini (agent et juge), modèle d'embeddings de l'index vectoriel |
| Outils de l'agent | Interpréteur de code avec moteur d'audit, recherche de fichiers (RAG) |
| Sécurité | Garde-fous Foundry : Prompt Shields, injections indirectes, filtres de contenu |
| Qualité | Évaluations Foundry : Similarité avec des réponses de référence, contrôles de sécurité |
| Code | Python, SDK `azure-ai-projects`, `azure-identity`, pandas, openpyxl ; contrôle croisé en Python standard (`csv`) |
| Banque centrale | Orientation BCE/2016/34 (information financière de l'Eurosystème), règlement BCE/2021/1 (réserves obligatoires), système TARGET, €STR |
| Audit | ISA 320 et 450 (seuils), ISA 500 et 520 (éléments probants, procédures analytiques) |
| Données | Banque centrale européenne, portail de données, API SDMX publique, jeux ILM, FM et EST |
| Gouvernance des coûts | Budget Azure à 5 € avec alertes à 80 % et 100 % |

---

## 📂 Structure du dépôt

```
liquiditypilot-foundry-agent/
├── agent/
│   ├── instructions_agent.txt               instructions complètes de l'agent (5 459 caractères)
│   ├── moteur_liquidite.py                  moteur d'audit à joindre à l'interpréteur de code
│   ├── appel_agent.py                       appel de l'agent depuis Python (SDK Foundry)
│   └── requirements.txt
├── donnees/
│   ├── liquidite_bce_2019_2026.zip          140 112 observations, 10 colonnes, à joindre telle quelle
│   ├── DICTIONNAIRE.md                      colonnes, postes, sources, population et licence
│   └── bce/                                 les sept fichiers officiels de la BCE, tels que téléchargés
├── programme/
│   └── Programme_Audit_Liquidite_BCE.pdf    sources, population, seuils, tests, registre, cartographie, suites, règles
├── evaluation/
│   ├── eval_liquiditypilot.jsonl            14 questions et réponses de référence
│   ├── synthese_evaluation.csv              indicateurs de l'évaluation
│   ├── resultats_evaluation.csv             note, contrôles de sécurité, latence et jetons par question
│   └── reponses_agent.csv                   réponses de l'agent face aux références
├── outils/
│   ├── preparer_donnees.py                  reconstruction du fichier préparé depuis les sept fichiers de la BCE
│   ├── verifier_liquidite.py                second chemin de calcul et contrôle croisé du moteur
│   └── requirements.txt
└── docs/
    ├── Guide_Foundry_LiquidityPilot_Public_9.pdf   guide pas à pas en 10 étapes, avec le cours sur la liquidité
    └── images/
```

---

## 🚀 Reproduire le projet

Le guide complet commence par un cours en six leçons sur la liquidité de l'Eurosystème et son audit, illustré avec les vrais résultats, puis détaille chaque clic, chaque valeur à saisir et chaque résultat attendu, jusqu'aux résultats de l'évaluation.

<div align="center">

[![Aperçu du guide LiquidityPilot : couverture, bilan de l'Eurosystème, cartographie et résultats](docs/images/guide_apercu.png)](https://github.com/abdoulhamiddiallo/liquiditypilot-foundry-agent/raw/main/docs/Guide_Foundry_LiquidityPilot_Public_9.pdf)

**[📘 Télécharger le guide en PDF (18 pages)](https://github.com/abdoulhamiddiallo/liquiditypilot-foundry-agent/raw/main/docs/Guide_Foundry_LiquidityPilot_Public_9.pdf)**

</div>

En résumé :

| Étape | Où | Ce que vous faites |
|:---:|---|---|
| 1 | `ai.azure.com` | créer le projet `proj-riskpilot`, puis un budget de 5 € |
| 2 | Découvrir › Modèles | déployer `gpt-5-mini` |
| 3 | Build › Agents | créer `liquiditypilot-bce` et coller [`agent/instructions_agent.txt`](agent/instructions_agent.txt) |
| 4 | Outils › Interpréteur de code › ⋮ › Modifier | joindre [`agent/moteur_liquidite.py`](agent/moteur_liquidite.py) et [`donnees/liquidite_bce_2019_2026.zip`](donnees/liquidite_bce_2019_2026.zip), sans le décompresser |
| 5 | Outils › Charger des fichiers | indexer le [programme d'audit](https://github.com/abdoulhamiddiallo/liquiditypilot-foundry-agent/raw/main/programme/Programme_Audit_Liquidite_BCE.pdf) dans `vs-programme-liquidite` |
| 6 | Garde-fous | créer ou partager `gr-riskpilot` |
| 7 | Playground | poser les questions de test et comparer aux résultats clés |
| 8 | Évaluations | évaluer avec [`evaluation/eval_liquiditypilot.jsonl`](evaluation/eval_liquiditypilot.jsonl) |
| 9 | Terminal | appeler l'agent avec [`agent/appel_agent.py`](agent/appel_agent.py) |
| 10 | Portail Azure | tout fermer : rien ne facture à l'arrêt |

> Vous avez déjà construit un agent de la série ? Passez directement à l'étape 3 : même groupe de ressources, même projet, même modèle, même garde-fou.

💶 **Coût :** l'agent ne coûte rien en lui-même. Seuls les jetons du modèle et les sessions d'interpréteur de code sont facturés, soit moins de 1 € pour tout le projet, et 0 € avec le crédit d'essai Azure.

### Appeler l'agent depuis Python

Le point de terminaison de votre projet n'est jamais écrit dans le code : le script le lit dans une variable d'environnement.

```powershell
pip install -r agent/requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "<point de terminaison de votre projet, page Accueil de Foundry>"
python agent/appel_agent.py
```

Le script demande le rapport complet au comité d'audit, puis la simulation hors de la période d'entrée de la Bulgarie, dans la même conversation.

<div align="center">

![Simulation appelée depuis Python](docs/images/simulation_python.png)

*La simulation, appelée par code : chaque indicateur qui change, avant puis après, et les résultats officiels inchangés.*

</div>

---

## 🔬 Vérifier les chiffres sans AI

Les réponses de référence de l'évaluation ont été calculées hors de l'agent. Un **second chemin de calcul**, écrit sans pandas (module `csv` de Python), relit les sept fichiers de la BCE ligne à ligne, recompte le tableau de passage et recalcule chaque test, puis compare ses résultats à ceux du moteur :

```bash
pip install -r outils/requirements.txt
python outils/verifier_liquidite.py donnees/bce
```

```
✓ observations_source            moteur 143 958                contrôle 143 958
✓ hors_champ_quotidien           moteur 646                    contrôle 646
✓ bilans_incomplets              moteur 309                    contrôle 309
✓ taux_en_double                 moteur 2 891                  contrôle 2 891
✓ observations_retenues          moteur 140 112                contrôle 140 112
✓ observations_auditees_moteur   moteur 140 112                contrôle 140 112
✓ t1_controles                   moteur 2 247                  contrôle 2 247
✓ t1_max                         moteur 3,0000                 contrôle 3,0000
✓ t2_controles                   moteur 21 065                 contrôle 21 065
✓ t2_ecarts                      moteur 7                      contrôle 7
✓ t2_max                         moteur 113,3918               contrôle 113,3918
✓ t3_controles                   moteur 1 360                  contrôle 1 360
✓ t3_ecarts                      moteur 2                      contrôle 2
✓ t3_max                         moteur 1 719,7419             contrôle 1 719,7419
✓ t4_controles                   moteur 1 233                  contrôle 1 233
✓ t4_ecarts                      moteur 23                     contrôle 23
✓ t4_max                         moteur 1 741,6347             contrôle 1 741,6347
✓ t5_ecarts                      moteur 2                      contrôle 2
✓ t5_max                         moteur 224,3575               contrôle 224,3575
✓ t6_mois                        moteur 93                     contrôle 93
✓ t6_ecarts                      moteur 15                     contrôle 15
✓ t6_max                         moteur 125,6103               contrôle 125,6103
✓ t7_jours                       moteur 1 835                  contrôle 1 835
✓ t7_hors                        moteur 0                      contrôle 0
✓ registre                       moteur 49                     contrôle 49

25 indicateurs sur 25 identiques.
```

Le fichier préparé se reconstruit aussi depuis les fichiers sources : `python outils/preparer_donnees.py donnees/bce`. Le moteur s'exécute seul et affiche tous les résultats, registre, cartographie et suites à donner compris : `python agent/moteur_liquidite.py`.

---

## 📐 Méthodologie

| Étape | Règle appliquée (sections 2 à 6 du programme) |
|---|---|
| Population | sept extractions officielles de la BCE, de janvier 2019 à la dernière publication, hors séries arrêtées, bilans sans total publié et doublons |
| Seuils | tolérance d'arrondi : 3 M€ (séries publiées en millions) ; remontée : 10 M€ ; signification : 0,01 % du dernier total du bilan consolidé |
| Statut | FAIBLE sans écart au-delà de la remontée ; MODÉRÉ au-delà de la remontée ; ÉLEVÉ au-delà de la signification ; NON APPLICABLE si la série n'est pas publiée |
| Test 1 · Bilan hebdomadaire | total de l'actif et du passif égal à la somme des postes, chaque sous-total égal à la somme de ses lignes |
| Test 2 · Bilans des banques centrales | bilan mensuel de la BCE et de chaque banque centrale nationale équilibré, sous-totaux exacts |
| Test 3 · Excédent de liquidité | comptes courants + facilité de dépôt − réserves obligatoires − prêt marginal ; et opérations d'open market − facteurs autonomes − réserves |
| Test 4 · Cohérence entre publications | comptes courants, facilité de dépôt et prêt marginal de la situation hebdomadaire égaux à la série quotidienne du même vendredi |
| Test 5 · Équation par période | apport de liquidité − facteurs autonomes = comptes courants + facilité de dépôt ; base monétaire = billets + comptes courants + facilité de dépôt |
| Test 6 · Bouclage TARGET | somme mensuelle des créances TARGET égale à celle des engagements ; autres positions intra-Eurosystème compensées |
| Test 7 · €STR | le €STR reste entre le taux de dépôt moins 15 pb et le taux de dépôt ; ÉLEVÉ si plus de 5 % des jours en sortent |
| Contexte | un écart qui coïncide avec l'entrée de la Bulgarie (29 décembre 2025 au 31 janvier 2026, période 2025/8) est rattaché à ce changement de périmètre, sans être retiré du registre |
| Simulation | recalcul complet sur le périmètre demandé (période exclue, autre seuil, banque centrale retirée), présenté à côté des résultats officiels |

> ⚖️ **Un écart n'est pas une accusation.** Un écart au-delà d'un seuil signale un point à examiner : il ne prouve ni erreur, ni falsification, ni faute de la BCE ou d'une banque centrale. L'agent ne fait aucune prévision de politique monétaire et ne donne aucun conseil d'investissement.

> 📊 **Données.** Banque centrale européenne, portail de données (ECB Data Portal), jeux ILM, FM et EST, téléchargés au format CSV. Statistiques publiques, réutilisables avec mention de la source. Détail des colonnes, des postes et des fichiers dans [`donnees/DICTIONNAIRE.md`](donnees/DICTIONNAIRE.md).

---

## ✅ Conclusion

LiquidityPilot montre ce qu'un agent AI doit être pour entrer dans une fonction d'audit de banque centrale : **exact**, parce que chaque chiffre vient d'un moteur contrôlé par un second chemin de calcul ; **exhaustif**, parce qu'il recalcule 28 052 contrôles sur huit ans de publications avant de désigner un seul point de revue ; **sceptique**, parce qu'il rapproche deux publications du même jour au lieu de croire l'une ou l'autre ; **nuancé**, parce qu'il distingue un écart expliqué par l'entrée de la Bulgarie d'un écart non documenté ; **reproductible**, parce que le moteur rédige chaque réponse et que le rapport au comité est le même, mot pour mot, à chaque exécution ; **prudent**, parce qu'il n'accuse personne, ne prédit aucun taux et refuse de toucher à la population ; **mesuré**, parce qu'une évaluation sur des réponses de référence prouve sa qualité avant toute mise en service.

---

## 💡 Mot de la fin

> Les chiffres d'une banque centrale font bouger des marchés entiers. Les auditer ne veut pas dire les soupçonner : c'est les recalculer, les rapprocher, et nommer avec précision ce qui ne se retrouve pas. Un écart de 1,7 milliard sur un bilan de près de 6 000 milliards est minuscule ; c'est justement pour cela qu'il mérite une question.
>
> **Construire pour explorer. Explorer pour comprendre. Et apprendre en chemin.**

---

## 👤 Auteur

**Abdoul Hamid Diallo** · Microsoft Data & AI Engineer

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Abdoul_Hamid_Diallo-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/abdoul-hamid-diallo-fabric-data-engineer/)
[![GitHub](https://img.shields.io/badge/GitHub-abdoulhamiddiallo-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/abdoulhamiddiallo)

**Certifications Microsoft :**
AI-102 Azure AI Engineer Associate · DP-100 Azure Data Scientist Associate · DP-600 Fabric Analytics Engineer Associate · DP-700 Fabric Data Engineer Associate · PL-300 Power BI Data Analyst Associate · AI-900 Azure AI Fundamentals · DP-900 Azure Data Fundamentals
