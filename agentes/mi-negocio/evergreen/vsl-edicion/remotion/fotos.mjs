import {openBrowser, renderStill, selectComposition} from "@remotion/renderer"; import fs from "fs";
const [id, lista, out] = process.argv.slice(2); fs.mkdirSync(out, {recursive: true});
const serveUrl = process.cwd() + (process.env.B ?? "/out-bundle"); const o = {browserExecutable: "/opt/pw-browsers/chromium_headless_shell", chromeMode: "headless-shell", logLevel: "error"};
const b = await openBrowser("chrome", o); const c = await selectComposition({serveUrl, id, puppeteerInstance: b, ...o});
const ts = lista.split(",").map(Number); let i = 0;
await Promise.all([0, 1, 2].map(async () => {while (i < ts.length) {const t = ts[i++]; try {await renderStill({timeoutInMilliseconds: 90000, serveUrl, composition: c, frame: Math.min(c.durationInFrames - 1, Math.round(t * 50)), output: `${out}/${String(t.toFixed(2)).padStart(7, "0")}.jpeg`, imageFormat: "jpeg", jpegQuality: 80, scale: 0.4, puppeteerInstance: b, ...o});} catch (e) {console.log(t, String(e).slice(0, 300));}}}));
await b.close({silent: true}); process.exit(0);
