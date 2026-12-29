import React from "react";
import {AbsoluteFill} from "remotion";
import * as L from "lucide-react";
import d from "./datos_v1.json";
import mapa from "./mapa_v1.json";
import {pegar, planosEstrictos, Barras, Camara, Carrusel, Contador, Destello, Detras, Esfera, Escena, Fila, hacerCue, Lado, Pecho, Persona, Prov, Titulo, C} from "./kit";
import * as Z from "./piezas";
const {q, qe} = hacerCue(d.words as any, mapa);
const w = (f: string, x: string, de = 0, c?: string) => ({t: q(f, de), x, c});
const N = C.nar2;

// ---- tiempos de las escenas a pantalla completa ----
const E: Record<string, [number, number]> = {
  tienda: [q("tu marca de"), q("vendiendo") - 0.05], ventas: [q("vendiendo") - 0.05, q("sin necesidad") - 0.05],
  marcas: [q("Hoy tengo 2"), q("y llevo más de 5")], cinco: [q("5 millones de dólares") - 0.05, qe("facturados", 26) + 0.15],
  consul: [q("donde trabajo con") - 0.05, q("y más de 15") - 0.02],
  jose: [q("Como por ejemplo José") + 0.3, q("En cambio") - 0.02], lio: [q("facturó 161") - 0.35, q("Andy lleva") - 0.02], andi: [q("Andy lleva"), q("y Carlitos") - 0.02], carl: [q("y Carlitos") + 0.05, qe("un solo día", 55) + 0.1],
  logo: [q("Génesis es el") - 0.05, q("Está armado") - 0.1], dias: [q("desde cero en menos", 70) - 0.05, qe("empezar a escalarla") + 0.1], pil: [q("se apoya en"), q("Primero") - 0.05],
  road: [q("Fast Roadmap", 79) - 0.1, q("donde te enseño")], camino: [q("búsqueda y validación") - 0.15, q("todo el paso a paso") + 0.1],
  tb: [q("El Test Builder", 94) - 0.05, q("que hacen el 80")], sem: [q("tardarías semanas") - 0.2, q("la investigación de mercado", 105) - 0.05], listo: [q("la investigación de mercado", 105) - 0.05, q("y vos solamente te")],
  gai: [q("Genesis AI", 112) - 0.1, q("que tiene cargado")], ment: [q("de más de 55", 117) - 0.1, q("Simplemente le")], duda: [q("Simplemente le") + 0.15, q("como si fuera yo")],
  radar: [q("el Ad Radar") - 0.05, q("con qué productos están")], funnel: [q("el funnel hacking") - 0.05, q("toda su estrategia") - 0.02],
  cont: [q("todos los contactos del rubro", 144) - 0.1, q("De laboratorios") - 0.02], red: [q("De laboratorios") - 0.02, q("absolutamente todo te lo")],
  c1: [q("El curso grabado"), q("en cualquier otro lado") + 0.3], c2: [q("Eso mínimo sale"), q("Genesis AI", 179) - 0.1], c3: [q("Tranquilamente la"), q("Y el Ad", 187) + 0.1], carr: [q("Y el Ad", 187) + 0.1, q("200 dólares") - 0.35], c4: [q("200 dólares") - 0.35, qe("entre los dos") + 0.1],
  red2: [q("tardar meses o años") - 0.6, q("lo valuamos") - 0.05], c5: [q("lo valuamos") - 0.05, qe("es de 3200 dólares", 201) + 0.2],
  precio: [qe("es de 3200 dólares", 201) + 0.2, q("No 3200") - 0.05], reloj: [q("solamente por 48", 222) - 0.05, q("esta es una oferta") - 0.1], reloj2: [q("solamente tenés 48") - 0.05, q("Y eso no es todo") - 0.05],
  bonus: [q("un tremendo bonus") - 0.15, q("básicamente vas a tener", 246)], envio: [q("servicio logístico") - 0.3, q("Vas a tener los envíos")], envio2: [q("Vas a tener los envíos"), q("y esto te ahorra") + 0.1], margen: [q("así teniendo") - 0.1, q("Pero lo mejor de todo") - 0.05],
  meta: [q("Si en 45 días") - 0.05, q("te devuelvo cada peso") - 0.05], opc: [q("o facturás 5") - 0.1, q("Es matemáticamente")],
};
pegar(E, d.cortes);
const R = (k: keyof typeof E) => ({t: E[k][0], fin: E[k][1]});
const DET = {catorce: [0.12, E.tienda[0]], humo: [q("ni humo") - 0.55, q("es lo que estoy haciendo yo")], peso: [q("te devuelvo cada peso") - 0.02, q("Sin preguntas") - 0.1]} as Record<string, [number, number]>;
export const DETRAS = DET;
const lado = {
  anos: [q("Vivo del"), E.marcas[0]], seg: [q("y más de 15"), qe("redes sociales") + 0.15], och: [q("que hacen el 80"), E.sem[0]], rep: [q("para que las puedas"), qe("para tu marca", 134) + 0.15],
  dosa: [q("a mí tardó") - 0.1, q("pero lo tenés")], tach: [q("No 3200") - 0.05, q("Menos de lo que")], ofe: [q("esta es una oferta") - 0.1, q("y agarrar una")], sabe: [q("Sabés qué incluye") - 0.1, q("Así que dale", 293)], contacto: [q("te voy a dejar mi contacto"), qe("te respondo personalmente") + 0.1],
} as Record<string, [number, number]>;
pegar(lado, d.cortes, E); pegar(DET, d.cortes, {...E, ...lado});
const fijos = [
  ...Object.values(DET).map(([t, fin]) => ({t, fin, e: "frente"})), 
  {t: lado.anos[0], fin: lado.anos[1], e: "der"}, {t: lado.seg[0], fin: lado.seg[1], e: "izq"}, {t: lado.och[0], fin: lado.och[1], e: "izq"}, {t: lado.rep[0], fin: lado.rep[1], e: "der"}, {t: lado.dosa[0], fin: lado.dosa[1], e: "izq"},
  {t: lado.tach[0], fin: lado.tach[1], e: "izq"}, {t: lado.ofe[0], fin: lado.ofe[1], e: "der"}, {t: lado.sabe[0], fin: lado.sabe[1], e: "izq"}, {t: lado.contacto[0], fin: lado.contacto[1], e: "der"},
].map((f) => f.t < 0.2 ? {...f, t: 0} : f);
const escenas = Object.values(E).sort((a, b) => a[0] - b[0]);
// el plano de atrás de Funnel Hacking no se ve: se calcula con el final anterior para no mover los cambios de cámara que siguen
const escP = escenas.map((x) => x === E.funnel ? [E.funnel[0], q("y básicamente cómo arman")] as [number, number] : x);
const planos = planosEstrictos(d.cortes, d.words as any, fijos, escP);
const LL = (k: string) => ({t: lado[k][0], fin: lado[k][1]});
export const META1 = {escenas: E, det: DET, planos, lado, extra: {sinExp: q("sin necesidad de tener experiencia"), cta: q("tocá el botón que"), fin: q("Tocá el botón acá")}};

export const V1: React.FC = () => <Prov value={{v: "v1", planos, escenas, dur: d.dur}}><AbsoluteFill style={{background: "#000"}}>
  <Persona />
  <Detras t={DET.catorce[0]} fin={DET.catorce[1]} id="v1_catorce" x={["14", "DÍAS"]} tam={310} top={130} />
  <Z.TiendaLista {...R("tienda")} ok={q("funcionando", 1)} />
  <Esfera t={E.ventas[1] - 0.02}><Z.Ventas t={E.ventas[0]} fin={E.ventas[1] + 0.62} /></Esfera>
  <Fila t={q("sin necesidad") + 0.3} fin={q("Y te voy a mostrar") - 0.05} items={[{t: q("experiencia previa"), I: L.X, x: "Sin experiencia", mal: true}, {t: q("tener contactos"), I: L.X, x: "Sin contactos", mal: true}, {t: q("miles de dólares en"), I: L.X, x: "Sin mentorías de miles de dólares", mal: true}]} ancho={470} />
  <Pecho t={q("en los próximos")} fin={qe("5 minutos") + 0.12} a={[w("en los próximos", "En los próximos")]} b={[w("5 minutos", "5"), {t: q("5 minutos") + 0.2, x: "minutos", c: N}]} tam={160} />
  <Destello t={qe("5 minutos") + 0.12} />
  <Pecho t={q("por qué tiene")} fin={qe("que me escuches") + 0.15} a={[w("por qué tiene", "¿Por qué")]} b={[w("que me escuches", "escucharme?")]} />
  <Lado {...LL("anos")} lado="der" a={[w("Vivo del", "Vivo del e-commerce")]} b={[w("hace más de 3", "hace"), w("más de 3", "+3"), w("años", "años", 20, N)]} y={200} tam={140} />
  <Z.Marcas {...R("marcas")} sus={q("4000 suscriptores") - 0.1} />
  <Z.GolpeNegro {...R("cinco")} x="US$ 5 millones" sub="facturados con e-commerce" ts={q("facturados", 26)} arriba="Más de" />
  <Z.Foto {...R("consul")} src="mesa" a="Trabajo con" b="dueños de marca" tb={q("dueños de marca")} />
  <Lado {...LL("seg")} lado="izq" b={[]} y={300}><Contador t={q("y más de 15") + 0.1} hasta={15000} pre="+" tam={210} color="#fff" /><div style={{fontFamily: "Inter Tight V", fontSize: 60, fontWeight: 700, color: N, letterSpacing: "-0.03em"}}>seguidores en mis redes</div></Lado>
  <Pecho t={q("exactamente lo mismo") - 0.2} fin={E.jose[0]} a={[w("exactamente lo", "Mis alumnos hacen")]} b={[{t: q("lo mismo", 38), x: "lo mismo"}]} />
  <Z.Caso {...R("jose")} nombre="José" dato="Solo en noviembre" td={q("solamente en noviembre", 41)} monto={1000} tm={q("mil millones")} que="de pesos facturados" prueba="jose" wp={860} pie="1 al 30 de noviembre" extra="+17.000 pedidos" te={q("17000 pedidos")} />
  <Z.Caso {...R("lio")} nombre="Lio" prueba="lio" dato="Su propio e-commerce" td={E.lio[0] + 0.3} monto={161} tm={q("161 millones")} que="en su segundo mes" I={L.Rocket} />
  <Z.Caso {...R("andi")} nombre="Andi" dato="Su propio e-commerce" td={q("facturados con su e-commerce", 50)} pre="+$" monto={150} tm={q("150 millones")} que="de pesos facturados" prueba="andi" extra="Días de $6,6 millones" te={q("con días de 6")} />
  <Z.Caso {...R("carl")} nombre="Carlitos" dato="16 años" td={q("16 años")} monto={10} tm={q("10 millones", 55)} que="en un solo día" I={L.CalendarCheck} />
  <Z.Desfile t={E.carl[1]} fin={qe("muchísimos casos más") + 0.35} />
  <Detras t={DET.humo[0]} fin={DET.humo[1]} id="v1_humo" x={["NO ES", "HUMO"]} tam={250} top={120} />
  <Z.Logo {...R("logo")} />
  <Pecho t={q("con o sin")} fin={q("pueda armar")} a={[w("con o sin", "Con o sin")]} b={[w("experiencia", "experiencia", 67, N)]} />
  <Z.DiasEscala {...R("dias")} t14={q("14 días", 70)} te={q("escalarla")} />
  <Z.Pilares {...R("pil")} t0={q("6 pilares")} />
  <Z.Tomas {...R("road")} n="1" b="Fast Roadmap" tomas={[{t: E.road[0], src: "fr-road", vel: 0.9, enq: [{t: 0, x: 500, y: 675, w: 1620}], marcas: [{t: q("Roadmap", 78), fin: E.road[1], tipo: "caja", x: 724, y: 694, w: 256, h: 84, r: 42, luz: false}]}]} />
  <Pecho t={q("lo más rápido")} fin={E.camino[0]} a={[w("lo más rápido", "Desde cero,")]} b={[w("lo más rápido", "lo más"), w("rápido", "rápido posible", 84, N)]} tam={120} />
  <Z.Camino {...R("camino")} pasos={[{t: q("búsqueda y validación"), I: L.SearchCheck, x: "Producto validado"}, {t: q("investigación de mercado", 87), I: L.ChartColumn, x: "Investigación"}, {t: q("sistemas de oferta"), I: L.BadgePercent, x: "Oferta"}, {t: q("branding"), I: L.Palette, x: "Branding"}, {t: q("tienda online"), I: L.Store, x: "Tienda online"}, {t: q("anuncios", 90), I: L.Megaphone, x: "Anuncios"}]} />
  <Z.Tomas {...R("tb")} n="2" b="Test Builder · 13 agentes" w={1400} tomas={[{t: E.tb[0], src: "fr-ag", ini: 0.5, enq: [{t: 0, x: 880, y: 395, w: 1335}], marcas: [[1352, 715, 155], [1345, 615, 158], [1417, 515, 180], [1592, 445, 168], [1815, 427, 178], [2070, 485, 133], [1992, 1125, 158], [1617, 1203, 233], [1277, 1173, 155], [947, 1035, 145]].map(([x, y, w], i) => ({t: q("13 agentes", 95) + i * 0.07, fin: E.tb[1], tipo: "caja" as const, luz: false, x: x - 8, y: y - 24, w: w + 16, h: 48, r: 24}))}]} />
  <Lado {...LL("och")} lado="izq" b={[]} y={240}><Contador t={q("80%")} hasta={80} suf="%" tam={300} color={N} dur={0.9} /><div style={{fontFamily: "Inter Tight V", fontSize: 66, fontWeight: 800, color: "#fff", letterSpacing: "-0.04em", lineHeight: 1.05}}>del trabajo pesado,<br />hecho por la IA</div></Lado>
  <Z.SemanasDia {...R("sem")} td={q("menos de un día")} />
  <Z.Listo {...R("listo")} a="Te lo arma en automático" items={[{t: q("la investigación de mercado", 105), x: "Investigación", I: L.ChartColumn}, {t: q("la marca", 106), x: "Marca", I: L.Palette}, {t: q("la tienda", 106), x: "Tienda", I: L.Store}, {t: q("los anuncios", 106), x: "Anuncios", I: L.Megaphone}, {t: q("la campaña"), x: "Campaña", I: L.Target}]} />
  <Pecho t={q("y vos solamente te")} fin={qe("encargar de publicarla") + 0.15} a={[w("y vos solamente te", "Vos solamente")]} b={[w("publicarla", "la publicás", 109, N)]} />
  <Z.Tomas {...R("gai")} n="3" b="Genesis AI" fondo="negro" tomas={[{t: E.gai[0], src: "fr-gen", enq: [{t: 0, x: 525, y: 160, w: 1560}], marcas: [{t: q("inteligencia artificial", 112), fin: E.gai[1], tipo: "linea", x: 1002, y: 903, w: 601}]}]} />
  <Pecho t={q("todo lo que aplico", 113)} fin={E.ment[0]} a={[w("todo lo que aplico", "Tiene cargado", 113)]} b={[w("lo que aplico", "todo lo que aplico", 113), w("en mis marcas", "en mis marcas", 113, N)]} tam={100} />
  <Z.Mentorias {...R("ment")} tn={q("55000", 117)} />
  <Z.Tomas t={E.duda[0]} fin={E.radar[0]} b="Le escribís y te contesta como un mentor" tomas={[
    {t: E.duda[0], src: "gai-pregunta", ini: 4.6, vel: 5.5, enq: [{t: 0, x: 606, y: 700, w: 1400}], marcas: [{t: q("tu duda", 121), fin: q("te contesta", 122) + 0.2, tipo: "linea", x: 795, y: 963, w: 278}]},
    {t: q("te contesta", 122), src: "fr-res", ini: 0.2, paso: "sube", enq: [{t: 0, x: 595, y: 304, w: 1400}], marcas: [{t: q("te contesta", 122) + 0.4, fin: E.radar[0], tipo: "linea", x: 654, y: 462, w: 1184}, {t: q("te contesta", 122) + 0.8, fin: E.radar[0], tipo: "linea", x: 654, y: 497, w: 104}]},
  ]} />
  <Z.Tomas {...R("radar")} n="4" b="Ad Radar" tomas={[
    {t: E.radar[0], src: "ad-radar", ini: 1, pie: {src: "pie-radar", y: 1440}, enq: [{t: 0, x: 185, y: 325, w: 2240}, {t: q("con esteroides", 126) - 0.35, x: 185, y: 1000, w: 2240, d: 1.5}], marcas: [{t: q("Ad Radar") + 0.1, fin: q("una biblioteca", 126) - 0.1, tipo: "linea", x: 210, y: 398, w: 762}, {t: q("una biblioteca", 126), fin: E.radar[1], tipo: "caja", x: 198, y: 1022, w: 2210, h: 860}]},
  ]} />
  <Fila t={q("afuera", 129)} fin={lado.rep[0]} items={[{t: q("todos los países"), I: L.Globe, x: "Todos los países"}, {t: q("qué anuncios le"), I: L.Megaphone, x: "Qué anuncios"}, {t: q("qué funnels"), I: L.Filter, x: "Qué funnels"}]} />
  <Lado {...LL("rep")} lado="der" a={[w("para que las puedas", "Lo que funciona,")]} b={[w("replicar", "replicalo", 133), w("para tu marca", "en tu marca", 133, N)]} y={190} tam={128} />
  <Z.Tomas {...R("funnel")} n="5" b="Funnel Hacking" tomas={[
    {t: E.funnel[0], src: "fr-busca", ini: 1.4, vel: 1.8, enq: [{t: 0, x: 186, y: 325, w: 2240}], marcas: [{t: E.funnel[0] + 0.5, fin: q("elegís una marca", 137) - 0.05 + 0.1, tipo: "caja", x: 200, y: 584, w: 2212, h: 102}]},
    {t: q("elegís una marca", 137) - 0.05, src: "fr-lista", ini: 1, enq: [{t: 0, x: 186, y: 325, w: 2240}], marcas: [{t: q("elegís una marca", 137) - 0.05 + 0.05, fin: q("te muestra cómo", 137) - 0.05 + 0.1, tipo: "caja", x: 204, y: 741, w: 552, h: 114}]},
    {t: q("te muestra cómo", 137) - 0.05, paso: "sube", src: "fr-mapa", enq: [{t: 0, x: 186, y: 352, w: 2240}], marcas: [
      {t: q("sus anuncios", 137), fin: q("sus páginas", 137), tipo: "caja", x: 202, y: 942, w: 716, h: 502, et: "Los anuncios"}, {t: q("sus páginas", 137), fin: q("su oferta", 137), tipo: "caja", x: 1088, y: 950, w: 512, h: 484, et: "A dónde manda"},
      {t: q("su oferta", 137), fin: E.funnel[1], tipo: "caja", x: 1770, y: 960, w: 640, h: 412, et: "Qué promete"}]},
  ]} />
  <Pecho t={q("toda su estrategia")} fin={q("Y sexto")} a={[w("toda su", "Toda su")]} b={[w("estrategia de marketing", "estrategia", 140, N)]} />
  <Z.Icon1 {...R("cont")} I={L.Users} a="Sexto" b="Todos los contactos del rubro" tb={q("todos los contactos del rubro", 144)} />
  <Z.Red {...R("red")} nodos={[["laboratorios", "Laboratorios"], ["importadores", "Importadores"], ["packaging", "Packaging"], ["logística", "Logística"], ["abogado", "Abogado"], ["contador", "Contador"], ["de registro de", "ANMAT"], ["de SENASA", "SENASA"], ["de INPI", "INPI"]].map(([a, x]) => ({t: q(a, 146.8), x}))} />
  <Lado {...LL("dosa")} lado="izq" a={[w("a mí tardó", "A mí me llevó")]} b={[w("dos años", "2 años", 155, N)]} y={330} tam={200} />
  <Pecho t={q("cuánto vale cada")} fin={qe("por separado", 160) + 0.15} a={[w("cuánto vale cada", "Por separado")]} b={[w("cuánto vale cada", "¿cuánto"), w("vale cada", "vale?", 160, N)]} tam={150} />
  <Z.Cuenta tramos={["c1", "c2", "c3"].map((k) => R(k as any))} tt={q("Y sumando")} filas={[{t: q("800 dólares"), x: "Curso grabado", n: 800}, {t: q("500 dólares", 170), x: "Test Builder", n: 500}, {t: q("1000 dólares", 180), x: "Genesis AI", n: 1000}, {t: q("200 dólares", 188), x: "Ad Radar + Funnel Hacking", n: 200}, {t: q("700 dólares", 193), x: "Contactos del rubro", n: 700}]} />
  <Pecho t={q("específicamente con mi")} fin={q("no existe en")} a={[w("específicamente con", "Diseñado con mi equipo")]} b={[w("para e-commerce", "para e-commerce", 173, N)]} tam={112} />
  <Pecho t={q("no existe en")} fin={E.c2[0]} a={[w("no existe en", "No existe en ningún otro")]} b={[w("programa argentino", "programa argentino")]} tam={112} />
  <Pecho t={q("55000", 179)} fin={q("y todo lo que aplico", 180)} a={[w("en mentorías", "en mentorías", 180)]} b={[w("55000", "+US$ 55.000", 179, N)]} tam={150} />
  <Pecho t={q("adentro de una sola")} fin={E.c3[0]} a={[w("adentro de", "Todo adentro de")]} b={[w("una sola inteligencia", "una sola IA", 183, N)]} tam={140} />
  <Escena {...R("carr")}><div style={{display: "flex", flexDirection: "column", alignItems: "center", gap: 30}}><Titulo t={E.carr[0]} b="Cómo escala y cómo vende cada marca" tam={74} /><Carrusel w={1500} h={806} tiempos={[E.carr[0], q("con el", 188)]} pantallas={[<Camara src="ad-radar" en={E.carr[0]} ini={1} w={1482} h={788} enq={[{t: 0, x: 185, y: 1012, w: 2240}]} pie={{src: "pie-radar", y: 1440}} />, <Camara src="fr-mapa" en={E.carr[0]} w={1482} h={788} enq={[{t: 0, x: 186, y: 325, w: 2240}]} marcas={[{t: q("cómo escala", 188), fin: q("cómo vende", 188), tipo: "caja", x: 908, y: 362, w: 796, h: 136, r: 68}, {t: q("cómo vende", 188), fin: E.carr[1], tipo: "caja", x: 200, y: 872, w: 2212, h: 580}]} />]} /></div></Escena>
  <Z.Cuenta tramos={["c4"].map((k) => R(k as any))} tt={q("Y sumando")} filas={[{t: q("800 dólares"), x: "Curso grabado", n: 800}, {t: q("500 dólares", 170), x: "Test Builder", n: 500}, {t: q("1000 dólares", 180), x: "Genesis AI", n: 1000}, {t: q("200 dólares", 188), x: "Ad Radar + Funnel Hacking", n: 200}, {t: q("700 dólares", 193), x: "Contactos del rubro", n: 700}]} />
  <Z.Red {...R("red2")} malo={{t: E.red2[0] + 0.1, fin: q("armar tu propia red"), x: "Meses o años buscando"}} nodos={["Laboratorios", "Importadores", "Packaging", "Logística", "Abogado", "Contador", "Registros"].map((x, i) => ({t: q("armar tu propia red") + 0.15 + i * 0.14, x}))} />
  <Z.Cuenta tramos={["c5"].map((k) => R(k as any))} tt={q("Y sumando")} filas={[{t: q("800 dólares"), x: "Curso grabado", n: 800}, {t: q("500 dólares", 170), x: "Test Builder", n: 500}, {t: q("1000 dólares", 180), x: "Genesis AI", n: 1000}, {t: q("200 dólares", 188), x: "Ad Radar + Funnel Hacking", n: 200}, {t: q("700 dólares", 193), x: "Contactos del rubro", n: 700}]} />
  <Z.Precio {...R("precio")} tv={E.precio[0]} ts={q("78 dólares", 206)} sub="por mes" />
  <Z.Tachados {...LL("tach")} ps={[{t: q("3200", 211), x: "US$ 3.200"}, {t: q("no 1000"), x: "US$ 1.000"}, {t: q("no 500"), x: "US$ 500"}]} t78={q("78 dólares", 212)} />
  <Pecho t={q("Menos de lo que")} fin={qe("un sábado") + 0.15} a={[w("Menos de lo que", "Menos que")]} b={[w("dos salidas", "dos salidas"), w("un sábado", "un sábado", 216, N)]} tam={116} />
  <Pecho t={q("algo muy importante") - 0.1} fin={q("Y es que este")} a={[w("algo muy", "Algo")]} b={[w("muy importante", "muy importante")]} />
  <Z.Reloj {...R("reloj")} a="Este precio dura 48 horas" b="Después vuelve a su precio normal" tb={q("vuelve a su precio")} negro />
  <Lado {...LL("ofe")} lado="der" a={[w("oferta de lanzamiento", "Oferta de")]} b={[w("lanzamiento", "lanzamiento", 228, N)]} y={220} tam={132} />
  <Pecho t={q("casos de éxito")} fin={qe("casos de éxito posibles") + 0.2} a={[w("casos de éxito", "La mayor cantidad de")]} b={[w("casos de éxito", "casos de"), w("éxito", "éxito", 233, N)]} />
  <Z.Reloj {...R("reloj2")} a="Desde que ves este video" />
  <Z.Icon1 {...R("bonus")} I={L.Gift} a="Si entrás ahora te llevás" b="Un bonus" tb={q("bonus", 243)} entra="blur" sale="sube" fondo="negro" />
  <Z.Icon1 {...R("envio")} I={L.Truck} a="Acceso a nuestro" b="Servicio logístico" tb={q("logístico", 247)} />
  <Z.Icon1 {...R("envio2")} I={L.PackageCheck} a="Los envíos" b="más baratos del mercado" tb={q("más baratos")} />
  <Pecho t={q("cientos de miles")} fin={E.margen[0]} a={[w("cientos de miles", "Te ahorra")]} b={[w("cientos de miles", "cientos de miles"), w("de pesos en cada", "de pesos", 250, N)]} tam={112} />
  <Z.Margen {...R("margen")} tm={q("más margen")} />
  <Z.Meta45 {...R("meta")} td={q("45 días", 257)} tm={q("5 millones de pesos", 258)} />
  <Detras t={DET.peso[0]} fin={DET.peso[1]} id="v1_peso" x={["CADA", "PESO"]} tam={270} top={100} />
  <Fila t={q("Sin preguntas") - 0.1} fin={q("Pensalo bien") - 0.1} items={[{t: q("Sin preguntas"), I: L.Check, x: "Sin preguntas"}, {t: q("sin cosas raras"), I: L.Check, x: "Sin cosas raras"}, {t: q("sin letra chica"), I: L.Check, x: "Sin letra chica"}]} />
  <Z.Opciones {...R("opc")} t1={E.opc[0] + 0.05} t2={q("recuperás")} />
  <Fila t={q("es que apliques")} fin={q("Si lo haces y no") - 0.05} items={[{t: q("apliques"), I: L.Hammer, x: "Aplicás"}, {t: q("mires las"), I: L.Play, x: "Mirás las clases"}, {t: q("los pasos y"), I: L.ListChecks, x: "Seguís los pasos"}, {t: q("te comprometas"), I: L.Flame, x: "Te comprometés"}]} ancho={405} />
  <Z.Tildes {...LL("sabe")} lado="izq" items={[{t: q("qué incluye"), x: "Qué incluye"}, {t: q("cuánto vale", 288), x: "Cuánto vale"}, {t: q("garantía total"), x: "Garantía total"}, {t: q("el precio va a subir"), x: "Sube en 48 horas"}]} />
  <Z.Boton t={q("tocá el botón que")} fin={q("completás los datos")} />
  <Fila t={q("completás los datos")} fin={qe("se acaba el tiempo") + 0.15} items={[{t: q("completás los datos"), I: L.CreditCard, x: "Completás tus datos"}, {t: q("empezás hoy"), I: L.Rocket, x: "Empezás hoy mismo"}]} ancho={560} />
  <Pecho t={q("un plan con más")} fin={q("o tenés alguna duda")} a={[w("un plan con más", "¿Querés")]} b={[w("más acompañamiento", "más"), w("acompañamiento", "acompañamiento?", 301, N)]} tam={120} />
  <Lado {...LL("contacto")} lado="der" a={[{t: q("te respondo personalmente") - 1, x: "Escribime"}]} b={[w("te respondo personalmente", "y te respondo"), w("personalmente", "yo", 308, N)]} y={200} tam={84} />
  <Z.Boton t={q("Dale son 48")} fin={d.dur + 1} />
</AbsoluteFill></Prov>;
