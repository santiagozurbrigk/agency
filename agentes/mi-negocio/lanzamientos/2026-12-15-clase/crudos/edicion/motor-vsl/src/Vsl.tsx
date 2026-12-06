import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, FondoEscena, entrada} from './fondo';
import {Abanico, Anillo, Checklist, Flujo, Semana, TarjetaCifra, TarjetaNum, Titulo, Titular, avance, entra} from './piezas';

export type Recorte = {x: number; y: number; ancho: number};

export type Elemento =
  | {clase: 'tarjeta'; n?: number; icono: string; titulo: string; bajada?: string; desde: number; chica?: boolean}
  | {clase: 'cifra'; cifra: string; bajada?: string; desde: number}
  | {clase: 'titular'; t: Titular; desde: number; tam?: number}
  | {clase: 'check'; items: {texto: string; desde: number}[]};

export type Dibujo = ({clase: 'anillo'; valor: string} | {clase: 'abanico'; n: number} | {clase: 'semana'} | {clase: 'flujo'}) & {
  /** segundo en que arranca y cuántos segundos tarda en completarse */
  desde?: number;
  dur?: number;
};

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
  const ap = (d: number) => entra(t, d, fps);
  if (e.clase === 'tarjeta') {
    return <TarjetaNum n={e.n} icono={e.icono} titulo={e.titulo} bajada={e.bajada} ap={ap(e.desde)} chica={e.chica} />;
  }
  if (e.clase === 'cifra') {
    // la cifra no aparece hecha: cuenta desde cero en tres cuartos de segundo
    return <TarjetaCifra cifra={e.cifra} bajada={e.bajada} ap={ap(e.desde)}
                         cuenta={avance(t, e.desde, 0.75)} />;
  }
  if (e.clase === 'check') {
    return <Checklist items={e.items.map((i) => ({texto: i.texto, ap: ap(i.desde)}))} />;
  }
  return (
    <Titulo t={e.t} fondo={sobre ? 'sobre' : fondo} tam={e.tam ?? (sobre ? 34 : 56)}
            alinear={sobre ? 'left' : 'center'} ahora={t} fps={fps} />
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
  // el dibujo tarda segundos en completarse, no milisegundos: el anillo se
  // llena, la semana se va marcando día por día
  const d = e.dibujo;
  const ap = d ? avance(t, d.desde ?? e.desde, d.dur ?? 1.6) : 0;
  // un empuje muy lento para que el cuadro nunca quede del todo quieto
  const empuje = interpolate(f, [0, dur], [1, 1.035], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <FondoEscena fondo={e.fondo} />
      {/* Tres bandas en posiciones fijas, como la referencia: el titular arriba
          (medido entre el 10% y el 25% del alto), el dibujo al medio (30-57%) y
          el tercer elemento abajo (70-85%). No va todo apilado en el centro. */}
      <AbsoluteFill style={{transform: `scale(${empuje})`, ...entrada(f, dur)}}>
        {e.titular ? (
          <div style={{position: 'absolute', top: '9%', left: 90, right: 90,
                       display: 'flex', justifyContent: 'center'}}>
            <Titulo t={e.titular} fondo={e.fondo} tam={e.tam ?? 56} ahora={t} fps={fps} />
          </div>
        ) : null}
        <div style={{position: 'absolute', top: '34%', bottom: '18%', left: 90, right: 90,
                     display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 34}}>
          {/* sin dibujo, los elementos ocupan la banda del medio */}
          {!d && e.elementos?.length
            ? e.elementos.map((el, i) => <Pieza key={i} e={el} t={t} sobre={false} fondo={e.fondo} />)
            : null}
          {d ? (
            <div style={{opacity: Math.min(1, entra(t, d.desde ?? e.desde, fps)),
                         transform: `scale(${0.94 + 0.06 * Math.min(1, entra(t, d.desde ?? e.desde, fps))})`}}>
              {d.clase === 'anillo' ? <Anillo valor={d.valor} ap={ap} fondo={e.fondo} /> : null}
              {d.clase === 'abanico' ? <Abanico n={d.n} ap={ap} /> : null}
              {d.clase === 'semana' ? <Semana ap={ap} /> : null}
              {d.clase === 'flujo' ? <Flujo ap={ap} fondo={e.fondo} /> : null}
            </div>
          ) : null}
        </div>
        {d && e.elementos?.length ? (
          <div style={{position: 'absolute', bottom: '11%', left: 90, right: 90,
                       display: 'flex', gap: 34, justifyContent: 'center'}}>
            {e.elementos.map((el, i) => (
              <Pieza key={i} e={el} t={t} sobre={false} fondo={e.fondo} />
            ))}
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Un whoosh por cada elemento que entra, bien por debajo de la voz. */
const Sonidos: React.FC<{escenas: Escena[]; desde: number}> = ({escenas, desde}) => {
  const {fps} = useVideoConfig();
  const golpes: number[] = [];
  for (const e of escenas) {
    if (e.tipo === 'pleno') {
      golpes.push(e.desde);
      if (e.titular?.tClave) golpes.push(e.titular.tClave);
      if (e.dibujo?.desde) golpes.push(e.dibujo.desde);
    }
    const els = e.tipo === 'sobre' ? e.elementos : e.tipo === 'pleno' ? e.elementos ?? [] : [];
    for (const el of els) {
      if (el.clase === 'check') el.items.forEach((i) => golpes.push(i.desde));
      else golpes.push(el.desde);
    }
  }
  const unicos = [...new Set(golpes.map((g) => Math.round((g - desde) * fps)))]
    .filter((f) => f >= 0)
    .sort((a, b) => a - b);
  return (
    <>
      {unicos.map((f, i) => (
        <Sequence key={i} from={Math.max(0, f - 3)} durationInFrames={24} layout="none">
          <Audio src={staticFile('sfx/whoosh-sube.wav')} volume={0.16} />
        </Sequence>
      ))}
    </>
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
      <Sonidos escenas={escenas} desde={desde} />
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
