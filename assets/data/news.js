/* ==========================================================
   Novidades: the posters in the 3D carousel
   Edit this list to update the news on the homepage.

   - poster: the image, portrait 4:5 (960x1200), in assets/images/posters/.
             Any finished design works (Canva, Photoshop...). The current ones are
             made by the scripts in design/posters/.
   - alt:    what the poster shows and says, for screen readers.
   - title, text, cta: shown under the carousel while the poster is in front.
             cta is optional: { label, href }.
   Five or more posters keep the carousel full on wide screens.
   ========================================================== */
window.SITE_NEWS = [
  {
    poster: "assets/images/posters/procura-se.webp",
    alt: "A parte de trás de uma cabeça com Procura-se barbeiro rapado no cabelo. O último O ainda está só desenhado a lápis branco",
    title: "Procura-se barbeiro",
    text: "Falta alguém para acabar o último O. Traz mão firme, bom feitio e o teu CV.",
    cta: { label: "Quero a vaga", href: "#contacto" }
  },
  {
    poster: "assets/images/posters/haltere.webp",
    alt: "Um haltere em que a barra é um poste de barbeiro às riscas. No disco lê-se Treina na Tonik, corta na 2685",
    title: "Treina na Tonik, corta na 2685",
    text: "Somos parceiros do ginásio Tonik Sacavém. Pergunta pelas vantagens na tua próxima visita.",
    cta: { label: "Saber mais", href: "#contacto" }
  },
  {
    poster: "assets/images/posters/espelho.webp",
    alt: "O espelho da barbearia embaciado, com Hot Towel escrito com o dedo. Pelas letras vê-se a sala",
    title: "Hot Towel",
    text: "Toalha quente, navalha e massagem incluída. 11€ sozinha, ou 23€ com skinfade.",
    cta: { label: "Ver preços", href: "#servicos" }
  },
  {
    poster: "assets/images/posters/bandana.webp",
    alt: "Uma bandana preta em que os desenhos são girinos que ganham pernas até virarem um sapo de coroa. Lê-se Onde os sapos viram príncipes",
    title: "Onde os sapos viram príncipes",
    text: "Na bandana das nossas capas, cada girino acaba de coroa. Escolhe o teu barbeiro e senta-te.",
    cta: { label: "Conhecer os barbeiros", href: "#barbeiros" }
  },
  {
    poster: "assets/images/posters/pentes.webp",
    alt: "Dois pentes de máquina, o número 5 e o número 0, com uma madeixa loira a fazer de vírgula: 5,0",
    title: "5,0 no Booksy",
    text: "Pente 5, pente 0. É a nossa média em mais de 400 avaliações.",
    cta: { label: "Ler avaliações", href: "#avaliacoes" }
  },
  {
    poster: "assets/images/posters/olho-magico.webp",
    alt: "O sapo visto pelo olho mágico da porta, com a mala da 2685 ao lado e um tapete que diz Vamos até ti",
    title: "Vamos até ti",
    text: "Também cortamos ao domicílio. Fala connosco para combinar o dia e a morada.",
    cta: { label: "Falar connosco", href: "#contacto" }
  },
  {
    poster: "assets/images/posters/taca.webp",
    alt: "Uma taça de campeão cheia de espuma de barbear, com o pincel lá dentro. Na base lê-se Quem volta, ganha",
    title: "Quem volta, ganha",
    text: "Temos programa de fidelização. Pergunta na tua próxima visita como funciona.",
    cta: { label: "Ver horário", href: "#contacto" }
  }
];
