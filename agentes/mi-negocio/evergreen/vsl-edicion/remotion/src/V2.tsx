import React from "react";
import {AbsoluteFill} from "remotion";
import * as L from "lucide-react";
import d from "./datos_v2.json";
import {armarPlanos, Destello, Detras, Esfera, Fila, hacerCue, Lado, Pecho, Persona, Prov, C} from "./kit";
import * as Z from "./piezas";
const {q, qe} = hacerCue(d.words as any);
const w = (f: string, x: string, de = 0, c?: string) => ({t: q(f, de), x, c});
const N = C.nar2;
const E: Record<string, [number, number]> = {
  meta: [q("con este testeador") - 0.05, q("te devuelvo toda")],
  pil: [q("te voy a mostrar por dentro") + 0.2, q("Lo primero") - 0.05],
  tb: [q("que se llama Test") - 0.05, q("que te arman todo")], listo: [q("Te buscan el producto") - 0.05, q("para que vos solamente")], sem: [q("Es el trabajo") + 0.1, q("Después está Genesis") - 0.05],
  gai: [q("Genesis AI", 26) - 0.1, q("Yo pagué")], ment: [q("de 55000") - 0.1, q("y todo eso más")], duda: [q("simplemente vos") - 0.05, q("el Ad", 42) - 0.05],
  radar: [q("el Ad", 42) - 0.05, q("que básicamente te muestra", 44)], funnel: [q("con Funnel Hacking") - 0.05, q("con qué escala")], road: [q("el Fast Roadmap") - 0.05, q("en orden para que")], camino: [q("lanzar tu propia") - 0.1, qe("largo plazo") + 0.1],
  red: [q("Laboratorios", 77.5) - 0.45, q("O sea es la red") - 0.02], marcas: [q("Tengo dos marcas"), q("y llevo más de 5")], cinco: [q("5 millones de dólares") - 0.05, qe("con e-commerce", 94) + 0.12],
  jose: [q("Por ejemplo José") + 0.35, q("O Lío") - 0.02], lio: [q("facturó 161") - 0.35, q("O también Andy") - 0.02], andi: [q("O también Andy") + 0.1, q("O también Carlitos") - 0.02], carl: [q("O también Carlitos") + 0.1, qe("un solo día", 113) + 0.1],
  reloj: [q("solamente 48 horas") - 0.05, qe("horas corriendo") + 0.2], precio: [q("78 dólares") - 0.15, qe("cuando vos quieras") + 0.15], opc: [q("no facturaste 5", 136) - 0.1, q("así que dale", 139)],
};
const R = (k: keyof typeof E) => ({t: E[k][0], fin: E[k][1]});
const DET = {plata: [q("te devuelvo toda"), q("No tenés nada") - 0.05], todo: [q("sabe absolutamente") - 0.05, q("Ese cerebro")], yo: [q("Pero no soy solo") - 0.03, E.jose[0]]} as Record<string, [number, number]>;
export const DETRAS2 = DET;
const lado = {ele: [q("y así elegís"), q("mirando lo que")], esc: [q("con qué escala"), qe("hace rato") + 0.12], meses: [q("O sea es la red") - 0.02, q("pero acá lo tenés")], mil: [q("miles y miles") - 0.3, E.precio[0]]} as Record<string, [number, number]>;
const fijos = [...Object.values(DET).map(([t, fin]) => ({t, fin, e: "frente"})), {t: lado.ele[0], fin: lado.ele[1], e: "izq"}, {t: lado.esc[0], fin: lado.esc[1], e: "der"}, {t: lado.meses[0], fin: lado.meses[1], e: "izq"}, {t: lado.mil[0], fin: lado.mil[1], e: "der"}];
const escenas = Object.values(E).sort((a, b) => a[0] - b[0]);
// el plano de atrás de Funnel Hacking no se ve: se calcula con el final anterior para no mover los cambios de cámara que siguen
const escP = escenas.map((x) => x === E.duda ? [q("vos le escribís") - 0.1, q("básicamente como si fuera yo")] as [number, number] : x === E.funnel ? [E.funnel[0], q("absolutamente todo de cómo")] as [number, number] : x);
const planos = armarPlanos(d.cortes, d.words as any, d.dur, fijos, escP);
const LL = (k: string) => ({t: lado[k][0], fin: lado[k][1]});
export const META2 = {escenas: E, det: DET, planos, lado, extra: {cta: q("Tocá el botón")}};
export const V2: React.FC = () => <Prov value={{v: "v2", planos, escenas, dur: d.dur}}><AbsoluteFill style={{background: "#000"}}>
  <Persona />
  <Pecho t={0.15} fin={E.meta[0]} a={[w("Si no facturas", "Si no facturás")]} b={[w("5 millones", "$5 millones", 0, N)]} tam={190} />
  <Z.Meta45 {...R("meta")} td={E.meta[0] + 0.15} tm={E.meta[0] + 0.7} />
  <Detras t={DET.plata[0]} fin={DET.plata[1]} id="v2_plata" x="TODA LA PLATA" tam={240} top={130} />
  <Pecho t={q("No tenés nada")} fin={qe("nada para perder") + 0.12} a={[w("No tenés nada", "No tenés")]} b={[w("nada para perder", "nada para perder")]} tam={130} />
  <Destello t={qe("nada para perder") + 0.12} />
  <Esfera t={E.pil[1] - 0.02}><Z.Pilares t={E.pil[0]} fin={E.pil[1] + 0.62} t0={E.pil[0] + 0.15} /></Esfera>
  <Pecho t={q("testeador en automático", 9)} fin={E.tb[0]} a={[w("testeador en", "Un testeador", 9)]} b={[w("en automático", "en automático", 9, N)]} />
  <Z.Tomas {...R("tb")} b="Test Builder · 13 agentes" w={1400} tomas={[{t: E.tb[0], src: "agentes", ini: 0.5, enq: [{t: 0, x: 880, y: 395, w: 1335}], marcas: [[1352, 715, 155], [1345, 615, 158], [1417, 515, 180], [1592, 445, 168], [1815, 427, 178], [2070, 485, 133], [1992, 1125, 158], [1617, 1203, 233], [1277, 1173, 155], [947, 1035, 145]].map(([x, y, w], i) => ({t: q("13 agentes", 12) + i * 0.07, fin: E.tb[1], tipo: "caja" as const, luz: false, x: x - 8, y: y - 24, w: w + 16, h: 48, r: 24}))}]} />
  <Pecho t={q("que te arman todo")} fin={E.listo[0]} a={[w("que te arman todo", "Todo el testeo de tu marca")]} b={[w("en automático", "en automático", 15, N)]} />
  <Z.Listo {...R("listo")} a="Te arman todo" items={[{t: q("Te buscan el producto"), x: "Producto", I: L.SearchCheck}, {t: q("investigación de mercado", 17), x: "Investigación", I: L.ChartColumn}, {t: q("la marca", 18), x: "Marca", I: L.Palette}, {t: q("la tienda", 18), x: "Tienda", I: L.Store}, {t: q("los anuncios", 18), x: "Anuncios", I: L.Megaphone}, {t: q("toda la campaña"), x: "Campaña", I: L.Target}]} />
  <Pecho t={q("para que vos solamente")} fin={E.sem[0]} a={[w("para que vos solamente", "Vos solamente")]} b={[w("la publiques", "la publicás", 20, N)]} />
  <Z.SemanasDia {...R("sem")} td={q("menos de un solo")} />
  <Z.Tomas {...R("gai")} b="Genesis AI" fondo="negro" tomas={[{t: E.gai[0], src: "genesis-ai", enq: [{t: 0, x: 525, y: 160, w: 1560}], marcas: [{t: E.gai[0] + 0.5, fin: E.gai[1], tipo: "linea", x: 1002, y: 903, w: 601}]}]} />
  <Z.Mentorias {...R("ment")} tn={q("55000")} />
  <Pecho t={q("lo que aplico")} fin={q("está cargado")} a={[w("lo que aplico", "Más todo lo que aplico")]} b={[w("en mis propias", "en mis marcas", 30, N)]} />
  <Detras t={DET.todo[0]} fin={DET.todo[1]} id="v2_todo" x={["SABE", "TODO"]} tam={270} top={100} />
  <Z.Tomas t={E.duda[0]} fin={E.radar[0]} b="Le escribís y te contesta como un mentor" tomas={[
    {t: E.duda[0], src: "gai-pregunta", ini: 4.6, vel: 5.5, enq: [{t: 0, x: 606, y: 700, w: 1400}], marcas: [{t: q("tu duda", 38), fin: q("te contesta", 38) + 0.2, tipo: "linea", x: 795, y: 963, w: 278}]},
    {t: q("te contesta", 38), src: "gai-respuesta", ini: 1, enq: [{t: 0, x: 595, y: 304, w: 1400}], marcas: [{t: q("te contesta", 38) + 0.4, fin: E.radar[0], tipo: "linea", x: 654, y: 462, w: 1184}, {t: q("te contesta", 38) + 0.8, fin: E.radar[0], tipo: "linea", x: 654, y: 497, w: 104}]},
  ]} />

  <Z.Tomas {...R("radar")} b="Ad Radar" tomas={[
    {t: E.radar[0], src: "ad-radar", ini: 1, enq: [{t: 0, x: 185, y: 325, w: 2240}], marcas: [{t: E.radar[0] + 0.25, fin: q("una biblioteca", 42), tipo: "linea", x: 210, y: 398, w: 762}, {t: q("una biblioteca", 42), fin: q("pero con esteroides", 42), tipo: "caja", x: 200, y: 1022, w: 2210, h: 392}]},
    {t: q("pero con esteroides", 42), src: "ad-radar", ini: 4.2, vel: 4, enq: [{t: 0, x: 185, y: 325, w: 2240}, {t: q("pero con esteroides", 42) + 0.2, x: 185, y: 112, w: 2240, d: 0.6}]},
  ]} />
  <Fila t={q("con qué productos")} fin={lado.ele[0]} items={[{t: q("con qué productos"), I: L.Package, x: "Qué productos escalan"}, {t: q("varios países"), I: L.Globe, x: "En varios países"}]} ancho={560} />
  <Lado {...LL("ele")} lado="izq" a={[w("y así elegís", "Elegís")]} b={[w("qué vender", "qué vender", 47, N)]} y={330} tam={150} />
  <Pecho t={q("replicar anuncios")} fin={qe("son ganadores") + 0.15} a={[w("replicar anuncios", "Replicás anuncios")]} b={[w("ganadores", "ganadores", 50, N)]} tam={150} />
  <Z.Tomas {...R("funnel")} b="Funnel Hacking" tomas={[
    {t: E.funnel[0], src: "funnel-reporte", ini: 1.4, vel: 1.8, enq: [{t: 0, x: 186, y: 325, w: 2240}], marcas: [{t: E.funnel[0] + 0.5, fin: q("elegís una marca", 55) - 0.05 + 0.1, tipo: "caja", x: 200, y: 584, w: 2212, h: 102}]},
    {t: q("elegís una marca", 55) - 0.05, src: "funnel-reporte", ini: 20, enq: [{t: 0, x: 186, y: 325, w: 2240}], marcas: [{t: q("elegís una marca", 55) - 0.05 + 0.05, fin: q("te muestra absolutamente", 55) - 0.05 + 0.1, tipo: "caja", x: 204, y: 741, w: 552, h: 114}]},
    {t: q("te muestra absolutamente", 55) - 0.05, src: "funnel-reporte", ini: 46, enq: [{t: 0, x: 186, y: 352, w: 2240}], marcas: [
      {t: q("qué anuncios corre"), fin: q("qué cantidad"), tipo: "caja", x: 202, y: 942, w: 716, h: 502, et: "Los anuncios"}, {t: q("qué cantidad"), fin: q("qué páginas"), tipo: "caja", x: 908, y: 362, w: 796, h: 136, r: 68}, {t: q("qué páginas"), fin: q("qué ofertas"), tipo: "caja", x: 1088, y: 950, w: 512, h: 484, et: "A dónde manda"},
      {t: q("qué ofertas"), fin: q("absolutamente todo para") + 0.15, tipo: "caja", x: 1770, y: 960, w: 640, h: 412, et: "Qué promete"}]},
    {t: q("absolutamente todo para") + 0.05, src: "funnel-reporte", ini: 80.3, enq: [{t: 0, x: 186, y: 345, w: 2240}], marcas: [{t: q("para saber"), fin: E.funnel[1], tipo: "caja", x: 202, y: 1070, w: 2208, h: 356}]},
  ]} />
  <Lado {...LL("esc")} lado="der" a={[w("con qué escala", "Con qué")]} b={[w("escala", "escala", 61, N), w("la persona", "el que ya vende", 61)]} y={180} tam={120} />
  <Z.Tomas {...R("road")} b="Fast Roadmap" tomas={[{t: E.road[0], src: "fast-roadmap", enq: [{t: 0, x: 500, y: 675, w: 1620}], marcas: [{t: q("Roadmap", 67), fin: E.road[1], tipo: "caja", x: 724, y: 694, w: 256, h: 84, r: 42, luz: false}]}]} />
  <Pecho t={q("en orden para que")} fin={E.camino[0]} a={[w("para que entiendas", "En orden, para entender")]} b={[w("cada paso", "cada paso", 70, N)]} />
  <Z.Camino {...R("camino")} pasos={[{t: q("lanzar tu propia"), I: L.Rocket, x: "Lanzás tu marca"}, {t: q("poder escalarla"), I: L.TrendingUp, x: "La escalás"}, {t: q("mediano"), I: L.CalendarRange, x: "Mediano y largo plazo"}]} />
  <Z.Red {...R("red")} nodos={[["Laboratorios", "Laboratorios"], ["importadores", "Importadores"], ["packaging", "Packaging"], ["logística", "Logística"], ["abogados", "Abogados"], ["contador", "Contador"], ["registro de", "ANMAT"], ["registro de cenaza", "SENASA"], ["de impi", "INPI"]].map(([a, x]) => ({t: q(a, 77.5), x}))} />
  <Lado {...LL("meses")} lado="izq" a={[w("solo tardás", "Solo, tardás")]} b={[w("meses o años", "meses o"), w("años en armar", "años", 85, N)]} y={320} tam={170} />
  <Pecho t={q("pero acá lo tenés")} fin={qe("todo para vos") + 0.12} a={[w("pero acá lo", "Acá lo tenés")]} b={[w("todo para vos", "todo para vos")]} />
  <Z.Marcas {...R("marcas")} sus={q("4000 suscriptores") - 0.1} />
  <Z.GolpeNegro {...R("cinco")} x="US$ 5 millones" sub="facturados con e-commerce" ts={q("facturados con", 94)} arriba="Más de" />
  <Detras t={DET.yo[0]} fin={DET.yo[1]} id="v2_yo" x="NO SOY SOLO YO" tam={222} top={130} />
  <Z.Caso {...R("jose")} nombre="José" dato="Solo en noviembre" td={q("solamente en noviembre")} monto={1000} tm={q("1000 millones")} que="de pesos facturados" prueba="jose" wp={860} pie="1 al 30 de noviembre" extra="+17.000 ventas" te={q("17000")} />
  <Z.Caso {...R("lio")} nombre="Lio" prueba="lio" dato="Su propio e-commerce" td={E.lio[0] + 0.3} monto={161} tm={q("161 millones")} que="en su segundo mes" I={L.Rocket} />
  <Z.Caso {...R("andi")} nombre="Andi" dato="Su propio e-commerce" td={q("con su e-commerce", 107)} pre="+$" monto={150} tm={q("150 millones")} que="de pesos facturados" prueba="andi" extra="Días de $6,6 millones" te={q("con días de 6")} />
  <Z.Caso {...R("carl")} nombre="Carlitos" dato="16 años" td={q("16 años")} pre="Casi $" monto={10} tm={q("casi 10")} que="en un solo día" I={L.CalendarCheck} />
  <Z.Desfile t={E.carl[1]} fin={qe("casos más", 118) + 0.3} />
  <Pecho t={q("Ahora lo vuelvo")} fin={E.reloj[0]} a={[w("Ahora lo vuelvo", "Ahora lo vuelvo a abrir")]} b={[w("con todo esto", "con todo esto adentro", 122, N)]} tam={116} />
  <Z.Reloj {...R("reloj")} a="Abierto solamente 48 horas" negro />
  <Fila t={q("todas estas herramientas")} fin={lado.mil[0]} items={[{t: q("herramientas"), I: L.Wrench, x: "Herramientas"}, {t: q("información", 127), I: L.BookOpen, x: "Información"}, {t: q("contactos", 127), I: L.Users, x: "Contactos"}]} />
  <Lado {...LL("mil")} lado="der" a={[w("lo pagan miles", "Muchos lo pagan", 126)]} b={[w("miles y miles", "miles"), w("de dólares para", "de dólares", 126)]} y={190} tam={140} />
  <Z.Precio {...R("precio")} ts={q("78 dólares")} sub="por mes" pie="Cancelás cuando quieras" tpie={q("podés cancelar")} />
  <Z.Opciones {...R("opc")} t1={E.opc[0] + 0.05} t2={q("devolver toda")} />
  <Z.Boton t={q("Tocá el botón")} fin={d.dur + 1} />
</AbsoluteFill></Prov>;
