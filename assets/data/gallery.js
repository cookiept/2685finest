/* ==========================================================
   Galeria: the photos under the shaving foam (4 side by side on desktop, 2 by 2 on phones)
   Only photos of people (cuts and barbers), square, 1000 px or more.
   - title / subtitle: written at the foot of the photo
   - eyes: where the middle of the eyes is in the photo, [across, down], 0 to 1.
           Every photo is placed so that all the eyes sit on one line, where the razor passes first.
   - zoom: photo height compared with the wall; bigger brings the face closer
   Add photos in groups of 4 so the rows stay full.
   ========================================================== */
window.SITE_GALLERY = [
  {
    image: "assets/images/gallery/corte-01.webp",
    alt: "Cabelo encaracolado com fade baixo, feito na 2685 Finest",
    title: "Low fade",
    subtitle: "Encaracolado",
    eyes: [0.42, 0.37], zoom: 1.32
  },
  {
    image: "assets/images/gallery/simoes.webp",
    alt: "Simões, barbeiro da 2685 Finest",
    title: "Simões",
    subtitle: "Barbeiro",
    eyes: [0.55, 0.415], zoom: 1.2
  },
  {
    image: "assets/images/gallery/corte-02.webp",
    alt: "Buzz cut com fade e linhas marcadas, feito na 2685 Finest",
    title: "Buzz cut",
    subtitle: "Com linhas",
    eyes: [0.5, 0.48], zoom: 1.06
  },
  {
    image: "assets/images/gallery/ricardo.webp",
    alt: "Ricardo, barbeiro da 2685 Finest",
    title: "Ricardo",
    subtitle: "Barbeiro",
    eyes: [0.535, 0.265], zoom: 1.72
  }
];
