# 2685 Finest — Design System

The shop feels clean, calm, artistic and natural: white light, sage-green walls, hanging ivy, black paisley capes.
The site mirrors that. It is about 90% white paper, with one deep green taken from the walls doing all the work,
generous whitespace and hairline borders instead of shadows. The frog shows up a few times, with restraint.

All values live in [`assets/css/tokens.css`](../assets/css/tokens.css).

## Colour

One green family only: every green in the interface is a shade or tint of the wall green (hue ~109°). Don't introduce yellow-greens or blue-greens; the frog illustrations and the plant photos are the only exceptions.

| Token | Hex | Use |
| --- | --- | --- |
| `--paper` | `#ffffff` | Page canvas, cards. |
| `--fog` | `#f2f4f0` | Alternate sections (Serviços, Avaliações), tab hover. A pale wash of the wall green. |
| `--moss-wash` | `#e4eae1` | Brand-tinted cards: news image backgrounds. |
| `--cream` | `#f6efdc` | Warm highlight card. Used once ("Há lugar na lagoa?"). |
| `--ink` | `#151e1b` | Text. A green-tinted near-black, never pure black. |
| `--graphite` | `#4d4f4c` | Secondary text. |
| `--border` | `#e0e4dd` | Hairlines for cards, inputs, dividers. |
| `--forest` | `#3b5236` | The wall green, darker (same hue). Buttons, links, hero title, text on tints. |
| `--wall` | `#4d6747` | The shop's wall green, sampled from the interior photo. Novidades section, footer, barber cromos, the "Combo da casa" card, icons and eyebrows. |
| `--leaf` | `#4d6747` | Success messages. Same as the wall. |

Rules:
- `--forest` is for actions and the hero title, never for large background blocks.
- The wall green is the brand's surface colour: the footer sits on it with white text. The darkest place is the photo band.
- Stars are green, not yellow.

## Typography

| Role | Font | Notes |
| --- | --- | --- |
| Display | **Antonio** 700 | Hero title only ("2685 Finest"), uppercase, wide tracking. Echoes the condensed letters in the logo. |
| Everything else | **Manrope** 400–700 | Section titles 700 with tight tracking; body 400; buttons and nav 500. |

Eyebrows (`.eyebrow`) are 12px, 600, tracked `.14em`, uppercase, in `--wall`.

## Shape & space

- Radii: **4px** buttons, **8px** cards, photos and inputs, **12px** larger panels.
- Max width 1200px. Sections are 72–120px apart.
- Shadows only on the hero photo (`--shadow-photo`). Everything else uses hairline borders.

## Components

- **Buttons**: `.btn--primary` (forest fill), `.btn--outline` (hairline), `.btn--light` (on the dark band). `.link` for text links.
- **Novidades (3D poster carousel)**: portrait 4:5 posters in a coverflow (effect after Skiper UI's Carousel_003, written in plain JS): the front poster is flat, the others turn 40° towards it in an endless loop and fall into shade. Title, text and button of the front poster sit under it as real text. Arrows top right (hidden on phones), dots below, drag/swipe, keyboard arrows, or a click on a side poster; a click on the front one opens its link. Autoplay every 5s, waiting on hover/keyboard focus; none with reduced motion.
- **Posters**: each one is made of a real thing from the shop and the message lives in that thing, never as a label on top. No shared layout, palette or typeface: the object decides. Before drawing a new one, ask which object at the chair could say it. Prices and numbers that change stay in the caption. Source: the scripts in `design/posters/`.
- **Barbeiros (bancadas)**: one station of the shop per barber, three equal columns (one per row below 860px). Each is a single render: green wall, real ivy, the black-framed mirror with their photo, the turf shelf with that barber's own tools (Simões: clippers and guards; Ricardo: scissors, shaving brush, towels) and their name embroidered in white on black twill, like on the work vests. The open spot is the same station, empty: the frog with his CV in the mirror, a reel of thread, and "O teu nome" only tacked with running stitches. Role, bio and button are real text under the picture. Source: `design/posters/bancada.py`.
- **Plants**: cut-out photos of real plants (`assets/images/plants/`), never drawings. Each one starts at a real edge of the page, never in empty space: ivy over the top of the hero photo, an ivy basket hanging by its cords from the header line, a vine from the edge of the Serviços section, and two potted plants standing on the floor of A casa and on the footer. They stay in the margins and never cover text. Still by default. The photo bends: moving the mouse through a plant pushes nearby leaves in the direction of travel like a breeze, they settle on damped springs (WebGL grid in `main.js`), and a resting pointer adds nothing. `data-hang` / `data-rim` mark the part that never moves. The basket shows from 1400px, the vine and pots from 1280px; the ivy on the hero photo stays everywhere (still on touch screens and with reduced motion).
- **Feature**: 28px outline icon (1.5px stroke) in `--wall`, title, short text. No card around it.
- **Serviços (talão)**: the price list is a till receipt that comes out of a receipt printer. The printer is a render (`assets/images/services/impressora.webp`, source `design/posters/impressora.py`) in the wall green, with its paper roll on top, the heading on its front and a real button that prints it again. The paper is live HTML hanging from the slot, sized in `cqw` so both stay aligned; `.till__slot` hides what is still inside. It prints the first time it is seen, line by line, and prints on when "Ver todos os preços" opens. The uneven rhythm comes from `LINES` in main.js. No sound (tried and removed at the client's request). With reduced motion the paper is simply there. Names in Manrope, time and note under the name, prices large in Antonio; Skinfade is printed in reverse with a "★ Mais popular" tag; Space Mono only on the small print ("Preços atualizados a <data>": edit the date in index.html when prices change). The barcode is a comb. No total and no booking button.
- **Inputs**: hairline border that turns forest on focus. No glow.

- **Avaliações (respostas)**: "Está bom assim?", what the barber asks at the end with the mirror behind your head, and every answer from Booksy written out: SIM for 5 stars, QUASE for 4, NÃO for 1, in Antonio. Together the words form the "5,0": it is one small SVG (`assets/images/reviews/cinco-zero.svg`) used as a background clipped to the text. The three buttons are the real counts and pick out their own words. Never hide the bad ones and never write a review that isn't on Booksy. The counts live in the buttons in `index.html` (`data-count` and text). It must stay light: plain text, no canvas, no animation (a crowd of 464 rendered heads was tried and dropped at the client's request because it was too heavy for ordinary PCs). The lines and the type size work themselves out for any total. Without JavaScript it is a plain big 5,0.
- **Galeria (espuma)**: "Sapos a virar príncipes", literally. Four faces edge to edge across the page (2 by 2 on phones), all with the eyes on one line, under one sheet of shaving foam with a frog drawn by finger over each. The blade cuts like a blade: a straight track as wide as the head, square where it is set down and where it is lifted, foam gathering in front of it and squeezed out along both sides; the head follows the hand and never spins round on the way back. When it comes into view the razor makes one pass along the eyes; the visitor shaves the rest with the mouse or a sideways swipe (vertical swipes still scroll), or clicks a photo to have it finished in strokes side by side; a photo that is mostly clean clears itself. "Rapar tudo" does it all and then becomes "Pôr espuma outra vez". Title and subtitle sit at the foot of each photo, under the foam. WebGL in `main.js` (`startFoam`): `espuma.webp` is a rendered, tiling foam texture; edges, finger lines and shadows are lit live. Slow graphics get a coarser foam. Without WebGL the photos are simply shown; with reduced motion the first pass is already done. Only photos of people, from `assets/data/gallery.js` (`eyes` and `zoom` place each face).

## The frog

The shop's mascot (crown, gold chain with "85"):

1. Hero: `frog-lounging`, resting on the corner of the interior photo.
2. Novidades posters: hair (Procura-se barbeiro shaved in, the last O still in white pencil), a dumbbell with a barber-pole bar (Tonik), the steamed-up shop mirror (Hot Towel), the black bandana of the capes with tadpoles for paisleys (Onde os sapos viram príncipes), clipper guards 5 and 0 on the green turf counter (5,0), the door's peephole with `frog-standing` outside (Vamos até ti), the shaving mug as a winner's cup, full of lather (Quem volta, ganha).
3. Barbeiros: `frog-cv` in the mirror of the empty station (pointing at the reader).
4. Contact form: `frog-head`. Footer: `frog-standing`. Favicon: frog head from the sticker.
5. Banners: the "Sapos a virar príncipes" Sacavém sticker. The gallery itself only shows people.

## Imagery

Real photos only: the interior, the façade, the barbers, the cuts. The only decoration is the mascot and the cut-out plants.

## Voice

Portuguese (pt-PT), informal "tu", calm and warm. Short sentences.
