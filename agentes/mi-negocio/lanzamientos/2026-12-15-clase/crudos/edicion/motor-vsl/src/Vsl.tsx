import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, FondoEscena, entrada} from './fondo';
import {Abanico, Anillo, Barras, Bola, Caida, Captura, Checklist, CifraGrande, Contraste, Fecha, Flujo, Marcas, Paralelo, Piso, Red, Rueda, Salto, Semana, TarjetaCifra, TarjetaNum, Titulo, Titular, Trio, avance, entra, flota, curvas, CURVA_DE} from './piezas';

export type Recorte = {x: number; y: number; ancho: number};

export type Elemento =
  | {clase: 'tarjeta'; n?: number; icono: string; titulo: string; bajada?: string; desde: number; chica?: boolean; tachado?: boolean}
  | {clase: 'cifra'; cifra: string; bajada?: string; desde: number}
  | {clase: 'titular'; t: Titular; desde: number; tam?: number}
  | {clase: 'check'; items: {texto: string; desde: number}[]}
  | {clase: 'captura'; src: string; ancho?: number; desde: number};

export type Dibujo = ({clase: 'anillo'; valor: string} | {clase: 'abanico'; n: number} | {clase: 'semana'} | {clase: 'flujo'} | {clase: 'cifraGrande'; simbolo?: string; cifra: string}
  | {clase: 'red'; nodos: string[]}
  | {clase: 'barras'; datos: {rot: string; valor: number; txt: string}[]}
  | {clase: 'marcas'; marcas: {nombre: string; dato: string; logo?: string}[]}) & {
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
// Medido sobre el master de la referencia: el video de la persona NUNCA está
// quieto. En 20 s la figura pasa de 191 a 156 px de ancho, un 18%, o sea unos
// 0,9% por segundo, más una deriva vertical. Mis planos eran el cuadro fijo, y
// por eso nuestros planos de cámara se movían 1,03 contra sus 1,60.
const RITMO = 0.009;

const Toma: React.FC<{
  video: string; desde: number; recorte?: Recorte; anchoToma: number;
  mov?: {desde: number; hasta: number; idx: number}; t: number;
}> = ({video, desde, recorte, anchoToma, mov, t}) => {
  const {width, fps} = useVideoConfig();
  const r = recorte ?? {x: 0, y: 0, ancho: anchoToma};
  const escala = width / r.ancho;

  let vivo = 1;
  let deriva = 0;
  if (mov) {
    const largo = Math.max(0.5, mov.hasta - mov.desde);
    const p = Math.max(0, Math.min(1, (t - mov.desde) / largo));
    const total = RITMO * largo;
    // alterna el sentido plano a plano, como hace la referencia
    const aleja = mov.idx % 2 === 0;
    vivo = 1 + total * (aleja ? 1 - p : p);
    deriva = (aleja ? 1 : -1) * 9 * (aleja ? 1 - p : p);
  }

  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#000'}}>
      <div style={{position: 'absolute', inset: 0,
                   transform: `scale(${vivo}) translateY(${deriva}px)`}}>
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
      </div>
    </AbsoluteFill>
  );
};

const Pieza: React.FC<{e: Elemento; t: number; sobre: boolean; fondo: Fondo; i?: number}> = ({
  e, t, sobre, fondo, i = 0,
}) => {
  const {fps} = useVideoConfig();
  const f = useCurrentFrame();
  const ap = (d: number) => entra(t, d, fps);
  // lo que ya entró no se queda clavado: deriva muy despacio, con su propia fase
  const vivo = flota(f, i, sobre ? 6 : 13);
  if (e.clase === 'tarjeta') {
    return <div style={vivo}><TarjetaNum n={e.n} icono={e.icono} titulo={e.titulo} bajada={e.bajada} ap={ap(e.desde)} chica={e.chica} tachado={e.tachado} /></div>;
  }
  if (e.clase === 'cifra') {
    // la cifra no aparece hecha: cuenta desde cero en tres cuartos de segundo
    return <div style={vivo}><TarjetaCifra cifra={e.cifra} bajada={e.bajada} ap={ap(e.desde)}
                         grande={!sobre}
                         cuenta={curvas.salida(avance(t, e.desde, 0.75))} /></div>;
  }
  if (e.clase === 'captura') {
    // a pantalla completa la banda del dibujo da 345 px de alto: una captura de
    // 760 de ancho mide 550 y se comia el titular
    return <Captura src={staticFile(e.src)} ancho={e.ancho ?? (sobre ? 460 : 520)}
                    ap={ap(e.desde)} f={f} i={i} />;
  }
  if (e.clase === 'check') {
    return <Checklist items={e.items.map((i) => ({texto: i.texto, ap: ap(i.desde)}))} />;
  }
  return (
    <div style={vivo}>
      <Titulo t={e.t} fondo={sobre ? 'sobre' : fondo} tam={e.tam ?? (sobre ? 38 : 72)}
              alinear={sobre ? 'left' : 'center'} ahora={t} fps={fps} />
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
        <Pieza key={i} e={el} t={t} sobre fondo="oscuro" i={i} />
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
  // cada dibujo con su curva: lineal se siente mecánico
  const crudo = d ? avance(t, d.desde ?? e.desde, d.dur ?? 1.6) : 0;
  const ap = d ? (curvas[CURVA_DE[d.clase] ?? 'salida'] ?? curvas.lineal)(crudo) : 0;
  // un empuje muy lento para que el cuadro nunca quede del todo quieto
  // el empuje más marcado: el cuadro nunca queda del todo quieto entre eventos
  const empuje = 1 + 0.065 * curvas.salida(Math.max(0, Math.min(1, f / Math.max(1, dur))));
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
            <Titulo t={e.titular} fondo={e.fondo} tam={e.tam ?? 72} ahora={t} fps={fps} />
          </div>
        ) : null}
        <div style={{position: 'absolute', top: '34%', bottom: '18%', left: 90, right: 90,
                     display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 34}}>
          {/* sin dibujo, los elementos ocupan la banda del medio */}
          {!d && e.elementos?.length
            ? e.elementos.map((el, i) => <Pieza key={i} e={el} t={t} sobre={false} fondo={e.fondo} i={i} />)
            : null}
          {d ? (
            <div style={{opacity: Math.min(1, entra(t, d.desde ?? e.desde, fps)),
                         transform: `scale(${0.74 + 0.26 * Math.min(1, entra(t, d.desde ?? e.desde, fps))}) translateY(${(1 - Math.min(1, entra(t, d.desde ?? e.desde, fps))) * 50}px)`}}>
              {d.clase === 'anillo' ? <Anillo valor={d.valor} ap={ap} fondo={e.fondo} /> : null}
              {d.clase === 'abanico' ? <Abanico n={d.n} ap={ap} /> : null}
              {d.clase === 'semana' ? <Semana ap={ap} /> : null}
              {d.clase === 'flujo' ? <Flujo ap={ap} fondo={e.fondo} /> : null}
              {d.clase === 'cifraGrande'
                ? <CifraGrande simbolo={d.simbolo} cifra={d.cifra}
                               ap={entra(t, d.desde ?? e.desde, fps)}
                               cuenta={curvas.salida(avance(t, d.desde ?? e.desde, 0.9))} />
                : null}
              {d.clase === 'red' ? <Red nodos={d.nodos} ap={ap} f={f} /> : null}
              {d.clase === 'barras' ? <Barras datos={d.datos} ap={ap} f={f} /> : null}
              {d.clase === 'marcas'
                ? <Marcas ap={ap} f={f}
                          marcas={d.marcas.map((m) => ({...m, logo: m.logo ? staticFile(m.logo) : undefined}))} />
                : null}
              {d.clase === 'caida' ? <Caida ap={ap} f={f} /> : null}
              {d.clase === 'contraste' ? <Contraste izq={d.izq} der={d.der} ap={ap} f={f} /> : null}
              {d.clase === 'bola' ? <Bola meses={d.meses ?? 5} ap={ap} f={f} /> : null}
              {d.clase === 'piso' ? <Piso ap={ap} f={f} /> : null}
              {d.clase === 'paralelo' ? <Paralelo ap={ap} f={f} /> : null}
              {d.clase === 'trio' ? <Trio items={d.items} ap={ap} f={f} /> : null}
              {d.clase === 'fecha' ? <Fecha dia={d.dia} mes={d.mes} hora={d.hora} ap={ap} f={f} /> : null}
              {d.clase === 'salto' ? <Salto de={d.de} a={d.a} ap={ap} f={f} /> : null}
              {d.clase === 'rueda' ? <Rueda ap={ap} f={f} /> : null}
              {d.clase === 'captura'
                ? <Captura src={staticFile(d.src)} ancho={d.ancho ?? 520} ap={ap} f={f} />
                : null}
            </div>
          ) : null}
        </div>
        {d && e.elementos?.length ? (
          <div style={{position: 'absolute', bottom: '11%', left: 90, right: 90,
                       display: 'flex', gap: 34, justifyContent: 'center'}}>
            {e.elementos.map((el, i) => (
              <Pieza key={i} e={el} t={t} sobre={false} fondo={e.fondo} i={i} />
            ))}
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** El sonido, copiado de lo que medí restándole la voz al master:
 *
 *   · 202 efectos en 279 s, uno cada 1,38 s, en dos familias
 *   · 97 impactos graves de 40 a 180 Hz, unos 50 ms
 *   · 105 whooshes agudos de 4 a 15 kHz, unos 40 ms
 *   · y una cama musical corriendo todo el tiempo, 11 dB bajo la voz
 *
 * Acá el whoosh va en cada corte de escena y el impacto en cada cosa que
 * aterriza. Antes había un solo whoosh y nada más.
 */
const Sonidos: React.FC<{escenas: Escena[]; desde: number; duracion: number}> = ({
  escenas, desde, duracion,
}) => {
  const {fps} = useVideoConfig();
  const cortes: number[] = [];
  const golpes: number[] = [];
  for (const e of escenas) {
    cortes.push(e.desde);
    if (e.tipo === 'pleno') {
      if (e.titular?.tClave) golpes.push(e.titular.tClave);
      if (e.dibujo?.desde) golpes.push(e.dibujo.desde);
    }
    const els = e.tipo === 'sobre' ? e.elementos : e.tipo === 'pleno' ? e.elementos ?? [] : [];
    for (const el of els) {
      if (el.clase === 'check') el.items.forEach((i) => golpes.push(i.desde));
      else golpes.push(el.desde);
    }
  }
  const aCuadros = (xs: number[]) =>
    [...new Set(xs.map((g) => Math.round((g - desde) * fps)))].filter((f) => f >= 0).sort((a, b) => a - b);
  return (
    <>
      <Audio src={staticFile('sfx/musica.wav')} volume={0.07} />
      {aCuadros(cortes).map((f, i) => (
        <Sequence key={`w${i}`} from={Math.max(0, f - 4)} durationInFrames={26} layout="none">
          <Audio src={staticFile('sfx/whoosh-sube.wav')} volume={0.2} />
        </Sequence>
      ))}
      {aCuadros(golpes).map((f, i) => (
        <Sequence key={`g${i}`} from={Math.max(0, f - 2)} durationInFrames={18} layout="none">
          <Audio src={staticFile('sfx/impacto.wav')} volume={0.26} />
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
  // el movimiento arranca de nuevo en cada plano donde se ve la toma
  const iMov = escenas.findIndex(
    (e) => (e.tipo === 'camara' || e.tipo === 'sobre') && t >= e.desde && t < e.hasta
  );
  const mov = iMov >= 0
    ? {desde: escenas[iMov].desde, hasta: escenas[iMov].hasta, idx: iMov}
    : undefined;

  return (
    <AbsoluteFill style={{backgroundColor: '#0a0a0a'}}>
      <Toma video={video} desde={desde} recorte={camara?.recorte} anchoToma={anchoToma} mov={mov} t={t} />
      <Sonidos escenas={escenas} desde={desde} duracion={duracion} />
      {escenas.map((e, i) => {
        if (e.tipo === 'camara') return null;
        const inicio = Math.round((e.desde - desde) * fps);
        // El largo llega hasta donde arranca la escena siguiente, NO se redondea
        // desde su propia duración: redondeando cada una por separado quedaba un
        // cuadro sin nadie encima entre escena y escena, y por ese agujero
        // asomaba la toma de Manu un fotograma.
        const sig = escenas[i + 1];
        const fin = sig ? Math.round((sig.desde - desde) * fps) : Math.round((e.hasta - desde) * fps);
        const largo = Math.max(1, fin - inicio);
        return (
          <Sequence key={i} from={inicio} durationInFrames={largo} layout="none">
            {e.tipo === 'sobre' ? <Sobre e={e} t={t} /> : <Pleno e={e} t={t} dur={largo} />}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
