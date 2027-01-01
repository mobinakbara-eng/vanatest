// نسخهٔ نمایشی را در یک فایل می‌سازد: node build-demo.mjs → dist/shab-shirin-demo.html
import {readFileSync as r,writeFileSync as w,mkdirSync} from 'node:fs';
const A='public/assets/',js=s=>s.replace(/<\/(script)/gi,'<\\/$1');
const css=['base','shop','admin'].map(f=>r(A+f+'.css','utf8')).join('\n').replace(/url\((fonts\/[^)]+)\)/g,(_,f)=>`url(data:font/woff2;base64,${r(A+f).toString('base64')})`);
const seed=JSON.stringify(JSON.parse(r('demo/seed.json','utf8'))).replace(/</g,'\\u003c');
const h=`<!DOCTYPE html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>مزون شب شیرین</title>
<meta name="claude:search" content="نسخهٔ نمایشی فروشگاه اینترنتی یک مزون لباس زنانه در چالوس. بازدیدکننده لباس‌ها را فیلتر می‌کند، رنگ و سایز برمی‌دارد، سبد را پر می‌کند و با درگاه نمایشی سفارش می‌دهد. پرتال مدیر سفارش، موجودی، عکس، تخفیف و تنظیمات را نشان می‌دهد. ظاهر روشن با ابریشم صورتی و تکه‌پارچه. Persian fashion shop demo with cart, checkout and admin portal.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>${css}</style></head>
<body><header id="head"></header><main id="app"></main><footer id="foot"></footer><div id="portal" hidden></div><dialog id="drawer" aria-label="پنجره"></dialog><div id="toast" role="status" aria-live="polite"></div>
<script>window.SEED=${seed}</script>
${['demo/mock.js',A+'admin.js',A+'shop.js'].map(f=>`<script>${js(r(f,'utf8'))}</script>`).join('\n')}
</body></html>`;
mkdirSync('dist',{recursive:true});w('dist/shab-shirin-demo.html',h);console.log((Buffer.byteLength(h)/1024|0)+' KB');
