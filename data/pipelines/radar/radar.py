"""Radar vendeurs : repère, dans une ville, les biens qui pourraient être mis en vente.

Sources publiques :
  - ADEME  : diagnostics de performance énergétique (DPE) des logements existants
  - BODACC : dissolutions de sociétés civiles immobilières (SCI)
  - DGFiP  : locaux appartenant à des personnes morales (situation au 1er janvier)

Usage : python radar.py [--jours 30] [--mois-sci 6] [--sortie sortie/]
Les résultats contiennent des adresses réelles : ne jamais les committer.
"""
import argparse
import csv
import io
import json
import re
import unicodedata
import urllib.parse
import urllib.request
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

DPE_URL = "https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/lines"
BODACC_URL = "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/exports/json"
LOCAUX_URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "fichiers-des-locaux-et-des-parcelles-des-personnes-morales/attachments/"
    "fichiers_des_locaux_situation_2026zip"
)
LOCAUX_CSV = "PM_26_B_310.csv"
LOCAUX_SITUATION = "2026-01-01"
VILLE, CODE_COMMUNE, CODE_INSEE = "Toulouse", "555", "31555"
MAX_DPE_PAR_ADRESSE = 2
# Bailleurs publics et sociaux : État, région, département, commune, HLM, établissements publics.
GROUPES_PUBLICS = {"1", "2", "3", "4", "5", "9"}

ABREVIATIONS = {
    "AV": "AVENUE", "BD": "BOULEVARD", "CHE": "CHEMIN", "IMP": "IMPASSE", "PL": "PLACE",
    "ALL": "ALLEE", "ALLEES": "ALLEE", "RTE": "ROUTE", "SQ": "SQUARE", "CRS": "COURS",
    "FG": "FAUBOURG", "PAS": "PASSAGE", "RLE": "RUELLE", "QUAI": "QUAI", "RES": "RESIDENCE",
    "PTR": "PETITE RUE", "GR": "GRANDE RUE", "DOM": "DOMAINE", "ESP": "ESPLANADE",
    "ST": "SAINT", "STE": "SAINTE", "GAL": "GENERAL", "DR": "DOCTEUR", "PROF": "PROFESSEUR",
}
MOTS_VIDES = {"DE", "DU", "DES", "LA", "LE", "LES", "L", "D", "ET"}


def cle_adresse(texte):
    """Clé comparable entre sources : « 12 Av. de la Gloire 31500 Toulouse » -> « 12 AVENUE GLOIRE »."""
    t = unicodedata.normalize("NFD", texte or "").encode("ascii", "ignore").decode().upper()
    t = re.sub(r"\b\d{5}\b.*$", "", t)
    t = re.sub(r"[^A-Z0-9]+", " ", t)
    t = re.sub(r"^\s*0*(\d+)\s*(BIS|TER|QUATER|[A-Z])?\b(?=\s)", lambda m: m[1] + {"BIS": "B", "TER": "T", "QUATER": "Q"}.get(m[2] or "", m[2] or ""), t)
    mots = [ABREVIATIONS.get(m, m) for m in t.split()]
    return " ".join(m for m in mots if m not in MOTS_VIDES)


def adresse_local(r):
    num = r["N° voirie"].lstrip("0")
    return " ".join(x for x in (num + r["Indice de répétition"].strip(), r["Nature voie"].strip(), r["Nom voie"].strip()) if x)


def sirens(annonce):
    reg = annonce.get("registre") or []
    if isinstance(reg, str):
        reg = reg.split(",")
    return {s for s in (re.sub(r"\D", "", x) for x in reg) if len(s) == 9}


def _json(v):
    return json.loads(v) if isinstance(v, str) and v else (v or {})


def liquidateurs(administration):
    """« modification du Gérant A ; modification du Liquidateur Associé B, C » -> « B, C »."""
    noms = []
    for partie in (administration or "").split(" ; "):
        m = re.match(r"(?:(?:modification|nomination) du )?Liquidateur\b(?:(?:,| et)? *associé(?: indéfiniment responsable)?)*\s*:?\s*(.+)", partie.strip(), re.I)
        if m and m[1] not in noms:
            noms.append(m[1])
    return " / ".join(noms)


def analyser_sci(annonce):
    """Renvoie les infos utiles si l'annonce est bien la dissolution d'une SCI, sinon None."""
    p = _json(annonce.get("listepersonnes")).get("personne", {})
    if isinstance(p, list):
        p = p[0] if p else {}
    if "civile immobili" not in (p.get("formeJuridique") or "").lower():
        return None
    descriptif = _json(annonce.get("modificationsgenerales")).get("descriptif") or ""
    d = descriptif.lower()
    # « Sans liquidation » : le bien passe à l'associé unique, il n'est pas à vendre.
    if "dissolution" not in d or "sans liquidation" in d:
        return None
    a = p.get("adresseSiegeSocial") or {}
    siege = " ".join(a[k] for k in ("numeroVoie", "typeVoie", "nomVoie", "complGeographique", "codePostal", "ville") if a.get(k))
    return {
        "nom": p.get("denomination") or annonce.get("commercant") or "SCI",
        "siege": siege,
        "liquidateur": liquidateurs(p.get("administration")),
        "date": annonce["dateparution"],
        "lien": annonce.get("url_complete") or "",
    }


def signaux_sci(dissolutions, radiees, locaux):
    par_siren = defaultdict(list)
    for r in locaux:
        if r["Code droit"].strip().startswith("P"):
            par_siren[r["N° SIREN"].strip()].append(r)
    vus, sortie = set(), []
    for ann in sorted(dissolutions, key=lambda x: x["dateparution"], reverse=True):
        for s in sirens(ann):
            if s in vus or s in radiees or s not in par_siren:
                continue
            info = analyser_sci(ann)
            if not info:
                continue
            vus.add(s)
            biens = Counter(adresse_local(r) for r in par_siren[s])
            sortie.append({
                "id": f"sci-{s}", "signal": "sci", "date": info["date"],
                "adresse": next(iter(biens)).title(), "cp": "",
                "biens": [{"adresse": a.title(), "locaux": n} for a, n in biens.items()],
                "siren": s, **{k: info[k] for k in ("nom", "siege", "liquidateur", "lien")},
                "raisons": ["SCI en cours de dissolution", f"{sum(biens.values())} local(aux) à son nom au {LOCAUX_SITUATION[8:]}/{LOCAUX_SITUATION[5:7]}/{LOCAUX_SITUATION[:4]}"],
            })
    return sortie


def signaux_dpe(dpes, locaux):
    """Garde les diagnostics isolés ; écarte immeubles entiers, lots et bailleurs publics ou sociaux."""
    publics = {cle_adresse(adresse_local(r)) for r in locaux if r["Groupe personne"].strip()[:1] in GROUPES_PUBLICS}
    par_adresse = Counter(cle_adresse(d.get("adresse_ban")) for d in dpes)
    ecartes, sortie, vus = Counter(), [], set()
    for d in sorted(dpes, key=lambda x: x["date_reception_dpe"], reverse=True):
        cle = cle_adresse(d.get("adresse_ban"))
        if d["type_batiment"] == "immeuble" or "immeuble" in (d.get("methode_application_dpe") or ""):
            ecartes["immeubles entiers"] += 1
        elif not re.match(r"\d", cle):
            ecartes["adresses sans numéro"] += 1
        elif par_adresse[cle] > MAX_DPE_PAR_ADRESSE:
            ecartes["lots de diagnostics"] += 1
        elif cle in publics:
            ecartes["bailleurs publics ou sociaux"] += 1
        elif d["numero_dpe"] in vus:
            ecartes["doublons"] += 1
        else:
            vus.add(d["numero_dpe"])
            maison, note = d["type_batiment"] == "maison", d.get("etiquette_dpe") or "?"
            raisons = [f"Nouveau diagnostic ({'maison' if maison else 'appartement'})"]
            if note == "G":
                raisons.append("Classé G : interdit à la nouvelle location, vente plus probable")
            sortie.append({
                "id": f"dpe-{d['numero_dpe']}", "signal": "maison" if maison else "appartement",
                "date": d["date_reception_dpe"], "adresse": d["adresse_ban"], "cp": d.get("code_postal_ban") or "",
                "surface": d.get("surface_habitable_logement"), "note": note, "raisons": raisons,
            })
    return sortie, ecartes


def trier(signaux):
    ordre = {"sci": 0, "maison": 1, "appartement": 2}
    s = sorted(signaux, key=lambda x: x["date"], reverse=True)
    return sorted(s, key=lambda x: (ordre[x["signal"]], x.get("note") != "G"))


def telecharger(url, params=None, delai=100):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=delai) as r:
        return r.read()


def charger_dpe(jours):
    fin = date.today()
    params = {
        "size": 5000,
        "qs": f"code_insee_ban:{CODE_INSEE} AND date_reception_dpe:[{fin - timedelta(days=jours)} TO {fin}]",
        "select": "numero_dpe,adresse_ban,code_postal_ban,type_batiment,date_reception_dpe,methode_application_dpe,surface_habitable_logement,etiquette_dpe",
    }
    page = json.loads(telecharger(DPE_URL, params))
    total, lignes = page["total"], page["results"]
    while page.get("next") and len(lignes) < total:
        page = json.loads(telecharger(page["next"]))
        if not page["results"]:
            break
        lignes += page["results"]
    if len(lignes) != total:
        raise RuntimeError(f"DPE incomplets : {len(lignes)} reçus sur {total}")
    return lignes


def charger_bodacc(famille, mois, extra=""):
    fin, bornes = date.today() + timedelta(days=1), []
    for i in range(mois):
        bornes.append((fin - timedelta(days=31 * (i + 1)), fin - timedelta(days=31 * i)))

    def tranche(b):
        w = f"familleavis='{famille}' and 'société civile immobilière'{extra} and dateparution>='{b[0]}' and dateparution<'{b[1]}'"
        return json.loads(telecharger(BODACC_URL, {"where": w, "select": "dateparution,commercant,registre,listepersonnes,modificationsgenerales,url_complete"}))

    with ThreadPoolExecutor(4) as ex:
        return [a for t in ex.map(tranche, bornes) for a in t]


def charger_locaux(cache):
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / LOCAUX_CSV
    if not f.exists():
        z = zipfile.ZipFile(io.BytesIO(telecharger(LOCAUX_URL, delai=300)))
        nom = next(n for n in z.namelist() if n.endswith(LOCAUX_CSV))
        f.write_bytes(z.read(nom))
    with f.open(encoding="utf-8") as h:
        return [r for r in csv.DictReader(h, delimiter=";") if r["Code Commune"] == CODE_COMMUNE]


def marquer_nouveaux(signaux, fichier_vus):
    """Marque ce qui n'était pas dans les passages précédents (rien au tout premier passage)."""
    connus = set(json.loads(fichier_vus.read_text())) if fichier_vus.exists() else None
    for s in signaux:
        s["nouveau"] = connus is not None and s["id"] not in connus
    fichier_vus.write_text(json.dumps(sorted((connus or set()) | {s["id"] for s in signaux})))


def page_html(donnees):
    modele = (Path(__file__).parent / "modele.html").read_text(encoding="utf-8")
    return modele.replace("/*DONNEES*/null", json.dumps(donnees, ensure_ascii=False).replace("<", "\\u003c"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jours", type=int, default=30)
    p.add_argument("--mois-sci", type=int, default=6)
    p.add_argument("--sortie", type=Path, default=Path(__file__).parent / "sortie")
    a = p.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        f_dpe = ex.submit(charger_dpe, a.jours)
        f_dis = ex.submit(charger_bodacc, "modification", a.mois_sci, " and 'dissolution'")
        f_rad = ex.submit(charger_bodacc, "radiation", a.mois_sci)
        f_loc = ex.submit(charger_locaux, a.sortie / "cache")
        dpes, dis, rad, locaux = f_dpe.result(), f_dis.result(), f_rad.result(), f_loc.result()
    sci = signaux_sci(dis, set().union(*map(sirens, rad)) if rad else set(), locaux)
    dpe, ecartes = signaux_dpe(dpes, locaux)
    signaux = trier(sci + dpe)
    marquer_nouveaux(signaux, a.sortie / "vus.json")
    donnees = {
        "ville": VILLE, "genere": date.today().isoformat(), "jours": a.jours, "moisSci": a.mois_sci,
        "dernierDpe": max((d["date_reception_dpe"] for d in dpes), default=""),
        "dpeLus": len(dpes), "ecartes": dict(ecartes), "signaux": signaux,
    }
    (a.sortie / "radar.html").write_text(page_html(donnees), encoding="utf-8")
    print(json.dumps({"dpe_lus": len(dpes), "sci": len(sci), "signaux": dict(Counter(s["signal"] for s in signaux)),
                      "classe_G": sum(s.get("note") == "G" for s in signaux), "ecartes": dict(ecartes), "dernier_dpe": donnees["dernierDpe"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
