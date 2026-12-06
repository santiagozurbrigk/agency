import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';

// Todo medido sobre la referencia, no sacado de la paleta de la landing: son los
// colores como salen en el video, ya con su corrección de color.
export const NARANJA = '#E4662B';        // acento sobre fondo claro
export const NARANJA_SUAVE = '#DA6744';  // acento sobre fondo oscuro
export const TINTA = '#131313';          // texto neutro sobre claro
export const GRIS = '#9A9694';           // línea de apoyo
export const TIPO = '"Inter Display", Inter, "Helvetica Neue", Helvetica, sans-serif';

export type Fondo = 'claro' | 'oscuro';

export const colorTexto = (f: Fondo) => (f === 'claro' ? TINTA : '#ffffff');
export const colorApagado = (f: Fondo) => (f === 'claro' ? '#c9c2bd' : '#6b6360');

/** Los fondos, reconstruidos de una grilla de 16x9 promediada sobre los cuadros
 *  de gráfico puro de la referencia.
 *
 *  Claro: base casi blanca con un resplandor durazno EN DIAGONAL, arriba a la
 *  izquierda y abajo a la derecha. Las otras dos esquinas quedan blancas.
 *
 *  Oscuro: no es negro con brillos en las esquinas. Es negro con EL CENTRO MÁS
 *  CLARO (#353332 en el medio contra #010101 en las esquinas), más el mismo
 *  resplandor cálido en diagonal.
 */
export const FondoEscena: React.FC<{fondo: Fondo; semilla?: number}> = ({fondo, semilla = 0}) => {
  const f = useCurrentFrame();
  const v = (p: number, amp: number) => Math.sin(f / p + semilla) * amp;

  if (fondo === 'claro') {
    return (
      <AbsoluteFill style={{backgroundColor: '#fbfbfa'}}>
        <AbsoluteFill
          style={{
            background: `radial-gradient(85% 95% at ${-10 + v(90, 2)}% ${-12 + v(105, 3)}%, rgba(236,184,155,.98) 0%, rgba(236,184,155,.42) 36%, rgba(236,184,155,0) 66%)`,
          }}
        />
        <AbsoluteFill
          style={{
            background: `radial-gradient(85% 95% at ${110 + v(100, 2)}% ${112 + v(95, 3)}%, rgba(236,184,155,.98) 0%, rgba(236,184,155,.42) 36%, rgba(236,184,155,0) 66%)`,
          }}
        />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{backgroundColor: '#050505'}}>
      {/* el centro iluminado, que es lo que más distingue este fondo */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(52% 62% at ${50 + v(130, 2)}% ${46 + v(115, 3)}%, rgba(63,61,60,.95) 0%, rgba(40,39,38,.5) 42%, rgba(5,5,5,0) 74%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(62% 70% at ${-6 + v(95, 2)}% ${-8 + v(110, 3)}%, rgba(74,20,8,.85) 0%, rgba(74,20,8,.28) 40%, rgba(74,20,8,0) 70%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(62% 70% at ${106 + v(105, 2)}% ${110 + v(100, 3)}%, rgba(86,22,8,.9) 0%, rgba(86,22,8,.3) 40%, rgba(86,22,8,0) 70%)`,
        }}
      />
    </AbsoluteFill>
  );
};

/** Entrada y salida de una escena completa. Corta, porque lo que se anima son
 *  los elementos de adentro, no el bloque entero. */
export const entrada = (f: number, dur: number, retraso = 0) => {
  const t = f - retraso;
  const op = interpolate(t, [0, 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const sale = interpolate(f, [dur - 5, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return {opacity: Math.min(op, sale)};
};
