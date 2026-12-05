import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {EscenaCifra, EscenaTarjetas, EscenaTexto, Linea, Tarjeta} from './escenas';
import {Fondo} from './fondo';

export type Recorte = {x: number; y: number; ancho: number};

export type Escena =
  | {tipo: 'camara'; desde: number; hasta: number; recorte?: Recorte}
  | {tipo: 'texto'; desde: number; hasta: number; fondo: Fondo; lineas: Linea[]; icono?: string}
  | {
      tipo: 'cifra';
      desde: number;
      hasta: number;
      fondo: Fondo;
      antes?: Linea;
      simbolo?: string;
      cifra: string;
      despues?: Linea;
    }
  | {tipo: 'tarjetas'; desde: number; hasta: number; fondo: Fondo; titulo?: Linea; items: Tarjeta[]};

export type VslProps = {
  video: string;
  duracion: number;
  desde?: number;
  anchoToma?: number;
  escenas: Escena[];
};

/** La toma va abajo de todo y nunca se corta: así el audio sigue corriendo
 *  aunque arriba haya una escena animada tapando la imagen. */
const Toma: React.FC<{video: string; desde: number; recorte?: Recorte; anchoToma: number}> = ({
  video,
  desde,
  recorte,
  anchoToma,
}) => {
  const {width, height, fps} = useVideoConfig();
  const r = recorte ?? {x: 0, y: 0, ancho: anchoToma};
  const escala = width / r.ancho;
  const alto = (anchoToma * 9) / 16;
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#000'}}>
      <OffthreadVideo
        src={video.startsWith('http') ? video : staticFile(video)}
        startFrom={Math.round(desde * fps)}
        style={{
          position: 'absolute',
          width: anchoToma * escala,
          height: alto * escala,
          left: -r.x * escala,
          top: -r.y * escala,
          objectFit: 'fill',
        }}
      />
      <AbsoluteFill style={{pointerEvents: 'none', width, height}} />
    </AbsoluteFill>
  );
};

export const Vsl: React.FC<VslProps> = ({video, duracion, desde = 0, anchoToma = 1920, escenas}) => {
  const {fps} = useVideoConfig();
  const f = useCurrentFrame();
  const t = desde + f / fps;

  // El recorte de cámara vigente en este cuadro.
  const camara = escenas.find(
    (e) => e.tipo === 'camara' && t >= e.desde && t < e.hasta
  ) as Extract<Escena, {tipo: 'camara'}> | undefined;

  return (
    <AbsoluteFill style={{backgroundColor: '#0a0a0a'}}>
      <Toma video={video} desde={desde} recorte={camara?.recorte} anchoToma={anchoToma} />

      {escenas.map((e, i) => {
        if (e.tipo === 'camara') return null;
        const inicio = Math.round((e.desde - desde) * fps);
        const largo = Math.max(1, Math.round((e.hasta - e.desde) * fps));
        return (
          <Sequence key={i} from={inicio} durationInFrames={largo} layout="none">
            <Capa escena={e} t={t} dur={largo} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

const Capa: React.FC<{escena: Exclude<Escena, {tipo: 'camara'}>; t: number; dur: number}> = ({
  escena,
  t,
  dur,
}) => {
  if (escena.tipo === 'texto') {
    return <EscenaTexto fondo={escena.fondo} lineas={escena.lineas} icono={escena.icono} t={t} dur={dur} />;
  }
  if (escena.tipo === 'cifra') {
    return (
      <EscenaCifra
        fondo={escena.fondo}
        antes={escena.antes}
        simbolo={escena.simbolo}
        cifra={escena.cifra}
        despues={escena.despues}
        t={t}
        dur={dur}
      />
    );
  }
  return <EscenaTarjetas fondo={escena.fondo} titulo={escena.titulo} items={escena.items} t={t} dur={dur} />;
};
