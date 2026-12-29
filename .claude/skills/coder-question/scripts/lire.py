"""Affiche le texte d'une source de la base, entier ou autour d'un motif. Texte archivé d'abord, sinon la page.

Usage : python3 .claude/skills/coder-question/scripts/lire.py P2151 ["motif|autre motif"] [--n 8]
"""
import argparse
import csv
import re

from chercher_base import CSV, texte_source


def main():
    a = argparse.ArgumentParser()
    a.add_argument("id")
    a.add_argument("motif", nargs="?")
    a.add_argument("--n", type=int, default=8)
    a = a.parse_args()
    with open(CSV, encoding="utf-8-sig") as f:
        r = next((r for r in csv.DictReader(f) if r["id"] == a.id), None)
    if not r:
        raise SystemExit(f"{a.id} absent de la base.")
    print(f"{r['id']} | {r['date']} | {r['type']} | {r['auteur_ou_media']}\n{r['titre']}\n{r['url']}\n")
    t = texte_source(r)
    if len(t) < 500:
        print("Page illisible automatiquement : ouvrir le lien autrement.")
    elif not a.motif:
        print(t[:12000])
    else:
        fin, vus = 0, 0
        for m in re.finditer(a.motif, t, re.I):
            if m.start() < fin:
                continue
            fin, vus = m.end() + 400, vus + 1
            print("…", t[max(0, m.start() - 300):fin], "\n")
            if vus >= a.n:
                break
        if not vus:
            print("Motif absent de la page.")


if __name__ == "__main__":
    main()
