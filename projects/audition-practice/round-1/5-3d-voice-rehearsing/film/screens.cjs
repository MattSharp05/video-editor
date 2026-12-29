// Draws the phone screens and the plain script page. NODE_PATH=$(npm root -g) node screens.cjs
const {chromium} = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const b = await chromium.launch(), f = (n) => 'data:font/woff2;base64,' + fs.readFileSync(path.join(__dirname, 'public/fonts', n + '.woff2')).toString('base64');
  const css = `<style>@font-face{font-family:C;src:url(${f('courier-prime-latin-700-normal')})}@font-face{font-family:A;font-weight:800;src:url(${f('archivo-latin-800-normal')})}@font-face{font-family:A;font-weight:600;src:url(${f('archivo-latin-600-normal')})}*{box-sizing:border-box}body{margin:0}</style>`;
  const shot = async (n, w, h, html) => { const p = await b.newPage({viewport: {width: w, height: h}}); await p.setContent(css + html); await p.waitForTimeout(300); await p.screenshot({path: path.join(__dirname, 'tex', n + '.png')}); await p.close(); };
  const wrap = (x) => `<div style="width:500px;height:1000px;background:linear-gradient(#1F45C4,#10204F);color:#fff;font-family:A;text-align:center;position:relative">${x}</div>`;
  await shot('sides', 500, 1000, wrap(`<div style="font:800 118px/1 A;padding-top:120px">9:41</div><div style="position:absolute;left:28px;right:28px;top:370px;background:#fff;color:#10204F;border-radius:44px;padding:44px 30px"><div style="font:800 74px/1.05 A">Your sides</div><div style="font:600 50px/1.2 A;margin-top:20px">Due tomorrow</div></div>`));
  await shot('call', 500, 1000, wrap(`<div style="font:600 48px/1 A;padding-top:170px">Incoming call</div><div style="font:800 96px/1 A;margin-top:34px">Casting</div><div style="position:absolute;left:60px;bottom:120px;width:150px;height:150px;border-radius:99px;background:#FF8A7A"></div><div style="position:absolute;right:60px;bottom:120px;width:150px;height:150px;border-radius:99px;background:#fff"></div>`));
  const L = [['RILEY', "You said you'd be there."], ['YOU', 'I was there.\nI just couldn\'t\ncome in.'], ['RILEY', "Why didn't you knock?"], ['YOU', "You were laughing.\nI hadn't heard that\nin a while."]];
  await shot('them', 1240, 1736, `<div style="width:1240px;height:1736px;background:#f4f2ec;color:#10204F;padding:120px">${L.map(([a, t]) => `<div style="font:800 46px/1 A">${a}</div><div style="font:62px/76px C;white-space:pre;margin:16px 0 90px">${t}</div>`).join('')}</div>`);
  await b.close();
})();
