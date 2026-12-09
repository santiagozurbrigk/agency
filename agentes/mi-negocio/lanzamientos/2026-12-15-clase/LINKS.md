# Clase 15/12 · Dónde está cada cosa

## Artifacts (para revisar y pasar al equipo)

| Qué | Link | Archivo en el repo |
|---|---|---|
| Brief de la clase | https://claude.ai/artifact/49N7tu5Nff1ca19PE1ZvgW | `brief-clase-15-12.html` |
| Narrativa y regalos | https://claude.ai/artifact/FhaaSpGgT64br6YDFDdXPj | `narrativa-y-regalos.md` |
| Board de ángulos | https://claude.ai/artifact/FswR4GvjhWrjTxLZHffbKV | `ads/board-angulos.html` |
| Guiones de adquisición (28) | https://claude.ai/artifact/H3NdDb84oWrv8FtpD3AZpL | `ads/guiones-ads.html` |
| Formatos para el estudio | https://claude.ai/artifact/4SV8gKp6cV7snS1BeVXzWX | `ads/formatos-estudio.html` |
| Regalos para el iPad | https://claude.ai/artifact/VsSDiazRPBKB1QFJmLE33E | `ads/regalos-ipad.html` |
| Nutrición y reminder | https://claude.ai/artifact/T8wt1qwCjH9VUNSJuxjHVu | `ads/nutricion-reminder.html` |
| Post-clase y VSL | https://claude.ai/artifact/MTMWJmUufnv3nx13EfFrzH | `ads/post-clase-y-vsl.html` |
| Mapa de landings (avatar → anuncios → landing → versión) | https://claude.ai/artifact/YZFoWSmXd7rX9D3Zss62hF | `mapa-landings/` (con capturas del sitio publicado) |
| Historias de IG (04/12 al 19/12) | — | `historias/historias-15-12.md` |
| Tablero semana 1 del orgánico (7 al 13/12) | https://claude.ai/artifact/81pCMqNfx2bXVCeEDYwFQC | `../../evergreen/tablero-semana-1.html` |
| Plan del orgánico evergreen | https://claude.ai/artifact/XDnR8iBJgWKqo17w5ij6yj | `../../evergreen/plan-contenido-organico.md` |

## Teleprompter (Google Docs, solo el texto que se dice)

| Qué | Link |
|---|---|
| Adquisición (28 anuncios, v2) | https://docs.google.com/document/d/1heTSWMmf-cdn0islFp050EI7Lidh0X5FQBokX8Auenc |
| **Todo junto: nutrición, reminder, VSL de registro, VSL de thank you y post-clase** | https://docs.google.com/document/d/10H2gwnBSE2G1Brugajs_o4T5CiGdfvNeCiaIawa_Rm0 |
| Nutrición (N10 a N14) | https://docs.google.com/document/d/1zpP4XukkGlIVoB6R2Gp4tiv3e0guunnGzFVVXD5YlDQ |
| Reminder (2 videos) | https://docs.google.com/document/d/10sb2SFzGcmrI_5aq0TlX2o9vPyNOVOrGvtEbz_Raeuc |
| Post-clase (3 anuncios) | https://docs.google.com/document/d/1UifCjH66PLCpVWLQcBCFD9wwqmMVSpXwg6FQHCSHxxY |
| VSL de registro | https://docs.google.com/document/d/19dGK4RoIO101-b0LVDVQ8hCxqVew17c3RShqGSj0K8I |
| VSL de la thank you | https://docs.google.com/document/d/1j-wX6dinb9LuoBiwwW0-3mcApHZj12FrPX91nF0pNf0 |
| (Viejo: los dos VSL juntos, reemplazado por los dos de arriba) | https://docs.google.com/document/d/1YzfeOhJ4eqnG7uxCj_Aultk5fygJigDhKLWO1r_az3I |

Los guiones de los Google Docs son copias. Si se cambia un guion, se cambia primero el artifact (la fuente) y después se arma un teleprompter nuevo.

## Investigación relacionada

- `../../investigacion/2026-12-01-proximo-ciclo-agentes-ia.md`: qué dolores dejó en EE.UU. la moda de las oficinas de agentes de IA.

## Landings (`../../landing/`, actualizadas el 03/12)

Cómo llegan al campus los leads B2C y B2B de cada landing: [`campus-leads-b2b-b2c.md`](campus-leads-b2b-b2c.md) (para la sesión del campus).

| Qué | Link | Qué muestra |
|---|---|---|
| Landing A · Genesis Lite | dominio + `/lite` | **Desde el 09/12 solo a1** (ganó el test; `GANADORA` en `index.html`). `/a2` y `/a3` también muestran a1. También `/` y `/clase` |
| Landing B · Genesis OS | dominio + `/os` | Reparte entre b1, b2 y b3 |
| Cada versión sola, para revisar | dominio + `/a1` … `/b3` | Una versión fija |
| Thank you | dominio + `/thank-you` | Grupo de WhatsApp con el roadmap y los 3 regalos |
| Repetición | dominio + `/replay` | Arriba hasta el viernes 18/12 a las 23:59 |

**Revisión del 06/12 (antes de arrancar la adquisición):** probadas en celular y escritorio las 6 versiones (`/a1` … `/b3`), `/lite`, `/os`, `/` y `/clase`: headline y bajada de cada una igual a `narrativa-y-regalos.md`, en la B los bullets propios y el sistema de creativos primero, sin errores ni imágenes rotas, el reparto al azar entre las 3 versiones funciona y el registro viaja con la versión (`variant` y `tracking.ab`) y las UTM hasta `/thank-you`.

Pendiente antes de prender los anuncios:

1. ~~El sitio en producción estaba caído~~ (`402 · DEPLOYMENT_DISABLED` en la cuenta OTC). **Resuelto el 06/12:** el proyecto `optin-genesis` se transfirió a la cuenta de Vercel GENESIS (`genesis-d74d`) y se desplegó `main` con la versión del 15/12; probados en producción `/lite`, `/os`, `/a1` … `/b3`, `/thank-you`, `/replay` y `/api/visita`. **Ojo: el proyecto no tiene Git conectado** (la cuenta GENESIS está vinculada al GitHub `genesisosecom-cmyk`, que no ve `santiagozurbrigk/agency`), así que un cambio en la landing no se publica solo: se despliega a mano con `vercel deploy --prod` desde una copia de `agentes/mi-negocio/landing` (el proyecto tiene ese Root Directory).
2. ~~Grupo de WhatsApp~~: **decidido el 06/12, se usa el mismo grupo del 17/11** (`HBbSIYz620WJgSQp0ZuVDJ`), que es el que ya tiene la thank you.
3. ~~**VSL**~~ **Resuelto el 07/12:** VSL de registro Lite `6b16d06058c3d4163c52c0d4` y OS `6b16d0c758c3d4163c52c11a` (`VSL_ID` en `index.html`), VSL de la thank you `6b16d01f6eee23a21da48138` (`VSL_TY_ID` en `thank-you.html`). Con video, la landing va titular + video + registro. Falta solo `REPLAY_VSL_ID` en `replay.html` (la repetición, después de la clase).
4. **Píxel:** los eventos `Optin` y `Lead` todavía mandan `content_name: 'Clase 19/10'`. No afecta la optimización por Lead; cambiarlo solo si no hay una conversión personalizada que filtre por ese texto.
