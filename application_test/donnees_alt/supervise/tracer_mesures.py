"""Étape 1 : rattache chaque mesure de l'inventaire aux sources qui la contiennent.

Usage (depuis la racine) : python3 application_test/donnees_alt/supervise/tracer_mesures.py
Lit extraits_anonymes_q1.csv et trace_q1.csv, écrit trace_mesures_q1.csv (à n'ouvrir qu'à l'étape 4).
N'affiche que l'année la plus récente et un extrait anonyme par mesure, jamais les partis.
"""
import csv
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
MESURES = {
    # Q1.1 fortune
    "F1": r"expropriation directe des grandes fortunes",
    "F2": r"(?:taxe Zucman|minimum|minimal|plancher|garantie d.imp[oô]t).{0,80}2 ?%|2 ?%.{0,60}(?:100 millions|centimillionaires)",
    "F3": r"contribution exceptionnelle de 5 %|contribution exceptionnelle sur les plus hauts patrimoines|sup[ée]rieurs [àa] dix millions|taxer [àa] 0,5 %",
    "F4": r"ISF climatique|composante climatique|volet climatique|biens professionnels, imp[oô]t|ISF int[ée]grant|le tripler",
    "F5": r"bar[eè]me proche de (?:celui de )?2016|imp[oô]t unique sur le patrimoine",
    "F6": r"(?:remplac|[àa] la place|cr[ée]er un IFF|transformant).{0,90}fortune (?:financi|improductive)|fortune financi[eè]re [àa] la place",
    "F7": r"droit actuel inchang[ée]|pas de retour de l.ISF",
    "F8": r"r[ée]sidence principale de l.assiette|IFI.{0,40}logements|logements.{0,60}IFI",
    "F9": r"[Ss]upprimer l.(?:IFI|imp[oô]t sur la fortune immobili[eè]re)|suppression de l.IFI",
    # Q1.1 héritage
    "H1": r"12 (?:M€|millions d.euros)",
    "H2": r"4 (?:M€|millions)|4 et 13 millions|taux marginaux plus [ée]lev[ée]s|1 % des (?:successions|plus gros)|m[ée]ga.h[ée]ritages|tout au long de la vie",
    "H3": r"abattement propre [àa] l.assurance.vie|plafonner [àa] 50 % l.abattement Dutreil|supprimer le .{0,3}Pacte Dutreil|raboter.{0,120}Dutreil|Dutreil resserr",
    "H4": r"jusqu.[àa] un million d.euros les successions|aucun droit (?:de succession )?sous 1 M€|exon[ée]ration unique de 170",
    "H5": r"n.augmenteront pas|[Aa]ucune hausse d.imp[oô]t sur l.h[ée]ritage|garantit la p[ée]rennit[ée] du cr[ée]dit|ne pas augmenter la fiscalit[ée] sur l.h[ée]ritage",
    "H6": r"100 ?000 ?(?:€|euros) par (?:enfant|descendant)|200 ?000 euros|150 ?000 (?:€|euros)|plafonds de donation|doublement des plafonds|trois enfants ou plus",
    "H7": r"immobili.{0,60}300 ?000 (?:€|euros)|300 ?000 (?:€|euros) d.immobilier|succession sur la r[ée]sidence principale|100 premiers hectares",
    "H8": r"90 ?% (?:d.exon|de leur)|exon[ée]ration de 100 %|conserv[ée]e dix ans|exon[ée]rer totalement.{0,60}transmissions|tant que l.activit[ée]",
    "H9": r"suppression des droits de succession en ligne directe|supprimer l.imp[oô]t sur les successions en ligne directe|IFI et des droits de succession en ligne directe",
    # Q1.1 foncier
    "T1": r"taxe fonci[eè]re pour la rendre progressive|taxe d.habitation progressive",
    "T2": r"foncier nu|foncier non b[âa]ti|valeurs v[ée]nales",
    "T3": r"taxe fonci[eè]re pour les familles nombreuses|franchise locale|droits de mutation pour les primo",
    # Q1.2
    "E1": r"confisquer les b[ée]n[ée]fices",
    "E2": r"imp[oô]t sur les soci[ée]t[ée]s (?:universel, )?(?:plus )?progressif|v[ée]ritable progressivit[ée]|rendre plus progressif l.imp[oô]t sur les soci[ée]t[ée]s|usage des b[ée]n[ée]fices",
    "E3": r"taxe (?:permanente |exceptionnelle )?sur les (?:super.?profits|profits exceptionnels)|taxation des superprofits|taxe exceptionnelle de 25",
    "E4": r"taxe universelle sur les multinationales|imp[oô]t universel sur les entreprises|15 ?% [àa] 25 ?%|b[ée]n[ée]fice consolid[ée]|minimum mondial de 25|Gafam|correctif de l.imp[oô]t sur les soci[ée]t[ée]s|correction de l.imp[oô]t sur les soci[ée]t[ée]s",
    "E5": r"maintenir dans son int[ée]gralit[ée] la CVAE|r[ée]tabli(?:r|ssement).{0,20}CVAE|(?:CVAE\) )par un (?:nouvel )?imp[oô]t",
    "E6": r"rachats d.actions? 11,35|superdividendes|rachats d.actions \(2,5",
    "E7": r"cr[ée]dit d.imp[oô]t recherche.{0,60}(?:plafonn|Dutreil , Cisap)|Refonder le Cr[ée]dit d.Imp[oô]t Recherche|[Ss]upprimer les (?:exon[ée]rations sociales et fiscales|niches fiscales jug)",
    "E8": r"[àa] 17,9 ?%|35,8 ?%|surtaxe.{0,60}(?:reconduit|r[ée]tablie|allég)",
    "E9": r"suppression pure et simple de cette surtaxe|supprimant cette surtaxe|surtaxe.{0,80}supprim[ée]e",
    "E10": r"imp[oô]t sur les soci[ée]t[ée]s maintenu [àa] 25|IS.{0,12}[àa] 25 %|soci[ée]t[ée]s [àa] 25 %",
    "E11": r"soci[ée]t[ée]s.{0,80}cinq tranches",
    "E12": r"taux r[ée]duit (?:de l.imp[oô]t|d.imp[oô]t) sur les soci[ée]t[ée]s|10 millions d.euros de chiffre d.affaires|Exon[ée]rer de CFE|entrepreneurs de moins de 30 ans|cr[ée]dit d.imp[oô]t pour les b[ée]n[ée]fices r[ée]investis|part industrielle",
    "E13": r"20 (?:Md€|milliards d.euros).{0,60}(?:production)|(?:production).{0,60}(?:30|40|50|18|15|20) (?:Md€|milliards)|(?:30|40|50) (?:Md€|milliards).{0,50}production",
    "E14": r"soci[ée]t[ée]s [àa] 20 %|ramen[ée] [àa] 20 %|IS [àa] 15 %",
    "E15": r"[Ss]upprimer (?:les principaux |les )?imp[oô]ts de production|C3S, la CVAE et la CFE|CFE, CVAE et C3S supprim|int[ée]gr(?:er|[ée]s) (?:dans|[àa]) l.imp[oô]t sur les soci[ée]t[ée]s|absorbant (?:l.ensemble des|les) imp[oô]ts de production",
    "E16": r"contre 50 milliards d.aides|autant d.aides|en [ée]change d.une r[ée]duction",
    # Q1.3 revenu
    "R1": r"14 tranches|quatorze tranches|tranches [àa] 15|plus progressif",
    "R2": r"tranche (?:d.imp[oô]t sur le revenu )?[àa] 60 %|tranche sup[ée]rieure au taux actuel",
    "R3": r"taux applicables aux deux tranches de la CEHR|contribution exceptionnelle sur les hauts revenus",
    "R4": r"[ée]largi le 23 novembre|[ée]largit l.assiette de l.imp[oô]t plancher",
    "R5": r"quotient conjugal|niches fiscales par foyer|abattement fiscal de 10 %",
    "R6": r"[Ii]ndexation du bar[eè]me|refus[ée] de geler le bar[eè]me",
    "R7": r"heures.{0,80}(?:imp[oô]t sur le revenu|d[ée]fiscalis)|d[ée]fiscalis.{0,40}heures",
    "R8": r"quotient familial (?:relev|d[ée]plafonn|et|pour)|d[ée]plafonnement du quotient|part (?:fiscale )?(?:pleine|compl[eè]te) d[eè]s le deuxi[eè]me|3 000 € par demi-part",
    "R9": r"jeunes actifs jusqu.[àa] 30 ans|jeunes de moins de 30 ans|revenu des classes moyennes les trois premi|trois ans apr[eè]s un premier enfant|Retour au pays|Cinq ans sans imp[oô]t",
    "R10": r"tranche [àa] 30 %|revenu des tranches les plus basses",
    "R11": r"mod[ée]r[ée]ment progressive",
    # Q1.3 capital
    "K1": r"(?:[Ss]uppression|[Ss]upprimer|[Aa]bolition|abandon) de la flat tax|[Ss]upprimer la flat tax|supprimer le pr[ée]l[eè]vement forfaitaire",
    "K2": r"30 [àa] 33 %|3 points chacun|taux de PFU augmente|majorant d.un point|moduler le taux de flat tax",
    "K3": r"[Ff]lat tax maintenue|[Mm]aintien de la flat tax|flat tax inchang",
    "K4": r"retour [àa] 30 ?%|ramener [àa] 30 %|[Rr]amener le pr[ée]l[eè]vement forfaitaire unique [àa] 30",
    "K5": r"flat tax (?:[àa]|de) 25 %|forfaitaire unique sur les revenus de la location",
    "K6": r"plus.values? (?:immobili|lors de la vente)|plus-value lors de la vente|exon[ée]ration fiscale des plus-values",
    "K7": r"exit tax",
    "K8": r"[ée]pargne fran[cç]aise investie [àa] l.[ée]tranger",
    # Périmètre à confirmer
    "X1": r"transactions financi[eè]res (?:relev[ée]e|port[ée]e|\(5)|taxe sur les transactions financi[eè]res",
}


def main():
    with open(ICI / "extraits_anonymes_q1.csv", encoding="utf-8") as f:
        ext = list(csv.DictReader(f))
    with open(ICI / "trace_q1.csv", encoding="utf-8") as f:
        tr = {r["n"]: r["source"] for r in csv.DictReader(f)}
    with open(ICI.parents[1] / "donnees" / "sources.csv", encoding="utf-8-sig") as f:
        dates = {r["id"]: r["date"][:4] for r in csv.DictReader(f)}
    with open(ICI / "trace_mesures_q1.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mesure", "sources"])
        for k, motif in MESURES.items():
            ok = [(r, m) for r in ext if (m := re.search(motif, r["extrait"], re.I))]
            ids = sorted({tr[r["n"]] for r, _ in ok})
            w.writerow([k, " ; ".join(ids)])
            r, m = (ok or [({"extrait": ""}, None)])[0]
            x = r["extrait"][max(0, m.start() - 90):m.end() + 110] if m else "AUCUN EXTRAIT"
            print(k, max((dates[i] for i in ids), default="?"), "|", x)


if __name__ == "__main__":
    main()
