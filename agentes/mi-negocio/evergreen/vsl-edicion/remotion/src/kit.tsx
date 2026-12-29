import React, {createContext, useContext} from "react";
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

export const C = {nar: "#F26A1B", nar2: "#FF9A52", negro: "#0B0B0C", hueso: "#F2EDE4", tinta: "#17181C", verde: "#1FA855", rojo: "#D93025", gris: "#6B6D75"};
const esperar = delayRender("fuente");
const ff = new FontFace("Inter Tight V", `url(${staticFile("inter-tight-latin-wght-normal.woff2")})`, {weight: "100 900"});
ff.load().then((f) => {(document.fonts as any).add(f); continueRender(esperar);});
export const FUENTE = "'Inter Tight V', Inter, sans-serif";

export const suave = Easing.bezier(0.16, 1, 0.3, 1);
export const rebote = Easing.bezier(0.22, 1.32, 0.36, 1);
export const medio = Easing.inOut(Easing.cubic);
const lim = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
export const useS = () => {const f = useCurrentFrame(); const {fps} = useVideoConfig(); return f / fps;};
export const pr = (s: number, a: number, b: number, e: (x: number) => number = suave) => interpolate(s, [a, b], [0, 1], {...lim, easing: e});
export const lin = (s: number, a: number, b: number) => pr(s, a, b, (x) => x);

/* ---------- tiempos por palabra ---------- */
const norm = (x: string) => x.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9%]/g, "");
export const hacerCue = (words: [string, number, number][], mapa?: number[][]) => {
  /** los `desde` escritos a mano estan en el tiempo del corte anterior: se pasan al nuevo */
  const pasar = (d: number) => {if (!mapa || !d) return d; const i = mapa.findIndex((m) => m[0] >= d); if (i <= 0) return i ? mapa[mapa.length - 1][1] : mapa[0][1]; const [a, b] = [mapa[i - 1], mapa[i]]; return b[0] === a[0] ? b[1] : a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0]);};
  const W: {n: string; s: number; e: number}[] = [];
  words.forEach(([w, s, e]) => {const n = norm(w); if (n) W.push({n, s, e});});
  const txt = W.map((w) => w.n);
  /** segundo en que empieza (o termina) una frase, buscada desde `d` */
  const buscar = (frase: string, d: number, fin: boolean) => {
    const obj = frase.split(/\s+/).map(norm).join("");
    for (let i = 0; i < txt.length; i++) {
      if (W[i].s < d - 0.05) continue;
      let ac = ""; let j = i;
      while (j < txt.length && ac.length < obj.length) ac += txt[j++];
      if (ac === obj || (ac.startsWith(obj))) return fin ? W[j - 1].e : W[i].s;
    }
    throw new Error(`No encuentro «${frase}» desde ${d}`);
  };
  return {q: (f: string, d = 0) => buscar(f, pasar(d), false), qe: (f: string, d = 0) => buscar(f, pasar(d), true)};
};

/** pega los bordes de cada escena al corte o a la escena de al lado cuando quedarian destellos de menos de un segundo */
export const pegar = (G: Record<string, [number, number]>, cortes: number[], otras: Record<string, [number, number]> = {}) => {
  for (const x of Object.values(G)) {
    const a = cortes.filter((c) => c < x[0] && x[0] - c < 0.65).pop(); if (a) x[0] = a;
    const b = cortes.find((c) => c > x[1] && c - x[1] < 0.95); if (b) x[1] = b;
    const cb = cortes.filter((c) => c < x[1] && x[1] - c < 0.35).pop(); if (cb && cb > x[0] + 0.8) x[1] = cb;
    const ca = cortes.find((c) => c > x[0] && c - x[0] < 0.35); if (ca) x[0] = ca;
  }
  const L = [...Object.values(G), ...Object.values(otras)].sort((p, q) => p[0] - q[0]);
  for (let i = 0; i < L.length - 1; i++) {const h = L[i + 1][0] - L[i][1]; if (h < 1 && h !== 0) {if (Object.values(G).includes(L[i])) L[i][1] = L[i + 1][0]; else L[i + 1][0] = L[i][1];}}
};

/** todo corte del crudo cambia de plano; los demas cambios respetan aire a los dos lados */
export const planosEstrictos = (cortes: number[], words: [string, number, number][], fijos: {t: number; fin: number; e: string}[], escenas: [number, number][]): Plano[] => {
  const tapado = (t: number) => escenas.some(([a, b]) => t > a + 0.1 && t < b - 0.1); const enF = (t: number) => fijos.find((f) => t >= f.t - 0.01 && t < f.fin - 0.01);
  const duros = [...cortes.filter((t) => t > 0 && !tapado(t)), ...fijos.flatMap((f) => [f.t, f.fin]), ...escenas.flat()].sort((a, b) => a - b);
  const pausas = words.flatMap((w, i) => (i && /[.,?]$/.test(words[i - 1][0].trim())) || (i && w[1] - words[i - 1][2] > 0.14) ? [Math.round(w[1] * 25) / 25] : []);
  const out: Plano[] = [{t: 0, e: enF(0)?.e ?? "B"}]; const ciclo = ["B", "C", "D", "A"]; let c = 0; let u = 0;
  const sig = () => {const p = ENC[out[out.length - 1].e]; for (let k = 0; k < 8; k++) {const e = ciclo[c++ % 4]; if (ENC[e].cam !== p.cam) return e;} return "A";};
  const T = [...new Set([...duros, ...pausas])].sort((a, b) => a - b);
  for (const t of T) {
    if (t <= 0.05) continue; const f = enF(t); const corte = cortes.some((x) => Math.abs(x - t) < 0.03); const ult = out[out.length - 1];
    if (f) {if (Math.abs(f.t - t) < 0.02) out.push({t, e: f.e}); else if (corte && !tapado(t)) out.push({t, e: ult.e.endsWith("2") ? f.e : f.e === "frente" ? "frente" : f.e + "2"}); u = t; continue;}
    const finF = fijos.some((x) => Math.abs(x.fin - t) < 0.02); const finE = escenas.some((x) => Math.abs(x[1] - t) < 0.02);
    if (tapado(t)) continue;
    if (corte || finF || finE) {if (t - ult.t > 0.02) out.push({t, e: sig()}); u = t; continue;}
    if (t - u >= 3.6 && !duros.some((x) => x > t && x - t < 1.3)) {out.push({t, e: sig()}); u = t;}
  }
  return out;
};

/* ---------- persona ---------- */
export type Enc = {cam: 1 | 2; z: number; dx?: number; dy?: number};
// cara: cámara 1 en 40 % / 31 %, cámara 2 en 48,5 % / 31 %
export const ENC: Record<string, Enc> = {
  A: {cam: 2, z: 1.06}, B: {cam: 1, z: 1.1}, C: {cam: 2, z: 1.42, dy: 3}, D: {cam: 1, z: 1.34, dx: 4, dy: 2},
  izq: {cam: 2, z: 1.42, dx: 17, dy: 3}, // persona a la derecha, lugar a la izquierda
  der: {cam: 1, z: 1.12, dx: -4}, // persona a la izquierda, lugar a la derecha
  frente: {cam: 2, z: 1.2, dy: 5}, // para texto detrás
  izq2: {cam: 2, z: 1.75, dx: 21, dy: 4}, der2: {cam: 1, z: 1.42, dx: -9, dy: 2}, // mismo lugar para el texto, otro tamaño: para tapar un corte
};
export type Plano = {t: number; e: string};
const Ctx = createContext<{v: string; planos: Plano[]; escenas: [number, number][]; dur: number}>(null as any);
export const Prov = Ctx.Provider;

const usePlano = () => {
  const s = useS(); const {planos, dur, v} = useContext(Ctx);
  let i = 0; while (i < planos.length - 1 && planos[i + 1].t <= s + 1e-4) i++;
  const p = planos[i]; const fin = planos[i + 1]?.t ?? dur; const e = ENC[p.e];
  const z = e.z * interpolate(s, [p.t, Math.max(fin, p.t + 0.1)], [1, Math.min(1.045, 1 + 0.008 * (fin - p.t) + 0.008)], lim);
  const fx = e.cam === 1 ? 40 : 48.5; const fy = 31;
  const mx = Math.min(fx, 100 - fx); void mx;
  // el desplazamiento nunca deja ver el borde
  const tx = Math.max(-(z - 1) * (100 - fx), Math.min((z - 1) * fx, e.dx ?? 0)); const ty = Math.max(-(z - 1) * (100 - fy), Math.min((z - 1) * fy, e.dy ?? 0));
  return {s, e, v, st: {transformOrigin: `${fx}% ${fy}%`, transform: `translate(${tx}%, ${ty}%) scale(${z})`} as React.CSSProperties};
};
export const Persona: React.FC = () => {
  const {s, e, v, st} = usePlano(); const {escenas} = useContext(Ctx);
  if (escenas.some(([a, b]) => s >= a + 0.3 && s < b - 0.05)) return null;
  let b = 0; for (const [a, z] of escenas) {b = Math.max(b, pr(s, a - 0.15, a, (x) => x) * (s < a + 0.3 ? 1 : 0), (s >= z - 0.05 && s < z + 0.2) ? 1 - lin(s, z, z + 0.2) : 0);}
  return <AbsoluteFill style={{background: "#000", overflow: "hidden", filter: b > 0.01 ? `blur(${b * 16}px) brightness(${1 + b * 0.25})` : undefined}}>
    <AbsoluteFill style={st}>
      <OffthreadVideo muted src={staticFile(`base_${v}_c${e.cam}.mp4`)} style={{width: "100%", height: "100%"}} /></AbsoluteFill>
  </AbsoluteFill>;
};
/** persona recortada (secuencia de cuadros con transparencia), para que el texto quede detrás */
export const Recorte: React.FC<{t: number; fin: number; id: string}> = ({t, fin, id}) => {
  const {s, st} = usePlano(); const f = Math.max(Math.ceil(t * 25 - 1e-3), Math.floor(s * 25 + 1e-3));
  if (s < t - 1e-4 || s >= fin - 1e-4) return null;
  return <AbsoluteFill style={{overflow: "hidden"}}><AbsoluteFill style={st}><Img src={staticFile(`matte/${id}/${String(f).padStart(5, "0")}.webp`)} style={{width: "100%", height: "100%"}} /></AbsoluteFill></AbsoluteFill>;
};

/* ---------- textos ---------- */
export type P = {t: number; x: string; c?: string};
export const Palabras: React.FC<{ps: P[]; tam: number; peso?: number; color?: string; align?: any; sombra?: boolean}> = ({ps, tam, peso = 800, color = "#fff", align = "center", sombra}) => {
  const s = useS();
  return <div style={{fontFamily: FUENTE, fontSize: tam, fontWeight: peso, color, letterSpacing: "-0.035em", lineHeight: 1.04, textAlign: align, textShadow: sombra ? "0 6px 30px rgba(0,0,0,.65), 0 2px 6px rgba(0,0,0,.5)" : undefined}}>
    {ps.map((w, i) => {const k = pr(s, w.t, w.t + 0.3); return <span key={i} style={{display: "inline-block", marginRight: i < ps.length - 1 ? "0.24em" : 0, color: w.c, opacity: k, filter: k < 0.99 ? `blur(${(1 - k) * 8}px)` : undefined, transform: `translateY(${(1 - k) * 16}px)`}}>{w.x}</span>;})}
  </div>;
};
const salida = (s: number, fin: number) => 1 - pr(s, fin - 0.18, fin, (x) => x);
/** dos renglones abajo, sobre degradé negro */
export const Pecho: React.FC<{t: number; fin: number; a?: P[]; b: P[]; tam?: number}> = ({t, fin, a, b, tam = 128}) => {
  const s = useS(); if (s < t || s >= fin) return null; const o = salida(s, fin);
  return <AbsoluteFill style={{opacity: o}}>
    <AbsoluteFill style={{background: "linear-gradient(to top, rgba(0,0,0,.92) 0%, rgba(0,0,0,.62) 22%, rgba(0,0,0,0) 48%)", opacity: pr(s, t, t + 0.3)}} />
    <div style={{position: "absolute", left: 90, right: 90, bottom: 78}}>{a ? <Palabras ps={a} tam={56} peso={600} color="#F2EDE4" sombra /> : null}<Palabras ps={b} tam={tam} sombra /></div>
  </AbsoluteFill>;
};
/** dos renglones al costado de la persona */
export const Lado: React.FC<{t: number; fin: number; lado: "izq" | "der"; a?: P[]; b: P[]; tam?: number; y?: number; children?: React.ReactNode}> = ({t, fin, lado, a, b, tam = 124, y = 330, children}) => {
  const s = useS(); if (s < t || s >= fin) return null;
  return <AbsoluteFill style={{opacity: salida(s, fin)}}>
    <AbsoluteFill style={{background: `linear-gradient(to ${lado === "izq" ? "right" : "left"}, rgba(5,5,6,.88) 0%, rgba(5,5,6,.6) 34%, rgba(5,5,6,0) 58%)`, opacity: pr(s, t, t + 0.35)}} />
    <div style={{position: "absolute", top: y, width: 880, [lado === "izq" ? "left" : "right"]: 100}}>
      {a ? <Palabras ps={a} tam={58} peso={600} color="#F2EDE4" align={lado === "izq" ? "left" : "right"} sombra /> : null}
      <div style={{height: 8}} /><Palabras ps={b} tam={tam} align={lado === "izq" ? "left" : "right"} sombra />{children}
    </div></AbsoluteFill>;
};
/** texto gigante detrás de la persona: va entre Persona y Recorte */
export const Detras: React.FC<{t: number; fin: number; id: string; x: string | [string, string]; hueco?: number; tam?: number; top?: number; color?: string}> = ({t, fin, id, x, hueco = 175, tam = 300, top = 120, color = "#fff"}) => {
  const s = useS(); if (s < t || s >= fin) return null; const k = pr(s, t, t + 0.45);
  return <><AbsoluteFill style={{background: "rgba(0,0,0,.38)", opacity: k * salida(s, fin)}} />
    <div style={{position: "absolute", top, left: 0, right: 0, textAlign: "center", fontFamily: FUENTE, fontWeight: 900, fontSize: tam, letterSpacing: "-0.05em", lineHeight: 1, color, whiteSpace: "nowrap", opacity: k * salida(s, fin), filter: k < 0.99 ? `blur(${(1 - k) * 18}px)` : undefined, transform: `scale(${1.12 - 0.12 * k + 0.012 * (s - t)})`, textShadow: "0 0 60px rgba(255,255,255,.35), 0 0 140px rgba(242,106,27,.45)"}}>{typeof x === "string" ? x : <><div style={{position: "absolute", right: 960 + hueco}}>{x[0]}</div><div style={{position: "absolute", left: 960 + hueco}}>{x[1]}</div></>}</div>
    <Recorte t={t} fin={fin} id={id} /></>;
};

/* ---------- escenas ---------- */
export const Escena: React.FC<{t: number; fin: number; fondo?: "claro" | "negro"; entra?: "blur" | "sube" | "seco"; sale?: "blur" | "sube" | "seco"; quieta?: boolean; children: React.ReactNode}> = ({t, fin, fondo = "claro", entra = "blur", sale = "blur", quieta, children}) => {
  const s = useS(); const {escenas} = useContext(Ctx); const sube = sale === "sube"; const COLA = sube ? 0 : 0.3;
  if (s < t || s >= fin + COLA) return null;
  // si otra escena arranca donde termina esta, queda debajo mientras la nueva aparece; si no, se disuelve sobre la persona
  const sigue = escenas.some(([a]) => Math.abs(a - fin) < 0.1);
  const e = pr(s, t, t + (entra === "sube" ? 0.6 : 0.45)); const o = sube ? pr(s, fin - 0.45, fin, Easing.in(Easing.cubic)) : pr(s, fin - 0.06, fin + COLA, Easing.inOut(Easing.quad));
  const bl = (entra === "blur" ? (1 - e) * 12 : 0) + (sube ? 0 : o * 12);
  const y = (entra === "sube" ? (1 - e) * 100 : 0) - (sube ? o * 100 : 0);
  return <AbsoluteFill style={{transform: `translateY(${y}%)`, opacity: (entra === "blur" ? pr(s, t, t + 0.26, Easing.inOut(Easing.quad)) : 1) * (sube || sigue ? 1 : 1 - o), background: fondo === "claro" ? "radial-gradient(circle at 50% 44%, #f7f6f4 0%, #e9e7e4 52%, #b3afaa 100%)" : "radial-gradient(circle at 50% 46%, #2a1409 0%, #0d0705 55%, #050404 100%)"}}>
    <AbsoluteFill style={{filter: bl > 0.1 ? `blur(${bl}px)` : undefined, transform: `scale(${(quieta ? 1 : interpolate(s, [t, fin], [1, 1.045])) + (entra === "blur" ? (1 - e) * 0.08 : 0)})`, alignItems: "center", justifyContent: "center", fontFamily: FUENTE}}>{children}</AbsoluteFill>
  </AbsoluteFill>;
};
export const Pop: React.FC<{t: number; d?: number; y?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({t, d = 0.5, y = 26, style, children}) => {
  const s = useS(); const k = pr(s, t, t + d);
  return <div style={{...style, opacity: Math.min(1, k * 1.4), transform: `translateY(${(1 - k) * y}px) scale(${0.85 + 0.15 * pr(s, t, t + d * 1.25, rebote)}) ${style?.transform ?? ""}`, filter: k < 0.98 ? `blur(${(1 - k) * 8}px)` : undefined}}>{children}</div>;
};
export const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
export const Contador: React.FC<{t: number; desde?: number; hasta: number; dur?: number; pre?: string; suf?: string; tam?: number; color?: string; grad?: boolean; dec?: number}> = ({t, desde = 0, hasta, dur = 1.3, pre = "", suf = "", tam = 190, color = C.tinta, grad, dec}) => {
  const s = useS(); const v = desde + (hasta - desde) * pr(s, t, t + dur);
  return <div style={{fontFamily: FUENTE, fontVariantNumeric: "tabular-nums", fontWeight: 800, letterSpacing: "-0.045em", fontSize: tam, lineHeight: 1.05, whiteSpace: "nowrap", color, ...(grad ? {background: `linear-gradient(180deg, ${C.nar2} 10%, ${C.nar} 80%)`, WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent"} : {})}}>{pre}{dec ? v.toFixed(dec).replace(".", ",") : fmt(v)}{suf}</div>;
};
/** la frase cae desde seis veces su tamaño */
export const Golpe: React.FC<{t: number; children: React.ReactNode}> = ({t, children}) => {const s = useS(); const k = pr(s, t, t + 0.7); return <div style={{transform: `scale(${1 + (1 - k) * 5})`, filter: k < 0.98 ? `blur(${(1 - k) * 10}px)` : undefined, opacity: pr(s, t, t + 0.12), whiteSpace: "nowrap"}}>{children}</div>;};
export const Barras: React.FC<{t: number; vs: number[]; alto?: number; ancho?: number; et?: string[]}> = ({t, vs, alto = 400, ancho = 130, et}) => {
  const s = useS(); const mx = Math.max(...vs);
  return <div style={{display: "flex", gap: 34, alignItems: "flex-end"}}>{vs.map((v, i) => <div key={i} style={{textAlign: "center"}}><div style={{width: ancho, height: alto, borderRadius: 26, background: "rgba(0,0,0,.06)", display: "flex", alignItems: "flex-end"}}>
    <div style={{width: "100%", height: `${(v / mx) * 100 * pr(s, t + i * 0.16, t + i * 0.16 + 0.7)}%`, borderRadius: 26, background: `linear-gradient(${C.nar2}, ${C.nar})`, boxShadow: "0 14px 34px rgba(242,106,27,.3)"}} /></div>{et ? <div style={{marginTop: 14, fontSize: 30, fontWeight: 600, color: C.gris}}>{et[i]}</div> : null}</div>)}</div>;
};
export const Tarjeta: React.FC<{oscura?: boolean; style?: React.CSSProperties; children: React.ReactNode}> = ({oscura, style, children}) => <div style={{background: oscura ? "#17120f" : "#fff", color: oscura ? "#fff" : C.tinta, borderRadius: 34, boxShadow: "0 36px 80px rgba(40,20,5,.2), 0 4px 14px rgba(40,20,5,.08)", padding: "38px 46px", ...style}}>{children}</div>;
export const Titulo: React.FC<{t: number; a?: string; b: string; tam?: number; claro?: boolean}> = ({t, a, b, tam = 88, claro}) => <Pop t={t} style={{textAlign: "center"}}>{a ? <div style={{fontSize: 44, fontWeight: 600, color: claro ? "#CFC6BC" : C.gris, letterSpacing: "-0.02em"}}>{a}</div> : null}<div style={{fontSize: tam, fontWeight: 800, letterSpacing: "-0.04em", lineHeight: 1.05, color: claro ? "#fff" : C.tinta}}>{b}</div></Pop>;
export const Icono: React.FC<{I: any; tam?: number; color?: string; fondo?: string}> = ({I, tam = 120, color = "#fff", fondo}) => <div style={{width: tam, height: tam, borderRadius: tam * 0.28, background: fondo ?? `linear-gradient(160deg, ${C.nar2}, ${C.nar})`, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: fondo ? undefined : "0 16px 36px rgba(242,106,27,.35)", flexShrink: 0}}><I size={tam * 0.52} color={color} strokeWidth={2} /></div>;

/* ---------- pantallas del producto ---------- */
export const Clip: React.FC<{src: string; en: number; dur: number; vel?: number}> = ({src, en, dur, vel = 1}) => {
  const {fps} = useVideoConfig(); const s = useS(); const t0 = Math.round(en * fps); const n = Math.max(1, Math.floor((dur / vel) * fps) - 2);
  // al terminar queda en el último cuadro
  const frozen = s * fps >= t0 + n;
  return <Sequence from={frozen ? 0 : t0} layout="none"><Video1 src={src} frame={frozen ? Math.floor(dur * fps) - 3 : undefined} vel={vel} /></Sequence>;
};
const Video1: React.FC<{src: string; frame?: number; vel: number}> = ({src, frame, vel}) => frame !== undefined ? <Congelado src={src} frame={frame} /> : <OffthreadVideo muted playbackRate={vel} src={staticFile(`ui/${src}.mp4`)} style={{width: "100%", display: "block"}} />;
const Congelado: React.FC<{src: string; frame: number}> = ({src, frame}) => {const f = useCurrentFrame(); return <Sequence from={f - frame} layout="none"><OffthreadVideo muted src={staticFile(`ui/${src}.mp4`)} style={{width: "100%", display: "block"}} /></Sequence>;};
/** pantalla en marco naranja, con giro 3D al entrar */
export const Pantalla: React.FC<{t: number; w: number; giro?: number; et?: string; children: React.ReactNode}> = ({t, w, giro = 14, et, children}) => {
  const s = useS(); const k = pr(s, t, t + 0.75); const g = giro * (1 - k) * 2.2 + Math.sign(giro) * 3 * (1 - lin(s, t, t + 5));
  return <div style={{perspective: 1800, position: "relative"}}><div style={{width: w, transform: `translateY(${(1 - k) * 70}px) rotateY(${g}deg) rotateX(${(1 - k) * 10}deg) scale(${0.86 + 0.14 * k})`, opacity: Math.min(1, k * 1.6), borderRadius: 34, border: `10px solid ${C.nar}`, overflow: "hidden", background: C.negro, boxShadow: "0 50px 100px rgba(60,25,5,.35)", position: "relative"}}>{children}</div>
    {et ? <div style={{position: "absolute", left: "50%", bottom: -34, transform: "translateX(-50%)", whiteSpace: "nowrap", background: C.nar, color: "#fff", fontWeight: 700, fontSize: 38, padding: "12px 34px", borderRadius: 999, opacity: k}}>{et}</div> : null}</div>;
};
/** carrusel en profundidad */
export const Carrusel: React.FC<{tiempos: number[]; pantallas: React.ReactNode[]; w?: number; h?: number}> = ({tiempos, pantallas, w = 1120, h = 600}) => {
  const s = useS(); const pos = tiempos.slice(1).reduce((a, t) => a + pr(s, t - 0.15, t + 0.7, medio), 0);
  return <div style={{position: "relative", width: w, height: h, perspective: 1600}}>{pantallas.map((x, i) => {const d = i - pos, a = Math.abs(d), sg = Math.sign(d); const X = sg * Math.min(a, 1) * 560 + sg * Math.max(0, a - 1) * 160;
    return <div key={i} style={{position: "absolute", inset: 0, zIndex: 100 - Math.round(a * 10), opacity: interpolate(a, [2.4, 3.2], [1, 0], lim), transform: `translateX(${X}px) translateZ(${-Math.min(a, 3) * 420}px) rotateY(${-Math.max(-1, Math.min(1, d)) * 48}deg)`, border: `9px solid ${C.nar}`, borderRadius: 34, overflow: "hidden", background: C.negro, boxShadow: "0 40px 80px rgba(60,25,5,.3)", display: "flex", alignItems: "center", justifyContent: "center"}}>{x}</div>;})}</div>;
};
/** tarjetas que entran una por una abajo, sobre la persona */
export const Fila: React.FC<{t: number; fin: number; items: {t: number; I: any; x: string; mal?: boolean}[]; ancho?: number}> = ({t, fin, items, ancho = 400}) => {
  const s = useS(); if (s < t || s >= fin) return null; const o = salida(s, fin);
  return <AbsoluteFill style={{opacity: o, fontFamily: FUENTE}}><AbsoluteFill style={{background: "linear-gradient(to top, rgba(0,0,0,.9) 0%, rgba(0,0,0,.5) 26%, rgba(0,0,0,0) 48%)", opacity: pr(s, t, t + 0.3)}} />
    <div style={{position: "absolute", left: 0, right: 0, bottom: 84, display: "flex", justifyContent: "center", gap: 28}}>{items.map((it, i) => <Pop key={i} t={it.t}><div style={{width: ancho, background: "#fff", borderRadius: 30, padding: "26px 24px", display: "flex", alignItems: "center", gap: 20, boxShadow: "0 24px 60px rgba(0,0,0,.45)"}}><Icono I={it.I} tam={78} fondo={it.mal ? C.rojo : undefined} /><div style={{fontSize: 38, fontWeight: 750 as any, letterSpacing: "-0.03em", lineHeight: 1.08, color: C.tinta}}>{it.x}</div></div></Pop>)}</div></AbsoluteFill>;
};
/** destello claro, para cerrar un bloque */
export const Destello: React.FC<{t: number}> = ({t}) => {const s = useS(); if (s < t - 0.12 || s > t + 0.3) return null; return <AbsoluteFill style={{background: "radial-gradient(circle at 60% 40%, #fff6e0, #ffb36b 70%)", opacity: s < t ? lin(s, t - 0.12, t) * 0.85 : 0.85 * (1 - lin(s, t, t + 0.25)), mixBlendMode: "screen"}} />;};
/** esfera de vidrio: la escena se encierra en un círculo, se achica y cae */
export const Esfera: React.FC<{t: number; children: React.ReactNode}> = ({t, children}) => {
  const s = useS(); if (s < t) return <>{children}</>; if (s > t + 0.62) return null; const k = pr(s, t, t + 0.3, Easing.inOut(Easing.cubic)); const c = pr(s, t + 0.28, t + 0.6, Easing.in(Easing.quad)); const r = interpolate(k, [0, 1], [1110, 250]);
  return <AbsoluteFill style={{transform: `translateY(${c * 850}px)`}}><AbsoluteFill style={{clipPath: `circle(${r}px at 50% 50%)`}}><AbsoluteFill style={{transform: `scale(${1 - 0.45 * k})`}}>{children}</AbsoluteFill></AbsoluteFill>
    <div style={{position: "absolute", left: 960 - r, top: 540 - r, width: r * 2, height: r * 2, borderRadius: "50%", opacity: k, boxShadow: "inset 0 0 70px rgba(255,255,255,.9), inset 30px 40px 90px rgba(255,255,255,.55), inset -30px -40px 90px rgba(80,30,0,.35), 0 40px 90px rgba(0,0,0,.4)"}} /></AbsoluteFill>;
};

/** arma los cambios de encuadre: aprovecha los cortes de voz y nunca deja un plano fijo mucho tiempo */
export const armarPlanos = (cortes: number[], words: [string, number, number][], dur: number, fijos: {t: number; fin: number; e: string}[], escenas: [number, number][]): Plano[] => {
  const ciclo = ["B", "C", "D", "A"]; let c = 0; const out: Plano[] = [];
  const sig = (prev?: string) => {let e = ciclo[c++ % 4]; if (prev && ENC[prev].cam === ENC[e].cam && Math.abs(ENC[prev].z - ENC[e].z) < 0.2) e = ciclo[c++ % 4]; return e;};
  const cand = new Set<number>(cortes); words.forEach((w, i) => {if (i && (/[.,?]$/.test(words[i - 1][0]) || w[1] - words[i - 1][2] > 0.14)) cand.add(Math.round(w[1] * 25) / 25);});
  const L = [...cand].sort((a, b) => a - b); const cs = new Set(cortes);
  out.push({t: 0, e: sig()}); let u = 0;
  for (const t of L) {
    const f = fijos.find((x) => t >= x.t - 0.01 && t < x.fin - 0.01); if (f) {u = f.fin; continue;}
    if (t <= 0 || escenas.some(([a, b]) => t > a && t < b)) continue;
    const prox = fijos.find((x) => x.t > t && x.t - t < 0.9); if (prox) continue;
    if ((cs.has(t) && t - u >= 1.5) || t - u >= 3.8) {out.push({t, e: sig(out[out.length - 1].e)}); u = t;}
  }
  let r = out.filter((p) => !fijos.some((f) => p.t >= f.t - 0.01 && p.t < f.fin - 0.01));
  for (const f of fijos) {r.push({t: f.t, e: f.e}); if (!r.some((p) => Math.abs(p.t - f.fin) < 0.3) && !fijos.some((g) => Math.abs(g.t - f.fin) < 0.05)) r.push({t: f.fin, e: ENC[f.e].cam === 1 ? "C" : "D"});}
  return r.sort((a, b) => a.t - b.t);
};

/* ---------- grabaciones reales del campus ---------- */
/** encuadre sobre la grabación de 2520x1530: borde izquierdo, borde superior y ancho; el alto sale de la proporción del marco */
/** señal sobre la grabación, en píxeles de la grabación: `linea` = subrayado; `caja` = recuadro y el resto oscurecido */
export type Marca = {t: number; fin: number; tipo: "linea" | "caja"; x: number; y: number; w: number; h?: number; r?: number; et?: string; luz?: boolean};
const Linea: React.FC<Marca & {z: number}> = ({t, fin, x, y, w, z}) => {const s = useS(); if (s < t || s >= fin + 0.25) return null; const e = pr(s, t, t + 0.6, Easing.bezier(0.45, 0, 0.15, 1));
  return <div style={{position: "absolute", left: x, top: y, width: w * e, height: 7 / z, borderRadius: 9, background: C.nar2, boxShadow: `0 0 ${16 / z}px rgba(255,138,60,.8)`, opacity: 1 - lin(s, fin, fin + 0.25)}} />;};
const Pastilla: React.FC<Marca & {z: number}> = ({t, fin, x, y, w, h = 0, r = 26, z}) => {const s = useS(); if (s < t || s >= fin + 0.3) return null; const e = pr(s, t, t + 0.45); const g = (1 - e) * 16;
  return <div style={{position: "absolute", left: x - g, top: y - g, width: w + 2 * g, height: h + 2 * g, borderRadius: r + g, boxSizing: "border-box", border: `${6 / z}px solid ${C.nar2}`, boxShadow: `0 0 ${34 / z}px rgba(255,138,60,.7)`, opacity: e}} />;};
/** un solo recuadro que se desliza de una parte a la otra */
const Foco: React.FC<{ms: Marca[]; z: number}> = ({ms, z}) => {
  const s = useS(); if (!ms.length || s < ms[0].t) return null; const D = 0.44;
  let g = {x: ms[0].x, y: ms[0].y, w: ms[0].w, h: ms[0].h ?? 0, r: ms[0].r ?? 26}; let o = pr(s, ms[0].t, ms[0].t + 0.35, medio) * (1 - pr(s, ms[0].fin, ms[0].fin + 0.35, medio));
  for (let i = 1; i < ms.length; i++) {const m = ms[i], p = ms[i - 1]; if (s < m.t - 0.2) break; const junto = m.t - p.fin < 0.3; const k = junto ? pr(s, m.t - 0.2, m.t - 0.2 + D, medio) : 1; const b = {x: m.x, y: m.y, w: m.w, h: m.h ?? 0, r: m.r ?? 26};
    g = Object.fromEntries(Object.keys(g).map((q) => [q, (g as any)[q] + ((b as any)[q] - (g as any)[q]) * k])) as typeof g; o = (junto ? 1 : pr(s, m.t - 0.2, m.t + 0.25, medio)) * (1 - pr(s, m.fin, m.fin + 0.35, medio)); if (junto && s < m.fin) o = 1;}
  // entre dos marcas seguidas la luz no se apaga
  for (let i = 1; i < ms.length; i++) if (ms[i].t - ms[i - 1].fin < 0.3 && s >= ms[i - 1].fin - 0.01 && s < ms[i].t) o = 1;
  return <><div style={{position: "absolute", left: g.x, top: g.y, width: g.w, height: g.h, borderRadius: g.r, boxSizing: "border-box", border: `${6 / z}px solid ${C.nar2}`, boxShadow: `0 0 ${34 / z}px rgba(255,138,60,.7), 0 0 0 5000px rgba(5,3,2,.46)`, opacity: o}} />
    {ms.map((m, i) => {if (!m.et) return null; const e = pr(s, m.t, m.t + 0.45); const f = 1 - pr(s, m.fin - 0.15, m.fin + 0.1, medio); if (e * f < 0.01) return null; return <div key={i} style={{position: "absolute", left: g.x + g.w / 2, top: g.y - 14 / z, transform: `translate(-50%, -100%) translateY(${(1 - e) * 24}px)`, whiteSpace: "nowrap", background: C.nar, color: "#fff", fontWeight: 750 as any, letterSpacing: "-0.02em", fontSize: 46 / z, lineHeight: 1, padding: `${15 / z}px ${30 / z}px`, borderRadius: 99, opacity: e * f}}>{m.et}</div>;})}</>;
};
/** continuación de la página debajo de la grabación (sale de la misma grabación, ya bajada) */
export type Pie = {src: string; y: number};
export type Enq = {t: number; x: number; y: number; w: number; d?: number};
const DURC: Record<string, number> = {"fr-road": 112, "fr-ag": 154, "fr-gen": 154, "fr-res": 86, "fr-lista": 124, "fr-mapa": 164, "fr-mapa2": 174, "fr-busca": 149, "ad-radar": 100, "gai-pregunta": 1200};
export const Camara: React.FC<{src: string; en: number; ini?: number; vel?: number; w: number; h: number; enq: Enq[]; marcas?: Marca[]; pie?: Pie}> = ({src, en, ini = 0, vel = 1, w, h, enq, marcas = [], pie}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const s = f / fps; const io = Easing.bezier(0.5, 0, 0.12, 1);
  let [x, y, a] = [enq[0].x, enq[0].y, enq[0].w];
  for (const e of enq.slice(1)) {const k = pr(s, e.t, e.t + (e.d ?? 0.6), io); x += (e.x - x) * k; y += (e.y - y) * k; a += (e.w - a) * k;}
  const z = w / a; const cuadro = Math.max(0, Math.min((DURC[src] - 2) / 25 * fps, Math.round((ini + (s - en) * vel) * fps)));
  return <div style={{position: "relative", width: w, height: h, overflow: "hidden", background: C.negro}}><div style={{position: "absolute", left: 0, top: 0, width: 2520, height: 1530, transformOrigin: "0 0", transform: `scale(${z}) translate(${-x}px, ${-y}px)`}}>
    <Sequence from={f - cuadro} layout="none"><OffthreadVideo muted src={staticFile(`campus/${src}.mp4`)} style={{width: 2520, height: 1530, display: "block"}} /></Sequence>
    {pie ? <Img src={staticFile(`campus/${pie.src}.png`)} style={{position: "absolute", left: 0, top: pie.y, width: 2520}} /> : null}
    <Foco ms={marcas.filter((m) => m.tipo === "caja" && m.luz !== false)} z={z} />{marcas.map((m, i) => m.tipo === "linea" ? <Linea key={i} {...m} z={z} /> : m.luz === false ? <Pastilla key={i} {...m} z={z} /> : null)}
  </div></div>;
};
/** vista previa en bucle, ya recortada */
export const Clip50: React.FC<{src: string; en: number; w: number; h: number}> = ({src, en, w, h}) => {const f = useCurrentFrame(); const {fps} = useVideoConfig(); const c = Math.max(0, Math.min(5.8 * fps, Math.round(f - en * fps))); return <Sequence from={f - c} layout="none"><OffthreadVideo muted src={staticFile(`campus/${src}.mp4`)} style={{width: w, height: h, display: "block"}} /></Sequence>;};
