#!/usr/bin/env python3
"""Intègre resultats/tiktok_signals.csv (comment_analyzer.py) dans resultats/trends_summary.csv,
SANS relancer la collecte : les scores, courbes et dates de collecte restent identiques.

Les colonnes tiktok_* de trends_summary.csv sont remplies pour les tendances analysées, et la
recommandation est nuancée exactement comme dans collect_trends.py (buzz moqueur / engouement sincère).
L'API (trends_api.py) expose ensuite ces champs : tiktok_comments, tiktok_authenticity,
tiktok_moquerie_pct, tiktok_intention_pct, tiktok_verdict.

Usage : python integrer_tiktok.py
"""

import csv
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "resultats"
SUFFIXES = (" ; attention : sur TikTok, la viralité est surtout moqueuse",
            " ; sur TikTok : engouement sincère avec intention d'achat")


def main():
    sig_path, sum_path = OUT / "tiktok_signals.csv", OUT / "trends_summary.csv"
    if not sig_path.exists():
        sys.exit(f"{sig_path} introuvable : lancez d'abord python comment_analyzer.py")
    with open(sig_path, encoding="utf-8-sig", newline="") as f:
        signals = {r["trend_id"]: r for r in csv.DictReader(f)}
    with open(sum_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        champs, lignes = reader.fieldnames, list(reader)

    connus = {r["trend_id"] for r in lignes}
    for tid in sorted(set(signals) - connus):
        print(f"[ATTENTION] '{tid}' absent de trends_summary.csv : renommez le fichier de commentaires "
              f"avec l'identifiant de la tendance (ex. chocolat_de_dubai.json)")

    for r in lignes:
        tk = signals.get(r["trend_id"])
        if not tk:
            continue
        reco = r["recommendation"]
        for s in SUFFIXES:
            reco = reco.replace(s, "")
        if tk["verdict"].startswith("buzz moqueur"):
            reco += SUFFIXES[0]
        elif tk["verdict"].startswith("engouement sincère"):
            reco += SUFFIXES[1]
        r.update(recommendation=reco, tiktok_comments=tk["n_comments"],
                 tiktok_authenticity=tk["authenticity_score"], tiktok_moquerie_pct=tk["moquerie_pct"],
                 tiktok_intention_pct=tk["intention_pct"], tiktok_verdict=tk["verdict"])
        print(f"  {r['trend_id']:<20} score {r['score']:>3} (inchangé)  authenticité {tk['authenticity_score']:>3}"
              f"  -> {tk['verdict']}")

    with open(sum_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(lignes)
    print(f"\nÉcrit : {sum_path}")


if __name__ == "__main__":
    main()
