"""Tests unitaires du calcul du score (collect_trends.py), sans réseau."""

from datetime import date

import collect_trends as ct


def serie(valeurs):
    """Série mensuelle à partir d'une liste de valeurs."""
    return {date(2021 + i // 12, i % 12 + 1, 1): v for i, v in enumerate(valeurs)}


def test_normalize_ramene_le_pic_a_100():
    sn = ct.normalize(serie([10, 20, 50]))
    assert max(sn.values()) == 100
    assert ct.normalize(serie([0, 0, 0])) is None


def test_metrics_exige_15_mois():
    assert ct.metrics(serie([50] * 14)) is None
    assert ct.metrics(serie([50] * 15)) is not None


def test_scaled_growth_bornee():
    assert ct.scaled_growth(-50) == 0
    assert ct.scaled_growth(0) == 0
    assert ct.scaled_growth(2000) == 1
    assert ct.scaled_growth(100000) == 1
    assert 0 < ct.scaled_growth(100) < 1


def test_stades():
    m_haut, m_bas, m_milieu = {"last3": 90}, {"last3": 30}, {"last3": 60}
    assert ct.stage_of(m_haut, 60) == "croissance"
    assert ct.stage_of(m_bas, 60) == "émergente"
    assert ct.stage_of(m_haut, -30) == "déclin"
    assert ct.stage_of(m_milieu, 0) == "plateau"
    assert ct.stage_of(None, 10) == "inconnu"


def test_score_borne_entre_0_et_100():
    croissante = ct.normalize(serie([5 + i * 1.5 for i in range(61)]))
    m = ct.metrics(croissante)
    res = ct.compute_score({"google_trends": m, "wikipedia": m}, m, {"publishers_30d": 30})
    assert 0 <= res["score"] <= 100


def test_v2_ne_gonfle_plus_une_source_unique():
    """Correctif V2 : une seule série en hausse sans presse ne donne plus une diffusion de 100."""
    croissante = ct.normalize(serie([5 + i * 1.5 for i in range(61)]))
    m = ct.metrics(croissante)
    v1 = ct.compute_score({"google_trends": m}, m, None, version="v1")
    v2 = ct.compute_score({"google_trends": m}, m, None, version="v2")
    assert v1["diffusion"] == 100
    assert v2["diffusion"] < 100
    assert v2["score"] < v1["score"]


def test_tendance_en_hausse_mieux_notee_qu_une_tendance_en_declin():
    hausse = ct.metrics(ct.normalize(serie([5 + i * 1.5 for i in range(61)])))
    declin = ct.metrics(ct.normalize(serie([100 - i * 1.5 for i in range(61)])))
    news = {"publishers_30d": 5}
    s_hausse = ct.compute_score({"google_trends": hausse}, hausse, news)["score"]
    s_declin = ct.compute_score({"google_trends": declin}, declin, news)["score"]
    assert s_hausse > s_declin


def test_recommandation():
    assert ct.recommendation(80, "croissance", "Parfumerie", "élevée").startswith("Opportunité forte")
    assert ct.recommendation(60, "plateau", "Parfumerie", "moyenne").startswith("À surveiller")
    assert ct.recommendation(20, "déclin", "Parfumerie", "basse").endswith("(confiance basse)")
