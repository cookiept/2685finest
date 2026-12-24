# 2685 Finest — Website

Landing page for **2685 Finest Barbearia** (Sacavém, Loures). Static HTML/CSS/JS, no build step.

## Structure

```
.
├── index.html                 # The landing page
├── assets/
│   ├── css/
│   │   ├── tokens.css         # Design tokens (colours, type, spacing)
│   │   ├── base.css           # Reset, typography, layout helpers
│   │   ├── components.css     # Notice bar, header, buttons, tabs, form…
│   │   └── sections.css       # Hero, news, about, services, team, photo band, gallery, reviews, contact, footer
│   ├── data/
│   │   ├── news.js            # Novidades posters
│   │   └── gallery.js         # Galeria photos and captions
│   ├── js/
│   │   ├── config.js          # WhatsApp number, Booksy & Instagram links
│   │   └── main.js            # Nav, poster carousel, tabs, contact form, plant wind
│   └── images/
│       ├── brand/             # logo-light/dark, frog-standing, frog-lounging, frog-cigar, frog-cv,
│       │                      # frog-head, sticker-sacavem, favicon-48, apple-touch-icon
│       ├── posters/           # Novidades posters
│       ├── plants/            # ivy-basket, ivy-arch, vine, pothos-large, pothos-small (cut-out photos)
│       ├── services/          # impressora.webp, the receipt printer over the price list
│       ├── reviews/           # cinco-zero.svg, the 5,0 behind the answers
│       ├── team/              # simoes.webp, ricardo.webp (photos), bancada-*.webp (the three stations)
│       └── gallery/           # interior, exterior, the four gallery photos, espuma and lamina (foam and razor)
├── design/posters/            # Source of the Novidades posters, barber stations and receipt printer
└── docs/
    └── design-system.md       # Colours, type, components, mascot rules
```

## Run locally

Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000
```

## Updating the news ("Novidades")

Edit `assets/data/news.js`. Each item is one poster in the 3D carousel: the image, its alt text, and the title, text and button shown under it. Keep five or more so the carousel stays full on wide screens.

A poster is any portrait 4:5 image (960×1200) saved in `assets/images/posters/`, for example exported from Canva. The current ones come from the Python scripts in `design/posters/`; see the README there.

## Updating the reviews

When the numbers on Booksy change, edit the three buttons in the Avaliações section of `index.html` (the number and `data-count`), and the total in the text beside them, the hero, the meta description and the JSON-LD. The wall of answers rewrites itself with one word per review. Last taken from Booksy: 464 reviews (457 / 6 / 0 / 0 / 1), 30 Nov 2026.

## Updating the gallery

Edit `assets/data/gallery.js`: one entry per photo (image, alt, title, subtitle, eyes, zoom). Save the photos in `assets/images/gallery/`: people only, square, 1000 px or more, in groups of 4 so the rows stay full. `eyes` says where the eyes are in the photo, so every face lines up under the foam; the file explains it.

## Images

All images are WebP, resized for the web (the whole folder is about 1.4 MB).
To add a photo, export it as WebP around 1000–1600px wide and put it in the matching folder.

## Page order

Follows what people look for first on a barbershop site: the hero (name, Marcar button, rating, and a line with "Aberto agora", address and phone), then Serviços e preços, Barbeiros, Avaliações, Galeria, Novidades, A casa and Contacto. On phones a "Marcar no Booksy / Ligar" bar stays fixed at the bottom.

Opening hours for the "Aberto agora" line live in `assets/js/config.js` (`hours`).

## Contact via WhatsApp

The contact form composes a WhatsApp message (name, subject, barber, message) and opens a chat with the shop. No server or database needed.

Set the number in `assets/js/config.js`:

```js
whatsapp: "351912345678"
```

If it is left empty, the form points people to Booksy and the floating button scrolls to the contact section.

## Content to confirm with the shop

- That 927 266 234 is on WhatsApp (it is set as the form's WhatsApp number).
- Prices follow Booksy, which differ slightly from the first Netlify site.
- Which Instagram account is current.

## Cache

CSS and JS links in `index.html` end in `?v=40`. After changing a CSS or JS file, bump that number so visitors' browsers load the new version instead of a cached one.

## Deploy

Any static host works. Easiest: **GitHub Pages** → Settings → Pages → Deploy from branch `main`, folder `/ (root)`.
