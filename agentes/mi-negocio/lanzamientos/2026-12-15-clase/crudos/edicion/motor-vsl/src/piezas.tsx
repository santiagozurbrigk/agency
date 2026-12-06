import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, GRIS, NARANJA, NARANJA_SUAVE, TINTA, TIPO} from './fondo';
import {Icono} from './escenas';

// Medido sobre dieciséis entradas de la referencia, cuadro a cuadro: tardan
// entre 0,5 y 0,8 s en asentarse, con 0,65 de mediana. Las mías duraban 0,2 y
// por eso se leían como un parpadeo en vez de un movimiento.
const CURVA = {damping: 15, mass: 1.1, stiffness: 95};

export const asoma = (f: number, fps: number, retraso = 0) =>
  spring({frame: f - retraso, fps, config: CURVA});

/** Lo mismo pero por segundos absolutos del cortado. */
export const entra = (t: number, desde: number, fps: number) =>
  spring({frame: (t - desde) * fps, fps, config: CURVA});

/** Avance de 0 a 1 a lo largo de los segundos que dure el dibujo. */
export const avance = (t: number, desde: number, dur: number) =>
  Math.max(0, Math.min(1, (t - desde) / Math.max(0.01, dur)));

/** Curvas de velocidad. Todo lineal se siente mecánico, así que cada dibujo
 *  lleva la suya: el anillo frena al final, las barras pasan de largo y vuelven,
 *  la red arranca despacio y acelera, la semana hace las dos cosas. */
export const curvas: Record<string, (p: number) => number> = {
  lineal: (p) => p,
  salida: (p) => 1 - Math.pow(1 - p, 3),
  entrada: (p) => p * p * p,
  ambas: (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
  rebote: (p) => {
    const c = 1.70158;
    return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2);
  },
  latigo: (p) => {
    // arranca fuerte y se va frenando de a poco
    return 1 - Math.pow(1 - p, 5);
  },
};

/** Qué curva usa cada dibujo. */
export const CURVA_DE: Record<string, string> = {
  anillo: 'salida',
  barras: 'rebote',
  semana: 'ambas',
  red: 'entrada',
  abanico: 'latigo',
  flujo: 'salida',
  marcas: 'rebote',
  cifraGrande: 'salida',
  // el tramo largo
  caida: 'ambas',        // el trazo se dibuja parejo y frena al final
  contraste: 'salida',
  bola: 'salida',        // los bloques se apilan y asientan
  piso: 'rebote',
  paralelo: 'salida',
  trio: 'rebote',
  fecha: 'rebote',
  salto: 'rebote',
  rueda: 'ambas',        // la vuelta arranca despacio, acelera y frena
  captura: 'salida',
};

/** El número cuenta desde cero hasta su valor, respetando los separadores. */
export const Contador: React.FC<{valor: string; p: number}> = ({valor, p}) => {
  const m = valor.match(/[\d.,]+/);
  if (!m || p >= 1) return <>{valor}</>;
  const crudo = m[0];
  const sep = crudo.includes('.') ? '.' : crudo.includes(',') ? ',' : '';
  const n = parseInt(crudo.replace(/[.,]/g, ''), 10);
  let txt = String(Math.round(n * p));
  if (sep) txt = txt.replace(/\B(?=(\d{3})+(?!\d))/g, sep);
  return <>{valor.slice(0, m.index) + txt + valor.slice((m.index ?? 0) + crudo.length)}</>;
};

export const tinta = (fondo: Fondo | 'sobre') =>
  fondo === 'claro' ? TINTA : '#ffffff';
export const tintaSuave = (fondo: Fondo | 'sobre') =>
  fondo === 'claro' ? GRIS : 'rgba(255,255,255,.66)';
// Encima de Manu el acento NO puede ser naranja: el fondo del set ya es naranja
// y no se lee. Ahí va blanco, como hace la referencia.
export const acento = (fondo: Fondo | 'sobre') =>
  fondo === 'sobre' ? '#ffffff' : fondo === 'claro' ? NARANJA : NARANJA_SUAVE;

export type Titular = {
  antes?: string; clave: string; despues?: string; bajada?: string;
  /** segundo del cortado en que entra cada parte; si falta, entran escalonadas */
  tAntes?: number; tClave?: number; tDespues?: number; tBajada?: number;
};

/** El titular: tres a seis palabras, la clave en mayúsculas y en naranja.
 *  No es la oración de Manu: es la idea condensada, como hace la referencia. */
export const Titulo: React.FC<{
  t: Titular;
  fondo: Fondo | 'sobre';
  tam?: number;
  alinear?: 'center' | 'left';
  /** segundo actual del cortado, para encender cada parte a su tiempo */
  ahora?: number;
  fps?: number;
}> = ({t, fondo, tam = 56, alinear = 'center', ahora, fps = 30}) => {
  const paso = (momento?: number, orden = 0) => {
    if (ahora === undefined) return 1;
    const d = momento ?? (t.tClave ?? 0) + orden * 0.16;
    return entra(ahora, d, fps);
  };
  const vestir = (a: number, dy: number) => ({
    opacity: Math.min(1, a),
    transform: `translateY(${(1 - Math.min(1, a)) * dy * 3.4}px) scale(${0.88 + 0.12 * Math.min(1, a)})`,
  });
  return (
  <div style={{fontFamily: TIPO, textAlign: alinear, maxWidth: 1000}}>
    {t.antes ? (
      <div style={{fontSize: Math.max(16, tam * 0.42), fontWeight: 500, color: tintaSuave(fondo),
                   marginBottom: 6, ...vestir(paso(t.tAntes, -1), 12)}}>
        {t.antes}
      </div>
    ) : null}
    {t.clave ? (
    <div
      style={{
        fontSize: tam,
        fontWeight: 800,
        letterSpacing: '-0.02em',
        lineHeight: 1.05,
        color: acento(fondo),
        textTransform: 'uppercase',
        ...vestir(paso(t.tClave, 0), 18),
      }}
    >
      {t.clave}
    </div>
    ) : null}
    {t.despues ? (
      <div style={{fontSize: tam * 0.46, fontWeight: 700, color: tinta(fondo), marginTop: 4,
                   ...vestir(paso(t.tDespues, 1), 12)}}>
        {t.despues}
      </div>
    ) : null}
    {t.bajada ? (
      <div style={{fontSize: Math.max(16, tam * 0.33), fontWeight: 500, color: tintaSuave(fondo),
                   marginTop: 10, ...vestir(paso(t.tBajada, 2), 10)}}>
        {t.bajada}
      </div>
    ) : null}
  </div>
  );
};

/** Tarjeta blanca con ícono y número, como las que la referencia va apilando
 *  sobre la persona. */
export const TarjetaNum: React.FC<{
  n?: number;
  icono: string;
  titulo: string;
  bajada?: string;
  ap: number;
  chica?: boolean;
  /** cruza el ícono con una diagonal, como los «sin» de la referencia */
  tachado?: boolean;
}> = ({n, icono, titulo, bajada, ap, chica, tachado}) => {
  const w = chica ? 196 : 248;
  return (
    <div
      style={{
        position: 'relative',
        opacity: ap,
        transform: `translateY(${interpolate(ap, [0, 1], [58, 0])}px) scale(${interpolate(ap, [0, 1], [0.82, 1])})`,
      }}
    >
      {n ? (
        <div
          style={{
            position: 'absolute',
            left: -10,
            top: -10,
            width: 26,
            height: 26,
            borderRadius: 13,
            background: NARANJA,
            color: '#fff',
            fontFamily: TIPO,
            fontSize: 14,
            fontWeight: 700,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 2,
            boxShadow: '0 3px 10px rgba(0,0,0,.25)',
          }}
        >
          {n}
        </div>
      ) : null}
      <div
        style={{
          width: w,
          borderRadius: 16,
          background: '#fff',
          boxShadow: '0 16px 40px rgba(70,30,10,.28)',
          padding: '18px 14px 14px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 8,
        }}
      >
        <div style={{position: 'relative', lineHeight: 0}}>
          <Icono nombre={icono} color={NARANJA} tam={chica ? 54 : 66} />
          {tachado ? (
            <svg width={chica ? 54 : 66} height={chica ? 54 : 66} viewBox="0 0 24 24"
                 style={{position: 'absolute', left: 0, top: 0}}>
              <path d="M3.5 20.5 20.5 3.5" fill="none" stroke={NARANJA} strokeWidth="1.7"
                    strokeLinecap="round" strokeDasharray={25}
                    strokeDashoffset={25 * (1 - Math.max(0, Math.min(1, (ap - 0.35) / 0.65)))} />
            </svg>
          ) : null}
        </div>
        <div
          style={{
            fontFamily: TIPO,
            fontSize: chica ? 18 : 21,
            fontWeight: 800,
            letterSpacing: '0.01em',
            color: '#15110f',
            textAlign: 'center',
            textTransform: 'uppercase',
            lineHeight: 1.15,
          }}
        >
          {titulo}
        </div>
        {bajada ? (
          <div style={{fontFamily: TIPO, fontSize: 12, fontWeight: 500, color: '#9a928c', textAlign: 'center'}}>
            {bajada}
          </div>
        ) : null}
      </div>
    </div>
  );
};

/** Tarjeta de cifra, la que se va acumulando mientras Manu habla. */
export const TarjetaCifra: React.FC<{cifra: string; bajada?: string; ap: number; cuenta?: number;
  grande?: boolean}> = ({
  cifra,
  bajada,
  ap,
  cuenta,
  grande,
}) => (
  <div
    style={{
      opacity: ap,
      transform: `translateX(${interpolate(ap, [0, 1], [72, 0])}px) scale(${interpolate(ap, [0, 1], [0.84, 1])})`,
      background: 'rgba(255,255,255,.96)',
      borderRadius: grande ? 22 : 14,
      padding: grande ? '28px 52px' : '12px 20px',
      boxShadow: grande ? '0 22px 54px rgba(130,70,40,.2)' : '0 14px 36px rgba(70,30,10,.26)',
      border: grande ? `2px solid rgba(228,102,43,.2)` : 'none',
      fontFamily: TIPO,
      textAlign: grande ? 'center' : 'right',
    }}
  >
    <div style={{fontSize: grande ? 96 : 34, fontWeight: 800, letterSpacing: '-0.04em',
                 lineHeight: 1, color: grande ? NARANJA : '#15110f'}}>
      <Contador valor={cifra} p={cuenta ?? 1} />
    </div>
    {bajada ? (
      <div style={{fontSize: grande ? 22 : 14, fontWeight: grande ? 600 : 500,
                   marginTop: grande ? 10 : 0, color: grande ? GRIS : '#9a928c'}}>{bajada}</div>
    ) : null}
  </div>
);

/** Línea de checklist con tilde naranja, se van marcando una por una. */
export const Checklist: React.FC<{items: {texto: string; ap: number}[]}> = ({items}) => (
  <div style={{display: 'flex', flexDirection: 'column', gap: 16}}>
    {items.map((it, i) => (
      <div key={i} style={{display: 'flex', alignItems: 'flex-start', gap: 12, opacity: it.ap > 0 ? 1 : 0.35}}>
        <svg width="22" height="22" viewBox="0 0 24 24" style={{marginTop: 2, flexShrink: 0}}>
          <circle cx="12" cy="12" r="10" fill="none" stroke={NARANJA} strokeWidth="1.6"
                  strokeDasharray={63} strokeDashoffset={63 * (1 - it.ap)} />
          <path d="M7.5 12.4l3 3 6-6.4" fill="none" stroke={NARANJA} strokeWidth="2"
                strokeLinecap="round" strokeLinejoin="round"
                strokeDasharray={16} strokeDashoffset={16 * (1 - it.ap)} />
        </svg>
        <div style={{fontFamily: TIPO, fontSize: 19, fontWeight: 500, color: '#fff', lineHeight: 1.25}}>
          {it.texto}
        </div>
      </div>
    ))}
  </div>
);

/** Anillo de progreso, el de «88%» de la referencia. */
export const Anillo: React.FC<{valor: string; ap: number; tam?: number; fondo?: Fondo}> = ({valor, ap, tam = 280, fondo = 'oscuro'}) => {
  const r = tam / 2 - 10;
  const c = 2 * Math.PI * r;
  return (
    <div style={{position: 'relative', width: tam, height: tam}}>
      <svg width={tam} height={tam} style={{transform: 'rotate(-90deg)'}}>
        <circle cx={tam / 2} cy={tam / 2} r={r} fill="none"
                stroke={fondo === 'claro' ? 'rgba(21,17,15,.10)' : 'rgba(255,255,255,.12)'} strokeWidth="5" />
        <circle cx={tam / 2} cy={tam / 2} r={r} fill="none" stroke={NARANJA} strokeWidth="5"
                strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c * (1 - ap)} />
      </svg>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: TIPO,
          fontSize: tam * 0.26,
          fontWeight: 800,
          letterSpacing: '-0.03em',
          color: tinta(fondo),
        }}
      >
        <Contador valor={valor} p={ap} />
      </div>
    </div>
  );
};

/** Abanico de creativos: miniaturas que se van sumando, como «cada vez tenés
 *  que inventarte más CREATIVOS» de la referencia. */
export const Abanico: React.FC<{n: number; ap: number}> = ({n, ap}) => (
  <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', height: 150}}>
    {Array.from({length: n}).map((_, i) => {
      const vis = Math.max(0, Math.min(1, ap * n - i));
      const giro = (i - (n - 1) / 2) * 9;
      return (
        <div
          key={i}
          style={{
            width: 104,
            height: 146,
            marginLeft: i ? -16 : 0,
            borderRadius: 10,
            background: '#fff',
            boxShadow: '0 10px 26px rgba(70,30,10,.22)',
            transform: `rotate(${giro}deg) translateY(${interpolate(vis, [0, 1], [84, 0])}px) scale(${interpolate(vis, [0, 1], [0.7, 1])})`,
            opacity: vis,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <svg width="22" height="22" viewBox="0 0 24 24">
            <path d="M9 7.5l8 4.5-8 4.5z" fill={NARANJA} />
          </svg>
        </div>
      );
    })}
  </div>
);

/** Tira de semana que se llena día por día. */
export const Semana: React.FC<{ap: number}> = ({ap}) => {
  const dias = ['L', 'M', 'M', 'J', 'V', 'S', 'D'];
  return (
    <div style={{display: 'flex', gap: 10}}>
      {dias.map((d, i) => {
        const vis = Math.max(0, Math.min(1, ap * dias.length - i));
        return (
          <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
            <div style={{fontFamily: TIPO, fontSize: 13, fontWeight: 600, color: '#9a928c'}}>{d}</div>
            <div
              style={{
                width: 62,
                height: 62,
                borderRadius: 11,
                background: vis > 0.5 ? NARANJA : '#fff',
                boxShadow: '0 8px 20px rgba(70,30,10,.16)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                opacity: interpolate(vis, [0, 0.4], [0.25, 1], {extrapolateRight: 'clamp'}),
                transform: `scale(${interpolate(vis, [0, 1], [0.55, 1])}) translateY(${interpolate(vis, [0, 1], [34, 0])}px)`,
              }}
            >
              <svg width="16" height="16" viewBox="0 0 24 24">
                <path d="M9 7.5l8 4.5-8 4.5z" fill={vis > 0.5 ? '#fff' : NARANJA} />
              </svg>
            </div>
          </div>
        );
      })}
    </div>
  );
};


/** Tres cajas conectadas que se encienden una tras otra: «lo que ya tenés
 *  corriendo». El avance va de 0 a 1 a lo largo de los segundos de la escena. */
export const Flujo: React.FC<{ap: number; fondo?: Fondo}> = ({ap, fondo = 'oscuro'}) => {
  const claro = fondo === 'claro';
  const cajas = ['Tu producto', 'Tus anuncios', 'Tus ventas'];
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 0}}>
      {cajas.map((c, i) => {
        const vis = Math.max(0, Math.min(1, ap * cajas.length - i));
        return (
          <React.Fragment key={i}>
            {i ? (
              <div style={{width: 52, height: 2, background: claro ? '#e0dbd7' : '#2e2b29', position: 'relative'}}>
                <div style={{position: 'absolute', inset: 0, width: `${vis * 100}%`,
                             background: claro ? NARANJA : NARANJA_SUAVE}} />
              </div>
            ) : null}
            <div
              style={{
                minWidth: 164,
                borderRadius: 14,
                padding: '16px 18px',
                background: claro ? '#fff' : '#131313',
                border: `1px solid ${vis > 0.6 ? (claro ? NARANJA : NARANJA_SUAVE) : claro ? '#ece7e3' : '#262524'}`,
                boxShadow: claro ? '0 12px 30px rgba(120,60,30,.12)' : '0 12px 30px rgba(0,0,0,.45)',
                opacity: interpolate(vis, [0, 0.35], [0.3, 1], {extrapolateRight: 'clamp'}),
                transform: `translateY(${interpolate(vis, [0, 1], [46, 0])}px) scale(${interpolate(vis, [0, 1], [0.85, 1])})`,
                fontFamily: TIPO,
                fontSize: 17,
                fontWeight: 650,
                color: claro ? TINTA : '#fff',
                textAlign: 'center',
              }}
            >
              {c}
              <div style={{fontSize: 12, fontWeight: 500, color: claro ? GRIS : '#7d7571', marginTop: 3}}>
                sigue igual
              </div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};


/** La cifra grande del hook: tarjeta blanca, el símbolo separado por una línea
 *  fina, todo en el naranja de marca, y el número contando desde cero. */
export const CifraGrande: React.FC<{simbolo?: string; cifra: string; ap: number; cuenta: number}> = ({
  simbolo, cifra, ap, cuenta,
}) => (
  <div style={{position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    {/* el anillo fino que la referencia dibuja detrás */}
    <svg width={560} height={560} style={{position: 'absolute'}}>
      <circle cx={280} cy={280} r={268} fill="none" stroke={NARANJA} strokeWidth="3"
              strokeDasharray={2 * Math.PI * 268}
              strokeDashoffset={2 * Math.PI * 268 * (1 - Math.max(0, Math.min(1, (ap - 0.1) / 0.9)))}
              opacity={0.55} />
    </svg>
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 26,
        background: '#fff',
        borderRadius: 20,
        padding: '18px 46px',
        boxShadow: '0 20px 54px rgba(130,70,40,.18), 0 2px 8px rgba(0,0,0,.05)',
        transform: `scale(${0.93 + 0.07 * Math.min(1, ap)})`,
        opacity: Math.min(1, ap * 1.4),
        zIndex: 1,
      }}
    >
      {simbolo ? (
        <>
          <span style={{fontFamily: TIPO, fontSize: 80, fontWeight: 700, color: NARANJA}}>{simbolo}</span>
          <div style={{width: 2, height: 88, background: '#e8e3df'}} />
        </>
      ) : null}
      <span style={{fontFamily: TIPO, fontSize: 108, fontWeight: 700, letterSpacing: '-0.035em', color: NARANJA}}>
        <Contador valor={cifra} p={cuenta} />
      </span>
    </div>
  </div>
);

/** Deriva continua: cada elemento flota con su propia fase, muy poco, pero
 *  entre muchos elementos el cuadro deja de estar quieto. */
export const flota = (f: number, i: number, amp = 11, periodo = 70) => ({
  transform: `translate(${Math.sin(f / periodo + i * 1.7) * amp}px, ${
    Math.cos(f / (periodo * 1.3) + i * 2.3) * amp * 0.8}px)`,
});

/** Red de nodos que se dibuja sola, como la de la referencia: las líneas se
 *  trazan, los nodos entran en orden y cada uno queda flotando. */
export const Red: React.FC<{nodos: string[]; ap: number; f: number}> = ({nodos, ap, f}) => {
  const W = 1120, H = 360;
  const pos = nodos.map((_, i) => {
    const col = i % 3, fila = Math.floor(i / 3);
    return {x: 150 + col * 410 + (fila % 2 ? 100 : 0), y: 58 + fila * 122};
  });
  const lineas: [number, number][] = [];
  for (let i = 0; i < nodos.length - 1; i++) {
    lineas.push([i, i + 1]);
    if (i + 3 < nodos.length) lineas.push([i, i + 3]);
  }
  return (
    <div style={{position: 'relative', width: W, height: H}}>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {lineas.map(([a, b], i) => {
          const p = Math.max(0, Math.min(1, ap * lineas.length - i));
          const A = pos[a], B = pos[b];
          const largo = Math.hypot(B.x - A.x, B.y - A.y);
          return (
            <line key={i} x1={A.x} y1={A.y} x2={B.x} y2={B.y}
                  stroke={NARANJA} strokeWidth="1.4" opacity={0.42}
                  strokeDasharray={largo} strokeDashoffset={largo * (1 - p)} />
          );
        })}
      </svg>
      {nodos.map((n, i) => {
        const p = Math.max(0, Math.min(1, ap * nodos.length * 1.15 - i));
        return (
          <div key={i}
               style={{
                 position: 'absolute', left: pos[i].x, top: pos[i].y,
                 transform: `translate(-50%,-50%) scale(${0.45 + 0.55 * p}) translateY(${(1 - p) * 40}px)`,
                 opacity: p,
               }}>
            <div style={{...flota(f, i, 2.6)}}>
              <div style={{
                background: '#fff', borderRadius: 999, padding: '13px 26px',
                boxShadow: '0 8px 22px rgba(130,70,40,.16)',
                fontFamily: TIPO, fontSize: 21, fontWeight: 650, color: TINTA,
                whiteSpace: 'nowrap', border: `1px solid rgba(228,102,43,.22)`,
              }}>
                <span style={{color: NARANJA, marginRight: 7}}>+</span>{n}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Barras que crecen una tras otra, con su cifra arriba. */
export const Barras: React.FC<{datos: {rot: string; valor: number; txt: string}[]; ap: number; f: number}> = ({
  datos, ap, f,
}) => {
  const alto = 310;
  const max = Math.max(...datos.map((d) => d.valor));
  return (
    <div style={{position: 'relative', display: 'flex', alignItems: 'flex-end', gap: 64, height: alto + 70}}>
      <div style={{position: 'absolute', left: -24, right: -24, bottom: 26, height: 1.5,
                   background: 'rgba(21,17,15,.12)'}} />
      {datos.map((d, i) => {
        const p = Math.max(0, Math.min(1, ap * datos.length * 1.2 - i));
        // piso mínimo: con el valor real la primera barra era un hilo de 30 px y
        // encima iba casi del color del fondo, así que no se veía
        const prop = Math.max(0.22, d.valor / max);
        const h = prop * alto * p;
        const ult = i === datos.length - 1;
        return (
          <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8}}>
            <div style={{fontFamily: TIPO, fontSize: 26, fontWeight: 750,
                         color: ult ? NARANJA : TINTA, opacity: p}}>{d.txt}</div>
            <div style={{
              width: 128, height: h, borderRadius: '12px 12px 4px 4px',
              background: ult ? NARANJA : 'rgba(228,102,43,.16)',
              border: ult ? 'none' : `1.5px solid rgba(228,102,43,.42)`,
              boxShadow: ult ? '0 10px 26px rgba(228,102,43,.3)' : 'none',
              ...flota(f, i, 1.6, 120),
            }} />
            <div style={{fontFamily: TIPO, fontSize: 14, fontWeight: 500, color: GRIS, opacity: p}}>{d.rot}</div>
          </div>
        );
      })}
    </div>
  );
};

/** Las marcas grandes: una tarjeta por marca con su nombre y su cifra. */
export const Marcas: React.FC<{
  marcas: {nombre: string; dato: string; logo?: string; cuadrado?: boolean}[];
  ap: number; f: number;
}> = ({
  marcas, ap, f,
}) => (
  <div style={{display: 'flex', gap: 30, alignItems: 'center'}}>
    {marcas.map((m, i) => {
      const p = Math.max(0, Math.min(1, ap * marcas.length * 1.25 - i));
      return (
        <div key={i}
             style={{
               opacity: p,
               transform: `translateY(${(1 - p) * 78}px) scale(${0.78 + 0.22 * p})`,
             }}>
          <div style={{
            ...flota(f, i, 3.2, 110),
            background: '#fff', borderRadius: 20, padding: '34px 44px 26px',
            boxShadow: '0 18px 44px rgba(130,70,40,.16)',
            display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10,
            minWidth: 318,
          }}>
            {m.logo ? (
              <img src={m.logo} alt={m.nombre}
                   style={{height: m.cuadrado ? 112 : 70, width: 'auto', objectFit: 'contain',
                           display: 'block', borderRadius: m.cuadrado ? 22 : 0}} />
            ) : (
              <div style={{fontFamily: TIPO, fontSize: 60, fontWeight: 800,
                           letterSpacing: '-0.03em', color: TINTA}}>{m.nombre}</div>
            )}
            <div style={{height: 3, width: 54, background: NARANJA, opacity: 0.85}} />
            <div style={{fontFamily: TIPO, fontSize: 17, fontWeight: 600, color: NARANJA}}>{m.dato}</div>
          </div>
        </div>
      );
    })}
  </div>
);


/** Una captura real del repo: el dashboard de Manu, un testimonio. Entra con el
 *  mismo golpe que el resto y queda flotando. */
export const Captura: React.FC<{src: string; ancho: number; ap: number; f: number; i?: number}> = ({
  src, ancho, ap, f, i = 0,
}) => (
  <div style={{
    opacity: Math.min(1, ap),
    transform: `translateY(${(1 - Math.min(1, ap)) * 56}px) scale(${0.86 + 0.14 * Math.min(1, ap)})`,
  }}>
    <div style={{...flota(f, i, 7, 85), borderRadius: 16, overflow: 'hidden',
                 boxShadow: '0 22px 56px rgba(130,70,40,.22), 0 2px 10px rgba(0,0,0,.06)'}}>
      <img src={src} alt="" style={{width: ancho, height: 'auto', display: 'block'}} />
    </div>
  </div>
);

// ===========================================================================
// Piezas del tramo largo. Mismo molde que las de arriba: entran por `ap` (0 a 1,
// ya pasado por su curva), flotan con `f`, y van sobre blanco.
// ===========================================================================

/** Los winners que se mueren cada vez más rápido: picos que bajan y se angostan.
 *  Ilustra «cada winner dura menos y cada creativo te rinde menos». */
export const Caida: React.FC<{ap: number; f: number}> = ({ap, f}) => {
  const W = 760, H = 300;
  const picos = [
    {x: 70,  alto: 0.95, rot: 'winner 1'},
    {x: 250, alto: 0.62, rot: 'winner 2'},
    {x: 420, alto: 0.38, rot: 'winner 3'},
    {x: 570, alto: 0.20, rot: 'winner 4'},
    {x: 700, alto: 0.09, rot: ''},
  ];
  const piso = H - 46;
  const d = picos
    .map((p, i) => {
      const y = piso - p.alto * (piso - 26);
      const prev = i === 0 ? {x: 0, y: piso} : {x: picos[i - 1].x, y: piso - picos[i - 1].alto * (piso - 26)};
      const cx = (prev.x + p.x) / 2;
      return `${i === 0 ? `M ${prev.x} ${prev.y} ` : ''}C ${cx} ${prev.y} ${cx} ${y} ${p.x} ${y}`;
    })
    .join(' ');
  const largo = 1800;
  return (
    <div style={{position: 'relative', width: W, height: H}}>
      <svg width={W} height={H} style={{overflow: 'visible'}}>
        <line x1={0} y1={piso} x2={W} y2={piso} stroke="rgba(21,17,15,.12)" strokeWidth={1.5} />
        <path d={d} fill="none" stroke={NARANJA} strokeWidth={3.4} strokeLinecap="round"
              strokeDasharray={largo} strokeDashoffset={largo * (1 - ap)} />
      </svg>
      {picos.map((p, i) => {
        // cada pico se enciende cuando el trazo ya lo pasó
        const q = Math.max(0, Math.min(1, ap * picos.length * 1.1 - i));
        const y = piso - p.alto * (piso - 26);
        return (
          <div key={i} style={{position: 'absolute', left: p.x, top: y, opacity: q,
                               transform: 'translate(-50%,-50%)'}}>
            <div style={{...flota(f, i, 2.2, 95), width: 15 - i * 1.6, height: 15 - i * 1.6,
                         borderRadius: 999, background: NARANJA,
                         boxShadow: `0 0 0 ${5 - i}px rgba(228,102,43,.18)`}} />
            {p.rot ? (
              <div style={{position: 'absolute', top: -34, left: '50%', transform: 'translateX(-50%)',
                           fontFamily: TIPO, fontSize: 15, fontWeight: 600, color: GRIS,
                           whiteSpace: 'nowrap'}}>{p.rot}</div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

/** Los dos modelos uno al lado del otro. La columna de la izquierda entra
 *  primero y queda apagada; la de la derecha entra después, en naranja. */
export const Contraste: React.FC<{
  izq: {titulo: string; icono: string; puntos: string[]};
  der: {titulo: string; icono: string; puntos: string[]};
  ap: number; f: number;
}> = ({izq, der, ap, f}) => {
  const lados = [
    {d: izq, bueno: false, p: Math.max(0, Math.min(1, ap * 2.1))},
    {d: der, bueno: true,  p: Math.max(0, Math.min(1, ap * 2.1 - 1))},
  ];
  return (
    <div style={{display: 'flex', gap: 34, alignItems: 'stretch'}}>
      {lados.map(({d, bueno, p}, i) => (
        <div key={i} style={{opacity: p, transform: `translateY(${(1 - p) * 54}px) scale(${0.9 + 0.1 * p})`}}>
          <div style={{
            ...flota(f, i, 3, 115),
            width: 352, minHeight: 258, borderRadius: 20, padding: '26px 28px',
            background: '#fff',
            border: bueno ? `2px solid ${NARANJA}` : '1px solid rgba(21,17,15,.1)',
            boxShadow: bueno ? '0 20px 48px rgba(228,102,43,.22)' : '0 12px 32px rgba(130,70,40,.1)',
            display: 'flex', flexDirection: 'column', gap: 14,
          }}>
            <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
              <Icono nombre={d.icono} color={bueno ? NARANJA : GRIS} tam={38} />
              <div style={{fontFamily: TIPO, fontSize: 25, fontWeight: 750, letterSpacing: '-0.02em',
                           color: bueno ? NARANJA : GRIS}}>{d.titulo}</div>
            </div>
            <div style={{height: 1, background: 'rgba(21,17,15,.08)'}} />
            {d.puntos.map((t, j) => {
              const q = Math.max(0, Math.min(1, p * (d.puntos.length + 1) - j));
              return (
                <div key={j} style={{display: 'flex', gap: 10, alignItems: 'flex-start', opacity: q,
                                     transform: `translateX(${(1 - q) * 14}px)`}}>
                  <div style={{marginTop: 7, width: 7, height: 7, borderRadius: 999, flexShrink: 0,
                               background: bueno ? NARANJA : 'rgba(21,17,15,.22)'}} />
                  <div style={{fontFamily: TIPO, fontSize: 18, fontWeight: 500, lineHeight: 1.32,
                               color: bueno ? TINTA : GRIS}}>{t}</div>
                </div>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
};

/** La bola de nieve: cada mes suma los suscriptores del mes anterior más los
 *  nuevos. Es el gráfico central de la VSL, así que los bloques entran uno por
 *  uno de abajo hacia arriba, mes por mes. */
export const Bola: React.FC<{meses: number; ap: number; f: number}> = ({meses, ap, f}) => {
  const altoBloque = 42, hueco = 6, anchoCol = 124, sep = 30;
  const total = meses * (altoBloque + hueco);
  // cuantos bloques hay en total, para repartir el avance entre todos
  const bloques = (meses * (meses + 1)) / 2;
  let puestos = 0;
  const cols: React.ReactNode[] = [];
  for (let m = 0; m < meses; m++) {
    const piezas: React.ReactNode[] = [];
    for (let b = 0; b <= m; b++) {
      const orden = puestos++;
      const p = Math.max(0, Math.min(1, ap * bloques * 1.08 - orden));
      const nuevo = b === m;
      piezas.push(
        <div key={b} style={{
          width: anchoCol, height: altoBloque, borderRadius: 7, marginTop: hueco,
          background: nuevo ? NARANJA : 'rgba(228,102,43,.2)',
          border: nuevo ? 'none' : '1.5px solid rgba(228,102,43,.4)',
          boxShadow: nuevo ? '0 8px 20px rgba(228,102,43,.3)' : 'none',
          opacity: p,
          transform: `translateY(${(1 - p) * -26}px) scaleY(${0.5 + 0.5 * p})`,
        }} />
      );
    }
    const vista = Math.max(0, Math.min(1, ap * meses * 1.06 - m));
    cols.push(
      <div key={m} style={{display: 'flex', flexDirection: 'column', alignItems: 'center',
                           justifyContent: 'flex-end', height: total + 8}}>
        <div style={{display: 'flex', flexDirection: 'column-reverse', ...flota(f, m, 1.8, 130)}}>
          {piezas}
        </div>
        <div style={{marginTop: 12, fontFamily: TIPO, fontSize: 15, fontWeight: 600,
                     color: m === meses - 1 ? NARANJA : GRIS, opacity: vista}}>
          mes {m + 1}
        </div>
      </div>
    );
  }
  return (
    <div style={{position: 'relative', display: 'flex', gap: sep, alignItems: 'flex-end'}}>
      <div style={{position: 'absolute', left: -22, right: -22, bottom: 30, height: 1.5,
                   background: 'rgba(21,17,15,.12)'}} />
      {cols}
    </div>
  );
};

/** El piso de facturación: la parte de abajo ya está puesta antes de empezar el
 *  mes (los suscriptores) y arriba se le suma lo que vendas nuevo. */
export const Piso: React.FC<{ap: number; f: number}> = ({ap, f}) => {
  const alto = 300, meses = [
    {rot: 'mes 1', piso: 0.18, nuevo: 0.22},
    {rot: 'mes 2', piso: 0.38, nuevo: 0.2},
    {rot: 'mes 3', piso: 0.58, nuevo: 0.2},
    {rot: 'mes 4', piso: 0.76, nuevo: 0.2},
  ];
  return (
    <div style={{position: 'relative', display: 'flex', gap: 46, alignItems: 'flex-end', height: alto + 56}}>
      <div style={{position: 'absolute', left: -22, right: -22, bottom: 28, height: 1.5,
                   background: 'rgba(21,17,15,.12)'}} />
      {meses.map((m, i) => {
        const p = Math.max(0, Math.min(1, ap * meses.length * 1.15 - i));
        return (
          <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 9}}>
            <div style={{display: 'flex', flexDirection: 'column', justifyContent: 'flex-end',
                         ...flota(f, i, 1.5, 125)}}>
              <div style={{width: 112, height: m.nuevo * alto * p, borderRadius: '10px 10px 0 0',
                           background: 'rgba(228,102,43,.2)',
                           borderLeft: '1.5px solid rgba(228,102,43,.42)',
                           borderRight: '1.5px solid rgba(228,102,43,.42)',
                           borderTop: '1.5px solid rgba(228,102,43,.42)'}} />
              <div style={{width: 112, height: m.piso * alto * p, borderRadius: '0 0 4px 4px',
                           background: NARANJA, boxShadow: '0 10px 24px rgba(228,102,43,.26)'}} />
            </div>
            <div style={{fontFamily: TIPO, fontSize: 14, fontWeight: 500, color: GRIS, opacity: p}}>{m.rot}</div>
          </div>
        );
      })}
      {/* las dos referencias, para que se entienda qué es cada color */}
      <div style={{position: 'absolute', right: -186, bottom: 92, display: 'flex',
                   flexDirection: 'column', gap: 13, opacity: Math.max(0, Math.min(1, ap * 1.6 - 0.6))}}>
        {[{c: 'rgba(228,102,43,.2)', t: 'ventas nuevas'}, {c: NARANJA, t: 'tus suscriptores'}].map((r, i) => (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 9}}>
            <div style={{width: 16, height: 16, borderRadius: 4, background: r.c,
                         border: i === 0 ? '1.5px solid rgba(228,102,43,.42)' : 'none'}} />
            <div style={{fontFamily: TIPO, fontSize: 15, fontWeight: 600,
                         color: i === 0 ? GRIS : NARANJA, whiteSpace: 'nowrap'}}>{r.t}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

/** Dos vías que corren a la vez: lo que ya tenés arriba, la suscripción abajo.
 *  Ilustra «no rompés nada, lo implementás en paralelo». */
export const Paralelo: React.FC<{ap: number; f: number}> = ({ap, f}) => {
  const vias = [
    {t: 'tu compra única', sub: 'sigue corriendo igual', bueno: false, icono: 'producto'},
    {t: 'suscripción', sub: 'se suma en paralelo', bueno: true, icono: 'suscripcion'},
  ];
  const LARGO = 470;
  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 26}}>
      {vias.map((v, i) => {
        const p = Math.max(0, Math.min(1, ap * 2.2 - i * 1.1));
        const col = v.bueno ? NARANJA : GRIS;
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 20, opacity: p,
                               transform: `translateX(${(1 - p) * (i ? 40 : -40)}px)`}}>
            <div style={{...flota(f, i, 2.4, 120), display: 'flex', alignItems: 'center', gap: 14,
                         background: '#fff', borderRadius: 18, padding: '16px 24px', minWidth: 268,
                         border: v.bueno ? `2px solid ${NARANJA}` : '1px solid rgba(21,17,15,.1)',
                         boxShadow: v.bueno ? '0 16px 40px rgba(228,102,43,.2)'
                                            : '0 12px 30px rgba(130,70,40,.1)'}}>
              <Icono nombre={v.icono} color={col} tam={40} />
              <div>
                <div style={{fontFamily: TIPO, fontSize: 25, fontWeight: 780,
                             letterSpacing: '-0.02em', color: col, lineHeight: 1.1}}>{v.t}</div>
                <div style={{fontFamily: TIPO, fontSize: 16, fontWeight: 500, color: GRIS}}>{v.sub}</div>
              </div>
            </div>
            {/* la via: una pista con su relleno, no una linea fina */}
            <div style={{position: 'relative', width: LARGO, height: 30,
                         borderRadius: 999, background: 'rgba(21,17,15,.06)', overflow: 'hidden'}}>
              <div style={{position: 'absolute', inset: 0, width: `${p * 100}%`,
                           borderRadius: 999,
                           background: v.bueno ? NARANJA : 'rgba(21,17,15,.2)'}} />
              {/* los tramos, para que se vea que avanza */}
              {[0, 1, 2, 3, 4].map((j) => (
                <div key={j} style={{position: 'absolute', top: 0, bottom: 0,
                                     left: `${12 + j * 19}%`, width: 3,
                                     background: 'rgba(255,255,255,.55)'}} />
              ))}
            </div>
            <svg width={30} height={30} style={{flexShrink: 0}}>
              <path d="M 6 5 l 12 10 l -12 10" fill="none" stroke={col} strokeWidth={4}
                    strokeLinecap="round" strokeLinejoin="round" opacity={p} />
            </svg>
          </div>
        );
      })}
    </div>
  );
};

/** Las tres cosas que se regalan en vivo, o los tres puntos de lo que se va a
 *  dar en la clase. Entran de a una, numeradas. */
export const Trio: React.FC<{
  items: {icono: string; titulo: string; bajada: string}[];
  ap: number; f: number;
}> = ({items, ap, f}) => (
  <div style={{display: 'flex', gap: 26, alignItems: 'stretch'}}>
    {items.map((it, i) => {
      const p = Math.max(0, Math.min(1, ap * items.length * 1.2 - i));
      return (
        <div key={i} style={{opacity: p, transform: `translateY(${(1 - p) * 62}px) scale(${0.86 + 0.14 * p})`}}>
          <div style={{
            ...flota(f, i, 3.4, 105),
            width: 290, minHeight: 236, borderRadius: 20, padding: '24px 26px',
            background: '#fff', boxShadow: '0 18px 44px rgba(130,70,40,.15)',
            border: '1px solid rgba(228,102,43,.16)',
            display: 'flex', flexDirection: 'column', gap: 12,
          }}>
            <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
              <Icono nombre={it.icono} color={NARANJA} tam={44} />
              <div style={{fontFamily: TIPO, fontSize: 46, fontWeight: 800, letterSpacing: '-0.04em',
                           color: 'rgba(228,102,43,.34)', lineHeight: 1}}>{i + 1}</div>
            </div>
            <div style={{fontFamily: TIPO, fontSize: 23, fontWeight: 750, letterSpacing: '-0.02em',
                         color: TINTA, lineHeight: 1.2}}>{it.titulo}</div>
            <div style={{fontFamily: TIPO, fontSize: 16, fontWeight: 500, color: GRIS, lineHeight: 1.35}}>
              {it.bajada}
            </div>
          </div>
        </div>
      );
    })}
  </div>
);

/** La fecha de la clase, para el cierre. */
export const Fecha: React.FC<{dia: string; mes: string; hora: string; ap: number; f: number}> = ({
  dia, mes, hora, ap, f,
}) => {
  const p = Math.max(0, Math.min(1, ap * 1.5));
  const q = Math.max(0, Math.min(1, ap * 1.8 - 0.7));
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
      <div style={{opacity: p, transform: `translateY(${(1 - p) * 46}px) scale(${0.88 + 0.12 * p})`}}>
        <div style={{
          ...flota(f, 0, 3, 110),
          background: '#fff', borderRadius: 22, overflow: 'hidden', minWidth: 236,
          boxShadow: '0 22px 52px rgba(130,70,40,.18)',
        }}>
          <div style={{background: NARANJA, padding: '11px 0', textAlign: 'center',
                       fontFamily: TIPO, fontSize: 19, fontWeight: 700, letterSpacing: '.06em',
                       color: '#fff', textTransform: 'uppercase'}}>{mes}</div>
          <div style={{padding: '18px 34px 22px', textAlign: 'center'}}>
            <div style={{fontFamily: TIPO, fontSize: 104, fontWeight: 800, letterSpacing: '-0.05em',
                         lineHeight: 1, color: TINTA}}>{dia}</div>
          </div>
        </div>
      </div>
      <div style={{opacity: q, transform: `translateX(${(1 - q) * 26}px)`}}>
        <div style={{...flota(f, 1, 2.4, 128), display: 'flex', alignItems: 'center', gap: 13,
                     background: '#fff', borderRadius: 999, padding: '15px 28px',
                     boxShadow: '0 14px 34px rgba(130,70,40,.14)'}}>
          <Icono nombre="reloj" color={NARANJA} tam={34} />
          <div style={{fontFamily: TIPO, fontSize: 38, fontWeight: 800, letterSpacing: '-0.03em',
                       color: TINTA}}>{hora}</div>
        </div>
      </div>
    </div>
  );
};

/** Dos cifras enfrentadas, como el 5% de la primera venta contra el 45% de la
 *  segunda. No es `Barras`: acá importa el salto entre las dos, no una serie. */
export const Salto: React.FC<{
  de: {rot: string; cifra: string; valor: number};
  a: {rot: string; cifra: string; valor: number};
  ap: number; f: number;
}> = ({de, a, ap, f}) => {
  const alto = 268;
  const max = Math.max(de.valor, a.valor);
  const lados = [
    {d: de, bueno: false, p: Math.max(0, Math.min(1, ap * 2.2))},
    {d: a,  bueno: true,  p: Math.max(0, Math.min(1, ap * 2.2 - 1))},
  ];
  return (
    <div style={{position: 'relative', display: 'flex', gap: 88, alignItems: 'flex-end', height: alto + 92}}>
      <div style={{position: 'absolute', left: -22, right: -22, bottom: 30, height: 1.5,
                   background: 'rgba(21,17,15,.12)'}} />
      {lados.map(({d, bueno, p}, i) => (
        <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
          <div style={{fontFamily: TIPO, fontSize: bueno ? 52 : 38, fontWeight: 800,
                       letterSpacing: '-0.04em', color: bueno ? NARANJA : GRIS, opacity: p}}>
            <Contador valor={d.cifra} p={p} />
          </div>
          <div style={{
            // piso minimo: 5 contra 45 daba una barra de 30 px que no se veia
            width: 150, height: Math.max(0.2, d.valor / max) * alto * p,
            borderRadius: '12px 12px 4px 4px',
            background: bueno ? NARANJA : 'rgba(228,102,43,.18)',
            border: bueno ? 'none' : '1.5px solid rgba(228,102,43,.4)',
            boxShadow: bueno ? '0 12px 30px rgba(228,102,43,.3)' : 'none',
            ...flota(f, i, 1.6, 122),
          }} />
          <div style={{fontFamily: TIPO, fontSize: 16, fontWeight: 600, color: GRIS, opacity: p}}>{d.rot}</div>
        </div>
      ))}
    </div>
  );
};

/** La rueda de la que no se sale: buscar clientes nuevos todos los meses y
 *  pagar cada vez más por cada uno. */
export const Rueda: React.FC<{ap: number; f: number}> = ({ap, f}) => {
  const R = 118, C = 150;
  const vueltas = ['buscar clientes', 'pagar CPA', 'sacar creativos', 'volver a empezar'];
  const largo = 2 * Math.PI * R;
  return (
    <div style={{position: 'relative', width: 560, height: 300, display: 'flex', alignItems: 'center'}}>
      <div style={{position: 'relative', width: C * 2, height: C * 2}}>
        <svg width={C * 2} height={C * 2} style={{overflow: 'visible'}}>
          <circle cx={C} cy={C} r={R} fill="none" stroke="rgba(228,102,43,.16)" strokeWidth={10} />
          <circle cx={C} cy={C} r={R} fill="none" stroke={NARANJA} strokeWidth={10}
                  strokeLinecap="round" strokeDasharray={largo}
                  strokeDashoffset={largo * (1 - ap)}
                  transform={`rotate(-90 ${C} ${C})`} />
          {/* la punta, que sin ella el circulo no se leia como una vuelta */}
          {(() => {
            const a = (-90 + 360 * ap) * Math.PI / 180;
            const x = C + Math.cos(a) * R, y = C + Math.sin(a) * R;
            return (
              <path d="M -11 -11 L 0 0 L -11 11" fill="none" stroke={NARANJA}
                    strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"
                    opacity={Math.min(1, ap * 6)}
                    transform={`translate(${x} ${y}) rotate(${(-90 + 360 * ap) + 90})`} />
            );
          })()}
        </svg>
        {vueltas.map((t, i) => {
          const a = (-90 + i * 90) * Math.PI / 180;
          const p = Math.max(0, Math.min(1, ap * vueltas.length * 1.1 - i));
          return (
            <div key={i} style={{
              position: 'absolute', left: C + Math.cos(a) * R, top: C + Math.sin(a) * R,
              transform: `translate(-50%,-50%) scale(${0.6 + 0.4 * p})`, opacity: p,
            }}>
              <div style={{...flota(f, i, 2.4, 100), background: '#fff', borderRadius: 999,
                           padding: '9px 18px', whiteSpace: 'nowrap',
                           boxShadow: '0 8px 22px rgba(130,70,40,.16)',
                           border: '1px solid rgba(228,102,43,.22)',
                           fontFamily: TIPO, fontSize: 17, fontWeight: 650, color: TINTA}}>{t}</div>
            </div>
          );
        })}
      </div>
      <div style={{marginLeft: 44, opacity: Math.max(0, Math.min(1, ap * 1.7 - 0.7))}}>
        <div style={{...flota(f, 4, 3, 118), fontFamily: TIPO, textAlign: 'left'}}>
          <div style={{fontSize: 17, fontWeight: 600, color: GRIS}}>y todos los meses</div>
          <div style={{fontSize: 44, fontWeight: 800, letterSpacing: '-0.04em', color: NARANJA,
                       lineHeight: 1.1}}>de cero</div>
          <div style={{fontSize: 17, fontWeight: 600, color: GRIS}}>otra vez</div>
        </div>
      </div>
    </div>
  );
};
