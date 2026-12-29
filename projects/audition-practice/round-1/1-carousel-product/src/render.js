// Renders the 7 slides as JPEGs plus a contact sheet. Run: node src/render.js
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const out=path.join(__dirname,'../renders');fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'index.html'));await p.evaluate(()=>document.fonts.ready);
console.log('fonts',await p.evaluate(()=>[...document.fonts].map(f=>f.family+f.weight+f.status).join(' ')));
// headings, sub-lines and tags must stay 60px inside the slide
console.log('outside:',await p.evaluate(()=>[...document.querySelectorAll('h1,.sub,.tag')].filter(e=>{const r=document.createRange();r.selectNodeContents(e);const q=r.getBoundingClientRect(),s=e.closest('.s').getBoundingClientRect();return q.left<60||q.right>1020||q.bottom>s.bottom-60||q.top<s.top+60}).map(e=>e.closest('.s').id+' '+e.textContent)));
for(let i=1;i<=7;i++)await p.locator('#s'+i).screenshot({path:`${out}/slide-${i}.jpg`,type:'jpeg',quality:93});
await b.close()})()
