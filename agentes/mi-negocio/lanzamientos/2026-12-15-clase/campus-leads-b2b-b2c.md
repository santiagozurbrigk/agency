# Leads B2C y B2B de la clase del 15/12 en el campus

Para la sesión de Claude Code conectada al repo del campus. Escrito el 06/12/2026 con la base real (proyecto de Supabase `zanwrwysbmvgytfzymaz`), leída ese día en solo lectura. No se cambió nada en el campus. La landing ya se cambió (sección 5): **la sesión del campus tiene que aplicar los pasos 1 y 2 de la sección 6 antes de que entren registros**, si no, la respuesta de ahorro de la landing Lite se pierde.

**Objetivo:** que en el módulo de leads se vea de cada registrado de la clase del 15/12 **qué tipo de lead es** (B2C o B2B) y **de dónde viene** (landing Lite u OS, versión del titular y anuncio), y que se pueda filtrar, trabajar y medir por esas dos cosas.

---

## 1. Lo que ya existe (no hay que crearlo)

| Qué | Dónde | Estado |
|---|---|---|
| El ciclo `clase-15-12` | `launches` (funnel `webinar`, `is_current = true`) | Creado. **0 registros todavía**: no hay que migrar nada |
| La versión de la landing | `lead_launches.variant` | `ingest_optin` ya guarda `variant` (o `tracking.ab`): `a1`…`a3` = Lite, `b1`…`b3` = OS |
| El anuncio | `lead_launches.tracking` (UTM, `ad_id`, `fbclid`) y `lead_launches.source` | Ya se guarda |
| Las visitas por versión | `landing_visits.variant` | Ya se guarda |
| El carril de la oferta | `lead_launches.lane` (`os`, `lite`, `sin_llamada`) | Existe (lo usa el evergreen) |
| ¿Califica? | `lead_launches.califica` = `private.califica(inversion_meta)`: invierte 100 USD/día o más | Existe, **pensado para un solo avatar** (ver 2.3) |

Lo que falta: guardar el **segmento**, guardar la **landing** sin depender de la letra de la versión, un **catálogo de versiones** para mostrar nombres y titulares, y las vistas.

---

## 2. Decisiones de diseño

### 2.1 Dos datos separados: origen y segmento

| | **Origen** (de dónde viene) | **Segmento** (qué tipo de lead es) |
|---|---|---|
| Qué es | Landing (Lite/OS) + versión (a1…b3) + fuente/anuncio | B2C o B2B |
| De dónde sale | La URL por la que entró | Lo que la persona declara (inversión en Meta, después la aplicación) o lo que corrige el SDR |
| ¿Cambia? | No: queda el del **primer** registro | Sí: se puede corregir |

**No se usa la landing para decidir el segmento.** Alguien que entra por un anuncio de Lite y invierte 500 USD/día es B2B. Ese cruce es justamente el dato que sirve para saber si cada anuncio trae al avatar que buscaba.

Equivalencia con las ofertas (de `ventas/llamadas-b2b-b2c/README.md` y las landings):

| Segmento | Avatar | Landing pensada para él | Oferta / carril |
|---|---|---|---|
| **B2C** | Arranca de cero o vende sin estabilidad | A · `/lite` | Genesis Lite → `lane = 'lite'` |
| **B2B** | Ya vende con marca y quiere escalar | B · `/os` | Genesis OS → `lane = 'os'` |

### 2.2 La pregunta de cada landing y la regla del segmento

Cada landing hace **una pregunta distinta** al final del registro, y tocar una respuesta envía el registro (no hay botón de enviar).

**Landing A · Lite (B2C):** `ahorro` — «¿Cuánto tenés ahorrado hoy, en dólares, para arrancar tu ecommerce de químicos?»

| Respuesta | Segmento | Lead para Meta |
|---|---|---|
| Más de USD 3.000 | B2C | Sí |
| Entre USD 1.000 y 3.000 | B2C | Sí |
| Entre USD 500 y 1.000 | B2C | No |
| Menos de USD 500 | B2C | No |
| No tengo ahorros | B2C | No |

**Landing B · OS (B2B):** `inversion_meta` — «¿Cuánto estás invirtiendo en Meta por día?» (la de siempre)

| Respuesta | Segmento | Lead para Meta |
|---|---|---|
| 0, todavía no tengo marca | B2C | No |
| Menos de 100 dólares | B2C | No |
| De 100 a 200 dólares | B2B **[DECIDIR]** | Sí |
| De 200 a 500 · De 500 a 1.000 · Más de 1.000 dólares | B2B | Sí |

Consecuencia (confirmada): **todo el que entra por Lite queda B2C**, porque la pregunta de ahorro no distingue a un dueño de marca. Si uno de esos ya vende, lo corrige el SDR a mano (`segment_source = 'manual'`) o lo corrige la aplicación. En OS sí se detecta al B2C que entró por el anuncio equivocado.

La landing ya manda el `segmento` calculado; la base lo recalcula si falta (3.3). Prioridad, de mayor a menor: **manual** (SDR o closer) → **aplicación** (facturación) → **registro**. Una fuente de menor prioridad nunca pisa a una mayor. Se guarda de dónde salió (`segment_source`).

### 2.3 «Califica» pasa a ser por segmento

Hoy `califica = false` para todo el que invierte menos de 100 USD/día. Con dos ofertas eso deja a todos los B2C como «no califica», cuando son el público de Lite.

- `califica` sigue significando «invierte 100 USD/día o más» **solo para no romper el 17/11 y los reportes viejos**.
- Lo que se muestra en el módulo de leads del 15/12 es el **segmento**, no «califica / no califica».
- **[DECIDIR]** ¿Hay registrados que no sirven para ninguna oferta (por ejemplo «0, todavía no tengo marca» sin capital)? Si sí, eso lo marca el SDR con el `subavatar = 'sin_capital'` o `'afuera'` que ya existe, no la landing.

---

## 3. Cambios en la base

SQL orientativo; ajustalo al estilo de las migraciones del campus.

### 3.1 Columnas nuevas en `lead_launches`

```sql
alter table lead_launches
  add column segment text check (segment in ('b2c','b2b')),
  add column segment_source text check (segment_source in ('optin','aplicacion','manual')),
  add column landing text,   -- 'lite' | 'os' (texto libre: el próximo webinar puede tener otras)
  add column ahorro text;    -- respuesta de la landing Lite (cuánto tiene ahorrado para arrancar)
create index lead_launches_launch_segment on lead_launches(launch_id, segment);
create index lead_launches_launch_landing on lead_launches(launch_id, landing);
```

`landing` se guarda explícita porque la letra de la versión **no significa lo mismo en cada ciclo** (en el 17/11 `a2`, `b1`, `c1` y `d1` eran otros tests). Si no viene en el payload, se deriva de la versión con el catálogo (3.2).

### 3.2 Catálogo de versiones por ciclo

Para mostrar «OS · b2 · *…sin que el CPA te coma el margen*» en vez de solo `b2`.

```sql
create table landing_variants (
  launch_id text not null references launches(id) on update cascade,
  variant text not null,                 -- a1 … b3
  landing text not null,                 -- lite | os
  landing_name text not null,            -- «A · Genesis Lite» | «B · Genesis OS»
  target_segment text check (target_segment in ('b2c','b2b')),
  headline text not null default '',     -- el titular, sin HTML
  subheadline text not null default '',  -- la bajada, sin HTML (también cambia entre versiones)
  active boolean not null default true,
  primary key (launch_id, variant)
);
```

Carga del 15/12 (titulares y bajadas de `mi-negocio/landing/index.html`, objeto `VERSIONES`; si se cambia un texto en la landing, se cambia también acá):

| variant | landing | target | headline | subheadline |
|---|---|---|---|---|
| a1 | lite | b2c | Cómo llegar a tu primer millón por día estable con un ecommerce de químicos, sin perder plata en testeos a ciegas | Los químicos se terminan y se vuelven a comprar. Te muestro cómo elegir el producto con criterio y hacer que cada cliente te compre todos los meses: eso se llama modelo de suscripción. |
| a2 | lite | b2c | Cómo llegar a tu primer millón por día estable con un ecommerce de químicos y vivir del ecom sin depender de un winner | Un químico se termina y hay que reponerlo. En vez de buscar clientes nuevos todos los días, hacés que el que ya te compró te vuelva a comprar solo, cada mes. Eso se llama modelo de suscripción, y te enseño a armarlo desde tu primer producto. |
| a3 | lite | b2c | Cómo llegar a tu primer millón por día estable con un ecommerce de químicos, con el modelo que en Argentina casi nadie usa | Yo lo uso en mis marcas: 3.943 clientes me compran todos los meses y facturo $275M por mes con 40% de margen. Se llama modelo de suscripción, y te muestro paso a paso cómo aplicarlo desde tu primer producto. |
| b1 | os | b2b | Cómo escalar tu ecommerce de químicos a $100M por mes sin depender de renovar creativos todas las semanas | Con clientes que te compran todos los meses: eso se llama modelo de suscripción. Y si ya tenés una base de clientes, ahí están tus primeros suscriptores. Te muestro el panel real de mis marcas. |
| b2 | os | b2b | Cómo escalar tu ecommerce de químicos a $100M por mes sin que el CPA te coma el margen | Yo tengo $50.000 de CPA y facturo $275M por mes con 40% de margen. Me cierra porque cada cliente me compra todos los meses: el modelo de suscripción. Te muestro cómo pasar tu marca sin frenar lo que hoy vendés. |
| b3 | os | b2b | Cómo escalar tu ecommerce de químicos a $100M por mes con el modelo que en Argentina casi nadie usa | Pasé de $60M a $275M por mes con 40% de margen, con 3.943 clientes que me compran todos los meses. Se llama modelo de suscripción, y ningún mentor en Argentina te lo muestra con sus propias marcas. |

Sumá también una fila en `landing_tests`: `titulares-15-12`, «Lite y OS · 3 titulares cada una», tipo `test`, desde que se publiquen las landings.

### 3.3 Funciones

```sql
-- Segmento a partir de la respuesta del registro (si la landing no lo mandó)
create or replace function private.segmento_optin(inversion text, ahorro text) returns text
language sql immutable set search_path to '' as $$
  select case
    when nullif(trim(ahorro), '') is not null then 'b2c'
    when inversion in ('0, todavía no tengo marca','Menos de 100 dólares') then 'b2c'
    when inversion in ('De 100 a 200 dólares','De 200 a 500 dólares','De 500 a 1.000 dólares','Más de 1.000 dólares') then 'b2b'
  end;
$$;
```

**`ingest_optin`**, además de lo que ya hace:

- `landing := coalesce(nullif(p->>'landing',''), (select landing from landing_variants where launch_id = launch and variant = variante))`.
- `ah := nullif(trim(p->>'ahorro'), '')`.
- `seg := coalesce(nullif(lower(p->>'segmento'),''), private.segmento_optin(inv, ah))` (el payload manda `segmento`, pero la base lo recalcula si falta).
- En el insert: `segment = seg, segment_source = 'optin', landing = landing, ahorro = ah`. En el `on conflict`, `ahorro = coalesce(excluded.ahorro, ll.ahorro)`. Sumar `ahorro`, `segmento` y `landing` al `data` del evento.
- `califica`: en Lite no viene `inversion_meta`, así que `private.califica(null, p->>'califica')` usa el «Sí»/«No» que manda la landing (Sí = ahorro de USD 1.000 o más). No hay que tocarla.
- En el `on conflict`: `landing` igual que `variant` (queda la del primer registro). `segment` solo se actualiza si `segment_source` es null u `'optin'`.
- El `summary` del evento suma el segmento, la landing y la respuesta que corresponda: `Se registró en la landing · B2B · OS (b2) · invierte De 200 a 500 dólares · Anuncios de Meta` o `… · B2C · Lite (a3) · ahorro Entre USD 1.000 y 3.000 · …`.

**`ingest_aplicacion`**:

- Si la aplicación trae `facturacion`, actualiza el segmento con `segment_source = 'aplicacion'` (salvo que sea `'manual'`). **[DECIDIR]** el corte: propuesta `Menos de 10M` = B2C, el resto = B2B.
- **El rechazo es solo para B2B.** Hoy `inversion = 'Menos de USD 1.000'` → `rechazado`. Un B2C con capital para Lite caería ahí. **[DECIDIR]** el mínimo de inversión de Lite y aplicarlo por segmento.
- Si `lane` está vacío, se prellena: B2B → `os`, B2C → `lite`.

**Corrección manual:** una función `crm_set_segment(p_lead_launch uuid, p_segment text)` (mismo criterio de permisos que las otras `crm_*`) que pone `segment_source = 'manual'` y deja un `lead_events` de tipo `segmento` con quién lo cambió y de qué a qué.

**Reparto de SDR** (`private.assign_sdr`): **[DECIDIR]** si los B2B van a un SDR o closer distinto que los B2C. Si sí, `assign_sdr` recibe el segmento y reparte por equipo. Si no, no se toca.

---

## 4. Cómo se ve en el módulo de leads

### 4.1 Lista de leads

- **Filtros arriba**, junto al selector de funnel y ciclo que ya existe:
  `Segmento: Todos · B2B · B2C` · `Landing: Todas · Lite · OS` · `Versión: todas · a1 … b3` · `Cruzados` (ver abajo).
- **En cada fila**, dos marcas chicas al lado del nombre:
  - Segmento: **B2B** (un color) o **B2C** (otro), con un puntito si lo corrigió alguien a mano.
  - Origen: `OS · b2` en gris, con el titular completo en el tooltip.
- **Cruzado:** un aviso cuando el segmento no coincide con el `target_segment` de su landing (un B2B que entró por Lite o un B2C que entró por OS). Sirve para ver qué anuncios traen al avatar equivocado.
- La columna de inversión pasa a ser **«Respuesta»**: muestra `inversion_meta` o `ahorro`, la que tenga (con un prefijo corto: «Invierte …» / «Ahorro …»). El resto («califica», etapa, SDR) sigue igual.

### 4.2 Ficha del lead

Un bloque **Origen y segmento** arriba de la línea de tiempo (titular y bajada salen del catálogo 3.2 según `variant`):

```
Segmento   B2B  · salió del registro (invierte De 200 a 500 dólares)   [Cambiar ▾]
Respuesta  Invierte De 200 a 500 dólares por día en Meta  (en Lite: «Ahorro: Entre USD 1.000 y 3.000»)
Landing    B · Genesis OS · versión b2
Titular    «Cómo escalar tu ecommerce de químicos a $100M por mes sin que el CPA te coma el margen»
Bajada     «Yo tengo $50.000 de CPA y facturo $275M por mes…»
Llegó por  Anuncios de Meta · campaña / conjunto / anuncio (utm_campaign / utm_medium / utm_content)
Fecha      Registro 07/12 21:14 · se registró 1 vez
Carril     OS (sugerido por el segmento)                               [Cambiar ▾]
```

«Cambiar» en segmento llama a `crm_set_segment`. Si se cambia, se muestra «corregido por Fulano el 08/12».

### 4.3 Tablero del ciclo

Dos tablas nuevas en el resumen de la clase del 15/12:

**a) Landing × segmento** (para saber si cada landing trae a su avatar y cuánto rinde cada uno):

| Landing | Visitas | Registros | % conv. | B2B | B2C | % de su avatar | Aplicaron | Agendaron | Cerraron | Caja |
|---|---|---|---|---|---|---|---|---|---|---|
| A · Lite | | | | | | % B2C | | | | |
| B · OS | | | | | | % B2B | | | | |
| Total | | | | | | | | | | |

**b) Por versión** (para elegir el titular y la bajada ganadores dentro de cada landing): las mismas columnas, una fila por `a1`…`b3`, agrupadas por landing (Lite: a1–a3 · OS: b1–b3), con el titular y la bajada en el tooltip. Así se compara cada versión solo contra las de su mismo avatar. Las visitas salen de `landing_visits.variant`; los registros, de `lead_launches.variant`.

Los cerrados y la caja salen de `sales_calls` y `payments` cruzados con `lead_launches` por `segment` y `landing`, igual que hoy por ciclo. Si `meta_ads_cache` permite unir por anuncio o campaña, se suma el **costo por registro por segmento**; si no, queda para después.

### 4.4 Todas las métricas, separadas por avatar

Hoy el tablero mezcla los dos avatares: el CPL es el gasto de **todas** las campañas dividido **todos** los registros. Con dos avatares, dos landings y dos ofertas, eso no dice cuál de los dos es más rentable. **Cada métrica que hoy muestra el campus tiene que poder verse para B2C, para B2B y comparada lado a lado.**

#### Qué es «avatar» en las métricas

Hay dos formas de cortar, y se usan las dos, cada una para lo suyo:

| Corte | Qué agrupa | Para qué métricas | Por qué |
|---|---|---|---|
| **Avatar de la campaña** (principal) | Lite / B2C = campañas y registros de la landing `/lite`. OS / B2B = campañas y registros de `/os` | **Todo lo que tiene costo**: gasto, CPM, CTR, CPC, CPL, CPL calificado, costo por agenda, CPA, ROAS, y la conversión de cada landing | El gasto solo se puede repartir por campaña: Meta no sabe qué respondió cada persona. Gasto de las campañas Lite ÷ registros de la landing Lite es la única cuenta honesta |
| **Segmento declarado** (secundario) | B2C / B2B según la respuesta o la corrección del SDR | Mezcla de cada landing (qué % de su avatar trae), embudo de ventas, cierre, ticket, programa vendido | Dice si la campaña trae al avatar que buscaba y qué hace después cada tipo de lead |

Ejemplo: un B2B que entra por un anuncio de Lite y compra OS suma a la caja **de Lite** en el ROAS (esa campaña lo trajo) y a **B2B** en el embudo por segmento.

#### Cómo se reparte el gasto: cada campaña tiene un avatar

El gasto llega de `meta_ads_cache` (`kind = 'insights'`) con `porCampana`, `porConjunto`, `porAnuncio`, `porDia` y `anuncioDia`. Se le asigna avatar a cada **campaña**:

1. **Convención de nombre (principal).** Las campañas de adquisición del 15/12 empiezan con `LITE |` o `OS |` (ej.: `OS | ABO | 15/12 | CPA`). La función lee el prefijo.
2. **Tabla de asignación (respaldo y correcciones):**

```sql
create table ad_campaign_avatars (
  campaign_id text primary key,
  launch_id text not null references launches(id) on update cascade,
  avatar text not null check (avatar in ('lite','os','comun')),  -- comun = reminder, remarketing, etc.
  campaign_name text not null default '',
  source text not null default 'manual' check (source in ('nombre','manual','sugerido')),
  updated_at timestamptz not null default now()
);
```

3. **Control automático:** con el `ad_id` / `utm_campaign` que traen los registros (`lead_launches.tracking`) se ve a qué landing llegó la gente de cada campaña. Si una campaña marcada `LITE` manda registros a `/os` (o al revés), o si hay gasto de campañas **sin avatar**, el tablero muestra un aviso arriba: «USD X de gasto sin avatar asignado» con un botón para asignarlo.
4. **Gasto común** (reminder, remarketing de registrados, campañas que van a las dos landings): se muestra aparte como «Común», **no** se reparte en silencio. **[DECIDIR]** si se prorratea por cantidad de registros de cada avatar o se deja aparte. Propuesta: aparte, y un total «con común prorrateado» solo en el ROAS.

Para que funcione, los anuncios tienen que llevar estos parámetros de URL en Meta (Anuncio → Seguimiento → Parámetros de URL):

```
utm_source=fb&utm_medium=paid&utm_campaign={{campaign.name}}&utm_term={{adset.name}}&utm_content={{ad.name}}&ad_id={{ad.id}}
```

#### Las métricas, una por una

Cada una sale en tres columnas: **B2C · Lite**, **B2B · OS** y **Total** (más «Común» donde hay gasto).

| Bloque | Métrica | Cómo se calcula por avatar |
|---|---|---|
| Meta | Gasto, impresiones, CPM, clics, CTR, CPC | Suma de las campañas de ese avatar |
| Landing | Visitas (pauta y total), conversión de la landing | `landing_visits` por `variant` → landing (catálogo 3.2); registros de esa landing ÷ visitas |
| Registro | Registros, registros de pauta, **CPL** | Gasto del avatar ÷ registros de pauta de su landing |
| Registro | Calificados, % calificados, **CPL calificado** | `califica = true` (Lite: ahorro ≥ USD 1.000 · OS: ≥ 100 USD/día) ÷ registros; gasto ÷ calificados |
| Registro | Respuestas a la pregunta del registro | Lite: reparto de `ahorro`. OS: reparto de `inversion_meta`. Hoy `respuestas_pauta` solo muestra inversión |
| Registro | Países | Igual que hoy, por avatar |
| Registro | Mezcla de segmento | % B2C y % B2B dentro de cada landing (en Lite siempre 100% B2C salvo correcciones) |
| Nutrición | Entraron al grupo, % grupo | Por landing |
| Clase | Asistencia, retención (si se mide) | Por landing |
| VSL | Plays, play rate, retención, clics | Cada landing tiene su VSL (`VSL_ID.a` / `VSL_ID.b`): `vsl_players` gana un campo `landing` |
| SDR | Contactados, tasa de contacto, pickup, contestaron, calificaron SDR, calificación real, agendaron, tasa de agenda, costo por agenda | Por landing; costo por agenda = gasto ÷ agendados |
| Aplicación | Aplicaron, rechazados, % aplicación, costo por aplicación | Por landing |
| Ventas | Se presentaron, show rate, cerraron, % cierre, programa vendido (Lite / OS / otro), ticket promedio | Por landing **y** por segmento declarado |
| Caja | Vendido, cobrado, cuotas vencidas, **CPA** (gasto ÷ ventas), **ROAS** (cobrado ÷ gasto), **ROAS sobre vendido** | Por landing (con y sin gasto común prorrateado) |
| Objetivo | Avance contra `cash_goal` | Total, con el aporte de cada avatar. **[DECIDIR]** si cada avatar tiene su objetivo de caja |
| Equipo | Métricas por SDR y closer (`crm_team_metrics`) | Filtro por avatar: un SDR puede ser bueno con B2C y malo con B2B |
| Test de titulares | Visitas, registros, conversión, % calificados por versión y ganador | **Solo contra las versiones de la misma landing** (a1–a3 entre sí, b1–b3 entre sí). Hoy `crm_ads_metrics` tiene fijas las versiones `'1','2','3'` y compara todas contra todas: hay que leerlas de `landing_variants` y calcular un ganador por landing |
| Por día | Toda la serie diaria (`por_dia`) | Con las dos líneas, B2C y B2B |

#### Cambios en las funciones

- `crm_ads_metrics`, `crm_team_metrics`, `crm_launch_progress`, `crm_landing_tests` y `crm_vsl` reciben `p_avatar text default null` (`'lite'`, `'os'` o null = todos) y filtran por `lead_launches.landing`, por la landing de `landing_visits.variant` y por el avatar de la campaña.
- `private.ads_leads` devuelve también `landing`, `segment`, `ahorro` y `califica` ya resuelto.
- `crm_ads_metrics` devuelve, además del bloque de siempre, un bloque `por_avatar` con el resumen de cada uno (para la vista «Comparar» sin hacer tres llamadas), y los `versiones` y `ganador` agrupados por landing.
- El cruce con el gasto (que hoy hace el frontend con `meta_ads_cache`) suma el avatar de cada campaña: una función `private.campaign_avatar(campaign_id, campaign_name, launch_id)` que mira primero `ad_campaign_avatars` y después el prefijo del nombre.

#### Cómo se ve

- **Arriba de todo el tablero del ciclo**, al lado del selector de funnel y ciclo: `Avatar: Todos · B2C (Lite) · B2B (OS) · Comparar`. Aplica a **todas** las pestañas y tarjetas (anuncios, landing, SDR, ventas, caja, equipo, VSL, tests).
- **Comparar**: cada tarjeta muestra los dos números lado a lado, con el mejor resaltado, y una fila de diferencia. Arriba, una tarjeta resumen: **gasto, CPL, CPL calificado, costo por agenda, CPA, cobrado y ROAS de cada avatar**, para ver de un vistazo cuál rinde más.
- El gráfico por día muestra dos líneas (B2C y B2B) en vez de una.
- El aviso de gasto sin avatar asignado queda fijo arriba hasta que se resuelva.

---

## 5. Cambios en la landing (este repo, `mi-negocio/landing/`)

**Hechos el 06/12** en `index.html`:

- La pregunta final cambia por landing (objeto `PREGUNTAS`, junto al form): Lite pregunta el ahorro, OS la inversión en Meta (2.2).
- Las respuestas son botones: tocar una envía el registro y pasa a la thank you. Si falta el nombre, el email o el WhatsApp, se marcan los campos, la respuesta queda elegida y se envía al volver a tocarla.
- Cada registro manda, además de lo de antes: `launch_id: "clase-15-12"`, `landing` (`lite`/`os`), `segmento` (`b2c`/`b2b`) y `ahorro` **o** `inversion_meta` según la landing. Ejemplo de Lite:

```json
{"nombre":"…","email":"…","telefono":"+549…","tracking":{"utm_source":"fb","utm_medium":"paid","ab":"a3"},
 "launch_id":"clase-15-12","landing":"lite","segmento":"b2c","ahorro":"Entre USD 1.000 y 3.000",
 "variant":"a3","califica":"Sí"}
```

- Lo mismo va al webhook de GHL: ya se puede etiquetar B2B/B2C y mandar mails distintos.
- El píxel: `Lead` sale para las respuestas marcadas como Lead en cada landing (tablas de 2.2); `Optin`, para todos. Cortes confirmados: Lite, ahorro de USD 1.000 o más; OS, 100 USD/día o más.
- La landing guarda `landing` y `segmento` en el navegador (`genesis_optin`), para que la aplicación los pueda mandar.

**Falta:** `aplication.html` todavía no manda `launch_id`, `landing` ni `segmento` (depende de las decisiones 3 y 6).

## 6. Orden para aplicarlo

1. **Campus:** migración de 3.1 y 3.2, carga del catálogo del 15/12 y `private.segmento_optin`.
2. **Campus:** `ingest_optin` con segmento y landing. Probarlo con un POST a `/ingest/optin` con `launch_id: "clase-15-12"`, `variant: "b2"`, `inversion_meta: "De 200 a 500 dólares"` y verificar `segment = 'b2b'`, `landing = 'os'`. Borrar el lead de prueba.
3. ~~**Landing (este repo):** los campos de la sección 5.~~ Hecho el 06/12.
4. **Campus:** filtros, marcas y ficha (4.1 y 4.2).
5. **Campus:** `ingest_aplicacion`, `crm_set_segment` y reparto, cuando estén las decisiones.
6. **Campus:** tablero (4.3) y métricas por avatar (4.4): asignación de campañas, `p_avatar` en las funciones, versiones por landing y la vista «Comparar». La asignación de campañas y el arreglo de las versiones (hoy fijas en 1/2/3) conviene tenerlos el día que se prenden los anuncios, para que el CPL por avatar sea correcto desde el primer día.

Los pasos 1 y 2 tienen que estar antes de prender los anuncios del 15/12 (la landing ya manda `ahorro`, y hoy la base lo descarta); el resto puede ir mientras entran los registros, porque los datos ya quedan guardados.

---

## 7. Decisiones pendientes

| # | Qué | Propuesta |
|---|---|---|
| 1 | «De 100 a 200 dólares»: ¿B2B o B2C? | B2B (es el corte actual de «califica») |
| 1b | ~~Qué ahorro cuenta como Lead para Meta en Lite~~ | Confirmado: USD 1.000 o más. En OS, 100 USD/día o más |
| 2 | Corte de facturación en la aplicación para B2B | Menos de 10M = B2C |
| 3 | Mínimo de inversión de Lite en la aplicación | Hoy rechaza «Menos de USD 1.000» para todos |
| 4 | ¿SDR distinto para B2B y B2C? | — |
| 5 | ~~Evento `Lead` del píxel por landing~~ | Resuelto en la landing: cada una tiene sus respuestas de Lead (2.2) |
| 6 | ¿La aplicación tiene que ser distinta para B2C? | Las preguntas hoy hablan de «tu marca» y facturación |
| 7 | Gasto común (reminder, remarketing): ¿aparte o prorrateado? | Aparte; prorrateado solo en el ROAS |
| 8 | ¿Objetivo de caja por avatar? | — |
| 9 | Nombre de las campañas con prefijo «LITE \|» y «OS \|» | Sí, desde la primera campaña del 15/12 |
