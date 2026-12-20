#!/usr/bin/env python3
"""
Gather facts about flowering plants from legal, openly available sources.

These facts are verification markers only. The model never reads them:
they exist so a human can check whether what the model grows by internal
computation matches a real plant. Nothing here is a parameter.

Sources (all public APIs, no account needed):
  - GBIF species API: taxonomy. Licence read from the GBIF dataset record.
  - Wikidata SPARQL: every numeric and item-valued statement on the taxon.
    Licence CC0 1.0.
  - Wikipedia REST: short summary text. Licence CC BY-SA 4.0, attributed.

Every fact is stored with its source, URL and licence, as key => value.

Usage:
  python3 scripts/gather_flowers.py                      # default flowers
  python3 scripts/gather_flowers.py "Bellis perennis" "Papaver rhoeas"

Output: data/facts/flowers/<Taxon_name>.json
Python 3.8+ standard library only.
"""
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "repulsion-lab-facts/0.1 (https://github.com/vaidas919/repulsion-lab)"
PAUSE = 1.0  # seconds between requests: be a polite guest

DEFAULT_TAXA = [
    "Bellis perennis",        # daisy
    "Taraxacum officinale",   # dandelion
    "Helianthus annuus",      # sunflower
    "Papaver rhoeas",         # common poppy
    "Tulipa gesneriana",      # garden tulip
]

WIKIDATA_LICENCE = "CC0 1.0"
WIKIPEDIA_LICENCE = "CC BY-SA 4.0 (Wikipedia contributors)"


def fetch_json(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    time.sleep(PAUSE)
    return data


def fact(key, value, source, url, licence, unit=None):
    f = {"key": key, "value": value, "source": source, "url": url, "licence": licence}
    if unit:
        f["unit"] = unit
    return f


# ---- GBIF: taxonomy ----

def gather_gbif(name, errors):
    facts = []
    try:
        q = urllib.parse.urlencode({"name": name, "strict": "true"})
        m = fetch_json("https://api.gbif.org/v1/species/match?" + q)
        key = m.get("usageKey")
        if not key:
            errors.append("gbif: no match for " + name)
            return facts
        sp = fetch_json("https://api.gbif.org/v1/species/%d" % key)
        licence = "unknown"
        if sp.get("datasetKey"):
            ds = fetch_json("https://api.gbif.org/v1/dataset/" + sp["datasetKey"])
            licence = ds.get("license", "unknown")
        url = "https://www.gbif.org/species/%d" % key
        for k in ("scientificName", "rank", "kingdom", "phylum", "class",
                  "order", "family", "genus", "species", "taxonomicStatus"):
            if sp.get(k):
                facts.append(fact("taxon." + k, sp[k], "GBIF", url, licence))
    except (urllib.error.URLError, ValueError, KeyError) as e:
        errors.append("gbif: %s" % e)
    return facts


# ---- Wikidata: statements on the taxon item ----

SPARQL_STATEMENTS = """
SELECT ?item ?article ?prop ?propLabel ?value ?valueLabel ?amount ?unitLabel WHERE {
  ?item wdt:P225 "%s" .
  OPTIONAL { ?article schema:about ?item ;
                      schema:isPartOf <https://en.wikipedia.org/> . }
  OPTIONAL {
    ?item ?p ?st .
    ?prop wikibase:claim ?p ; wikibase:statementProperty ?ps .
    OPTIONAL { ?prop wikibase:statementValue ?psv .
               ?st ?psv ?q .
               ?q wikibase:quantityAmount ?amount ; wikibase:quantityUnit ?unit . }
    OPTIONAL { ?st ?ps ?value . FILTER(isIRI(?value)) }
  }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
LIMIT 400
"""


def gather_wikidata(name, errors):
    facts, article = [], None
    try:
        q = urllib.parse.urlencode({"query": SPARQL_STATEMENTS % name.replace('"', ""),
                                    "format": "json"})
        res = fetch_json("https://query.wikidata.org/sparql?" + q,
                         accept="application/sparql-results+json")
        seen = set()
        for b in res["results"]["bindings"]:
            item = b["item"]["value"]
            if not article and "article" in b:
                article = b["article"]["value"]
            if "prop" not in b:
                continue
            pid = b["prop"]["value"].rsplit("/", 1)[-1]
            label = b.get("propLabel", {}).get("value", pid)
            key = "wikidata.%s.%s" % (pid, label.replace(" ", "_"))
            if "amount" in b:
                unit = b.get("unitLabel", {}).get("value")
                if unit == "1":
                    unit = None
                entry = (key, b["amount"]["value"], unit)
                if entry not in seen:
                    seen.add(entry)
                    facts.append(fact(key, float(b["amount"]["value"]), "Wikidata",
                                      item, WIKIDATA_LICENCE, unit))
            elif "valueLabel" in b:
                entry = (key, b["valueLabel"]["value"], None)
                if entry not in seen:
                    seen.add(entry)
                    facts.append(fact(key, b["valueLabel"]["value"], "Wikidata",
                                      item, WIKIDATA_LICENCE))
        if not res["results"]["bindings"]:
            errors.append("wikidata: no item with taxon name " + name)
    except (urllib.error.URLError, ValueError, KeyError) as e:
        errors.append("wikidata: %s" % e)
    return facts, article


# ---- Wikipedia: summary text, attributed ----

def gather_wikipedia(name, article, errors):
    title = article.rsplit("/", 1)[-1] if article else urllib.parse.quote(name.replace(" ", "_"))
    try:
        s = fetch_json("https://en.wikipedia.org/api/rest_v1/page/summary/" + title)
        page = s.get("content_urls", {}).get("desktop", {}).get("page",
                                                                  "https://en.wikipedia.org/wiki/" + title)
        return {"title": s.get("title"), "text": s.get("extract"),
                "source": "Wikipedia", "url": page, "licence": WIKIPEDIA_LICENCE}
    except (urllib.error.URLError, ValueError, KeyError) as e:
        errors.append("wikipedia: %s" % e)
        return None


def main():
    taxa = sys.argv[1:] or DEFAULT_TAXA
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "data", "facts", "flowers")
    os.makedirs(out_dir, exist_ok=True)
    today = datetime.date.today().isoformat()

    for name in taxa:
        errors = []
        gbif = gather_gbif(name, errors)
        wd, article = gather_wikidata(name, errors)
        summary = gather_wikipedia(name, article, errors)
        doc = {
            "taxon": name,
            "retrieved": today,
            "note": "Verification markers only. The model never reads this file.",
            "facts": gbif + wd,
            "summary": summary,
            "errors": errors,
        }
        path = os.path.join(out_dir, name.replace(" ", "_") + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2, ensure_ascii=False)
        print("%-24s gbif %3d  wikidata %3d  summary %-3s  errors %d  -> %s" % (
            name, len(gbif), len(wd), "yes" if summary else "no", len(errors),
            os.path.relpath(path, root)))
        for e in errors:
            print("    " + e)


if __name__ == "__main__":
    main()
