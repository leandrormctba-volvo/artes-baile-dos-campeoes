/* =========================================================
   PÓRTICO — peças comuns (estrela, ícones, modalidades, animação)
   Para trocar o nome de uma modalidade, edite a lista CENAS abaixo.
   ========================================================= */
const Q = new URLSearchParams(location.search);
const GRAVAR = Q.has('gravar');

// Telas do topo: a primeira é a abertura; depois uma por modalidade (na ordem da premiação)
const CENAS = [
  { id: 'abertura' },
  { id: 'corrida',       nome: 'Corrida Associação Volvo', ic: 'corrida' },
  { id: 'tenis',         nome: 'Tênis de Campo',           ic: 'tenis' },
  { id: 'tenis-mesa',    nome: 'Tênis de Mesa',            ic: 'pingpong' },
  { id: 'poker',         nome: 'Poker',                    ic: 'poker' },
  { id: 'xadrez',        nome: 'Xadrez',                   ic: 'xadrez' },
  { id: 'futevolei',     nome: 'Futevôlei',                ic: 'futevolei' },
  { id: 'volei-areia',   nome: 'Vôlei de Areia',           ic: 'volei' },
  { id: 'truco',         nome: 'Truco',                    ic: 'truco' },
  { id: 'basquete',      nome: 'Basquete 3x3',             ic: 'basquete' },
  { id: 'fut7-feminino', nome: 'Fut-7 Feminino',           ic: 'fut7b' },
  { id: 'fut7-livre',    nome: 'Fut-7 Livre',              ic: 'fut7b' },
  { id: 'fut7-35',       nome: 'Fut-7 35+',                ic: 'fut7b' },
  { id: 'volei-quadra',  nome: 'Vôlei de Quadra Masculino', ic: 'volei' },
  { id: 'futebol',       nome: 'Futebol Masculino',        ic: 'futsal' },
  { id: 'cartola',       nome: 'Cartola',                  ic: 'cartola' }
];

// ícones das modalidades (os mesmos da apresentação)
const ICONS = {
  volei: '<circle cx="12" cy="12" r="9"/><path d="M12 3c-1.5 4-.5 8.5 3 11.5M3.4 9.6c4.2.9 8.6-.3 11.6-3.4M6.6 19.2c2-3.6 6.2-5.6 11.4-5.4"/>',
  futsal: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5l3.4 2.4-1.3 4H9.9l-1.3-4zM12 3v4.5M15.4 9.9l4.2-1.4M14.1 13.9l2.6 3.7M9.9 13.9l-2.6 3.7M8.6 9.9L4.4 8.5"/>',
  fut7b: '<circle cx="9.5" cy="10" r="7"/><path d="M9.5 6.6l2.6 1.9-1 3.1H7.9l-1-3.1zM9.5 3v3.6M12.1 8.5l3.3-1.1M11.1 11.6l2 2.9M7.9 11.6l-2 2.9M6.9 8.5L3.6 7.4"/><path d="M15.6 14.6h5.4l-3.3 7" stroke-width="2"/>',
  basquete: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3v18M5.6 5.6c3.2 3.2 3.2 9.6 0 12.8M18.4 5.6c-3.2 3.2-3.2 9.6 0 12.8"/>',
  xadrez: '<path d="M7 20.5h10.5M8.5 20.5c0-3 1.2-5.2 3.6-7.4-2.6.4-4.6-.6-4.6-2.6L11 5l1.4 1.2C16 7 17.5 10.5 17 14.5l-.6 6"/><circle cx="11.2" cy="8.6" r=".9" fill="currentColor"/>',
  tenis: '<ellipse cx="9.5" cy="9" rx="5.6" ry="6.8" transform="rotate(-38 9.5 9)"/><path d="M13.6 13.3l6.6 6.6M6 6.5l7 5.2M7.3 12.6l5.2-6.8" opacity=".55"/><circle cx="19" cy="5" r="2.2"/>',
  truco: '<rect x="3.5" y="5" width="10" height="14" rx="2" transform="rotate(-12 8.5 12)"/><rect x="10" y="4" width="10" height="14" rx="2" transform="rotate(10 15 11)"/><path d="M15.2 9.2l1 2 -1 2-1-2z" fill="currentColor"/>',
  poker: '<path d="M12 3.2c2.6 3.6 7 5.8 7 9.6a3.9 3.9 0 0 1-6.3 3.1l1.1 4.6H10.2l1.1-4.6A3.9 3.9 0 0 1 5 12.8c0-3.8 4.4-6 7-9.6z"/>',
  futevolei: '<circle cx="12" cy="7.5" r="4"/><path d="M2 20c3-2 5.5-2 8 0s5 2 8 0c1.4-.9 2.6-1.2 4-1"/><path d="M3 15.5h18" stroke-dasharray="2 2"/>',
  corrida: '<circle cx="14.5" cy="4.5" r="2"/><path d="M8 21l3-6 3 2v5M6 12l3-4 4 1 3 4h3M11 15l-1-5"/>',
  pingpong: '<circle cx="9.5" cy="9.5" r="6"/><path d="M13.7 13.7l5.8 5.8"/><circle cx="19" cy="6" r="1.8" fill="currentColor" stroke="none"/>',
  cartola: '<path d="M7 17V6.5c0-1 2.2-1.8 5-1.8s5 .8 5 1.8V17"/><path d="M3 17.5c0 1.4 4 2.5 9 2.5s9-1.1 9-2.5-4-2.5-9-2.5-9 1.1-9 2.5z"/><path d="M7 13.5c1.5.8 3 1 5 1s3.5-.2 5-1"/>'
};
const iconSVG = k => `<svg viewBox="0 0 24 24" fill="none" stroke="url(#icg)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="color:#f6d27a">
  <defs><linearGradient id="icg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d6"/><stop offset=".45" stop-color="#f2b632"/><stop offset=".6" stop-color="#c98a1c"/><stop offset="1" stop-color="#ffe9a8"/></linearGradient></defs>
  ${ICONS[k] || ''}</svg>`;

// estrela facetada (mesma da apresentação). p = prefixo para os ids não se repetirem
function starSVG(p) {
  const C = 300, R = 280, r = 112, L = [-0.55, -0.83];
  const P = (a, rad) => [C + rad * Math.cos(a * Math.PI / 180), C + rad * Math.sin(a * Math.PI / 180)];
  const lo = [96, 56, 6], hi = [255, 246, 205];
  const col = t => `rgb(${lo.map((v, i) => Math.round(v + (hi[i] - v) * t)).join(',')})`;
  let facets = '', outline = [];
  for (let k = 0; k < 5; k++) {
    const a = -90 + 72 * k, O = P(a, R), Ia = P(a - 36, r), Ib = P(a + 36, r);
    outline.push(Ia, O);
    for (const I of [Ia, Ib]) {
      let nx = -(O[1] - I[1]), ny = O[0] - I[0];
      const mx = (O[0] + I[0]) / 2 - C, my = (O[1] + I[1]) / 2 - C;
      if (nx * mx + ny * my < 0) { nx = -nx; ny = -ny; }
      const n = Math.hypot(nx, ny), t = Math.max(0, Math.min(1, .5 + .55 * ((nx / n) * L[0] + (ny / n) * L[1])));
      facets += `<path d="M${C} ${C}L${I.map(v => v.toFixed(1))}L${O.map(v => v.toFixed(1))}Z" fill="${col(t)}"/>`;
    }
  }
  const pts = outline.map(q => q.map(v => v.toFixed(1)).join(' ')).join(' L');
  return `<svg class="star-svg" viewBox="0 0 600 600">
    <defs>
      <radialGradient id="${p}sg" cx=".42" cy=".38" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/></radialGradient>
      <linearGradient id="${p}sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <clipPath id="${p}clip"><path d="M${pts}Z"/></clipPath>
    </defs>
    <g>${facets}</g>
    <path d="M${pts}Z" fill="url(#${p}sg)"/>
    <g clip-path="url(#${p}clip)"><rect class="star-shine" x="-200" y="-40" width="120" height="700" fill="url(#${p}sh)" transform="skewX(-18)"/></g>
    <path d="M${pts}Z" fill="none" stroke="#ffe9a8" stroke-width="3" stroke-linejoin="round" opacity=".85"/>
  </svg>`;
}

// ajudantes de animação
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const seg = (t, a, b) => cl((t - a) / (b - a));
const eo3 = x => 1 - Math.pow(1 - x, 3);
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eback = x => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const frac = x => x - Math.floor(x);
const TAU = Math.PI * 2;
const $ = id => document.getElementById(id);
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

// brilho (ponto dourado; os maiores ganham uma cruz de luz)
function sparkle(cx, x, y, r, a, hue, lit, big, tw) {
  if (a <= 0.004) return;
  if (big) {
    const g = cx.createRadialGradient(x, y, 0, x, y, r * 3);
    g.addColorStop(0, `hsla(${hue},95%,${lit}%,${a})`); g.addColorStop(1, `hsla(${hue},95%,${lit}%,0)`);
    cx.fillStyle = g; cx.beginPath(); cx.arc(x, y, r * 3, 0, TAU); cx.fill();
    return;
  }
  cx.fillStyle = `hsla(${hue},100%,${lit}%,${a})`;
  cx.beginPath(); cx.arc(x, y, r, 0, TAU); cx.fill();
  if (r > 1.9 && tw > .85) {
    const L = r * 5 * tw; cx.strokeStyle = `hsla(${hue},100%,85%,${a * .7})`; cx.lineWidth = Math.max(.8, r * .35);
    cx.beginPath(); cx.moveTo(x - L, y); cx.lineTo(x + L, y); cx.moveTo(x, y - L); cx.lineTo(x, y + L); cx.stroke();
  }
}

// encaixa o palco (W x H) na janela
function montarPalco(W, H) {
  const st = $('stage');
  st.style.width = W + 'px'; st.style.height = H + 'px';
  const fit = () => { const s = Math.min(innerWidth / W, innerHeight / H); st.style.transform = `scale(${s}) translate(-50%, -50%)`; };
  addEventListener('resize', fit); fit();
  return st;
}
