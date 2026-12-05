import React from 'react';
import {Composition} from 'remotion';
import {Vsl, VslProps} from './Vsl';

// 1280x720 a propósito: la referencia se publica a esa medida, y los planos
// cerrados salen de recortar una toma de 1920x1080, así que recortar y entregar
// a 720 no agranda nada. A 1080 habría que ampliar y se vería blando.
export const Root: React.FC = () => (
  <Composition
    id="Vsl"
    component={Vsl as unknown as React.FC<Record<string, unknown>>}
    width={1280}
    height={720}
    fps={30}
    durationInFrames={300}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => {
      const p = props as unknown as VslProps;
      return {durationInFrames: Math.max(1, Math.round((p.duracion || 10) * 30))};
    }}
  />
);
