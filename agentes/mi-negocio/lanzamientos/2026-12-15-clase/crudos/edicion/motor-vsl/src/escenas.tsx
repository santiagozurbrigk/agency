import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, FondoEscena, NARANJA, TIPO, colorApagado, colorTexto, entrada} from './fondo';

export type Palabra = {w: string; s: number};
export type Linea = {tam: 'chico' | 'grande' | 'gigante'; palabras: Palabra[]};

const TAMANOS = {chico: 30, grande: 68, gigante: 108} as const;
const PESOS = {chico: 500, grande: 800, gigante: 800} as const;

/** El texto no aparece de golpe: cada palabra se enciende cuando Manu la dice.
 *  Las que todavía no dijo quedan en gris, como en la referencia. */
export const Frase: React.FC<{linea: Linea; fondo: Fondo; t: number}> = ({linea, fondo, t}) => (
  <div
    style={{
      fontFamily: TIPO,
      fontSize: TAMANOS[linea.tam],
      fontWeight: PESOS[linea.tam],
      letterSpacing: linea.tam === 'chico' ? '-0.01em' : '-0.03em',
      lineHeight: 1.18,
      textAlign: 'center',
      maxWidth: 980,
    }}
  >
    {linea.palabras.map((p, i) => (
      <span
        key={i}
        style={{
          color: t >= p.s ? colorTexto(fondo) : colorApagado(fondo),
          transition: 'none',
        }}
      >
        {p.w}
        {i < linea.palabras.length - 1 ? ' ' : ''}
      </span>
    ))}
  </div>
);

export const EscenaTexto: React.FC<{
  fondo: Fondo;
  lineas: Linea[];
  t: number;
  dur: number;
  icono?: string;
}> = ({fondo, lineas, t, dur, icono}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <FondoEscena fondo={fondo} />
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          gap: 14,
          padding: '0 90px',
          ...entrada(f, dur),
        }}
      >
        {lineas.map((l, i) => (
          <Frase key={i} linea={l} fondo={fondo} t={t} />
        ))}
        {icono ? <div style={{marginTop: 26}}><Icono nombre={icono} color={NARANJA} tam={120} /></div> : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** La cifra grande dentro de la tarjeta blanca, como el «$ 100,000» de la referencia. */
export const EscenaCifra: React.FC<{
  fondo: Fondo;
  antes?: Linea;
  simbolo?: string;
  cifra: string;
  despues?: Linea;
  t: number;
  dur: number;
}> = ({fondo, antes, simbolo, cifra, despues, t, dur}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  // Resorte corto y sin rebote: la cifra tiene que estar puesta cuando la dice.
  const pop = spring({frame: f - 1, fps, config: {damping: 200, stiffness: 190, mass: 0.5}});
  const claro = fondo === 'claro';
  return (
    <AbsoluteFill>
      <FondoEscena fondo={fondo} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', gap: 18, ...entrada(f, dur)}}>
        {antes ? <Frase linea={antes} fondo={fondo} t={t} /> : null}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: claro ? 26 : 12,
            background: claro ? '#ffffff' : 'transparent',
            borderRadius: 18,
            padding: claro ? '14px 40px' : 0,
            boxShadow: claro ? '0 18px 50px rgba(120,60,30,.16), 0 2px 8px rgba(0,0,0,.06)' : 'none',
            transform: `scale(${interpolate(pop, [0, 1], [0.93, 1])})`,
          }}
        >
          {simbolo ? (
            <>
              <span
                style={{
                  fontFamily: TIPO,
                  fontSize: claro ? 58 : 86,
                  fontWeight: claro ? 700 : 800,
                  letterSpacing: '-0.03em',
                  // sobre blanco la cifra va en naranja: medido #E05B12 sobre el
                  // hook en 4K, que es el naranja puro de la marca
                  color: claro ? NARANJA : '#fff',
                }}
              >
                {simbolo}
              </span>
              {claro ? <div style={{width: 1, height: 62, background: '#e4e0dd'}} /> : null}
            </>
          ) : null}
          <span
            style={{
              fontFamily: TIPO,
              fontSize: claro ? 76 : 98,
              fontWeight: claro ? 700 : 800,
              letterSpacing: '-0.035em',
              color: claro ? NARANJA : '#fff',
            }}
          >
            {cifra}
          </span>
        </div>
        {despues ? <Frase linea={despues} fondo={fondo} t={t} /> : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export type Tarjeta = {icono: string; titulo: string; bajada?: string; veredicto?: string;
  /** segundo del cortado en que Manu la nombra; si no está, entra escalonada */
  desde?: number};

/** Las tarjetas con ícono, como «Tu contenido / NO VENDE» de la referencia.
 *  Entran una después de otra, no todas juntas. */
export const EscenaTarjetas: React.FC<{
  fondo: Fondo;
  titulo?: Linea;
  items: Tarjeta[];
  t: number;
  dur: number;
}> = ({fondo, titulo, items, t, dur}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const claro = fondo === 'claro';
  return (
    <AbsoluteFill>
      <FondoEscena fondo={fondo} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', gap: 44, ...entrada(f, dur, 0)}}>
        {titulo ? <Frase linea={titulo} fondo={fondo} t={t} /> : null}
        <div style={{display: 'flex', gap: 40, alignItems: 'flex-start'}}>
          {items.map((it, i) => {
            // Cada tarjeta entra cuando la nombra, no todas juntas al arrancar.
            const cuadro =
              it.desde !== undefined ? (t - it.desde) * fps + 2 : f - 1 - i * 5;
            const ap = spring({frame: cuadro, fps, config: {damping: 200, stiffness: 190, mass: 0.5}});
            return (
              <div
                key={i}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: 12,
                  opacity: ap,
                  transform: `translateY(${interpolate(ap, [0, 1], [9, 0])}px)`,
                }}
              >
                <div
                  style={{
                    width: 268,
                    height: 238,
                    borderRadius: 16,
                    background: claro ? '#ffffff' : '#141414',
                    border: `1px solid ${claro ? '#ece7e3' : '#2b2b2b'}`,
                    boxShadow: claro ? '0 14px 40px rgba(120,60,30,.12)' : '0 14px 40px rgba(0,0,0,.45)',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: 10,
                    padding: 16,
                  }}
                >
                  <Icono nombre={it.icono} color={claro ? NARANJA : '#ffffff'} tam={74} />
                  <div
                    style={{
                      fontFamily: TIPO,
                      fontSize: 24,
                      fontWeight: 650,
                      color: colorTexto(fondo),
                      textAlign: 'center',
                      marginTop: 6,
                    }}
                  >
                    {it.titulo}
                  </div>
                  {it.bajada ? (
                    <div
                      style={{
                        fontFamily: TIPO,
                        fontSize: 16,
                        fontWeight: 400,
                        color: claro ? '#9a928c' : '#7d7571',
                        textAlign: 'center',
                      }}
                    >
                      {it.bajada}
                    </div>
                  ) : null}
                </div>
                {it.veredicto ? (
                  <div
                    style={{
                      fontFamily: TIPO,
                      fontSize: 15,
                      fontWeight: 700,
                      letterSpacing: '0.04em',
                      color: colorTexto(fondo),
                      border: `1px solid ${claro ? '#e2ddd9' : '#333'}`,
                      borderRadius: 7,
                      padding: '5px 11px',
                      background: claro ? '#ffffff' : '#141414',
                    }}
                  >
                    {it.veredicto}
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Íconos de línea, dibujados acá para no depender de ninguna librería. */
export const Icono: React.FC<{nombre: string; color: string; tam: number}> = ({nombre, color, tam}) => {
  const comun = {
    fill: 'none',
    stroke: color,
    strokeWidth: 1.7,
    strokeLinecap: 'round' as const,
    strokeLinejoin: 'round' as const,
  };
  const caminos: Record<string, React.ReactNode> = {
    producto: (
      <>
        <path {...comun} d="M4 8.5 12 4l8 4.5v7L12 20l-8-4.5z" />
        <path {...comun} d="M4 8.5 12 13l8-4.5M12 13v7" />
      </>
    ),
    creativos: (
      <>
        <rect {...comun} x="3" y="5" width="13" height="14" rx="2" />
        <path {...comun} d="M19 7v12a2 2 0 0 1-2 2H7" />
        <path {...comun} d="M6 15l3-3.5 2.5 2.5L14 11l2 2.5" />
      </>
    ),
    testeo: (
      <>
        <circle {...comun} cx="11" cy="11" r="6" />
        <path {...comun} d="M15.5 15.5 21 21" />
        <path {...comun} d="M8.5 11h5M11 8.5v5" />
      </>
    ),
    reloj: (
      <>
        <circle {...comun} cx="12" cy="12" r="8" />
        <path {...comun} d="M12 7.5V12l3 2" />
      </>
    ),
    dinero: (
      <>
        <rect {...comun} x="3" y="6" width="18" height="12" rx="2" />
        <circle {...comun} cx="12" cy="12" r="2.6" />
        <path {...comun} d="M6.5 9.5v5M17.5 9.5v5" />
      </>
    ),
    gente: (
      <>
        <circle {...comun} cx="9" cy="9" r="3" />
        <path {...comun} d="M3.5 19c.6-3 2.8-4.5 5.5-4.5S14 16 14.5 19" />
        <path {...comun} d="M16 7.2a3 3 0 0 1 0 5.6M17.5 19c-.2-1.6-.8-2.9-1.7-3.8" />
      </>
    ),
    suscripcion: (
      <>
        <path {...comun} d="M20 12a8 8 0 1 1-2.6-5.9" />
        <path {...comun} d="M20 4v4h-4" />
        <path {...comun} d="M12 8.5v3.8l2.6 1.6" />
      </>
    ),
    estres: (
      <>
        <circle {...comun} cx="12" cy="13.5" r="3.6" />
        <path {...comun} d="M6.5 20c.6-2.3 2.8-3.4 5.5-3.4s4.9 1.1 5.5 3.4" />
        <path {...comun} d="M8.5 7.5 7 3.5l3 2.2L9.5 2l2.3 3.4M15.5 7.5 17 3.5l-3 2.2.5-3.7-2.3 3.4" />
      </>
    ),
    romper: (
      <>
        <path {...comun} d="M10 3 6.5 10h4l-1.5 11L17 12h-4l2-9z" />
      </>
    ),
    filtro: (
      <>
        <path {...comun} d="M3.5 5h17l-6.5 7.5V20l-4-2.5v-5z" />
      </>
    ),
    robot: (
      <>
        <rect {...comun} x="4" y="8" width="16" height="11" rx="3" />
        <path {...comun} d="M12 5.5V8M9 12.5h.01M15 12.5h.01" />
        <path {...comun} d="M9 16h6" />
        <circle {...comun} cx="12" cy="4" r="1.3" />
      </>
    ),
    cohete: (
      <>
        <path {...comun} d="M13.5 3c3.5 1.5 5.5 4.5 5.5 8.5L14 17l-4-4 5.5-5c-1 0-2.5.5-3.5 1.5" />
        <path {...comun} d="M10 13 6 12l1.5-3 3 .5M13 17l1 4 3-1.5-.5-3" />
        <path {...comun} d="M7.5 16.5 5 19" />
      </>
    ),
    calendario: (
      <>
        <rect {...comun} x="3.5" y="5.5" width="17" height="15" rx="2.5" />
        <path {...comun} d="M3.5 10h17M8 3.5v4M16 3.5v4" />
        <path {...comun} d="M8 14h3v3H8z" />
      </>
    ),
    nieve: (
      <>
        <circle {...comun} cx="8" cy="16" r="4" />
        <circle {...comun} cx="16.5" cy="13.5" r="5.5" />
        <path {...comun} d="M4 7.5 6 9M9 3.5v2.5M14 4.5l-1 2" />
      </>
    ),
  };
  return (
    <svg width={tam} height={tam} viewBox="0 0 24 24">
      {caminos[nombre] ?? caminos.producto}
    </svg>
  );
};
