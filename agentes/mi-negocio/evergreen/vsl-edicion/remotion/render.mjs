import {renderMedia, selectComposition} from "@remotion/renderer"; import fs from "fs";
const [id, tam, conc] = process.argv.slice(2); const serveUrl = process.cwd() + (process.env.B ?? "/out-bundle"); const o = {browserExecutable: "/opt/pw-browsers/chromium_headless_shell", chromeMode: "headless-shell", logLevel: "error"};
const c = await selectComposition({serveUrl, id, ...o}); const T = +tam; const max = +(process.argv[5] ?? 1e9); fs.mkdirSync("partes", {recursive: true});
for (let a = 0; a < Math.min(max, c.durationInFrames); a += T) {const b = Math.min(c.durationInFrames, max, a + T) - 1; const f = `partes/${id}_${String(a).padStart(5, "0")}.mp4`; if (fs.existsSync(f)) continue; const t0 = Date.now();
  await renderMedia({serveUrl, composition: c, codec: "h264", crf: 16, x264Preset: "fast", pixelFormat: "yuv420p", colorSpace: "bt709", imageFormat: "jpeg", jpegQuality: 93, muted: true, frameRange: [a, b], concurrency: +conc, outputLocation: f + ".tmp.mp4", timeoutInMilliseconds: 120000, offthreadVideoCacheSizeInBytes: 1500000000, ...o});
  fs.renameSync(f + ".tmp.mp4", f); console.log(f, ((Date.now() - t0) / 1000).toFixed(0) + "s");}
process.exit(0);
