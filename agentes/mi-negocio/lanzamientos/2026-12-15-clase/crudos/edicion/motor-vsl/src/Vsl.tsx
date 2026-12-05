import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, FondoEscena, entrada} from './fondo';
import {Abanico, Anillo, Checklist, Semana, TarjetaCifra, TarjetaNum, Titulo, Titular, asoma} from './piezas';

export type Recorte = {x: number; y: number; ancho: number};

export type Elemento =
  | {clase: 'tarjeta'; n?: number; icono: string; titulo: string; bajada?: string; desde: number; chica?: boolean}
  | {clase: 'cifra'; cifra: string; bajada?: string; desde: number}
  | {clase: 'titular'; t: Titular; desde: number; tam?: number}
  | {clase: 'check'; items: {texto: string; desde: number}[]};

export type Dibujo =
  | {clase: 'anillo'; valor: string}
  | {clase: 'abanico'; n: number}
  | {clase: 'semana'};

export type Escena =
  | {tipo: 'camara'; desde: number; hasta: number; recorte?: Recorte}
  /** gráficos ENCIMA de Manu, en la mitad vacía del cuadro */
  | {tipo: 'sobre'; desde: number; hasta: number; zona: 'derecha' | 'abajo'; elementos: Elemento[]}
  /** pantalla completa de gráfico */
  | {tipo: 'pleno'; desde: number; hasta: number; fondo: Fondo; titular?: Titular; tam?: number;
     dibujo?: Dibujo; elementos?: Elemento[]};

export type VslProps = {
  video: string;
  duracion: number;
  desde?: number;
  anchoToma?: number;
  escenas: Escena[];
};

/** La toma va abajo de todo y nunca se corta: el audio sigue corriendo aunque
 *  arriba haya una escena tapando la imagen. */
const Toma: React.FC<{video: string; desde: number; recorte?: Recorte; anchoToma: number}> = ({
  video, desde, recorte, anchoToma,
}) => {
  const {width, fps} = useVideoConfig();
  const r = recorte ?? {x: 0, y: 0, ancho: anchoToma};
  const escala = width / r.ancho;
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#000'}}>
      <OffthreadVideo
        src={video.startsWith('http') ? video : staticFile(video)}
        startFrom={Math.round(desde * fps)}
        style={{
          position: 'absolute',
          width: anchoToma * escala,
          height: ((anchoToma * 9) / 16) * escala,
          left: -r.x * escala,
          top: -r.y * escala,
          objectFit: 'fill',
        }}
      />
    </AbsoluteFill>
  );
};

const Pieza: React.FC<{e: Elemento; t: number; sobre: boolean; fondo: Fondo}> = ({e, t, sobre, fondo}) => {
  const {fps} = useVideoConfig();
  const f = useCurrentFrame();
  const ap = (d: number) => asoma((t - d) * fps + 2, fps);
  if (e.clase === 'tarjeta') {
    return <TarjetaNum n={e.n} icono={e.icono} titulo={e.titulo} bajada={e.bajada} ap={ap(e.desde)} chica={e.chica} />;
  }
  if (e.clase === 'cifra') {
    return <TarjetaCifra cifra={e.cifra} bajada={e.bajada} ap={ap(e.desde)} />;
  }
  if (e.clase === 'check') {
    return <Checklist items={e.items.map((i) => ({texto: i.texto, ap: ap(i.desde)}))} />;
  }
  const a = ap(e.desde);
  return (
    <div style={{opacity: a, transform: `translateY(${(1 - a) * 10}px)`}}>
      <Titulo t={e.t} fondo={sobre ? 'sobre' : fondo} tam={e.tam ?? (sobre ? 34 : 56)}
              alinear={sobre ? 'left' : 'center'} />
    </div>
  );
};

/** La capa que va sobre Manu. Ocupa la mitad vacía del cuadro y nunca le tapa
 *  la cara: en su toma él va de x=502 a x=1235 de 1920, así que el aire está a
 *  la derecha, y las tarjetas en fila van por debajo del mentón. */
const Sobre: React.FC<{e: Extract<Escena, {tipo: 'sobre'}>; t: number}> = ({e, t}) => {
  const derecha = e.zona === 'derecha';
  return (
    <AbsoluteFill
      style={{
        display: 'flex',
        flexDirection: derecha ? 'column' : 'row',
        alignItems: derecha ? 'flex-end' : 'center',
        // en columna se anclan arriba: si se centran, cada tarjeta nueva corre
        // a las que ya estaban
        justifyContent: derecha ? 'flex-start' : 'center',
        gap: derecha ? 16 : 30,
        padding: derecha ? '96px 58px 0 0' : '0 60px',
        // AbsoluteFill de Remotion trae width y height al 100%: si solo se le
        // corre el left, el contenido se va fuera del cuadro. Hay que darle
        // ancho y alto explícitos.
        ...(derecha
          ? {left: '54%', top: 0, width: '46%', height: '100%'}
          : {left: 0, top: '41%', width: '100%', height: '49%'}),
      }}
    >
      {e.elementos.map((el, i) => (
        <Pieza key={i} e={el} t={t} sobre fondo="oscuro" />
      ))}
    </AbsoluteFill>
  );
};

const Pleno: React.FC<{e: Extract<Escena, {tipo: 'pleno'}>; t: number; dur: number}> = ({e, t, dur}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ap = asoma(f - 2, fps);
  return (
    <AbsoluteFill>
      <FondoEscena fondo={e.fondo} />
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          gap: 30,
          padding: '0 90px',
          ...entrada(f, dur),
        }}
      >
        {e.titular ? <Titulo t={e.titular} fondo={e.fondo} tam={e.tam ?? 56} /> : null}
        {e.dibujo?.clase === 'anillo' ? <Anillo valor={e.dibujo.valor} ap={ap} fondo={e.fondo} /> : null}
        {e.dibujo?.clase === 'abanico' ? <Abanico n={e.dibujo.n} ap={ap} /> : null}
        {e.dibujo?.clase === 'semana' ? <Semana ap={ap} /> : null}
        {e.elementos?.length ? (
          <div style={{display: 'flex', gap: 34, alignItems: 'flex-start'}}>
            {e.elementos.map((el, i) => (
              <Pieza key={i} e={el} t={t} sobre={false} fondo={e.fondo} />
            ))}
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Vsl: React.FC<VslProps> = ({video, duracion, desde = 0, anchoToma = 1920, escenas}) => {
  const {fps} = useVideoConfig();
  const f = useCurrentFrame();
  const t = desde + f / fps;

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
            {e.tipo === 'sobre' ? <Sobre e={e} t={t} /> : <Pleno e={e} t={t} dur={largo} />}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
