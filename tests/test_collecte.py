"""Tests de la collecte automatique (sans réseau) : rafraîchissement de Google Trends et reprise des
données précédentes quand une source ne répond pas."""

from datetime import date

import pytest

import collect_trends as ct

KW = dict(name="yuzu", category="Test", wiki_fr=None, wiki_en=None, news_query="yuzu")


def serie(debut=2021, n=61, base=10.0, pas=1.0):
    return {date(debut + (i + 10) // 12, (i + 10) % 12 + 1, 1): base + i * pas for i in range(n)}


@pytest.fixture
def sans_reseau(monkeypatch, tmp_path):
    """Remplace les appels réseau ; chaque test choisit ce qui marche ou échoue."""
    monkeypatch.setattr(ct, "GT_DIR", str(tmp_path))
    vraie = ct.save_gt_cache    # son dossier par défaut est figé au chargement : on le redirige vers tmp_path
    monkeypatch.setattr(ct, "save_gt_cache", lambda name, series, folder=str(tmp_path): vraie(name, series, folder))
    monkeypatch.setattr(ct, "collect_wikipedia", lambda kw, sleep: (serie(base=50, pas=-0.5), ["fr:Yuzu"]))
    monkeypatch.setattr(ct, "collect_news",
                        lambda kw, sleep: dict(articles_30d=7, publishers_30d=5, articles_365d=40, capped=False))
    return monkeypatch


def collecter(**kw):
    return ct.collect_one(KW, kw.pop("gt"), {}, sleep=0, log=lambda *a: None, **kw)


def test_cache_google_utilise_sans_rafraichissement(sans_reseau):
    appels = []
    sans_reseau.setattr(ct, "collect_pytrends", lambda name, attempts=4: appels.append(name) or serie(base=99))
    cache = serie(base=5)
    _, row = collecter(gt={"yuzu": cache}, refresh_gt=False)
    assert appels == []                                   # comportement d'origine : Google n'est pas redemandé
    assert "google_trends" in row["sources"]


def test_rafraichissement_remplace_le_cache(sans_reseau, tmp_path):
    neuve = serie(base=20, pas=2)
    sans_reseau.setattr(ct, "collect_pytrends", lambda name, attempts=4: neuve)
    gt = {"yuzu": serie(base=5)}
    rows, _ = collecter(gt=gt, refresh_gt=True)
    assert gt["yuzu"] == neuve
    assert (tmp_path / "time_series_FR_yuzu.csv").exists()
    valeurs = [r["value"] for r in rows if r["source"] == "google_trends"]
    assert valeurs[-1] == round(max(neuve.values()), 2)


def test_google_refuse_le_cache_est_garde(sans_reseau):
    def refus(name, attempts=4):
        raise RuntimeError("The request failed: Google returned a response with code 429")
    sans_reseau.setattr(ct, "collect_pytrends", refus)
    cache = serie(base=5)
    gt = {"yuzu": cache}
    _, row = collecter(gt=gt, refresh_gt=True)
    assert gt["yuzu"] is cache
    assert "google_trends" in row["sources"]


def test_wikipedia_en_panne_valeurs_precedentes_reprises(sans_reseau):
    def panne(kw, sleep):
        raise OSError("timeout")
    sans_reseau.setattr(ct, "collect_wikipedia", panne)
    precedent = dict(series={("yuzu", "wikipedia"): serie(base=40)},
                     summary={"yuzu": dict(wiki_articles="fr:Yuzu;en:Yuzu")})
    _, row = collecter(gt={"yuzu": serie()}, previous=precedent, use_pytrends=False)
    assert "wikipedia" in row["sources"]
    assert row["wiki_articles"] == "fr:Yuzu;en:Yuzu"


def test_google_news_en_panne_valeurs_precedentes_reprises(sans_reseau):
    def panne(kw, sleep):
        raise OSError("timeout")
    sans_reseau.setattr(ct, "collect_news", panne)
    precedent = dict(series={}, summary={"yuzu": dict(news_articles_30d="3", news_publishers_30d="2",
                                                       news_articles_365d="25")})
    _, row = collecter(gt={"yuzu": serie()}, previous=precedent, use_pytrends=False)
    assert row["news_articles_30d"] == 3 and row["news_articles_365d"] == 25


def test_source_en_panne_sans_historique_reste_absente(sans_reseau):
    def panne(kw, sleep):
        raise OSError("timeout")
    sans_reseau.setattr(ct, "collect_wikipedia", panne)
    _, row = collecter(gt={"yuzu": serie()}, previous=dict(series={}, summary={}), use_pytrends=False)
    assert "wikipedia" not in row["sources"]              # on n'invente pas de données


def test_choix_des_courbes_a_rafraichir():
    kws = [dict(name=n) for n in ["a", "b", "c", "d"]]
    gt = {"a": serie(n=61), "b": serie(n=50), "c": serie(n=61), "d": serie(n=55)}
    choix = ct.gt_to_refresh(kws, gt, 2, today=date(2026, 12, 3))
    assert choix == {"b", "d"}                            # les courbes qui s'arrêtent le plus tôt d'abord
    assert ct.gt_to_refresh(kws, gt, 0) == set()
    # à égalité de fraîcheur, la rotation change selon le jour : en 4 jours, chaque courbe passe au moins une fois
    egales = {k: serie() for k in "abcd"}
    vus = set().union(*(ct.gt_to_refresh(kws, egales, 1, today=date(2026, 12, j)) for j in range(1, 5)))
    assert vus == {"a", "b", "c", "d"}


def test_load_previous_relit_les_resultats(tmp_path):
    (tmp_path / "trends_timeseries.csv").write_text(
        "trend_id,trend_name,category,source,period,value,value_norm\n"
        "yuzu,yuzu,x,wikipedia,2026-10-01,120,100\n", encoding="utf-8-sig")
    (tmp_path / "trends_summary.csv").write_text("trend_id,news_articles_30d\nyuzu,4\n", encoding="utf-8-sig")
    p = ct.load_previous(tmp_path)
    assert p["series"][("yuzu", "wikipedia")] == {date(2026, 10, 1): 120.0}
    assert p["summary"]["yuzu"]["news_articles_30d"] == "4"
