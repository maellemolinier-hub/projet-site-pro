import json

import pytest

import radar


def local(siren="111111111", num="0012", nat="RUE", voie="DES LILAS", groupe="0 - Personnes morales non remarquables", droit="P - Propriétaire"):
    return {"N° voirie": num, "Indice de répétition": " ", "Nature voie": nat, "Nom voie": voie,
            "N° SIREN": siren, "Groupe personne": groupe, "Code droit": droit}


def annonce(siren="111 111 111", texte="Dissolution de la société", forme="Société civile immobilière", jour="2026-12-01", admin=""):
    return {"dateparution": jour, "registre": [siren], "url_complete": "u",
            "listepersonnes": json.dumps({"personne": {"denomination": "SCI X", "formeJuridique": forme, "administration": admin}}),
            "modificationsgenerales": json.dumps({"descriptif": texte})}


def dpe(n, adresse="12 Rue des Lilas 31000 Toulouse", type_="maison", note="D", methode="dpe maison individuelle"):
    return {"numero_dpe": n, "adresse_ban": adresse, "type_batiment": type_, "etiquette_dpe": note,
            "date_reception_dpe": "2026-12-01", "methode_application_dpe": methode}


@pytest.mark.parametrize("a,b", [
    ("12 Avenue de la Gloire 31500 Toulouse", "12 AV DE LA GLOIRE"),
    ("5bis Rue de l'Étoile 31000 Toulouse", "5B RUE DE L ETOILE"),
    ("5 bis Rue Saint-Jean 31000 Toulouse", "0005B RUE ST JEAN"),
    ("3 Allées Jean Jaurès 31000 Toulouse", "3 ALL JEAN JAURES"),
])
def test_cle_adresse_rapproche_les_sources(a, b):
    assert radar.cle_adresse(a) == radar.cle_adresse(b)


def test_cle_adresse_distingue_les_numeros():
    assert radar.cle_adresse("5 Rue X") != radar.cle_adresse("5 bis Rue X")


def test_sci_dissoute_proprietaire():
    s = radar.signaux_sci([annonce(admin="modification du Liquidateur Nomg, Alix")], set(), [local(), local()])
    assert len(s) == 1
    assert s[0]["biens"] == [{"adresse": "12 Rue Des Lilas", "locaux": 2}]
    assert s[0]["liquidateur"] == "Nomg, Alix"


@pytest.mark.parametrize("ann,radiees,loc", [
    (annonce(), {"111111111"}, local()),
    (annonce(siren="222 222 222"), set(), local()),
    (annonce(texte="Dissolution sans liquidation de la société"), set(), local()),
    (annonce(forme="Société à responsabilité limitée"), set(), local()),
    (annonce(), set(), local(droit="G - Gérant")),
])
def test_sci_ecartees(ann, radiees, loc):
    assert radar.signaux_sci([ann], radiees, [loc]) == []


def test_sci_une_seule_fois():
    assert len(radar.signaux_sci([annonce(), annonce(jour="2026-11-01")], set(), [local()])) == 1


def test_dpe_filtres():
    lignes = [dpe("ok", "1 Rue A 31000 Toulouse"), dpe("imm", "2 Rue A 31000 Toulouse", "immeuble"),
              dpe("gen", "3 Rue A 31000 Toulouse", "appartement", methode="dpe appartement généré à partir des données DPE immeuble"),
              dpe("sans", "Rue A 31000 Toulouse"), dpe("hlm", "9 Rue A 31000 Toulouse")]
    lignes += [dpe(f"lot{i}", "4 Rue A 31000 Toulouse") for i in range(3)]
    s, e = radar.signaux_dpe(lignes, [local(num="0009", voie="A", groupe="5 - Office HLM")])
    assert [x["id"] for x in s] == ["dpe-ok"]
    assert e["lots de diagnostics"] == 3 and sum(e.values()) == 7


def test_tri_sci_puis_maison_g():
    s, _ = radar.signaux_dpe([dpe("a", "1 Rue A"), dpe("b", "2 Rue A", note="G"), dpe("c", "3 Rue A", "appartement", "G")], [])
    sci = radar.signaux_sci([annonce()], set(), [local()])
    assert [x["id"] for x in radar.trier(s + sci)] == ["sci-111111111", "dpe-b", "dpe-a", "dpe-c"]


def test_nouveaux(tmp_path):
    f = tmp_path / "vus.json"
    un, deux = [{"id": "a"}], [{"id": "a"}, {"id": "b"}]
    radar.marquer_nouveaux(un, f)
    radar.marquer_nouveaux(deux, f)
    assert [x["nouveau"] for x in un + deux] == [False, False, True]


def test_page_neutralise_les_balises():
    assert "</script><b>" not in radar.page_html({"x": "</script><b>"})


@pytest.mark.parametrize("texte,attendu", [
    ("Liquidateur : NOMA Alix", "NOMA Alix"),
    ("Liquidateur, Associé indéfiniment responsable, Associé : NOMB Alix", "NOMB Alix"),
    ("modification du Gérant A, B ; modification du Liquidateur Nomc, Alix", "Nomc, Alix"),
    ("modification du Liquidateur et associé indéfiniment responsable Nomd, Alix ; modification de l'Associé indéfiniment responsable X", "Nomd, Alix"),
    ("modification du Liquidateur Associé Nome, nom d'usage : Nomf, Alix", "Nome, nom d'usage : Nomf, Alix"),
    ("modification du Liquidateur A, B ; modification du Liquidateur C, D", "A, B / C, D"),
    ("Gérant : A", ""), (None, ""),
])
def test_liquidateurs(texte, attendu):
    assert radar.liquidateurs(texte) == attendu
