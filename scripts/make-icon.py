#!/usr/bin/env python3
"""Icône de Kaliz en pixel art.

Une grille de 32 × 32 dessinée ici, agrandie au plus proche voisin
(chaque pixel reste un carré net) :
- icon.png          1024 px, icône principale et apple-touch-icon
- icon-512.png      512 px
- icon-192.png      192 px, favicon
- icon-maskable.png 480 px, marge de sécurité pour les masques Android

Même palette et mêmes règles que le pixel art de l'app : contour sombre
autour du personnage, ombres tirées vers le violet.
Lancer : python3 scripts/make-icon.py (demande Pillow).
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
N = 32

PAL = {
    'k': (27, 23, 41),      # contour
    't': (217, 160, 102),   # peau
    'T': (156, 95, 69),     # peau ombre
    'l': (185, 242, 63),    # citron, débardeur et sol
    'L': (95, 163, 26),     # citron ombre
    'h': (42, 32, 64),      # cheveux et short
    'w': (255, 255, 255),
    's': (201, 206, 218),   # parallettes
    'S': (127, 132, 166),
}


def background(n):
    """Dégradé violet en trois bandes nettes, halo plus clair derrière le personnage, sol sombre."""
    bands = [(120, 106, 255), (102, 88, 240), (84, 68, 222)]
    halo = (140, 128, 255)
    floor = (34, 25, 104)
    off = (n - N) // 2
    img = []
    for y in range(n):
        row = []
        for x in range(n):
            gy, gx = y - off, x - off
            c = bands[min(2, y * 3 // n)]
            d = ((gx - 17) ** 2 + (gy - 15) ** 2) ** 0.5
            if d < 11:
                c = halo
            if gy >= 27:
                c = floor
            # Sol prolongé sur toute la largeur (marge de l'icône masquable).
            if gy == 27:
                c = PAL['l']
            elif gy == 28 and x % 2 == off % 2 ^ 1:
                c = PAL['L']
            row.append(c)
        img.append(row)
    return img


def figure():
    """Athlète en full planche sur parallettes, tourné vers la droite."""
    g = [['.'] * N for _ in range(N)]

    def rect(x0, y0, x1, y1, ch):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = ch

    rect(2, 14, 3, 15, 'w')        # chaussures
    rect(4, 14, 12, 15, 't')       # jambes tendues
    rect(4, 15, 12, 15, 'T')
    rect(12, 13, 15, 16, 'h')      # short
    rect(16, 13, 22, 16, 'l')      # débardeur
    rect(16, 16, 22, 16, 'L')
    rect(21, 12, 23, 13, 't')      # épaule et cou
    rect(24, 10, 27, 14, 't')      # tête
    rect(24, 9, 27, 10, 'h')       # cheveux
    rect(24, 11, 24, 12, 'h')
    g[12][26] = 'k'                # œil
    rect(27, 14, 27, 14, 'T')
    # Bras tendu, épaule en avant des mains comme en planche
    rect(20, 17, 21, 18, 't')
    rect(19, 19, 20, 21, 't')
    rect(20, 19, 20, 21, 'T')
    rect(18, 22, 21, 22, 't')      # main sur la poignée
    # Parallettes
    rect(15, 23, 25, 23, 's')
    rect(15, 24, 25, 24, 'S')
    rect(16, 25, 17, 26, 'S')
    rect(23, 25, 24, 26, 'S')
    return g


def outline(g):
    """Contour sombre d'un pixel autour de tout ce qui est dessiné."""
    out = [r[:] for r in g]
    for y in range(N):
        for x in range(N):
            if g[y][x] != '.':
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < N and 0 <= yy < N and g[yy][xx] not in '.k':
                    out[y][x] = 'k'
                    break
    return out


def decor(g):
    """Ligne de sol citron et étincelles, posées après le contour."""
    for x in range(N):
        if g[27][x] == '.':
            g[27][x] = 'l'
        if g[28][x] == '.' and x % 2:
            g[28][x] = 'L'
    for cx, cy, ch in ((6, 7, 'w'), (27, 4, 'l'), (8, 21, 'l')):
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if g[cy + dy][cx + dx] == '.':
                g[cy + dy][cx + dx] = ch
    return g


def render(n_grid, scale, path):
    bg = background(n_grid)
    g = decor(outline(figure()))
    off = (n_grid - N) // 2
    img = Image.new('RGB', (n_grid, n_grid))
    px = img.load()
    for y in range(n_grid):
        for x in range(n_grid):
            gy, gx = y - off, x - off
            ch = g[gy][gx] if 0 <= gy < N and 0 <= gx < N else '.'
            px[x, y] = PAL[ch] if ch != '.' else bg[y][x]
    img = img.resize((n_grid * scale, n_grid * scale), Image.NEAREST)
    img.save(path, optimize=True)
    return img


if __name__ == '__main__':
    big = render(N, 32, ROOT / 'icon.png')
    big.resize((512, 512), Image.NEAREST).save(ROOT / 'icon-512.png', optimize=True)
    big.resize((192, 192), Image.NEAREST).save(ROOT / 'icon-192.png', optimize=True)
    # Android rogne jusqu'à un cercle de 80 % : 4 pixels de fond en plus de chaque côté.
    render(N + 8, 12, ROOT / 'icon-maskable.png')
    print('icônes écrites')
