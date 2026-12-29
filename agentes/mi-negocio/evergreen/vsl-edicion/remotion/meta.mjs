import {bundle} from "@remotion/bundler"; import {getCompositions} from "@remotion/renderer"; import fs from "fs";
fs.rmSync("." + (process.env.B ?? "/out-bundle"), {recursive: true, force: true});
const b = await bundle({entryPoint: "./src/index.tsx", outDir: process.cwd() + (process.env.B ?? "/out-bundle"), symlinkPublicDir: true}); 
const cs = await getCompositions(process.cwd() + (process.env.B ?? "/out-bundle"), {browserExecutable: "/opt/pw-browsers/chromium_headless_shell", chromeMode: "headless-shell"}).catch((e) => {console.error(String(e).slice(0, 1500)); process.exit(1);});
for (const c of cs) fs.writeFileSync(`meta_${c.id}.json`, JSON.stringify({...c.props.meta, n: c.durationInFrames / 2}));
console.log(cs.map((c) => [c.id, c.durationInFrames]));
