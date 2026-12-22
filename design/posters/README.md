# Posters

One script per poster. Each writes a 960×1200 PNG; convert it to WebP into `assets/images/posters/`.

| Script | Poster | Made with |
| --- | --- | --- |
| `cabelo.py` | `procura-se` | Blender |
| `haltere.py` | `haltere` | Blender |
| `pentes.py` | `pentes` | Blender |
| `bumerangue.py` | `bumerangue` | Blender |
| `olho.py` | `olho-magico` | Blender |
| `espelho.py` | `espelho` | numpy, from `gallery/interior.webp` |
| `bandana.py` | `bandana` | SVG, Playwright and numpy |

Needs `pip install bpy numpy scipy pillow` (Python 3.13 for bpy 5.3) and, for the bandana, Node with Playwright.
Put the fonts in `fonts/` as `Antonio.ttf` (700), `Barlow.ttf` (Barlow Condensed 700) and `Gotisch.ttf` (Grenze Gotisch 800), all from Google Fonts.

```bash
python3 cabelo.py /tmp/procura-se.png 45 20   # quick look: 45% size, 20 samples
python3 cabelo.py /tmp/procura-se.png         # full quality
```
