# Kaliz — guide pour Claude

Application web (PWA) de suivi d'entraînement de calisthénie, de course et de
nutrition pour un seul utilisateur. Tout est en français.

## À lire avant de travailler

| Fichier | Contenu |
|---|---|
| `MonAppTacking.md` | Le programme complet, expliqué, avec ses sources. Document de référence |
| `RECHERCHES.md` | Journal de tout ce qui a déjà été vérifié dans la littérature, avec le niveau de vérification, les pistes écartées, les notes de l'audit et les décisions prises |
| `index.html` | L'app. Les séances y sont écrites en texte (objet `sessions`) |

**Avant toute recherche web sur l'entraînement, la nutrition ou la
physiologie, lire `RECHERCHES.md`.** Si la réponse y est, ne pas refaire la
recherche. Si une nouvelle recherche est faite, l'ajouter à `RECHERCHES.md`
dans la même modification (source, ce qu'elle dit, niveau de vérification,
à quoi elle sert), y compris quand l'affirmation cherchée n'est pas confirmée.

## L'utilisateur et ses contraintes

- 23 ans, 1m70, environ 65 kg.
- Objectifs, dans l'ordre : full planche, handstand push-up, physique
  esthétique, puis un corps complet (endurance, puissance, souplesse, équilibre).
- S'entraîne **tous les jours à 7 h, au réveil, à jeun**, en extérieur à la
  Sportek du parc HaYarkon (Tel Aviv) : barres, barres parallèles, bancs.
- Matériel : **gilet lesté de 10 kg, anneaux, parallettes, élastiques**. Pas
  d'haltères, pas de barre, pas de banc incliné. Ne jamais prescrire un
  exercice qui en demande.
- **Shabbat (samedi) : repos complet, aucune séance, aucune course.** Seule
  une marche tranquille est prévue. Ne rien y ajouter.
- **Lundi et jeudi : jours de bureau.** Course à 7 h, pas de calisthénie.
- Chaleur l'été : les courses se calent sur l'effort perçu, pas sur l'allure.

## Règles sur les sources

- Uniquement des sources évaluées par des pairs : méta-analyses, revues
  systématiques, essais, prises de position ACSM / OMS / ISSN. Jamais de blog
  ni de site de vulgarisation comme source citée.
- Dire honnêtement ce qui est prouvé, ce qui est déduit et ce qui est un
  choix de programmation. Aucune étude ne porte sur l'entraînement de la
  planche : ne pas prétendre le contraire, ni promettre un « 10/10 prouvé ».
- Vérifier qu'une source dit bien ce qu'on lui fait dire avant de la citer
  (plusieurs citations héritées étaient fausses, voir `RECHERCHES.md`).
- `pubmed.ncbi.nlm.nih.gov` ne s'ouvre pas avec WebFetch (mur de cookies) :
  passer par la recherche web, PMC ou un dépôt universitaire.

## Modifier le programme

Les séances vivent dans l'objet `sessions` de `index.html` (clés `a`,
`cardio`, `b`, `c`, `cardio2`, `d`). L'app déduit tout du texte :

- `sets` est lu par `parseSets` : `'4 × 3-6 reps'` donne 4 séries en reps,
  `'5 × 8-10 s'` des tenues en secondes, `'5-7 km'` ou `'10 min'` une durée.
  Pour `'A / B'` et `'A + B'` (variante, superset), seule la première partie
  compte. Un format comme `'4-5 × 1000 m'` n'est pas reconnu.
- `drills: drills('wrists', …)` référence les clés de l'objet `DRILL`.
- Pas de lecteur pas à pas : la fiche liste les exercices, cochés par
  défaut (blocs optionnels non), sans aucune valeur à noter, et le bouton
  « Séance terminée » enregistre tout d'un geste
  (`finishSession`, `buildEntry`). Un exercice coché vaut toutes ses séries
  de `parseSets`. Avant l'enregistrement les coches sont dans
  `planche_os_draft` (brouillon du jour), après elles modifient l'entrée du
  jour. Ne pas réintroduire d'étapes ni de champ à remplir : l'utilisateur
  ne veut qu'un bouton de fin.
- Une séance par jour (`SESSION_META.dow`). Un bloc optionnel s'ajoute comme
  exercice dans une séance existante, pas comme séance supplémentaire.
- **L'historique est indexé par nom d'exercice** (`previousValues`). Renommer
  un exercice fait perdre l'affichage des valeurs précédentes : garder le nom
  quand l'exercice reste le même.
- Les chaînes sont entre apostrophes : toute apostrophe dans un texte doit
  être écrite `\'`. Une seule oubliée casse toute l'app.

À chaque changement de programme :

1. Modifier `index.html` (séances, conseils, textes de nutrition concernés).
2. Reporter le changement dans `MonAppTacking.md`.
3. Ajouter les sources nouvelles dans `RECHERCHES.md`.
4. Incrémenter `VERSION` dans `sw.js` (sinon le téléphone garde l'ancienne
   version en cache).
5. Lancer `node scripts/check-app.js` : syntaxe, lecture de chaque séance par
   `parseSets`, drills manquants, erreurs de page.

## Mode jeu (onglet Progrès)

Section `MODE JEU` du script. L'état (XP, niveau, série, jokers, quêtes,
records, succès) est **recalculé** par `computeGame()` à partir de
`store.history`, de `sync.workouts` et des paliers cochés (`planche_os_game_v1`,
seule donnée propre au jeu). Ne pas stocker d'XP : tout doit rester dérivable.

- Plus de records affichés : sans score noté, aucun nouveau record. Les
  valeurs de l'ancien lecteur restent dans l'historique et gardent leur XP
  dans `computeGame()`. Ne pas créer de quête, de succès ou d'objet qui
  dépend de `prCount`.
- Les quêtes lisent les noms d'exercices (`^Micro-dose`, `^Mobilité`,
  `^Course facile`, `optionnelle`) : garder ces débuts de nom.
- Les phases de progression ne sont plus sur l'accueil : elles se lisent
  dans l'arbre (paliers marqués P1, P2, P3, barres de phase, `PHASE_MONTHS`).
- Un palier de l'arbre ne se valide ou ne se retire qu'après le bouton de
  confirmation qui s'ouvre sous lui (`skillAsk`, `skillConfirm`) : garder ces
  deux temps contre les mauvais taps.
- Ne jamais ajouter une quête ou une XP qui pousse à s'entraîner le Shabbat,
  deux fois le même jour ou au-delà du programme.

## Design arcade et pixel art

- Thème sombre par défaut. Couleurs par variables CSS : `--accent` (citron),
  `--accent-ink` pour un texte couleur d'accent posé sur une surface (plus
  foncé en thème clair), `--on-accent` pour le texte posé sur l'accent,
  `--navy` (violet des cartes hero), `--stage` (fond de la
  récompense). Ne pas écrire `color: var(--accent)` ni `#fff` sur l'accent.
- Pixel art : section `PIXEL ART` du script. Une icône est une liste de lignes
  de caractères (`PIX_ROWS`, palette `PAL`, `.` = vide), rendue en SVG par
  `pixelSvg` (un `<path>` par couleur, mis en cache). Un nouveau dessin se
  fait sans contour et passe par `selout()`, qui ajoute le contour sélectif.
  Une variante de couleur s'ajoute dans `PIX_VARIANTS` (palette swap) plutôt
  que par un nouveau dessin. `pix(nom)` donne l'icône d'une quête ou d'un
  succès (`PIX_ALIAS` pour les noms sans dessin). `data-pix="nom"` dans le
  HTML pose une icône au démarrage.
- Avatar : `AV_HEAD`, `PHYSIQUES` (buste, lignes 8 à 17, 16 colonnes),
  `AV_LEGS`, `HAIRSTYLES`, `ITEMS` (tête, haut, accessoire `vest`, pieds,
  animal), `SCENES`. Lettres propres à l'avatar : `t/T` haut, `u/U` manches,
  `m` relief des muscles, `a` mains, `z` chaussures (voir `avatarPalette`).
  Un objet a `need` (texte) et `prog(s) => [valeur, objectif]` lu sur l'état
  du jeu. Le physique suit `s.sessions`. Les objets sont purement
  esthétiques : jamais d'XP ni d'effet sur le programme. L'avatar choisi est
  dans `game.avatar` (`planche_os_game_v1`). La clé `vest` est gardée pour
  l'emplacement Accessoire : ne pas la renommer (choix déjà enregistrés).
- L'app s'appelle **Kaliz**. Les clés `localStorage` gardent le préfixe
  `planche_os_` : ne pas les renommer, ce serait perdre les données.
- `scripts/check-app.js` vérifie que chaque icône demandée existe et que
  l'avatar se dessine avec chaque objet.
- L'icône de l'app (`icon.png`, `icon-512.png`, `icon-192.png`,
  `icon-maskable.png`) est générée par `scripts/make-icon.py` à partir d'une
  grille de 32 × 32 : modifier le dessin là, relancer le script, ne pas
  retoucher les PNG à la main.

## Règles d'interface

- Aucune émoticône : les pictogrammes sont des SVG des objets `ICONS` (tracé)
  et `PIX` (pixel art).
- Aucune police distante ni ressource externe : l'app doit marcher hors ligne.
- Les données de l'utilisateur sont dans `localStorage` sur son téléphone :
  changer une valeur par défaut (poids, horaires de jeûne) ne modifie pas ce
  qu'il a déjà enregistré. Le lui signaler.

## Autres fichiers

`MonAppTacking.html`, `BackupAppTracking.html`, `AppCopineTracker.html` et
`App-sport-Codex/` sont d'anciennes versions ou des variantes. Ne pas les
modifier sauf demande explicite.

## Git

Travailler sur la branche indiquée par la session, pousser, ouvrir une pull
request en brouillon vers `main`. L'utilisateur fusionne lui-même.
