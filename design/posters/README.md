# Posters

One script per poster. Each writes a 960×1200 PNG; convert it to WebP into `assets/images/posters/`.

| Script | Poster | Made with |
| --- | --- | --- |
| `cabelo.py` | `procura-se` | Blender |
| `haltere.py` | `haltere` | Blender |
| `pentes.py` | `pentes` | Blender |
| `taca.py` | `taca` | Blender |
| `olho.py` | `olho-magico` | Blender |
| `espelho.py` | `espelho` | numpy, from `gallery/interior.webp` |
| `bandana.py` | `bandana` | SVG, Playwright and numpy |
| `bancada.py` | the barbers' stations, `team/bancada-*` (960×1240) | Blender |
| `impressora.py` | the receipt printer over the price list, `services/impressora` (1800×1000, transparent) | Blender |
| `lamina.py` | the razor in the gallery, `gallery/lamina` (transparent) | Blender |
| `cabecas.py`, `cabecas_folha.py` | the people in Avaliações: 13 haircuts from behind, nodding; the second script packs the frames into `reviews/cabecas` | Blender |
| `espuma.py` | the foam in the gallery, `gallery/espuma` (2048×1024, tiles both ways) | Blender |

Needs `pip install bpy numpy scipy pillow contourpy` (Python 3.13 for bpy 5.3) and, for the bandana, Node with Playwright.
Put the fonts in `fonts/` as `Antonio.ttf` (700), `Shoulders.ttf` (Big Shoulders Display 800), `Barlow.ttf` (Barlow Condensed 700) and `Gotisch.ttf` (Grenze Gotisch 800), all from Google Fonts.

```bash
python3 cabelo.py /tmp/procura-se.png 45 20   # quick look: 45% size, 20 samples
python3 cabelo.py /tmp/procura-se.png         # full quality
python3 bancada.py /tmp/simoes.png 100 64 simoes  # or ricardo, vaga
```

`espuma.py` comes out a little grey and cold: before saving the WebP, bring the saturation down to 35% and raise the whites (201 to 206, 224 to 243, 243 to 255).
