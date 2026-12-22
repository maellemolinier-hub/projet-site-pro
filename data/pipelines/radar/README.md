# Radar vendeurs (Toulouse)

Repère les biens qui pourraient être mis en vente, à partir de données publiques.

    python radar.py              # crée sortie/radar.html
    python -m pytest -q .        # tests

Aucune dépendance hors pytest. `sortie/` contient des adresses réelles : elle est ignorée par git et ne doit jamais être publiée.

- **SCI dissoutes** (BODACC, 6 mois) croisées par SIREN avec les locaux de personnes morales (DGFiP, 1er janvier 2026). SCI radiées et dissolutions sans liquidation écartées.
- **Diagnostics récents** (ADEME, 30 jours). Écartés : immeubles entiers, plus de 2 diagnostics à la même adresse, bailleurs publics ou sociaux.

Limites : publication des diagnostics avec 1 à 2 semaines de décalage ; un diagnostic peut servir à une location ; le bien d'une SCI peut avoir été vendu depuis janvier.
