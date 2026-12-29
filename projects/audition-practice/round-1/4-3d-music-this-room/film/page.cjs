// Draws the script page and its glow mask (only the yellow highlight). NODE_PATH=$(npm root -g) node page.cjs
const {chromium} = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1240, height: 1736}}), f = (n) => 'data:font/woff2;base64,' + require('fs').readFileSync(path.join(__dirname, 'public/fonts', n + '.woff2')).toString('base64');
  for (const glow of [0, 1]) {
    await p.setContent(`<style>@font-face{font-family:C;src:url(${f('courier-prime-latin-700-normal')})}@font-face{font-family:A;font-weight:800;src:url(${f('archivo-latin-800-normal')})}
    body{margin:0;width:1240px;height:1736px;background:${glow ? '#000' : '#fbf9f3'};color:${glow ? 'transparent' : '#10204F'};font:62px/76px C}
    div{position:absolute;left:120px;white-space:pre}.n{font:800 46px/1 A}.h{padding:12px 26px;margin-left:-26px;background:${glow ? '#fff' : '#FFE14A'};${glow ? 'color:#000;-webkit-text-stroke:7px #000' : ''}}</style>
    <div class=n style="top:130px">RILEY</div><div style="top:192px">You said you'd be there.</div>
    <div class=n style="top:368px">YOU</div><div style="top:430px">I was there.</div>
    <div class=h style="top:560px;font-size:70px;line-height:104px">I just couldn't
come in.</div>
    <div class=n style="top:880px">RILEY</div><div style="top:942px">Why didn't you knock?</div>
    <div class=n style="top:1118px">YOU</div><div style="top:1180px">You were laughing.
I hadn't heard that
in a while.</div>`);
    await p.waitForTimeout(300); await p.screenshot({path: path.join(__dirname, 'tex', glow ? 'page_glow.png' : 'page.png')});
  }
  await b.close();
})();
