# Prompt para la sesión del campus · leads y métricas B2C / B2B del 15/12

Pegale el texto de abajo a la sesión de Claude Code del campus y adjuntale `campus-leads-b2b-b2c.md` (está en la misma carpeta que este archivo).

---

Te adjunto `campus-leads-b2b-b2c.md`. Es el criterio de lo que necesitamos para la clase del 15/12 (ciclo `clase-15-12`, funnel `webinar`). Leelo entero antes de empezar.

**Contexto.** En esta clase hay dos avatares con dos landings y dos campañas de Meta:

- **B2C · Genesis Lite:** landing `applygenesis.com/lite` (versiones de titular a1, a2, a3). Campaña «ADQUISICION | ABO | 15/12 | B2C» (ID `120248851659150108`). Pregunta del registro: cuánto tiene ahorrado (`ahorro`).
- **B2B · Genesis OS:** landing `applygenesis.com/os` (versiones b1, b2, b3). Campaña «ADQUISICION | ABO | 15/12 | B2B» (ID `120248851659240108`). Pregunta del registro: cuánto invierte en Meta por día (`inversion_meta`).

La landing ya manda en cada registro `launch_id`, `landing` (`lite`/`os`), `segmento` (`b2c`/`b2b`), `variant` (a1…b3), `tracking` (UTM y `ad_id`), `califica` y `ahorro` **o** `inversion_meta`. El cuerpo exacto está en la sección 5 del documento.

**Qué queremos lograr:**

1. Que cada lead del 15/12 tenga guardado su **segmento** (B2C/B2B, corregible a mano), su **landing**, su **versión** y su **respuesta** (ahorro o inversión).
2. Que en el **módulo de leads** se pueda filtrar y ver todo eso: en la lista, en la ficha y en el tablero de versiones. Las versiones se comparan solo contra las de su misma landing.
3. Que **todas las métricas que hoy muestra el campus** se puedan ver por avatar: B2C, B2B, total y comparadas lado a lado. Eso incluye gasto, CPL, CPL calificado, conversión de cada landing, embudo del SDR, aplicaciones, ventas, caja, CPA y ROAS. El gasto se asigna al avatar **de la campaña** (el nombre termina en «| B2C» o «| B2B») y los registros, al avatar **de la landing**. El objetivo es saber cuál de los dos avatares es más rentable.

**Cómo trabajar:**

- **El documento es criterio, no receta.** Quien lo escribió leyó la base pero **no el código del campus**. Al principio hay una tabla con lo que se verificó y lo que no. El SQL y los nombres de tablas y funciones nuevas son una propuesta: implementalo como mejor encaje con el código. Si algo del documento no coincide con lo que encontrás, gana el código, y me lo avisás.
- **Paso 0, antes de cambiar nada:** auditá el código y mandame un resumen corto con tres cosas:
  - cómo sale hoy cada número del tablero, de qué tabla o función y con qué filtro, en especial el gasto y el CPL;
  - qué hace la Edge Function `ingest` con el cuerpo del registro;
  - qué cambiarías del plan.
- **Urgente:** los anuncios arrancan hoy, 06/12, desde las 09:00 (hora de Argentina). Antes de esa hora tienen que estar los pasos 1 y 2 de la sección 6: guardar segmento, landing, ahorro y versión del registro. Hoy la base descarta `ahorro`, y esos datos no se recuperan después. Si no llegás con todo, priorizá eso. Lo segundo más urgente es que la tabla de versiones deje de tener fijas las versiones `'1','2','3'`, y que el gasto se separe por campaña.
- **No rompas lo que ya existe:** los ciclos anteriores (17/11 y antes) y el evergreen tienen que seguir viéndose igual. Para cada métrica, B2C + B2B + Común tiene que dar lo mismo que el total de hoy.
- **Probá con datos de prueba y borralos después:** un registro por landing, con el mismo cuerpo que manda la landing. Revisá que queden bien el segmento, la landing, la respuesta y la versión, y que aparezcan en la lista, en la ficha y en las métricas del avatar correcto.
- **Decisiones abiertas** (sección 7 del documento): no las decidas vos. Dejalas configurables o con la propuesta del documento, y avisame cuáles quedaron así. Las que están tachadas ya se resolvieron.
- Al terminar, contame qué quedó hecho, qué falta, qué decisiones quedaron con la propuesta por defecto, y cualquier diferencia entre el documento y el código.
