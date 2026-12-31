// Vérifie que l'accueil, le sas et les 67 questions tiennent sans défilement, sur plusieurs tailles d'écran.
// Demande Node et Playwright (présents dans l'environnement de Claude). Durée : moins d'une minute.
//   streamlit run app.py --server.headless true --server.port 8599   (dans un autre terminal)
//   node scripts/mesurer_ecrans.js http://localhost:8599
// Affiche, par écran, la place qui reste sous le dernier élément (en px). Vérifie aussi que les quatre cartes d'une question
// ont la même taille et que leur texte est centré verticalement. Code de sortie 1 si une vérification échoue.
const {chromium} = require('playwright');
const URL_APP = process.argv[2] || 'http://localhost:8599';
const ECRANS = [[412, 732], [393, 690], [390, 664], [384, 700], [360, 660], [360, 600], [375, 553], [360, 560], [320, 568], [1280, 720]];

(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({viewport: {width: 412, height: 732}})).newPage();
  p.setDefaultTimeout(10000);
  const bilan = Object.fromEntries(ECRANS.map(e => [e.join('x'), {}]));
  const mesurer = async nom => {
    for (const [width, height] of ECRANS) {
      await p.setViewportSize({width, height});
      const r = await p.evaluate(() => {
        const m = document.querySelector('[data-testid="stMain"]'), c = document.querySelector('.block-container');
        const bas = Math.max(...[...c.querySelectorAll('button, [data-testid="stExpander"]')].map(x => x.getBoundingClientRect().bottom + m.scrollTop));
        const t = c.querySelector('.q-titre'), s = e => e && Math.round(10 * parseFloat(getComputedStyle(e).fontSize)) / 10;
        const boite = e => e.getBoundingClientRect(), cartes = [...c.querySelectorAll('.st-key-quiz [data-testid="stRadioOption"]')];
        const egal = f => { const v = cartes.map(f); return !v.length || Math.max(...v) - Math.min(...v) <= 1; };
        const decale = cartes.some(x => { const k = boite(x), q = boite(x.querySelector('p')); return Math.abs((q.top - k.top) - (k.bottom - q.bottom)) > 2; });
        return {cartes: !egal(x => boite(x).height) || !egal(x => boite(x).width), decale, reste: Math.round(innerHeight - bas), defile: m.scrollHeight > m.clientHeight, large: m.scrollWidth > m.clientWidth || (!!t && t.scrollWidth > t.clientWidth),
          texte: s(c.querySelector('.st-key-quiz [data-testid="stRadioOption"] p') || c.querySelector('[data-testid="stMarkdown"] p'))};
      });
      const cle = nom.startsWith('S') ? 'questions' : nom, o = bilan[width + 'x' + height], a = o[cle];
      if (!a || r.reste < a.reste) o[cle] = {...r, defile: r.defile || !!a?.defile, large: r.large || !!a?.large, cartes: r.cartes || !!a?.cartes, decale: r.decale || !!a?.decale, pire: nom};
      else for (const k of ['defile', 'large', 'cartes', 'decale']) a[k] ||= r[k];
    }
  };
  await p.goto(URL_APP);
  await p.getByRole('button', {name: 'Commencer', exact: true}).waitFor();
  await p.waitForTimeout(1200);
  await mesurer('accueil');
  await p.getByRole('button', {name: 'Commencer', exact: true}).click();
  await p.getByRole('button', {name: 'Commencer le complet'}).waitFor();
  await p.waitForTimeout(600);
  await mesurer('sas');
  // Carte des partis, ouverte depuis le sas : elle doit tenir elle aussi à l'écran.
  await p.getByRole('button', {name: 'Les partis et leurs abréviations'}).click();
  const carte = p.getByRole('dialog');
  await carte.locator('.legend-item').nth(12).waitFor();
  await p.waitForTimeout(600);
  for (const [width, height] of ECRANS) {
    await p.setViewportSize({width, height});
    await p.waitForTimeout(150);
    const r = await carte.evaluate(d => {
      const noms = d.querySelectorAll('.legend-item'), bas = noms[noms.length - 1].getBoundingClientRect().bottom;
      return {reste: Math.round(innerHeight - bas), haut: d.getBoundingClientRect().top};
    });
    bilan[width + 'x' + height].carte = {reste: r.reste, defile: r.reste < 0 || r.haut < 0, texte: '-'};
  }
  await p.keyboard.press('Escape');
  await carte.waitFor({state: 'hidden'});
  await p.getByRole('button', {name: 'Commencer le complet'}).click();
  for (let i = 1; i <= 67; i++) {
    await p.getByText(`Question ${i} sur 67`).waitFor();
    await p.waitForFunction(() => document.querySelectorAll('.st-key-quiz [data-testid="stRadioOption"]').length === 4 && !document.querySelector('.st-key-quiz [data-testid="stRadioOption"] input:checked'));
    await mesurer(`S (question ${i})`);
    await p.locator('.st-key-quiz [data-testid="stRadioOption"]').first().click();
    await p.waitForFunction(() => document.querySelector('.st-key-quiz [data-testid="stRadioOption"] input:checked'));
    await p.getByRole('button', {name: i < 67 ? 'Suivante →' : 'Terminer'}).click();
  }
  await p.getByRole('button', {name: 'Valider', exact: true}).waitFor();
  await p.waitForTimeout(400);
  await mesurer('validation');
  let echec = false;
  for (const [e, o] of Object.entries(bilan)) {
    console.log(e.padEnd(9), Object.entries(o).map(([n, r]) => {
      echec ||= r.defile || r.large || r.cartes || r.decale;
      return `${n} ${r.reste} px, texte ${r.texte}${n === 'questions' ? ` ${r.pire.slice(2)}` : ''}${r.defile ? ' DÉFILE' : ''}${r.large ? ' TROP LARGE' : ''}${r.cartes ? ' CARTES INÉGALES' : ''}${r.decale ? ' TEXTE NON CENTRÉ' : ''}`;
    }).join(' | '));
  }
  await b.close();
  process.exit(echec ? 1 : 0);
})().catch(e => { console.error(e.message); process.exit(2); });
