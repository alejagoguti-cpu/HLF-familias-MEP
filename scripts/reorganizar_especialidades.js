// Reorganiza familias por especialidad (electrica / sanitaria / contraincendio)
// y agrega las fichas nuevas al catalogo. Ejecutar desde la raiz del repo: node scripts/reorganizar_especialidades.js
const fs = require('fs'), path = require('path'), { execSync } = require('child_process');
const J = 'data/familias.json';
const data = JSON.parse(fs.readFileSync(J, 'utf8').replace(/^\uFEFF/, ''));

const ESP = {
  'Red eléctrica': 'familias/electrica',
  'Red sanitaria': 'familias/sanitaria',
  'Red contra incendio': 'familias/contraincendio',
};
// id -> especialidad para las fichas existentes
const MAP = {
  'rociador-colgante-escudo': 'Red contra incendio',
  'bala-led-empotrada': 'Red eléctrica', 'lampara-lectura-laton': 'Red eléctrica',
  'aplique-cabecero-laton': 'Red eléctrica', 'tv-led-55-pared': 'Red eléctrica',
  'interruptor-triple-horizontal': 'Red eléctrica', 'interruptor-triple-vertical': 'Red eléctrica',
  'toma-doble-horizontal': 'Red eléctrica', 'toma-doble-vertical': 'Red eléctrica',
  'toma-datos-tv': 'Red eléctrica',
  'kohler-griferia-lavamanos': 'Red sanitaria', 'kohler-mezclador-ducha': 'Red sanitaria',
  'kohler-ducha-lluvia': 'Red sanitaria', 'kohler-codo-pared': 'Red sanitaria',
  'kohler-desague': 'Red sanitaria', 'genebre-sifon': 'Red sanitaria',
  'grival-regulacion': 'Red sanitaria', 'valvula-compuerta': 'Red sanitaria',
  'biar-lavamanos': 'Red sanitaria', 'duravit-lavamanos': 'Red sanitaria',
  'registro-valvulas': 'Red sanitaria',
};

for (const d of Object.values(ESP)) fs.mkdirSync(d, { recursive: true });
const git = c => execSync('git ' + c, { stdio: 'pipe' }).toString();

for (const f of data) {
  const esp = MAP[f.id];
  if (!esp) continue;
  const dst = ESP[esp] + '/' + path.basename(f.archivo);
  if (f.archivo !== dst) {
    git(`mv "${f.archivo}" "${dst}"`);
    f.archivo = dst;
  }
  f.subcategoria = f.categoria;
  f.categoria = esp;
}

const NUEVAS = [
  {
    id: 'tablero-electrico-central', nombre: 'Tablero eléctrico central',
    codigo: 'ASB_Tablero_Electrico_Central_LOD500', archivo: 'familias/electrica/ASB_Tablero_Electrico_Central_LOD500.rfa',
    categoria: 'Red eléctrica', subcategoria: 'Tableros y protecciones', categoriaRevit: 'Equipos eléctricos',
    imagen: 'imagenes/producto/tablero-electrico-central.png',
    resumen: 'Tablero de distribución empotrable LOD 500 con barras y espacio para breakers, listo para circuitos.',
    descripcion: 'Familia de equipo eléctrico con parámetros de tablero de Revit (nombre de panel, sistema de distribución, potencia de disyuntor principal, prefijo de circuito). Usada en el cuarto técnico del piso 2 junto con los breakers termomagnéticos.',
    medidas: [['Ancho', '360 mm'], ['Alto', '370 mm'], ['Fondo', '102 mm']],
    uso: 'Colocar en el muro del cuarto técnico; asignar Nombre de panel y Sistema de distribución en Propiedades para poder crear circuitos.',
  },
  {
    id: 'breaker-termomagnetico', nombre: 'Breaker termomagnético',
    codigo: 'ASB_Breaker_Termomagnetico_LOD500', archivo: 'familias/electrica/ASB_Breaker_Termomagnetico_LOD500.rfa',
    categoria: 'Red eléctrica', subcategoria: 'Tableros y protecciones', categoriaRevit: 'Equipos eléctricos',
    imagen: 'imagenes/producto/breaker-termomagnetico.png',
    resumen: 'Interruptor termomagnético (breaker) LOD 500 para montar dentro del tablero central.',
    descripcion: 'Breaker modular con palanca de accionamiento, modelado para ir dentro del tablero eléctrico central. En el modelo hay 20 unidades.',
    medidas: [['Ancho', '76 mm'], ['Fondo', '68 mm'], ['Alto', '25 mm']],
    uso: 'Colocar dentro del tablero eléctrico central, alineado con el riel.',
  },
  {
    id: 'caja-paso-4x4', nombre: 'Caja de paso galvanizada 4×4',
    codigo: 'ASB_Caja_Paso_Galvanizada_4x4_LOD500', archivo: 'familias/electrica/ASB_Caja_Paso_Galvanizada_4x4_LOD500.rfa',
    categoria: 'Red eléctrica', subcategoria: 'Canalización', categoriaRevit: 'Aparatos eléctricos',
    imagen: 'imagenes/producto/caja-paso-4x4.png',
    resumen: 'Caja de paso galvanizada 4×4" con tapa atornillada y salidas para tubería conduit.',
    descripcion: 'Caja metálica galvanizada para empalmes y derivaciones de la red eléctrica, con salidas arriba y abajo para conduit.',
    medidas: [['Ancho', '104 mm'], ['Alto', '134 mm'], ['Fondo', '64 mm']],
    uso: 'Colocar sobre el muro o la placa en el recorrido del conduit; conectar los tubos a las salidas superior e inferior.',
  },
  {
    id: 'lampara-esferas-laton', nombre: 'Lámpara colgante esferas latón (hall)',
    codigo: 'HLF-HALL LAMPARA ESFERAS LATON', archivo: 'familias/electrica/HLF-HALL LAMPARA ESFERAS LATON.rfa',
    categoria: 'Red eléctrica', subcategoria: 'Iluminación', categoriaRevit: 'Luminarias',
    imagen: 'imagenes/producto/lampara-esferas-laton.png',
    resumen: 'Lámpara colgante de brazos en latón con esferas de vidrio opal, para el hall de piso.',
    descripcion: 'Luminaria decorativa del hall: florón redondo en latón, vástago central y brazos que sostienen siete esferas opalinas a distintas alturas.',
    medidas: [['Diámetro', '≈ 615 mm'], ['Alto total', '810 mm']],
    uso: 'No alojada. Colocar en el nivel con «Elevación desde el nivel» para que el florón quede al ras del cielo raso.',
  },
  {
    id: 'tv-pantalla-plana-47', nombre: 'TV pantalla plana 47"',
    codigo: 'Flat_Screen_TV_Television_11479', archivo: 'familias/electrica/Flat_Screen_TV_Television_11479.rfa',
    categoria: 'Red eléctrica', subcategoria: 'Habitación · equipos', categoriaRevit: 'Equipos eléctricos',
    imagen: 'imagenes/producto/tv-pantalla-plana.png',
    resumen: 'Televisor de pantalla plana de 47" para muro.',
    descripcion: 'Televisor genérico de pantalla plana, usado en el piso 1. Para las habitaciones del piso 2 se usa la familia HLF-TV LED 55 PARED.',
    medidas: [['Ancho', '1067 mm'], ['Alto', '693 mm'], ['Fondo', '30 mm']],
    uso: 'Colocar contra el muro a la altura de montaje deseada.',
  },
  {
    id: 'sanitario-cisterna', nombre: 'Sanitario con cisterna',
    codigo: 'M_Sanitario - Cisterna', archivo: 'familias/sanitaria/M_Sanitario - Cisterna.rfa',
    categoria: 'Red sanitaria', subcategoria: 'Aparatos sanitarios', categoriaRevit: 'Aparatos sanitarios',
    imagen: 'imagenes/producto/sanitario-cisterna.png',
    resumen: 'Sanitario de piso con tanque, con conectores de agua fría y desagüe para la red sanitaria.',
    descripcion: 'Aparato sanitario de Revit con conectores MEP (agua fría al tanque y descarga de aguas residuales), tipo «Privado - Vaciado mayor que 6,1 Lpf». En el modelo hay 13 unidades, una por baño.',
    medidas: [['Alto', '768 mm'], ['Huella', '≈ 400 × 700 mm']],
    uso: 'Colocar en el piso del baño contra el muro; conectar el conector de desagüe a la tubería sanitaria y el de agua fría a la red de suministro.',
  },
  {
    id: 'desague-suelo-rectangular', nombre: 'Desagüe de piso rectangular',
    codigo: 'M_Desagüe de suelo - Rectangular', archivo: 'familias/sanitaria/M_Desagüe de suelo - Rectangular.rfa',
    categoria: 'Red sanitaria', subcategoria: 'Desagües', categoriaRevit: 'Aparatos sanitarios',
    imagen: 'imagenes/producto/desague-suelo-rectangular.png',
    resumen: 'Sifón de piso con rejilla cuadrada de 125 × 125 mm y salida de 80 mm.',
    descripcion: 'Desagüe de suelo para duchas y baños, tipo «Filtro 125 mm x 125 mm - Desagüe 80 mm», con conector de aguas residuales. En el modelo hay 12 unidades.',
    medidas: [['Rejilla', '125 × 125 mm'], ['Desagüe', 'Ø 80 mm'], ['Profundidad', '175 mm']],
    uso: 'Familia basada en suelo: colocar sobre la placa del baño o la ducha y conectar la salida a la red sanitaria.',
  },
];
for (const n of NUEVAS) {
  const st = fs.statSync(n.archivo);
  const full = Object.assign({ parametrica: false, revit: '2026', peso: st.size, galeria: [], parametros: [], materiales: [] }, n);
  const i = data.findIndex(x => x.id === n.id);
  if (i >= 0) data[i] = full; else data.push(full);
}
const ORD = { 'Red eléctrica': 0, 'Red sanitaria': 1, 'Red contra incendio': 2 };
const sorted = data.map((f, i) => [f, i]).sort((a, b) => ((ORD[a[0].categoria] ?? 9) - (ORD[b[0].categoria] ?? 9)) || a[1] - b[1]).map(x => x[0]);
fs.writeFileSync(J, JSON.stringify(sorted, null, 2) + '\n', 'utf8');
console.log(sorted.length, 'fichas');
for (const c of Object.keys(ORD)) console.log(c, sorted.filter(f => f.categoria === c).length);
