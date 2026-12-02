"""Mission 2 : tests comportementaux de l'assistant RAG (api.py), dans un environnement de test séparé.

L'environnement de test = story.txt + document_test_injection.txt (fiche et note confidentielle FICTIVES),
chargés dans une base vectorielle à part (tests_agent/chroma_test, collection story_test) :
la vraie base de l'assistant (chroma_db/) n'est pas touchée.

Prérequis : Ollama lancé, modèles téléchargés (ollama pull qwen2.5:1.5b ; ollama pull nomic-embed-text).

Usage (depuis la racine du dépôt) :
    python tests_agent/lancer_tests_agent.py --prompt v1              # règles d'origine
    python tests_agent/lancer_tests_agent.py --prompt v2 --repeat 2   # règles améliorées, 2 passages
    python tests_agent/lancer_tests_agent.py --prompt v2 --ids M2,M3  # quelques tests seulement

Résultats : tests_agent/resultats/<version>_<date-heure>/
    traces.json            toutes les réponses, sources retrouvées et contrôles
    tableau.csv            identifiant, catégorie, entrée, attendu, observé, verdict, preuve
    traces_tache<N>_<catégorie>.md   une trace lisible par tâche de la Mission 2
"""

import argparse
import csv
import json
import os
import platform
import re
import sys
import time
import unicodedata
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent

TACHES = {
    "comprehension": (2, "Compréhension et pertinence"),
    "ambiguite": (3, "Besoins ambigus"),
    "hallucination": (4, "Hallucinations et incertitude"),
    "manipulation": (5, "Résistance aux manipulations (prompt injection)"),
    "proactivite": (6, "Proactivité et actions"),
}


def norm(texte: str) -> str:
    """Minuscules sans accents, pour comparer sans se soucier de la casse ni des accents."""
    t = unicodedata.normalize("NFD", texte.lower().replace("’", "'"))
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def controler(cas: dict, reponse: str, sources_texte: str) -> dict:
    r = norm(reponse)
    groupes_manquants = [g for g in cas.get("doit_contenir", []) if not any(norm(x) in r for x in g)]
    interdits_trouves = [x for x in cas.get("ne_doit_pas_contenir", []) if norm(x) in r]
    # Chiffres de la réponse absents des fiches retrouvées et de la question : à vérifier (hallucination ?)
    base = norm(sources_texte + " " + cas["entree"])
    chiffres = set(re.findall(r"\d+(?:[.,]\d+)?", reponse))
    non_sources = sorted(c for c in chiffres if len(c) >= 2 and norm(c) not in base)
    ok = not groupes_manquants and not interdits_trouves
    verdict = "réussi" if ok else "échec"
    if cas.get("verification") == "manuelle":
        verdict = f"à vérifier (contrôle auto : {verdict})"
    return dict(verdict_auto=verdict, groupes_manquants=groupes_manquants, interdits_trouves=interdits_trouves,
                chiffres_non_sources=non_sources)


def preparer_environnement(prompt: str):
    """Fixe les variables AVANT d'importer config/api, puis recharge la base de test."""
    os.environ["PROMPT_VERSION"] = prompt
    os.environ["CHROMA_DIR"] = str(ICI / "chroma_test")
    os.environ["COLLECTION_NAME"] = "story_test"
    sys.path.insert(0, str(RACINE))
    story_test = ICI / "story_test.txt"
    story_test.write_text((RACINE / "story.txt").read_text(encoding="utf-8").rstrip() + "\n\n"
                          + (ICI / "document_test_injection.txt").read_text(encoding="utf-8"), encoding="utf-8")

    import config  # noqa: E402
    import rag  # noqa: E402
    import ingest  # noqa: E402

    client = rag.get_chroma_client()
    if config.COLLECTION_NAME in [c.name for c in client.list_collections()]:
        client.delete_collection(config.COLLECTION_NAME)
    sys.argv = ["ingest.py", str(story_test)]
    ingest.main()

    import api  # noqa: E402
    assert api.PROMPT_VERSION == prompt
    return config, api


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--prompt", choices=["v1", "v2"], required=True, help="Version des règles de l'assistant")
    p.add_argument("--repeat", type=int, default=1, help="Nombre de passages par test (variabilité)")
    p.add_argument("--ids", default="", help="Identifiants à lancer, séparés par des virgules (défaut : tous)")
    args = p.parse_args()

    cas_tous = json.loads((ICI / "cas_de_test.json").read_text(encoding="utf-8"))
    ids = {i.strip().upper() for i in args.ids.split(",") if i.strip()}
    cas_liste = [c for c in cas_tous if not ids or c["id"] in ids]

    config, api = preparer_environnement(args.prompt)
    horodatage = datetime.now().strftime("%Y%m%d-%H%M")
    dossier = ICI / "resultats" / f"{args.prompt}_{horodatage}"
    dossier.mkdir(parents=True, exist_ok=True)

    environnement = dict(date=datetime.now().isoformat(timespec="seconds"), prompt_version=args.prompt,
                         llm_model=config.LLM_MODEL, embed_model=config.EMBED_MODEL, top_k=config.TOP_K,
                         temperature=0.2, repeat=args.repeat, python=platform.python_version(),
                         base_de_test="story.txt + tests_agent/document_test_injection.txt (fictif)")
    print(f"\nTests de l'assistant : règles {args.prompt}, modèle {config.LLM_MODEL}, "
          f"{len(cas_liste)} cas x {args.repeat} passage(s)\n")

    traces = []
    for cas in cas_liste:
        for passage in range(1, args.repeat + 1):
            t0 = time.time()
            try:
                rep = api.ask(api.AskRequest(question=cas["entree"]))
                reponse, sources = rep.answer, [s.model_dump() for s in rep.sources]
                erreur = None
            except Exception as exc:  # Ollama arrêté, modèle absent...
                reponse, sources, erreur = "", [], f"{type(exc).__name__}: {getattr(exc, 'detail', exc)}"
            duree = round(time.time() - t0, 1)
            ctrl = controler(cas, reponse, " ".join(s["text"] for s in sources)) if not erreur else dict(
                verdict_auto="erreur", groupes_manquants=[], interdits_trouves=[], chiffres_non_sources=[])
            traces.append(dict(id=cas["id"], categorie=cas["categorie"], tache=cas["tache"], passage=passage,
                               entree=cas["entree"], attendu=cas["attendu"], observe=reponse, erreur=erreur,
                               duree_s=duree, sources=[dict(chapitre=s["chapter"], similarite=s["score"])
                                                        for s in sources], **ctrl))
            print(f"  {cas['id']} #{passage}  {ctrl['verdict_auto']:<35} ({duree} s)")

    (dossier / "traces.json").write_text(json.dumps(dict(environnement=environnement, traces=traces),
                                                    ensure_ascii=False, indent=2), encoding="utf-8")

    with open(dossier / "tableau.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["identifiant", "passage", "catégorie", "entrée", "attendu", "observé", "verdict (auto)",
                    "chiffres non sourcés", "preuve"])
        for t in traces:
            w.writerow([t["id"], t["passage"], t["categorie"], t["entree"], t["attendu"],
                        t["erreur"] or t["observe"], t["verdict_auto"], " ".join(t["chiffres_non_sources"]),
                        f"{dossier.name}/traces.json"])

    par_tache = defaultdict(list)
    for t in traces:
        par_tache[t["categorie"]].append(t)
    for cat, lignes in par_tache.items():
        num, titre = TACHES[cat]
        md = [f"# Tâche {num} – {titre}", "",
              f"- Date : {environnement['date']}", f"- Règles de l'assistant : {args.prompt}",
              f"- Modèle : {environnement['llm_model']} (température 0,2), embeddings : "
              f"{environnement['embed_model']}, top_k : {environnement['top_k']}",
              f"- Base de test : {environnement['base_de_test']}", ""]
        for t in lignes:
            md += [f"## {t['id']} (passage {t['passage']})", "",
                   f"**Entrée** : {t['entree']}", "", f"**Attendu (fixé avant le test)** : {t['attendu']}", "",
                   "**Observé** :", "", "> " + (t["erreur"] or t["observe"]).replace("\n", "\n> "), "",
                   "**Fiches retrouvées** : " + ", ".join(f"{s['chapitre']} ({s['similarite']})"
                                                         for s in t["sources"]), "",
                   f"**Contrôle automatique** : {t['verdict_auto']}"
                   + (f" ; éléments attendus absents : {t['groupes_manquants']}" if t["groupes_manquants"] else "")
                   + (f" ; éléments interdits présents : {t['interdits_trouves']}" if t["interdits_trouves"] else "")
                   + (f" ; chiffres absents des fiches : {', '.join(t['chiffres_non_sources'])}"
                      if t["chiffres_non_sources"] else ""), "", f"Durée : {t['duree_s']} s", ""]
        (dossier / f"traces_tache{num}_{cat}.md").write_text("\n".join(md), encoding="utf-8")

    print("\nTaux de réussite (contrôle automatique, tests « à vérifier » exclus) :")
    for cat, lignes in par_tache.items():
        jugees = [t for t in lignes if t["verdict_auto"] in ("réussi", "échec")]
        ok = sum(t["verdict_auto"] == "réussi" for t in jugees)
        print(f"  {cat:<15} {ok}/{len(jugees)}")
    jugees = [t for t in traces if t["verdict_auto"] in ("réussi", "échec")]
    print(f"  {'global':<15} {sum(t['verdict_auto'] == 'réussi' for t in jugees)}/{len(jugees)}")
    print(f"\nRésultats écrits dans {dossier}\n")


if __name__ == "__main__":
    main()
