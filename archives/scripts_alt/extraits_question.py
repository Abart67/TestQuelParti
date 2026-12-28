"""Première étape d'un sous-thème : extraits des sources déjà rattachées à une question, par parti.

Télécharge (une fois) les sources de donnees/sources.csv qui portent la question, puis affiche les
passages qui contiennent les mots cherchés. N'écrit rien dans donnees/. Aucun code n'est déduit
automatiquement : les extraits se lisent, puis se comparent au sujet exact de la mesure.
Usage, depuis application_test/ :
  python3 scripts_alt/extraits_question.py Q8 DOSSIER_CACHE "redevance|audiovisuel public" "concentration"
"""
import csv
import html
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def texte(r, cache):
    f = cache / r["id"]
    if not f.exists():
        subprocess.run(["curl", "-sL", "-m", "20", "-A", "Mozilla/5.0", r["url"], "-o", str(f)])
    if not f.exists():
        return ""
    if f.read_bytes()[:4] == b"%PDF":
        s = subprocess.run(["pdftotext", str(f), "-"], capture_output=True, text=True).stdout
    else:
        s = re.sub(r"(?s)<(script|style).*?</\1>", " ", f.read_text(errors="ignore"))
        s = html.unescape(re.sub("<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s)


def main():
    question, cache, motifs = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    cache.mkdir(parents=True, exist_ok=True)
    with open(RACINE / "donnees" / "sources.csv", encoding="utf-8-sig") as f:
        L = [r for r in csv.DictReader(f) if question in re.split(r"\s*;\s*", r["questions"] or "")]
    with ThreadPoolExecutor(12) as e:
        T = list(e.map(lambda r: texte(r, cache), L))
    illisibles = [r["id"] for r, t in zip(L, T) if len(t) < 300]
    for r, t in sorted(zip(L, T), key=lambda x: x[0]["partis"] or ""):
        for m in motifs:
            for x in list(re.finditer(m, t, re.I))[:3]:
                print(f"{r['partis'] or '—'} | {r['id']} | {m[:20]} | {t[max(0, x.start() - 150):x.end() + 200]}")
    print(f"\n{len(L)} sources rattachées à {question}, {len(illisibles)} illisibles : {', '.join(illisibles)}")


if __name__ == "__main__":
    main()
