// usage: node shoot.mjs RENDERER_DIR STORY_JSON OUT_DIR PREFIX
import { createRequire } from "module";
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url";
const require = createRequire("/tmp/x/");
const { chromium } = require("playwright");
const [rd, storyPath, out, prefix] = process.argv.slice(2);
const story = JSON.parse(fs.readFileSync(storyPath, "utf8"));
const shots = story.shots;
const clock = { duration: shots.at(-1).end, shots: shots.map(s => ({ at: s.at, end: s.end })) };
const u = pathToFileURL(rd).href;
let shell = fs.readFileSync(path.join(rd, "index.html"), "utf8").split("\n").map(l => {
  if (l.includes('<script type="importmap">')) return l.replaceAll("./vendor/", u + "/vendor/");
  if (l.includes('<script src="../examples/')) return "<script>window.STORY=" + JSON.stringify(story).replace(/</g, "\\u003c") + ";window.CLOCK=" + JSON.stringify(clock) + ";</script>";
  if (l.includes('<script src="')) return l.replace('src="', 'src="' + u + "/");
  return l;
}).join("\n").replace("<main>", "<script>window.ERR=null;window.READY=false;window.onerror=(m,s,n)=>{window.ERR=String(m)+' @ '+n};</script><main>");
const page_path = path.join(out, prefix + "-preview.html");
fs.writeFileSync(page_path, shell);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--allow-file-access-from-files"] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
p.on("console", m => { if (m.type() === "error") console.log("console:", m.text().slice(0, 200)); });
await p.goto(pathToFileURL(page_path).href);
await p.waitForFunction(() => window.READY || window.ERR, null, { timeout: 120000 });
const err = await p.evaluate(() => window.ERR); if (err) { console.log("ERR", err); process.exit(1); }
const times = shots.flatMap(s => [s.at + (s.end - s.at) * 0.55]);
for (const [i, t] of times.entries()) {
  await p.evaluate(t => window.setT(t), t);
  await p.screenshot({ path: path.join(out, `${prefix}-${String(i + 1).padStart(2, "0")}.jpg`), type: "jpeg", quality: 88 });
}
console.log(prefix, times.length, "frames");
await b.close();
