import {bundle} from "@remotion/bundler"; import {openBrowser, renderStill, selectComposition} from "@remotion/renderer"; import fs from "fs";
const o = {browserExecutable: "/opt/pw-browsers/chromium_headless_shell", chromeMode: "headless-shell", logLevel: "error"};
const serveUrl = await bundle({entryPoint: "./fxsrc/src/index.tsx", outDir: process.cwd() + "/out-fx", publicDir: process.cwd() + "/public", symlinkPublicDir: true});
const b = await openBrowser("chrome", o);
for (const id of ["V1", "V2"]) {const m = JSON.parse(fs.readFileSync(`meta_${id}.json`)); const c = await selectComposition({serveUrl, id, puppeteerInstance: b, ...o}); const S = new Set();
  const ts = [...Object.values(m.escenas), ...Object.values(m.lado), ...Object.values(m.det)].flatMap(([a, z]) => [Math.max(a + 0.1, z - 0.3)]); if (id === "V1") ts.push(5, 299, 318); else ts.push(142); let i = 0;
  await Promise.all([0, 1].map(async () => {while (i < ts.length) {const t = ts[i++]; try {await renderStill({serveUrl, composition: c, frame: Math.round(t * 50), output: null, imageFormat: "jpeg", scale: 0.1, puppeteerInstance: b, timeoutInMilliseconds: 60000, onBrowserLog: (l) => {for (const x of String(l.text).split("\n")) if (x.startsWith("FX|")) S.add(x);}, ...o});} catch (e) {console.log(id, t, String(e).slice(0, 150));}}}));
  const r = [...S].map((x) => x.split("|")).map(([, k, t]) => [k, +(+t).toFixed(3)]).sort((a, b) => a[1] - b[1]); fs.writeFileSync(`../fx_${id.toLowerCase()}.json`, JSON.stringify(r)); console.log(id, r.length, JSON.stringify(r.reduce((a, [k]) => ({...a, [k]: (a[k] ?? 0) + 1}), {})));}
await b.close({silent: true}); process.exit(0);
