"""Tests fonctionnels de l'API de tendances (trends_api.py).

Ils lisent les vrais résultats de resultats/ et n'appellent aucun service externe :
la collecte à la demande est désactivée avec "auto_collect": false.

Lancement : python -m pytest -q
"""

import pytest
from fastapi.testclient import TestClient

import trends_api

client = TestClient(trends_api.app)


def test_racine_redirige_vers_swagger():
    r = client.get("/", follow_redirects=False)
    assert r.status_code in (302, 307)
    assert r.headers["location"] == "/docs"


def test_swagger_disponible():
    assert client.get("/docs").status_code == 200
    contrat = client.get("/openapi.json").json()
    for route in ["/health", "/trends", "/trends/{trend_id}", "/trends/{trend_id}/timeseries",
                  "/trends/score", "/catalogue", "/trends/{trend_id}/aromes"]:
        assert route in contrat["paths"], route


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["trends"] >= 1


def test_liste_triee_par_score_decroissant():
    tendances = client.get("/trends", params={"limit": 200}).json()
    assert len(tendances) >= 1
    scores = [t["score"] for t in tendances]
    assert scores == sorted(scores, reverse=True)
    assert all(0 <= s <= 100 for s in scores)


def test_filtres_de_la_liste():
    tendances = client.get("/trends", params={"min_score": 40, "stage": "émergente"}).json()
    assert all(t["score"] >= 40 and t["stage"] == "émergente" for t in tendances)
    beaute = client.get("/trends", params={"category": "beaute et actifs"}).json()
    assert beaute and all(t["category"] == "Beauté et actifs" for t in beaute)


def test_filtre_invalide_refuse():
    assert client.get("/trends", params={"min_score": 150}).status_code == 422
    assert client.get("/trends", params={"stage": "inexistant"}).status_code == 422


def test_detail_yuzu_et_sous_scores():
    t = client.get("/trends/yuzu").json()
    assert t["trend_id"] == "yuzu"
    for champ in ["evolution_score", "recurrence_score", "diffusion_score"]:
        assert 0 <= t[champ] <= 100
    assert t["stage"] in ["émergente", "croissance", "plateau", "déclin", "inconnu"]
    assert t["confidence"] in ["basse", "moyenne", "élevée"]
    assert t["n_sources"] == len(t["sources"])


def test_score_coherent_avec_la_ponderation():
    """Le score publié reste proche de 40 % évolution + 30 % récurrence + 30 % diffusion
    (les sous-scores publiés sont arrondis, d'où la tolérance de 2 points)."""
    for t in client.get("/trends", params={"limit": 200}).json():
        attendu = 0.4 * t["evolution_score"] + 0.3 * t["recurrence_score"] + 0.3 * t["diffusion_score"]
        assert abs(t["score"] - attendu) <= 2, t["trend_id"]


def test_tendance_inconnue_404():
    r = client.get("/trends/tendance_qui_nexiste_pas")
    assert r.status_code == 404
    assert "Tendance inconnue" in r.json()["detail"]


def test_timeseries():
    points = client.get("/trends/yuzu/timeseries").json()
    assert len(points) > 0
    assert all(0 <= p["value_norm"] <= 100.0001 for p in points)
    gt = client.get("/trends/yuzu/timeseries", params={"source": "google_trends"}).json()
    assert gt and all(p["source"] == "Google Trends" for p in gt)


@pytest.mark.parametrize("nom", ["Peptide Serum", "peptide serum", "peptide_serum"])
def test_score_par_nom_ignore_casse_et_espaces(nom):
    r = client.post("/trends/score", json={"trend_name": nom, "auto_collect": False})
    assert r.status_code == 200
    data = r.json()
    assert data["trend_name"] == "peptide serum"
    assert 0 <= data["score"] <= 100


def test_score_tendance_inconnue_sans_collecte():
    r = client.post("/trends/score", json={"trend_name": "xyz inconnue", "auto_collect": False})
    assert r.status_code == 404


def test_score_nom_vide_refuse():
    assert client.post("/trends/score", json={"trend_name": ""}).status_code == 422


def test_catalogue_simule():
    aromes = client.get("/catalogue").json()
    assert len(aromes) >= 20
    assert all(a["simule"] is True for a in aromes)
    au_cat = client.get("/catalogue", params={"au_catalogue": True}).json()
    assert au_cat and all(a["au_catalogue"] for a in au_cat)


def test_aromes_pour_une_tendance():
    r = client.get("/trends/yuzu/aromes")
    assert r.status_code == 200
    data = r.json()
    assert data["trend_id"] == "yuzu"
    assert isinstance(data["alternatives"], list)
    assert isinstance(data["matiere_sous_tension"], bool)
