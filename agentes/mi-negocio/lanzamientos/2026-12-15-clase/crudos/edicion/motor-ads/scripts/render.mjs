#!/usr/bin/env node
// render.mjs — Arma el reel a partir de edicion.json.
//
//   node render.mjs <carpeta-del-reel>                 → reel-editado.mp4
//   node render.mjs <carpeta-del-reel> --borrador      → a mitad de resolución, para mirar rápido
//   node render.mjs <carpeta-del-reel> --fotos 0.3,8,21 → solo fotos de esos segundos (para revisar)
//
// Los tiempos de planos, zooms y CTA son del video YA EDITADO. En vez de un número se puede
// poner "cue": "la frase" y el script busca cuándo se dice esa frase en lo que quedó.
import fs from "node:fs";
import path from "node:path";
import {spawnSync} from "node:child_process";
import {MOTOR, fallar, leerEstilo, leerJson, escribirJson} from "./comun.mjs";

const args = process.argv.slice(2);
const arg = args.find((a) => !a.startsWith("--") && !/^\d[\d.,]*$/.test(a));
// Absoluta: Remotion corre parado en motor/ y una ruta relativa no la encuentra.
const carpeta = arg && path.resolve(arg);
if (!carpeta) fallar("Uso: node render.mjs <carpeta-del-reel> [--borrador] [--fotos 1,5,9]");
const iFotos = args.indexOf("--fotos");
const fotos = iFotos >= 0 ? args[iFotos + 1].split(",").map(Number) : null;
const borrador = args.includes("--borrador");

if (!fs.existsSync(path.join(MOTOR, "node_modules", "remotion"))) fallar("El motor no está instalado. Corré: cd motor && npm install");
const ed = leerJson(path.join(carpeta, "edicion.json"));
const {palabras} = leerJson(path.join(carpeta, "palabras.json"));
const estilo = leerEstilo();

// Meta se reserva la franja de abajo del 9:16 para su propia interfaz: el boton
// («Registrarse» en los anuncios de clientes potenciales), el texto del
// anuncio, los iconos y la atribucion del audio. Lo que caiga ahi queda tapado.
// La guia de Meta pide dejar libre el 35% de abajo, o sea todo lo que pase de
// los 1248 px de 1920.
//
// El subtitulo se posiciona por su CENTRO, asi que el limite no es 0,65: hay
// que descontarle media altura del bloque. Con 66 px de tipografia, dos lineas
// en el peor caso y el borde, el centro no puede pasar de ~0,59.
const BANDA_META = 0.35;
const MARGEN = 0.015;
{
  const sub = estilo.subtitulos;
  const altoBloque = sub.tamano * 1.15 * 2 + (sub.grosorBorde || 0) * 2;
  const yMax = +(1 - BANDA_META - altoBloque / 2 / 1920 - MARGEN).toFixed(3);
  for (const k of ["posicionCam", "posicionSplit"]) {
    if (sub[k] > yMax) {
      console.error(`  subtitulos: ${k} ${sub[k]} cae en la franja de Meta, lo subo a ${yMax}`);
      sub[k] = yMax;
    }
  }
  estilo.subtitulos.yMaxMeta = yMax;
}
if (!fs.existsSync(path.join(carpeta, ed.toma))) fallar(`No encuentro la toma ${ed.toma} en la carpeta`);

// 1. Los tramos pegados uno atrás del otro.
let reloj = 0;
const segmentos = ed.segmentos.map((s) => {
  if (!(s.out > s.in)) fallar(`El tramo ${s.n ?? "?"} tiene out <= in`);
  const seg = {in: s.in, out: s.out, desde: +reloj.toFixed(3)};
  reloj += s.out - s.in;
  return seg;
});
// La placa de cierre. El guion la pide en los 22: «15 de Diciembre» grande en
// naranja y una flecha hacia el boton. Ademas los anuncios cortaban 0,1 s
// despues de la ultima palabra, y en varios el audio seguia sonando en el
// ultimo cuadro, asi que el final se sentia cortado. La placa da ese aire.
const CIERRE = 1.8;
const duracionVoz = +reloj.toFixed(3);
const duracion = +(duracionVoz + CIERRE).toFixed(3);

// 2. Las palabras que quedaron, en el tiempo del video editado.
const quedan = [];
for (const s of segmentos) {
  for (const w of palabras) {
    if (w.s >= s.in - 0.02 && w.e <= s.out + 0.05) {
      quedan.push({w: w.w, s: +(s.desde + w.s - s.in).toFixed(3), e: +(s.desde + Math.min(w.e, s.out) - s.in).toFixed(3)});
    }
  }
}

const norm = (x) => x.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9ñ ]/g, "").trim();
const quedanN = quedan.map((w) => norm(w.w));

// Devuelve el índice de la primera palabra de la frase, buscando desde el segundo `desde`.
function buscar(frase, desde = 0) {
  const p = norm(frase).split(/\s+/).filter(Boolean);
  for (let i = 0; i < quedan.length; i++) {
    if (quedan[i].s < desde - 0.01) continue;
    if (p.every((x, k) => quedanN[i + k] === x)) return i;
  }
  return -1;
}

function resolver(item, desde, que) {
  if (item.cue) {
    const i = buscar(item.cue, desde);
    if (i < 0) fallar(`${que}: no encontré la frase "${item.cue}" en lo que quedó del video (después de ${desde.toFixed(1)} s)`);
    return {t: quedan[i].s, i};
  }
  if (typeof item.t !== "number") fallar(`${que}: le falta "t" o "cue"`);
  return {t: item.t, i: quedan.findIndex((w) => w.e > item.t)};
}

// Fin de la frase: la próxima pausa de más de 0,3 s o un punto.
function finDeFrase(i) {
  for (let k = i; k < quedan.length - 1; k++) {
    if (/[.?!]$/.test(quedan[k].w) || quedan[k + 1].s - quedan[k].e > 0.3) return quedan[k].e;
  }
  return duracion;
}

// 3. Planos.
let ultimo = 0;
const planos = (ed.planos || []).map((p, n) => {
  const {t} = resolver(p, ultimo, `plano ${n + 1}`);
  ultimo = t;
  if (p.plano !== "cam" && !p.broll) fallar(`plano ${n + 1} (${p.plano}) necesita "broll": el archivo de lo que va arriba`);
  if (p.broll && !fs.existsSync(path.join(carpeta, p.broll))) fallar(`No encuentro ${p.broll} en la carpeta del reel`);
  return {t: +t.toFixed(3), plano: p.plano, broll: p.broll};
});

// 4. Zooms. Sin "dur", el zoom dura hasta el final de la frase.
const CONECTORES = new Set(["y", "que", "o", "pero", "entonces", "bueno", "osea", "o sea", "porque", "como", "el", "la", "los", "las", "un", "una", "de", "en", "es"]);
const avisos = [];
ultimo = 0;
const zooms = (ed.zooms || []).map((z, n) => {
  const {t, i} = resolver(z, 0, `zoom ${n + 1}`);
  const t1 = typeof z.dur === "number" ? t + z.dur : finDeFrase(Math.max(0, i));
  if (i >= 0 && CONECTORES.has(quedanN[i])) avisos.push(`el zoom ${n + 1} arranca en "${quedan[i].w}", que es un conector`);
  return {t0: +t.toFixed(3), t1: +t1.toFixed(3), zoom: z.zoom || estilo.zoom.cuanto, origenX: z.origenX ?? ed.origenX, origenY: z.origenY ?? ed.origenY};
});

// 5. Hook y CTA.
const primerCambio = planos.find((p) => p.t > 0.5)?.t ?? 3;
const hook = ed.hook ? {texto: ed.hook.texto, desde: ed.hook.desde ?? 0, hasta: ed.hook.hasta ?? Math.min(primerCambio, estilo.hook.duracion ?? 3), posicionY: ed.hook.posicionY} : null;
const cta = ed.cta ? {texto: ed.cta.texto, desde: resolver(ed.cta, 0, "cta").t} : null;
// 5b. Motion graphics. Arrancan en "cue" (o "t") y duran "dur" segundos, o hasta que se dice
//     "hasta", o lo que diga estilo.md (graficos.duracion).
const TIPOS = {
  cifra: (g) => (g.valores?.length ? null : 'necesita "valores": ["$50K", "$100K"]'),
  crecimiento: (g) => (!g.puntos || g.puntos.length >= 2 ? null : '"puntos" necesita al menos dos números'),
  pasos: (g) => (g.items?.length >= 2 && g.items.length <= 5 ? null : 'necesita "items" (de 2 a 5), cada uno con "titulo"'),
  titulo: (g) => (g.texto ? null : 'necesita "texto"'),
  rotulo: (g) => (g.texto ? null : 'necesita "texto"'),
};
const ICONOS = ["dinero", "caja", "persona", "grafico", "chat", "megafono", "engranaje", "rayo", "check", "estrella", "objetivo", "cruz"];
const durGrafico = estilo.graficos?.duracion ?? 3.5;
const graficos = (ed.graficos || []).map((g, n) => {
  const que = `gráfico ${n + 1} (${g.tipo})`;
  if (!TIPOS[g.tipo]) fallar(`${que}: el tipo tiene que ser uno de ${Object.keys(TIPOS).join(", ")}`);
  const error = TIPOS[g.tipo](g);
  if (error) fallar(`${que}: ${error}`);
  for (const ic of [g.icono, ...(g.items || []).map((x) => x.icono)]) {
    if (ic && !ICONOS.includes(ic)) fallar(`${que}: no hay ícono "${ic}". Los que hay: ${ICONOS.join(", ")}`);
  }
  if (!g.por) avisos.push(`${que} no tiene "por": si no se puede escribir el porqué, no va`);
  const {t} = resolver(g, 0, que);
  let t1 = typeof g.dur === "number" ? t + g.dur : g.hasta ? resolver({cue: g.hasta}, t + 0.1, `${que} → hasta`).t : t + durGrafico;
  t1 = Math.min(t1, duracion);
  if (t1 - t < 0.8) avisos.push(`${que} dura ${(t1 - t).toFixed(1)} s: no llega a leerse`);
  const {cue, hasta, dur, por, t: _t, ...resto} = g;
  return {...resto, t0: +t.toFixed(3), t1: +t1.toFixed(3)};
});
graficos.forEach((g, k) => {
  for (const h of graficos.slice(k + 1)) if (h.t0 < g.t1 && g.t0 < h.t1) avisos.push(`los gráficos ${g.tipo} (${g.t0.toFixed(1)} s) y ${h.tipo} (${h.t0.toFixed(1)} s) se pisan`);
  for (const z of zooms) if (["pasos", "titulo"].includes(g.tipo) && z.t0 < g.t1 && g.t0 < z.t1) avisos.push(`hay un zoom a los ${z.t0.toFixed(1)} s debajo de una placa a pantalla completa: no se ve`);
});

const visualAlArranque = graficos.some((g) => g.t0 < 1);
if (!hook && !visualAlArranque && (planos[0]?.plano ?? "cam") === "cam") avisos.push("el arranque es solo tu cara: no hay texto ni nada visual en el hook");

// 6. Subtítulos en líneas.
const sub = estilo.subtitulos;
// El bloque se cerraba SOLO por cantidad de palabras (3). Tres palabras largas
// no entran en el ancho del cuadro: «aprendiste absolutamente nada» son 29
// caracteres y el subtitulo se partia en dos lineas. Asi que tambien se cierra
// por ancho. A 66 px en negrita entran unos 24 caracteres en 1080 de ancho.
const MAX_LETRAS = sub.letrasPorLinea ?? 24;
const anchoDe = (bloque) => bloque.reduce((n, x) => n + x.w.length + 1, -1);

const lineas = [];
let cur = [];
const cerrar = () => {
  if (cur.length) lineas.push({t0: cur[0].s, t1: cur[cur.length - 1].e + 0.2, palabras: cur});
  cur = [];
};
quedan.forEach((w, k) => {
  const prev = quedan[k - 1];
  const limpia = sub.sinPuntuacion === false ? w.w : w.w.replace(/[.,;:]+$/, "");
  const noEntra = cur.length && anchoDe(cur) + 1 + limpia.length > MAX_LETRAS;
  if (cur.length && (cur.length >= sub.palabrasPorLinea || noEntra || (prev && w.s - prev.e > 0.3))) cerrar();
  cur.push({w: limpia, s: w.s, e: w.e});
  if (/[.?!]$/.test(w.w)) cerrar();
});
cerrar();

// Una palabra corta sola en su bloque («de», «a») se lee como un parpadeo: se
// junta con el bloque de al lado si ahi entra.
for (let k = lineas.length - 1; k >= 0; k--) {
  const L = lineas[k];
  if (L.palabras.length > 1 || anchoDe(L.palabras) > 4) continue;
  const antes = lineas[k - 1];
  const despues = lineas[k + 1];
  const cabeEnAntes = antes && anchoDe(antes.palabras) + 1 + anchoDe(L.palabras) <= MAX_LETRAS
    && antes.palabras.length < sub.palabrasPorLinea;
  const cabeEnDespues = despues && anchoDe(despues.palabras) + 1 + anchoDe(L.palabras) <= MAX_LETRAS
    && despues.palabras.length < sub.palabrasPorLinea;
  if (cabeEnAntes) {
    antes.palabras = antes.palabras.concat(L.palabras);
    antes.t1 = L.t1;
    lineas.splice(k, 1);
  } else if (cabeEnDespues) {
    despues.palabras = L.palabras.concat(despues.palabras);
    despues.t0 = L.t0;
    lineas.splice(k, 1);
  }
}
for (let k = 0; k < lineas.length - 1; k++) lineas[k].t1 = Math.min(lineas[k].t1, lineas[k + 1].t0);

const cierre = {texto: ed.cierre?.texto ?? "15 de Diciembre", desde: duracionVoz};
const props = {toma: ed.toma, duracion, duracionVoz, segmentos, planos, zooms, lineas, hook, cta, cierre,
  grises: ed.grises || [],
  // los corrimientos por anuncio tambien respetan la franja de Meta
  subtitulosEn: (ed.subtitulosEn || []).map((x) => {
    if (x.y > estilo.subtitulos.yMaxMeta) {
      console.error(`  subtitulos: el corrimiento a ${x.y} cae en la franja de Meta, lo subo a ${estilo.subtitulos.yMaxMeta}`);
      return {...x, y: estilo.subtitulos.yMaxMeta};
    }
    return x;
  }),
  graficos, estilo};
const dirRender = path.join(carpeta, ".render");
fs.mkdirSync(dirRender, {recursive: true});
const fprops = path.join(dirRender, "props.json");
escribirJson(fprops, props);

// Resumen: lo que hay que mirar antes de abrir el video.
const porPlano = {};
planos.forEach((p, k) => {
  const fin = planos[k + 1]?.t ?? duracion;
  porPlano[p.plano] = (porPlano[p.plano] || 0) + fin - p.t;
});
console.error(`  Duración: ${duracion.toFixed(1)} s · ${segmentos.length} tramos · ${zooms.length} zooms · ${planos.length} planos · ${graficos.length} gráficos`);
console.error("  Tiempo por plano: " + Object.entries(porPlano).map(([k, v]) => `${k} ${Math.round((v / duracion) * 100)}%`).join(" · "));
for (const a of avisos) console.error(`  ⚠️  ${a}`);

const npx = process.platform === "win32" ? "npx.cmd" : "npx";
// Sin --concurrency, Remotion usa todos los nucleos y el decodificador de video
// se atraganta: entrega algun cuadro a medias, partido en tiras horizontales.
// Es el otro sintoma de cuadro roto que aparecia en los 22, distinto del hueco
// entre tramos.
const comun = [`--props=${fprops}`, `--public-dir=${path.resolve(carpeta)}`, "--log=error",
               `--concurrency=${process.env.CONCURRENCIA || 2}`];
// Si Remotion no puede bajar su Chrome (redes cerradas), se le pasa uno: REMOTION_CHROME=/ruta/al/chrome
if (process.env.REMOTION_CHROME) comun.push(`--browser-executable=${process.env.REMOTION_CHROME}`);
const correr = (a) => {
  const r = spawnSync(npx, ["remotion", ...a, ...comun], {cwd: MOTOR, stdio: "inherit", shell: process.platform === "win32"});
  if (r.status !== 0) fallar("El render falló. Mirá el error de arriba.");
};

if (fotos) {
  const dirFotos = path.join(carpeta, "fotos");
  fs.mkdirSync(dirFotos, {recursive: true});
  for (const s of fotos) {
    const frame = Math.min(Math.round(s * 30), Math.round(duracion * 30) - 1);
    const out = path.join(dirFotos, `t${s.toFixed(1)}.png`);
    correr(["still", "src/index.ts", "Reel", out, `--frame=${frame}`]);
    console.log(out);
  }
} else {
  const out = path.join(carpeta, borrador ? "reel-borrador.mp4" : "reel-editado.mp4");
  correr(["render", "src/index.ts", "Reel", out, ...(borrador ? ["--scale=0.5"] : []), "--crf=18"]);
  console.error(`  ✅ ${out}`);
  console.log(out);
}
