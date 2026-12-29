// همه‌چیز را در یک فایل می‌گذارد: node build.mjs → dist/shab-shirin.html
import {readFileSync as r,writeFileSync as w,mkdirSync} from 'node:fs';
const uri=(f,t)=>`data:${t};base64,${r(f).toString('base64')}`;
const img=s=>s.replace(/img\/[\w-]+\.webp/g,f=>uri(f,'image/webp'));
const css=r('style.css','utf8').replace(/url\((fonts\/[^)]+)\)/g,(_,f)=>`url(${uri(f,'font/woff2')})`);
let h=img(r('index.html','utf8'));
h=h.replace('<link rel="stylesheet" href="style.css">',()=>`<style>\n${css}</style>`).replace('<script src="app.js"></script>',()=>`<script>\n${img(r('app.js','utf8'))}</script>`);
mkdirSync('dist',{recursive:true});w('dist/shab-shirin.html',h);console.log((h.length/1024|0)+' KB');
