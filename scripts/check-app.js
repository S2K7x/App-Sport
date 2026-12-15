// Vérifie index.html après une modification du programme.
//   node scripts/check-app.js
// 1. Syntaxe du script principal (une apostrophe non échappée casse toute l'app).
// 2. Si Playwright est disponible : charge l'app et liste, pour chaque exercice,
//    ce que parseSets en déduit (nombre de séries, unité, repos) et les drills.
// 3. Mode jeu : calcul de l'état et lien entre phases et arbre de compétences.
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const file = path.resolve(__dirname, '..', 'index.html');
const html = fs.readFileSync(file, 'utf8');

const scripts = [...html.matchAll(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const main = scripts.sort((a, b) => b.length - a.length)[0];
try {
  new vm.Script(main, { filename: 'index.html <script>' });
  console.log('Syntaxe : OK');
} catch (e) {
  console.error('Syntaxe : ERREUR —', e.message);
  console.error(e.stack.split('\n').slice(0, 4).join('\n'));
  process.exit(1);
}

let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  console.log('Playwright absent : vérification du rendu ignorée.');
  process.exit(0);
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('file://' + file);
  await page.waitForTimeout(800);
  const out = await page.evaluate(() => {
    const r = {};
    for (const k of Object.keys(sessions)) {
      r[k] = sessions[k].exercises.map(ex => {
        const ps = parseSets(ex.sets, ex.note);
        const missing = ex.drills ? ex.drills.filter(d => !d || !d.n).length : 0;
        return `${ex.name} | ${ex.sets} -> ${ps.count} x ${ps.type}, repos ${ps.rest} s`
          + (ex.drills ? ` | ${ex.drills.length} drills${missing ? `, ${missing} MANQUANT(S)` : ''}` : '');
      });
    }
    r.macros = macroTargets();
    // Mode jeu : l'état se calcule sans erreur, et chaque objectif des cartes
    // « Phases » de l'accueil est relié à un palier de l'arbre.
    const g = gameState();
    const targets = document.querySelectorAll('#phasesContent .phase-target').length;
    r.game = {
      niveau: g.level.lvl, xp: g.xp, paliers: SKILL_LIST.length, succes: BADGES.length,
      phases: targets === PHASE_TARGET_IDS.length && PHASE_TARGET_IDS.every(id => SKILL_BY_ID[id])
        ? 'OK' : `MANQUANT(S) : ${targets} objectifs pour ${PHASE_TARGET_IDS.length} paliers`,
    };
    // Pixel art : chaque icône demandée par une quête, un succès ou une
    // séance existe, et l'avatar se dessine avec chaque objet.
    const icons = [...Object.values(QUESTS).map(q => q.icon), ...BADGES.map(b => b.icon)];
    const noPix = [...new Set(icons)].filter(i => !PIX[i] && !PIX[PIX_ALIAS[i]]);
    const noArt = SESSION_ORDER.filter(k => !PIX[SESSION_ART[k]]);
    let avatarErr = '';
    try {
      for (const [slot] of SLOTS) for (const it of ITEMS[slot]) avatarSvg({ ...DEFAULT_AVATAR, [slot]: it.id });
      for (const id of Object.keys(SCENES)) sceneSvg(id);
      for (const id of Object.keys(HAIRSTYLES)) avatarSvg({ ...DEFAULT_AVATAR, hairStyle: id });
      for (const ph of PHYSIQUES) for (const top of ['gris', 'debardeur', 'torse']) avatarSvg({ ...DEFAULT_AVATAR, body: ph.id, top });
      // Chaque dessin d'avatar et d'objet a la bonne largeur de grille.
      const bad = [];
      for (const ph of PHYSIQUES) ph.rows.forEach(r => { if (r.length !== 16) bad.push(`physique ${ph.name}`); });
      for (const [slot] of SLOTS) for (const it of ITEMS[slot]) (it.rows || []).forEach(([, rs]) =>
        rs.forEach(r => { if (r.length !== (slot === 'pet' ? 8 : 16)) bad.push(it.name); }));
      if (bad.length) throw new Error('grille : ' + [...new Set(bad)].join(', '));
    } catch (e) { avatarErr = e.message; }
    r.pixel = {
      icones: Object.keys(PIX).length,
      objets: SLOTS.reduce((n, [slot]) => n + ITEMS[slot].length, 0) + Object.keys(SCENES).length + PHYSIQUES.length,
      manquantes: noPix.length || noArt.length ? `MANQUANT(S) : ${[...noPix, ...noArt].join(', ')}` : 'OK',
      avatar: avatarErr ? `MANQUANT(S) : ${avatarErr}` : 'OK',
    };
    return r;
  });
  await browser.close();
  console.log(JSON.stringify(out, null, 1));
  const missing = JSON.stringify(out).includes('MANQUANT');
  console.log('Erreurs de page :', errors.length ? errors : 'aucune');
  process.exit(errors.length || missing ? 1 : 0);
})();
