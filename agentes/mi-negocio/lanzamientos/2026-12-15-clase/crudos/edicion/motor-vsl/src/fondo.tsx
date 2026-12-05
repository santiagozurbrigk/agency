import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';

// La paleta sale de la landing: --accent #E15D12, --accent-deep #C24E0D,
// --accent-soft #F07A35. Los fondos, medidos sobre la referencia: el claro tiene
// el centro en #fafafa y las esquinas en #e9a580; el oscuro va de #0a0a0a a
// #230e03 en las esquinas, con un resplandor naranja abajo.
export const NARANJA = '#E15D12';
export const NARANJA_SUAVE = '#F07A35';
export const TIPO = '"Inter Display", Inter, "Helvetica Neue", Helvetica, sans-serif';

export type Fondo = 'claro' | 'oscuro';

export const colorTexto = (f: Fondo) => (f === 'claro' ? '#15110f' : '#ffffff');
export const colorApagado = (f: Fondo) => (f === 'claro' ? '#c9c2bd' : '#6b6360');

/** El fondo respira: los resplandores se mueven despacio, nunca queda quieto. */
export const FondoEscena: React.FC<{fondo: Fondo; semilla?: number}> = ({fondo, semilla = 0}) => {
  const f = useCurrentFrame();
  const vaiven = (p: number, amp: number) =>
    Math.sin((f / p) + semilla) * amp;

  if (fondo === 'claro') {
    return (
      <AbsoluteFill style={{backgroundColor: '#fbfaf9'}}>
        <AbsoluteFill
          style={{
            background: `radial-gradient(120% 120% at ${-12 + vaiven(80, 2)}% ${-8 + vaiven(95, 3)}%, rgba(231,150,110,.55) 0%, rgba(231,150,110,0) 45%)`,
          }}
        />
        <AbsoluteFill
          style={{
            background: `radial-gradient(110% 130% at ${112 + vaiven(90, 2)}% ${22 + vaiven(105, 4)}%, rgba(238,173,138,.5) 0%, rgba(238,173,138,0) 42%)`,
          }}
        />
        <AbsoluteFill
          style={{
            background: `radial-gradient(120% 110% at ${86 + vaiven(115, 3)}% ${114 + vaiven(88, 2)}%, rgba(233,160,118,.5) 0%, rgba(233,160,118,0) 44%)`,
          }}
        />
        <AbsoluteFill
          style={{
            background: `radial-gradient(90% 90% at ${-6 + vaiven(100, 2)}% ${108 + vaiven(92, 3)}%, rgba(236,176,145,.38) 0%, rgba(236,176,145,0) 42%)`,
          }}
        />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{backgroundColor: '#090909'}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(110% 110% at ${-8 + vaiven(85, 2)}% ${-6 + vaiven(98, 3)}%, rgba(120,48,12,.5) 0%, rgba(120,48,12,0) 46%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(100% 110% at ${106 + vaiven(102, 3)}% ${112 + vaiven(90, 2)}%, rgba(170,62,10,.55) 0%, rgba(170,62,10,0) 44%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(80% 60% at ${22 + vaiven(120, 4)}% ${116}%, rgba(140,52,10,.45) 0%, rgba(140,52,10,0) 46%)`,
        }}
      />
    </AbsoluteFill>
  );
};

/** Entrada y salida de una escena.
 *
 *  Corta: 12 cuadros de fundido mas el deslizamiento hacian que el texto llegara
 *  casi medio segundo despues de que Manu arrancara la frase, y se notaba. La
 *  escena ademas empieza unos 0,3 s antes de la primera palabra, asi que para
 *  cuando habla ya esta puesta.
 */
export const entrada = (f: number, dur: number, retraso = 0) => {
  const t = f - retraso;
  const sube = interpolate(t, [0, 5], [8, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const op = interpolate(t, [0, 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const sale = interpolate(f, [dur - 5, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return {transform: `translateY(${sube}px)`, opacity: Math.min(op, sale)};
};
