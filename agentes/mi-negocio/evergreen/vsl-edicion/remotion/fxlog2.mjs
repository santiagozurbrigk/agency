import {bundle} from "@remotion/bundler"; import {openBrowser, renderStill, selectComposition} from "@remotion/renderer"; import fs from "fs";
const o = {browserExecutable: "/opt/pw-browsers/chromium_headless_shell", chromeMode: "headless-shell", logLevel: "error"};
const serveUrl = await bundle({entryPoint: "./fxsrc/src/index.tsx", outDir: process.cwd() + "/out-fx2", publicDir: process.cwd() + "/public", symlinkPublicDir: true});
const b = await openBrowser("chrome", o);
for (const id of ["V1", "V2"]) {const m = JSON.parse(fs.readFileSync(`meta_${id}.json`)); const c = await selectComposition({serveUrl, id, puppeteerInstance: b, ...o}); const S = new Set();
  const ts = id === "V1" ? [79,81.4,95.5,98.2,113.5,115.1,123.4,124.1,126.5,128.5,130,138.5,140,141,142,143,190,192] : [12.5,14.3,28,28.7,38.5,40,41.9,42.8,44.5,55.9,57,58,59,60,61,62,63.7,67.8,70]; let i = 0;
  await Promise.all([0, 1].map(async () => {while (i < ts.length) {const t = ts[i++]; try {await renderStill({serveUrl, composition: c, frame: Math.round(t * 50), output: null, imageFormat: "jpeg", scale: 0.1, puppeteerInstance: b, timeoutInMilliseconds: 60000, onBrowserLog: (l) => {for (const x of String(l.text).split("\n")) if (x.startsWith("FX|")) S.add(x);}, ...o});} catch (e) {console.log(id, t, String(e).slice(0, 150));}}}));
  const r = [...S].map((x) => x.split("|")).map(([, k, t]) => [k, +(+t).toFixed(3)]).sort((a, b) => a[1] - b[1]); fs.writeFileSync(`../foco_${id.toLowerCase()}.json`, JSON.stringify(r)); console.log(id, r.length, JSON.stringify(r.reduce((a, [k]) => ({...a, [k]: (a[k] ?? 0) + 1}), {})));}
await b.close({silent: true}); process.exit(0);
