'use strict';
{
/* ---------- ابزار ---------- */
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const fa=n=>Number(n).toLocaleString('fa-IR'),toman=n=>fa(n)+' تومان';
const faDig=v=>String(v).replace(/\d/g,d=>'۰۱۲۳۴۵۶۷۸۹'[d]);
const latin=v=>String(v).replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
const norm=v=>latin(v).replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/[\u200c\s]+/g,' ').trim().toLowerCase();
const date=(t,o={day:'numeric',month:'long',hour:'2-digit',minute:'2-digit'})=>new Intl.DateTimeFormat('fa-IR',{...o,timeZone:'Asia/Tehran'}).format(t*1000);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,DEMO=!!API.demo;
const mem={};
const keep={get(k,d,s='localStorage'){try{const v=window[s].getItem('shab-'+k);return v?JSON.parse(v):(mem[k]??d)}catch{return mem[k]??d}},
  set(k,v,s='localStorage'){mem[k]=v;try{window[s].setItem('shab-'+k,JSON.stringify(v))}catch{}}};
const uuid=()=>[...crypto.getRandomValues(new Uint8Array(16))].map(b=>b.toString(16).padStart(2,'0')).join('');
const https=u=>/^https:\/\//.test(u||'')?u:'';
const hex=v=>/^#[0-9a-f]{6}$/i.test(v||'')?v:'#f2a7b5';
const mix=(a,b,k)=>{const p=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16)),x=p(hex(a)),y=p(hex(b));return'#'+x.map((v,i)=>Math.round(v+(y[i]-v)*k).toString(16).padStart(2,'0')).join('')};

/* ---------- نشانی صفحه‌ها ---------- */
const PAGES={about:'دربارهٔ ما',returns:'تعویض و مرجوعی',sizeguide:'راهنمای سایز',privacy:'حریم خصوصی'};
const to=(v,a='',t='')=>{
  if(DEMO)return{home:'#home',all:'#all',c:'#c-'+a,p:'#p-'+a,order:`#order-${a}-${t}`}[v]||'#'+v;
  return{home:'/',all:'/all',c:'/c/'+a,p:'/p/'+a,order:`/order/${a}?token=${t}`}[v]||'/'+v};
const where=()=>{
  if(DEMO){const h=decodeURIComponent(location.hash.slice(1))||'home';let m;
    if(m=h.match(/^c-(.+)$/))return{v:'c',a:m[1]};if(m=h.match(/^p-(.+)$/))return{v:'p',a:m[1]};
    if(m=h.match(/^(order|bank)-([A-Z0-9]+)-([0-9a-f]+)$/i))return{v:m[1],a:m[2],t:m[3]};
    return{v:h,a:''}}
  const s=location.pathname.split('/').filter(Boolean),q=new URLSearchParams(location.search);
  return{v:s[0]||'home',a:s[1]?decodeURIComponent(s[1]):'',t:q.get('token')||'',paid:q.get('paid'),pending:q.get('pending')}};
const go=u=>{if(DEMO)location.hash=u;else if(/^https?:/.test(u))location.href=u;else{history.pushState(null,'',u);render(true)}};

/* ---------- داده ---------- */
let B={settings:{shop:{},shipping:[],pay:[],pages:{}},categories:[],products:[]};
const load=async()=>{const el=$('#boot');if(el&&!load.done){load.done=1;try{return void(B=JSON.parse(el.textContent))}catch{}}B=await API.call('GET','/api/boot')};
const variant=id=>{for(const p of B.products){const v=p.variants.find(v=>String(v.id)===String(id));if(v)return{p,v}}};
let cart=keep.get('cart',[]);
const inCart=()=>cart.reduce((s,i)=>s+i.qty,0);
const setCart=c=>{cart=c.filter(i=>i.qty>0);keep.set('cart',cart);const n=$('#count');if(n){n.textContent=inCart()?fa(inCart()):'';n.hidden=!inCart()}};

/* ---------- تکه‌پارچه: وقتی محصول عکس ندارد ---------- */
let pid=0;
const hash=s=>[...String(s)].reduce((h,c)=>(h*31+c.charCodeAt(0))>>>0,7);
const weave=(p,tone)=>{
  const a=hex(tone),hi=mix(a,'#ffffff',.42),lo=mix(a,'#7a1744',.22),t=p.name+' '+p.fabric,id='w'+(++pid),W=(w,h,s,r=0)=>`<pattern id="${id}" width="${w}" height="${h}" patternUnits="userSpaceOnUse" patternTransform="rotate(${r})"><rect width="${w}" height="${h}" fill="${a}"/>${s}</pattern>`;
  const leaf=(x,y,r)=>`<path transform="translate(${x} ${y}) rotate(${r})" d="M0 0q7-9 0-20q-7 11 0 20" fill="${hi}"/>`;
  let d;
  if(/گل|بوته/.test(t))d=W(54,54,[0,72,144,216,288].map(r=>leaf(27,27,r)).join('')+`<circle cx="27" cy="27" r="4" fill="${lo}"/><circle cx="2" cy="2" r="3" fill="${hi}"/><circle cx="52" cy="52" r="3" fill="${hi}"/>`);
  else if(/گیپور|تور/.test(t))d=W(34,34,`<g fill="none" stroke="${hi}" stroke-width="2"><circle cx="17" cy="17" r="11"/><circle cx="17" cy="17" r="5"/><path d="M17 0v6M17 28v6M0 17h6M28 17h6"/></g>`);
  else if(/پلیسه/.test(t))d=`<linearGradient id="${id}" x1="0" x2="18" y1="0" y2="0" gradientUnits="userSpaceOnUse" spreadMethod="repeat"><stop stop-color="${hi}"/><stop offset=".8" stop-color="${a}"/><stop offset="1" stop-color="${lo}"/></linearGradient>`;
  else if(/ساتن|ابریشم|مخمل/.test(t))d=`<linearGradient id="${id}" x1="40" y1="60" x2="230" y2="210" gradientUnits="userSpaceOnUse" spreadMethod="reflect"><stop stop-color="${a}"/><stop offset=".3" stop-color="${hi}"/><stop offset=".5" stop-color="${a}"/><stop offset=".78" stop-color="${lo}"/><stop offset="1" stop-color="${a}"/></linearGradient>`;
  else if(/لینن|نخ|پوپلین/.test(t))d=hash(p.slug)%2?W(12,12,`<path d="M0 3h12M0 9h12" stroke="${hi}" stroke-width="1.6"/><path d="M3 0v12M9 0v12" stroke="${lo}" stroke-opacity=".35"/>`):W(40,40,`<path d="M0 0h20v40H0z" fill="${hi}" fill-opacity=".55"/><path d="M0 0h40v20H0z" fill="${hi}" fill-opacity=".55"/>`);
  else d=W(38,46,`<path d="M19 6c11 5 13 24 1 30c-11 1-13-13-4-16c5-1 7 5 3 7" fill="none" stroke="${hi}" stroke-width="3" stroke-linecap="round"/>`,-12);
  return{id,d,hi,lo}};
const SW=(()=>{const x0=62,x1=238,y0=56,y1=338,n=11,m=18,k=5;let s=`M${x0} ${y0}`;const dx=(x1-x0)/n,dy=(y1-y0)/m;
  for(let i=0;i<n;i++)s+=`l${dx/2} ${-k}l${dx/2} ${k}`;for(let i=0;i<m;i++)s+=`l${k} ${dy/2}l${-k} ${dy/2}`;
  for(let i=0;i<n;i++)s+=`l${-dx/2} ${k}l${-dx/2} ${-k}`;for(let i=0;i<m;i++)s+=`l${-k} ${-dy/2}l${k} ${-dy/2}`;return s+'z'})();
const swatch=(p,tone=p.tone)=>{const w=weave(p,tone),r=hash(p.slug)%7-3;
  return`<svg class="swatch" viewBox="0 0 300 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs>${w.d}</defs><rect width="300" height="400" fill="${mix(tone,'#ffffff',.76)}"/><g class="sway"><g transform="rotate(${r} 150 62)"><path d="${SW}" transform="translate(7 11)" fill="${mix(tone,'#a3577a',.45)}" fill-opacity=".3"/><path d="${SW}" fill="url(#${w.id})"/><path d="M62 56h176v26q-88 16-176 0z" fill="#fff" fill-opacity=".22"/><circle cx="150" cy="70" r="6.5" fill="#c81e58"/><circle cx="148" cy="68" r="2" fill="#fff"/></g></g></svg>`};
const cover=(p,tone,size='thumb')=>p.photos?.[0]?`<img src="${esc(p.photos[0][size]||p.photos[0].url)}" alt="${esc(p.name)}" loading="lazy" decoding="async" width="480" height="640">`:swatch(p,tone);

/* ---------- تکه‌های مشترک ---------- */
const I={bag:'<path d="M5 8h14l1 13H4zM8.500 8V6.500a3.500 3.500 0 017 0V8"/>',find:'<circle cx="11" cy="11" r="6.500"/><path d="M16 16l5 5"/>',menu:'<path d="M3 7h18M3 12h18M3 17h18"/>',x:'<path d="M5 5l14 14M19 5L5 19"/>'};
const ico=k=>`<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[k]}</svg>`;
const price=p=>`<span class="price">${p.old_price>p.price?`<s>${fa(p.old_price)}</s> `:''}${toman(p.price)}</span>`;
const card=p=>`<a class="card" href="${to('p',p.slug)}" data-p="${esc(p.id)}"><span class="pic">${cover(p)}${p.sold_out?'<span class="tag">ناموجود</span>':p.old_price>p.price?`<span class="tag off">${fa(Math.round(100-p.price/p.old_price*100))}٪ تخفیف</span>`:''}</span>
  <b>${esc(p.name)}</b>${price(p)}<span class="dots" aria-label="${fa(p.colors.length)} رنگ">${p.colors.map(c=>`<i data-bg="${hex(c.hex)}" title="${esc(c.name)}"></i>`).join('')}</span></a>`;
const paint=(r=document)=>$$('[data-bg]',r).forEach(e=>e.style.backgroundColor=e.dataset.bg);
let tt;const toast=m=>{const t=$('#toast');t.textContent=m;t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),4200)};
const busy=async(b,fn)=>{if(b.disabled)return;const t=b.innerHTML;b.disabled=true;b.textContent='کمی صبر کنید…';try{return await fn()}catch(e){if(!e||e.status===undefined)console.error(e);toast(e?.message&&e.status!==undefined?e.message:'مشکلی پیش آمد. دوباره امتحان کنید.');return null}finally{if(b.isConnected){b.disabled=false;b.innerHTML=t}}};
const para=t=>String(t||'').split(/\n{2,}/).filter(Boolean).map(x=>`<p>${esc(x)}</p>`).join('');
const waLink=t=>{const n=latin(B.settings.shop.whatsapp||'').replace(/\D/g,'').replace(/^00/,'').replace(/^0/,'98');return n?`https://wa.me/${n}?text=${encodeURIComponent(t)}`:''};
const empty=(h,t,a)=>`<section class="wrap blank"><h1>${h}</h1><p>${t}</p>${a||`<a class="btn" href="${to('all')}">دیدن همهٔ لباس‌ها</a>`}</section>`;

const frame=()=>{const s=B.settings.shop,c=B.categories;
  const links=c.map(x=>`<a href="${to('c',x.slug)}">${esc(x.name)}</a>`).join('');
  $('#head').innerHTML=`<a class="skip" href="#app" data-skip>رفتن به محتوا</a>${DEMO?`<p class="demo">نسخهٔ نمایشی با قیمت‌ها و نام‌های نمونه <a href="#admin">ورود به پرتال</a></p>`:''}
  <div class="bar"><button class="ib menu" data-a="menu" aria-label="فهرست">${ico('menu')}</button><a class="logo" href="${to('home')}"><i></i>${esc(s.name||'شب شیرین')}</a>
  <nav aria-label="دسته‌ها"><a href="${to('all')}">همه</a>${links}</nav>
  <div class="tools"><button class="ib" data-a="find" aria-label="جست‌وجو">${ico('find')}</button><a class="ib" href="${to('cart')}" data-a="bag" aria-label="سبد خرید">${ico('bag')}<span id="count"></span></a></div></div>`;
  const en=s.enamad_id&&s.enamad_code?`<a class="enamad" href="https://trustseal.enamad.ir/?id=${encodeURIComponent(s.enamad_id)}&Code=${encodeURIComponent(s.enamad_code)}" target="_blank" rel="noopener"><img src="https://trustseal.enamad.ir/logo.aspx?id=${encodeURIComponent(s.enamad_id)}&Code=${encodeURIComponent(s.enamad_code)}" alt="نماد اعتماد الکترونیکی" width="90" height="100" loading="lazy"></a>`:'';
  $('#foot').innerHTML=`<div class="wrap"><div><span class="logo"><i></i>${esc(s.name||'شب شیرین')}</span><p>${esc(s.tagline)}</p>${en}</div>
  <div><h2>خرید</h2><a href="${to('all')}">همهٔ لباس‌ها</a>${links}</div>
  <div><h2>راهنما</h2><a href="${to('track')}">پیگیری سفارش</a>${Object.entries(PAGES).map(([k,n])=>`<a href="${to(k)}">${n}</a>`).join('')}</div>
  <div><h2>مزون</h2>${contact()}</div></div>`;
  setCart(cart)};
const contact=()=>{const s=B.settings.shop,w=waLink('سلام، سؤالی داشتم.'),r=[];
  if(s.address)r.push(`<p>${esc(s.address)}</p>`);if(s.hours)r.push(`<p>${esc(s.hours)}</p>`);
  if(s.phone)r.push(`<a href="tel:${esc(latin(s.phone).replace(/[^\d+]/g,''))}" dir="ltr">${esc(faDig(latin(s.phone)))}</a>`);
  if(w)r.push(`<a href="${esc(w)}" target="_blank" rel="noopener">واتساپ</a>`);
  if(s.instagram)r.push(`<a href="https://instagram.com/${encodeURIComponent(s.instagram.replace(/^@/,''))}" target="_blank" rel="noopener">اینستاگرام</a>`);
  if(https(s.map_url))r.push(`<a href="${esc(s.map_url)}" target="_blank" rel="noopener">مسیر روی نقشه</a>`);
  return r.join('')||(DEMO?'<p>نشانی، ساعت کار و شماره‌ها را از پرتال وارد کنید.</p>':'<p>چالوس</p>')};

/* ---------- صفحه‌ها ---------- */
const V={};
V.home=()=>{const s=B.settings,feat=B.products.filter(p=>p.featured),list=(feat.length?feat:B.products).slice(0,4),rest=B.products.filter(p=>!list.includes(p)).slice(0,4);
  const post=s.shipping.find(x=>x.needs_address),pick=s.shipping.find(x=>!x.needs_address);
  return{html:`<section class="hero"><canvas id="silk" aria-hidden="true"></canvas><div class="wrap"><h1>${esc(s.shop.name||'شب شیرین')}</h1><p>${esc(s.shop.tagline)}. آنلاین سفارش بدهید یا بیایید و پرو کنید.</p><a class="btn" href="${to('all')}">دیدن لباس‌ها</a></div></section>
  <section class="rack" aria-label="دسته‌ها">${B.categories.map((c,i)=>{const p=B.products.find(p=>p.cat_id===c.id)||{slug:c.slug,name:c.name,fabric:'',tone:'#f2a7b5'},w=weave(p,p.tone);
    return`<a href="${to('c',c.slug)}"><svg aria-hidden="true"><defs>${w.d}</defs><rect width="100%" height="100%" fill="url(#${w.id})"/></svg><span><b>${esc(c.name)}</b>${fa(B.products.filter(p=>p.cat_id===c.id).length)} لباس</span></a>`}).join('')}</section>
  <section class="wrap sec"><div class="row"><h2>انتخاب مزون</h2><a href="${to('all')}">دیدن همه</a></div><div class="grid">${list.map(card).join('')}</div></section>
  <section class="facts"><div class="wrap">
    ${post?`<div><h3>ارسال</h3><p>${esc(post.name)}: ${esc(post.note)}.${s.free_ship_over?` برای خرید بالای ${toman(s.free_ship_over)} رایگان.`:''}</p></div>`:''}
    ${s.return_days?`<div><h3>${fa(s.return_days)} روز فرصت تعویض</h3><p>اگر اندازه نبود، سایز را عوض کنید یا پس بدهید. <a href="${to('returns')}">شرایط</a></p></div>`:''}
    ${pick?`<div><h3>پرو در مزون</h3><p>آنلاین انتخاب کنید و در چالوس تحویل بگیرید.</p></div>`:''}</div></section>
  ${rest.length?`<section class="wrap sec"><div class="row"><h2>لباس‌های دیگر</h2><a href="${to('all')}">دیدن همه</a></div><div class="grid">${rest.map(card).join('')}</div></section>`:''}`,after:silk}};

let F={size:'',color:'',stock:false,sort:'new',q:''};
const list=(cat)=>{
  const base=B.products.filter(p=>!cat||p.cat_id===cat.id),sizes=[...new Set(base.flatMap(p=>p.variants.map(v=>v.size)))].sort((a,b)=>latin(a).localeCompare(latin(b),undefined,{numeric:true})),cols=new Map(base.flatMap(p=>p.colors.map(c=>[c.name,c.hex])));
  if(F.size&&!sizes.includes(F.size))F.size='';if(F.color&&!cols.has(F.color))F.color='';
  const sel=()=>{const q=norm(F.q).split(' ').filter(Boolean);
    const r=base.filter(p=>{const hay=norm([p.name,p.desc,p.fabric,B.categories.find(c=>c.id===p.cat_id)?.name,...p.colors.map(c=>c.name)].join(' '));
      return q.every(w=>hay.includes(w))&&(!F.stock||!p.sold_out)&&(!(F.size||F.color)||p.variants.some(v=>(!F.size||v.size===F.size)&&(!F.color||v.color===F.color)&&(!F.stock||v.stock>0)))});
    return F.sort==='low'?r.sort((a,b)=>a.price-b.price):F.sort==='high'?r.sort((a,b)=>b.price-a.price):r};
  const grid=()=>{const r=sel();return`<p class="n" role="status">${fa(r.length)} لباس${F.q?` برای «${esc(F.q)}»`:''}</p><div class="grid">${r.map(card).join('')}</div>${r.length?'':`<div class="nores"><p>با این انتخاب‌ها لباسی پیدا نشد.</p><button class="btn soft" data-clear>پاک کردن فیلترها</button></div>`}`};
  return{title:cat?cat.name:'همهٔ لباس‌ها',html:`<section class="wrap list"><h1>${esc(cat?cat.name:'همهٔ لباس‌ها')}</h1>
  <nav class="chips" aria-label="دسته‌ها"><a href="${to('all')}"${cat?'':' aria-current="page"'}>همه</a>${B.categories.map(c=>`<a href="${to('c',c.slug)}"${cat?.id===c.id?' aria-current="page"':''}>${esc(c.name)}</a>`).join('')}</nav>
  <form class="filters" role="search"><label class="q">${ico('find')}<input id="f-q" type="search" placeholder="جست‌وجو در لباس‌ها" aria-label="جست‌وجو" value="${esc(F.q)}"></label>
  <label><select id="f-size" aria-label="سایز"><option value="">همهٔ سایزها</option>${sizes.map(s=>`<option${s===F.size?' selected':''}>${esc(s)}</option>`).join('')}</select></label>
  <label><select id="f-color" aria-label="رنگ"><option value="">همهٔ رنگ‌ها</option>${[...cols.keys()].map(s=>`<option${s===F.color?' selected':''}>${esc(s)}</option>`).join('')}</select></label>
  <label><select id="f-sort" aria-label="ترتیب">${[['new','ترتیب مزون'],['low','ارزان‌ترین'],['high','گران‌ترین']].map(([k,n])=>`<option value="${k}"${k===F.sort?' selected':''}>${n}</option>`).join('')}</select></label>
  <label class="tick"><input type="checkbox" id="f-stock"${F.stock?' checked':''}>فقط موجودها</label></form><div id="res">${grid()}</div></section>`,
  after(r){const f=$('.filters',r),up=()=>{F={q:$('#f-q').value,size:$('#f-size').value,color:$('#f-color').value,sort:$('#f-sort').value,stock:$('#f-stock').checked};$('#res').innerHTML=grid();paint(r)};
    f.oninput=up;f.onsubmit=e=>{e.preventDefault();document.activeElement.blur()};
    $('#res').onclick=e=>{if(e.target.closest('[data-clear]')){F={size:'',color:'',stock:false,sort:'new',q:''};render()}};
    if(list.focus){list.focus=0;$('#f-q').focus()}}}};
V.all=()=>list();
V.c=a=>{const c=B.categories.find(c=>c.slug===a);return c?list(c):null};

V.p=a=>{const p=B.products.find(p=>p.slug===a);if(!p)return null;
  const cat=B.categories.find(c=>c.id===p.cat_id),s=B.settings;let col=(p.colors.find(c=>p.variants.some(v=>v.color===c.name&&v.stock>0))||p.colors[0])?.name||'',size='';
  const sizes=[...new Set(p.variants.map(v=>v.size))],cur=()=>p.variants.find(v=>v.color===col&&v.size===size),tone=()=>p.colors.find(c=>c.name===col)?.hex||p.tone;
  const auto=()=>{if(sizes.length===1)size=sizes[0];if(!(cur()?.stock>0)&&sizes.length>1)size=''};auto();
  const pick=()=>{const v=cur(),left=v?.stock||0;return`
    ${p.colors.length?`<fieldset><legend>رنگ: ${esc(col)}</legend><div class="cols">${p.colors.map(c=>`<button type="button" data-col="${esc(c.name)}" aria-pressed="${c.name===col}" aria-label="${esc(c.name)}"><i data-bg="${hex(c.hex)}"></i></button>`).join('')}</div></fieldset>`:''}
    <fieldset><legend>سایز${size?': '+esc(size):''} <a href="${to('sizeguide')}">راهنمای سایز</a></legend><div class="sizes">${sizes.map(z=>{const st=p.variants.find(v=>v.color===col&&v.size===z)?.stock||0;return`<button type="button" data-size="${esc(z)}" aria-pressed="${z===size}"${st?'':' disabled'}>${esc(z)}</button>`}).join('')}</div></fieldset>
    <p class="left" role="status">${p.sold_out?'این لباس فعلاً تمام شده است.':v&&left<=2&&left>0?`فقط ${fa(left)} عدد مانده است.`:v&&left?'موجود است.':'سایز را انتخاب کنید.'}</p>
    <div class="buy"><button class="btn" data-add${p.sold_out?' disabled':''}>${p.sold_out?'ناموجود':`افزودن به سبد، ${toman(p.price)}`}</button>${(w=>w?`<a class="btn soft" href="${esc(w)}" target="_blank" rel="noopener">${p.sold_out?'خبرم کنید':'سؤال در واتساپ'}</a>`:'')(waLink(p.sold_out?`سلام، اگر «${p.name}» دوباره موجود شد خبرم کنید.`:`سلام، دربارهٔ «${p.name}» سؤال داشتم.`))}</div>`};
  const more=B.products.filter(x=>x!==p&&x.cat_id===p.cat_id).concat(B.products.filter(x=>x.cat_id!==p.cat_id&&x!==p)).slice(0,4),ship=s.shipping.map(x=>`<p><b>${esc(x.name)}</b>: ${esc(x.note)}${x.price?`، ${toman(x.price)}`:''}</p>`).join('');
  return{title:p.name,html:`<article class="wrap prod"><nav class="crumb" aria-label="مسیر"><a href="${to('all')}">همهٔ لباس‌ها</a>${cat?`<a href="${to('c',cat.slug)}">${esc(cat.name)}</a>`:''}</nav>
  <div class="gal">${p.photos.length?`<div class="reel" tabindex="0" aria-label="عکس‌های ${esc(p.name)}">${p.photos.map((f,i)=>`<figure><img src="${esc(f.url)}" alt="${esc(p.name)}، عکس ${fa(i+1)}" width="900" height="1200"${i?' loading="lazy"':''}></figure>`).join('')}</div>${p.photos.length>1?`<div class="thumbs">${p.photos.map((f,i)=>`<button data-th="${i}" aria-label="عکس ${fa(i+1)}"><img src="${esc(f.thumb)}" alt="" width="90" height="120"></button>`).join('')}</div>`:''}`:`<div class="one" id="one">${swatch(p,tone())}</div>`}</div>
  <div class="info"><h1>${esc(p.name)}</h1>${price(p)}<p class="desc">${esc(p.desc)}</p><div id="pick">${pick()}</div>
  <div class="more"><details open><summary>جنس و نگهداری</summary><p>${esc(p.fabric)}${p.fabric&&p.care?'. ':''}${esc(p.care)}</p></details>${p.size_note?`<details><summary>اندازه</summary><p>${esc(p.size_note)}</p></details>`:''}<details><summary>ارسال و تعویض</summary>${ship}${s.return_days?`<p>تا ${fa(s.return_days)} روز برای تعویض یا مرجوعی فرصت دارید. <a href="${to('returns')}">شرایط</a></p>`:''}</details></div></div></article>
  ${more.length?`<section class="wrap sec"><h2>شاید این‌ها هم</h2><div class="grid">${more.map(card).join('')}</div></section>`:''}`,
  after(r){const box=$('#pick'),draw=f=>{box.innerHTML=pick();paint(box);if(f)$(f,box)?.focus()};
    box.onclick=e=>{const b=e.target.closest('button');if(!b)return;
      if(b.dataset.col){col=b.dataset.col;auto();draw(`[data-col="${CSS.escape(col)}"]`);if($('#one'))$('#one').innerHTML=swatch(p,tone())}
      if(b.dataset.size){size=b.dataset.size;draw(`[data-size="${CSS.escape(size)}"]`)}
      if('add'in b.dataset){const v=cur();if(!v){toast('اول سایز را انتخاب کنید.');$('.sizes',box).classList.add('nudge');setTimeout(()=>$('.sizes',box)?.classList.remove('nudge'),700);return}
        const have=cart.find(i=>String(i.variant_id)===String(v.id));if((have?.qty||0)>=v.stock)return toast('بیشتر از این موجود نیست.');
        setCart(have?cart.map(i=>i===have?{...i,qty:i.qty+1}:i):[...cart,{variant_id:v.id,qty:1}]);openBag()}};
    const reel=$('.reel',r);if(reel)$$('[data-th]',r).forEach(b=>b.onclick=()=>reel.children[b.dataset.th].scrollIntoView({behavior:calm?'auto':'smooth',block:'nearest',inline:'center'}))}}};

/* ---------- سبد ---------- */
const lines=()=>cart.map(i=>({...i,...variant(i.variant_id)})).filter(i=>i.p);
const lineHtml=i=>`<div class="line" data-v="${esc(i.variant_id)}"><a class="pic" href="${to('p',i.p.slug)}">${cover(i.p,i.p.colors.find(c=>c.name===i.v.color)?.hex)}</a><div><a href="${to('p',i.p.slug)}"><b>${esc(i.p.name)}</b></a><small>${esc([i.v.color,i.v.size].filter(Boolean).join('، '))}</small><span>${toman(i.p.price*i.qty)}</span>${i.qty>i.v.stock?`<em>${i.v.stock?`فقط ${fa(i.v.stock)} عدد مانده`:'تمام شده است'}</em>`:''}
  <div class="qty"><button data-q="1" aria-label="یکی بیشتر"${i.qty>=i.v.stock?' disabled':''}>+</button><span>${fa(i.qty)}</span><button data-q="-1" aria-label="${i.qty>1?'یکی کمتر':'حذف'}">−</button><button class="rm" data-q="0">حذف</button></div></div></div>`;
const bagHtml=()=>{const l=lines(),sum=l.reduce((s,i)=>s+i.p.price*i.qty,0),free=B.settings.free_ship_over;
  return l.length?{items:l.map(lineHtml).join(''),foot:`${free?`<div class="free"><p>${sum>=free?'ارسال این خرید رایگان است.':`${toman(free-sum)} تا ارسال رایگان`}</p><progress max="${free}" value="${Math.min(sum,free)}"></progress></div>`:''}<p class="sum"><span>جمع</span><b>${toman(sum)}</b></p>`,ok:l.every(i=>i.qty<=i.v.stock)}:null};
const bagClick=(e,redraw)=>{const b=e.target.closest('[data-q]');if(!b)return;const id=b.closest('.line').dataset.v,d=+b.dataset.q;setCart(cart.map(i=>String(i.variant_id)===id?{...i,qty:d?i.qty+d:0}:i));redraw()};
const openBag=()=>{$('#toast').classList.remove('on');const d=$('#drawer'),draw=()=>{const b=bagHtml();d.innerHTML=`<div class="dh"><h2>سبد خرید</h2><button class="ib" data-x aria-label="بستن">${ico('x')}</button></div>${b?`<div class="ls">${b.items}</div><div class="df">${b.foot}<a class="btn" href="${to('checkout')}">ادامهٔ خرید</a><a class="btn soft" href="${to('cart')}">دیدن سبد</a></div>`:`<p class="ls">سبد خالی است.</p>`}`};
  draw();d.onclick=e=>{if(e.target===d||e.target.closest('[data-x]')||e.target.closest('a'))return d.close();bagClick(e,draw)};d.className='side';d.showModal()};
V.cart=()=>{const b=bagHtml();if(!b)return{title:'سبد خرید',html:empty('سبد خرید خالی است','هر لباسی را که پسندیدید، با رنگ و سایزش اینجا نگه می‌داریم.')};
  return{title:'سبد خرید',html:`<section class="wrap two"><div><h1>سبد خرید</h1><div class="ls">${b.items}</div></div><aside>${b.foot}<p class="hint">هزینهٔ ارسال و کد تخفیف در مرحلهٔ بعد حساب می‌شود.</p>${b.ok?`<a class="btn" href="${to('checkout')}">ادامهٔ خرید</a>`:'<p class="bad">تعداد بعضی لباس‌ها بیشتر از موجودی است. آن‌ها را کم کنید.</p>'}</aside></section>`,after(r){$('.ls',r).onclick=e=>bagClick(e,()=>render())}}};

/* ---------- تسویه ---------- */
const PROV='آذربایجان شرقی،آذربایجان غربی،اردبیل،اصفهان،البرز،ایلام،بوشهر،تهران،چهارمحال و بختیاری،خراسان جنوبی،خراسان رضوی،خراسان شمالی،خوزستان،زنجان،سمنان،سیستان و بلوچستان،فارس،قزوین،قم،کردستان،کرمان،کرمانشاه،کهگیلویه و بویراحمد،گلستان،گیلان،لرستان،مازندران،مرکزی،هرمزگان،همدان،یزد'.split('،');
V.checkout=()=>{if(!lines().length)return V.cart();const s=B.settings;
  const D={name:'',phone:'',province:'',city:'',address:'',postal:'',note:'',coupon:'',shipping_id:s.shipping[0]?.id,pay_method:s.pay[0]?.id,...keep.get('draft',{},'sessionStorage')};
  if(!s.shipping.some(x=>x.id===D.shipping_id))D.shipping_id=s.shipping[0]?.id;if(!s.pay.some(x=>x.id===D.pay_method))D.pay_method=s.pay[0]?.id;
  const inp=(k,l,o='')=>`<label class="field" data-f="${k}"><span>${l}</span><input id="k-${k}" name="${k}" value="${esc(D[k])}" ${o}></label>`;
  const radio=(n,x,sub,r)=>`<label class="opt"><input type="radio" name="${n}" value="${esc(x.id)}"${D[n]===x.id?' checked':''}><span><b>${esc(x.name)}</b>${esc(sub)}</span>${r?`<em>${r}</em>`:''}</label>`;
  return{title:'تکمیل خرید',html:`<form class="wrap two" id="co" novalidate><div><h1>تکمیل خرید</h1>
  <section><h2>گیرنده</h2><div class="g2">${inp('name','نام و نام خانوادگی','autocomplete="name" required')}${inp('phone','شمارهٔ موبایل','inputmode="tel" autocomplete="tel" dir="ltr" placeholder="۰۹…" required')}</div></section>
  <section><h2>روش تحویل</h2><div data-f="shipping_id">${s.shipping.map(x=>radio('shipping_id',x,x.note,x.pay_on_delivery?'پس‌کرایه':x.price?toman(x.price):'رایگان')).join('')}</div>
  <div class="g2" id="adr"><label class="field" data-f="province"><span>استان</span><select id="k-province" name="province" autocomplete="address-level1"><option value="">انتخاب کنید</option>${PROV.map(x=>`<option${x===D.province?' selected':''}>${x}</option>`).join('')}</select></label>${inp('city','شهر','autocomplete="address-level2"')}
  <label class="field wide" data-f="address"><span>نشانی کامل</span><textarea id="k-address" name="address" rows="2" autocomplete="street-address">${esc(D.address)}</textarea></label>${inp('postal','کد پستی (اختیاری)','inputmode="numeric" autocomplete="postal-code" dir="ltr" maxlength="10"')}</div></section>
  <section><h2>روش پرداخت</h2><div data-f="pay_method">${s.pay.map(x=>radio('pay_method',x,x.note)).join('')||'<p class="bad">خرید آنلاین هنوز فعال نشده است. برای سفارش با مزون تماس بگیرید.</p>'+contact()}</div></section>
  <section><label class="field"><span>یادداشت برای مزون (اختیاری)</span><textarea id="k-note" name="note" rows="2" maxlength="500">${esc(D.note)}</textarea></label></section></div>
  <aside><h2>خلاصهٔ سفارش</h2><div class="mini">${lines().map(i=>`<p><span>${esc(i.p.name)}، ${esc([i.v.color,i.v.size].filter(Boolean).join('، '))} × ${fa(i.qty)}</span><span>${fa(i.p.price*i.qty)}</span></p>`).join('')}</div>
  <div class="cp"><input id="k-coupon" name="coupon" value="${esc(D.coupon)}" placeholder="کد تخفیف" aria-label="کد تخفیف" dir="ltr" autocomplete="off"><button type="button" class="btn soft" id="cpb">اعمال</button></div><div id="tot" role="status"></div>
  <button class="btn" id="pay"${s.pay.length?'':' disabled'}>ثبت سفارش و پرداخت</button><p class="hint">با ثبت سفارش، <a href="${to('returns')}">شرایط تعویض و مرجوعی</a> را می‌پذیرید.</p></aside></form>`,
  after(r){const f=$('#co',r),val=()=>Object.fromEntries(new FormData(f));let seq=0;
    const fields=x=>{$$('.err',f).forEach(e=>e.remove());$$('[aria-invalid]',f).forEach(e=>{e.removeAttribute('aria-invalid');e.removeAttribute('aria-describedby')});let first;
      for(const[k,m]of Object.entries(x||{})){const w=$(`[data-f="${CSS.escape(k)}"]`,f);if(!w)continue;const e=document.createElement('span');e.className='err';e.id='err-'+k;e.textContent=m;w.append(e);const i=$('input,select,textarea',w);i.setAttribute('aria-invalid','true');i.setAttribute('aria-describedby',e.id);first??=i}first?.focus();return!!first};
    const needs=()=>s.shipping.find(x=>x.id===val().shipping_id)?.needs_address!==false;
    const quote=async()=>{const n=++seq,v=val();$('#adr').hidden=!needs();$('#pay').textContent=v.pay_method==='online'?'ثبت سفارش و پرداخت':'ثبت سفارش';
      try{const q=await API.call('POST','/api/cart/quote',{items:cart,shipping_id:v.shipping_id,coupon:v.coupon.trim()});if(n!==seq||!f.isConnected)return;const sh=s.shipping.find(x=>x.id===v.shipping_id),bad=q.items.filter(i=>!i.ok);
        $('#tot').innerHTML=`<p><span>جمع لباس‌ها</span><span>${fa(q.subtotal)}</span></p>${q.discount?`<p><span>تخفیف</span><span>${fa(q.discount)}−</span></p>`:''}<p><span>ارسال</span><span>${sh?.pay_on_delivery?'پس‌کرایه':q.ship_cost?fa(q.ship_cost):'رایگان'}</span></p><p class="sum"><span>مبلغ نهایی</span><b>${toman(q.total)}</b></p>${q.coupon&&!q.coupon.ok?`<p class="bad">${esc(q.coupon.message)}</p>`:''}${bad.map(i=>`<p class="bad">${esc(i.name||'یک لباس')}: ${i.available?`فقط ${fa(i.available)} عدد مانده`:'تمام شده'}</p>`).join('')}`}
      catch(e){if(n===seq)$('#tot').innerHTML=`<p class="bad">${esc(e.message||'محاسبه نشد. دوباره امتحان کنید.')}</p>`}};
    f.oninput=()=>keep.set('draft',val(),'sessionStorage');f.onchange=e=>{if(['shipping_id','pay_method'].includes(e.target.name))quote()};$('#cpb').onclick=quote;
    $('#k-coupon').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();quote()}};
    f.onsubmit=e=>{e.preventDefault();const v=val(),x={},need=needs();
      if(v.name.trim().length<3)x.name='نام و نام خانوادگی را بنویسید.';if(!/^(0098|98|0)?9\d{9}$/.test(latin(v.phone).replace(/[\s+-]/g,'')))x.phone='شماره باید با ۰۹ شروع شود و ۱۱ رقم باشد.';
      if(need){if(!v.province)x.province='استان را انتخاب کنید.';if(!v.city.trim())x.city='شهر را بنویسید.';if(v.address.trim().length<8)x.address='نشانی را کامل بنویسید.';if(v.postal&&!/^\d{10}$/.test(latin(v.postal).trim()))x.postal='کد پستی ۱۰ رقم است.'}
      if(fields(x))return;
      busy($('#pay'),async()=>{const key=JSON.stringify([cart,v]);let id=keep.get('idem',null,'sessionStorage');if(id?.key!==key){id={key,id:uuid()};keep.set('idem',id,'sessionStorage')}
        let o;try{o=await API.call('POST','/api/orders',{...v,...(need?{}:{province:'',city:'',address:'',postal:''}),items:cart,coupon:v.coupon.trim(),idem:id.id})}catch(er){if(er.code==='stock'){await load().catch(()=>{});toast(er.message);quote();return}if(er.fields)fields(er.fields);throw er}
        remember(o.order,o.token);if(o.pay_url){sessionClear(o.order);return go(o.pay_url)}sessionClear(o.order);go(to('order',o.order.code,o.token))})};
    quote()}}};
const sessionClear=()=>{setCart([]);keep.set('idem',null,'sessionStorage');const d=keep.get('draft',{},'sessionStorage');keep.set('draft',{...d,note:'',coupon:''},'sessionStorage');load().catch(()=>{})};
const remember=(o,t)=>keep.set('mine',[{code:o.code,token:t,at:o.created},...keep.get('mine',[]).filter(x=>x.code!==o.code)].slice(0,10));

/* ---------- سفارش ---------- */
const ST={new:'ثبت شد',confirmed:'تأیید شد',packing:'در حال آماده‌سازی',sent:'فرستاده شد',delivered:'تحویل شد',canceled:'لغو شد',returned:'مرجوع شد'};
V.order=async(a,t,w)=>{const{order:o}=await API.call('GET',`/api/orders/${encodeURIComponent(a)}?token=${encodeURIComponent(t)}`);remember(o,t);
  const off=['canceled','returned'].includes(o.status),flow=['new','confirmed','packing','sent','delivered'],at=flow.indexOf(o.status),wait=o.status==='new'&&o.pay_status==='unpaid';
  const head=off?ST[o.status]:o.pay_status==='paid'?(o.status==='new'?'پرداخت انجام شد. ممنون از خریدتان.':ST[o.status]):o.pay_status==='review'?'رسید شما رسید؛ مزون بررسی می‌کند.':wait&&o.pay_method==='card'?'سفارش ثبت شد. حالا کارت به کارت کنید.':wait&&o.can_pay?(w.pending?'بانک هنوز جواب نداده است.':w.paid==='0'?'پرداخت کامل نشد.':'منتظر پرداخت'):'سفارش شما ثبت شد.';
  return{title:'سفارش '+o.code,html:`<section class="wrap two ord"><div><h1>${head}</h1><p>کد سفارش: <b class="code" dir="ltr">${esc(o.code)}</b> <button class="link" data-copy="${esc(o.code)}">کپی</button></p>
  ${wait&&o.expires?`<p class="hint">این لباس‌ها تا ${date(o.expires,{day:'numeric',month:'long',hour:'2-digit',minute:'2-digit'})} برای شما نگه داشته می‌شود.</p>`:''}
  ${w.pending&&o.can_pay?'<p>اگر پول از حسابتان کم شده، دوباره پرداخت نکنید. چند دقیقه بعد همین صفحه را تازه کنید.</p>':''}${o.can_pay?`<button class="btn" id="again">پرداخت ${toman(o.total)}</button>`:''}
  ${o.card&&wait?`<div class="cardbox"><p>مبلغ <b>${toman(o.total)}</b> را به این کارت بریزید:</p>${o.card.number?`<p class="num" dir="ltr">${esc(faDig(String(o.card.number).replace(/\D/g,'').replace(/(.{4})(?=.)/g,'$1 ')))}</p><p>${esc([o.card.holder,o.card.bank].filter(Boolean).join('، '))} <button class="link" data-copy="${esc(String(o.card.number).replace(/\D/g,''))}">کپی شماره</button></p>`:'<p>شمارهٔ کارت هنوز در پرتال وارد نشده است.</p>'}
    <form id="cf"><label class="field" data-f="ref"><span>شمارهٔ پیگیری</span><input name="ref" inputmode="numeric" dir="ltr" autocomplete="off"></label><label class="field" data-f="last4"><span>۴ رقم آخر کارت شما</span><input name="last4" inputmode="numeric" maxlength="4" dir="ltr" autocomplete="off"></label><button class="btn">واریز کردم</button></form></div>`:''}
  ${off?'':`<ol class="steps">${flow.map((k,i)=>`<li class="${i<=at?'on':''}"${i===at?' aria-current="step"':''}>${ST[k]}</li>`).join('')}</ol>`}
  ${o.tracking?`<p>کد رهگیری ${esc(o.ship_name)}: <b dir="ltr">${esc(o.tracking)}</b> <button class="link" data-copy="${esc(o.tracking)}">کپی</button></p>`:''}
  <div class="ls">${o.items.map(i=>{const p=B.products.find(p=>p.slug===i.slug);return`<div class="line"><span class="pic">${i.thumb?`<img src="${esc(i.thumb)}" alt="">`:swatch(p||{slug:i.slug||'x',name:i.name,fabric:'',tone:'#f2a7b5'},p?.colors.find(c=>c.name===i.color)?.hex||p?.tone)}</span><div><b>${esc(i.name)}</b><small>${esc([i.color,i.size].filter(Boolean).join('، '))} × ${fa(i.qty)}</small><span>${toman(i.price*i.qty)}</span></div></div>`}).join('')}</div></div>
  <aside><h2>جزئیات</h2><p><span>جمع لباس‌ها</span><span>${fa(o.subtotal)}</span></p>${o.discount?`<p><span>تخفیف</span><span>${fa(o.discount)}−</span></p>`:''}<p><span>${esc(o.ship_name)}</span><span>${o.ship_cost?fa(o.ship_cost):'۰'}</span></p><p class="sum"><span>مبلغ نهایی</span><b>${toman(o.total)}</b></p>
  ${o.ref_id?`<p><span>شمارهٔ پیگیری بانک</span><span dir="ltr">${esc(o.ref_id)}</span></p>`:''}<p><span>گیرنده</span><span>${esc(o.name)}</span></p>${o.address?`<p class="adr">${esc([o.city,o.address].filter(Boolean).join('، '))}</p>`:''}
  ${(h=>h?`<a class="btn soft" href="${esc(h)}" target="_blank" rel="noopener">پیام به مزون</a>`:'')(waLink(`سلام، دربارهٔ سفارش ${o.code} پیام می‌دهم.`))}${o.status==='new'&&o.pay_status==='unpaid'?'<button class="link" id="cancel">لغو سفارش</button>':''}</aside></section>`,
  after(r){const P=`/api/orders/${encodeURIComponent(a)}`;
    if($('#again'))$('#again').onclick=e=>busy(e.currentTarget,async()=>go((await API.call('POST',P+'/pay',{token:t})).pay_url));
    if($('#cancel'))$('#cancel').onclick=e=>{const b=e.currentTarget;if(!b.dataset.sure){b.dataset.sure=1;b.textContent='مطمئنید؟ برای لغو دوباره بزنید.';return}busy(b,async()=>{await API.call('POST',P+'/cancel',{token:t});await load().catch(()=>{});render()})};
    if($('#cf'))$('#cf').onsubmit=e=>{e.preventDefault();const d=Object.fromEntries(new FormData(e.target));$$('.err',e.target).forEach(x=>x.remove());busy($('.btn',e.target),async()=>{try{await API.call('POST',P+'/card',{token:t,...d});render(true)}catch(x){for(const[k,m]of Object.entries(x.fields||{})){const w=$(`[data-f="${CSS.escape(k)}"]`,e.target);if(w){const s=document.createElement('span');s.className='err';s.textContent=m;w.append(s)}}throw x}})}}}};
V.bank=async(a,t)=>{if(!DEMO)return null;const{order:o}=await API.call('GET',`/api/orders/${a}?token=${t}`);
  return{title:'بانک نمایشی',html:`<section class="wrap blank bank"><h1>درگاه نمایشی</h1><p>در سایت اصلی اینجا صفحهٔ واقعی بانک باز می‌شود. اینجا پولی جابه‌جا نمی‌شود و نباید شمارهٔ کارت وارد کنید.</p><p class="big">${toman(o.total)}</p><div class="g2"><button class="btn" data-ok="1">پرداخت موفق</button><button class="btn soft" data-ok="">انصراف از پرداخت</button></div></section>`,
  after(r){$$('[data-ok]',r).forEach(b=>b.onclick=()=>busy(b,async()=>{await API.call('POST','/api/demo/pay',{code:a,token:t,ok:!!b.dataset.ok});go(to('order',a,t))}))}}};
V.track=()=>{const m=keep.get('mine',[]);return{title:'پیگیری سفارش',html:`<section class="wrap narrow"><h1>پیگیری سفارش</h1><form id="tr"><label class="field"><span>کد سفارش</span><input name="code" dir="ltr" autocomplete="off" placeholder="SH…" required></label><label class="field"><span>شمارهٔ موبایل</span><input name="phone" inputmode="tel" dir="ltr" autocomplete="tel" required></label><button class="btn">پیگیری</button></form>
  ${m.length?`<h2>سفارش‌های این دستگاه</h2>${m.map(x=>`<a class="mine" href="${to('order',x.code,x.token)}"><b dir="ltr">${esc(x.code)}</b><span>${date(x.at,{day:'numeric',month:'long'})}</span></a>`).join('')}`:''}</section>`,
  after(r){$('#tr').onsubmit=e=>{e.preventDefault();const d=Object.fromEntries(new FormData(e.target));busy($('.btn',e.target),async()=>{const o=await API.call('POST','/api/orders/track',{code:latin(d.code).trim().toUpperCase(),phone:latin(d.phone)});go(to('order',o.order.code,o.token))})}}}};
for(const k in PAGES)V[k]=()=>{const t=B.settings.pages?.[k];return{title:PAGES[k],html:`<section class="wrap narrow"><h1>${PAGES[k]}</h1>${k==='sizeguide'?`<p>دور سینه، کمر و باسن را با متر پارچه‌ای، روی لباس نازک و بدون کشیدن متر اندازه بگیرید. اگر بین دو سایز هستید، توضیح اندازهٔ همان لباس را ببینید.</p><table><thead><tr><th>سایز</th><th>سینه</th><th>کمر</th><th>باسن</th></tr></thead><tbody>${[[36,84,66,90],[38,88,70,94],[40,92,74,98],[42,96,78,102],[44,100,82,106],[46,106,88,112]].map(r=>`<tr>${r.map(n=>`<td>${fa(n)}</td>`).join('')}</tr>`).join('')}</tbody></table><p class="hint">اندازه‌ها به سانتی‌متر و تقریبی‌اند.</p>`:''}${para(t)}${k==='about'?contact():''}</section>`}};

/* ---------- ابریشم زنده ---------- */
let stopSilk=()=>{};
const silk=()=>{const cv=$('#silk');if(!cv)return;const gl=cv.getContext('webgl',{alpha:false,antialias:false,powerPreference:'low-power'});if(!gl)return;
  const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o},p=gl.createProgram();
  gl.attachShader(p,sh(gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));
  gl.attachShader(p,sh(gl.FRAGMENT_SHADER,`precision highp float;uniform vec2 r,m;uniform float t;
  float H(vec2 p){p+=.34*vec2(sin(p.y*1.6+t*.23),cos(p.x*1.25-t*.19));float a=p.x*1.15+p.y*.7;
    float d=length(p-m);a+=.42*exp(-d*d*2.2);
    return .55*sin(a*2.7+1.3*sin(p.y*1.3+t*.27))+.24*sin(a*5.9-p.y*1.9+t*.2)+.07*sin(a*12.+p.y*3.-t*.24);}
  void main(){vec2 p=(gl_FragCoord.xy-.5*r)/min(r.x,r.y)*2.1;float e=.012,h=H(p);
    vec3 n=normalize(vec3(h-H(p+vec2(e,0.)),h-H(p+vec2(0.,e)),e*1.5));
    float l=dot(n,normalize(vec3(-.45,.6,.75))),s=pow(max(dot(n,normalize(vec3(-.3,.45,1.))),0.),26.);
    float k=smoothstep(-1.1,1.1,p.x*.55+p.y*.5+h*.45);
    vec3 c=mix(vec3(1.,.74,.80),vec3(1.,.86,.72),k);c=mix(c,vec3(1.,.95,.90),smoothstep(.6,1.,k)*.7);
    c*=.9+.15*l;c=mix(c,vec3(.93,.50,.63),smoothstep(.35,-.35,l)*.5);c+=s*.22;
    gl_FragColor=vec4(c,1.);}`));
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))return;gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const A=gl.getAttribLocation(p,'a');gl.enableVertexAttribArray(A);gl.vertexAttribPointer(A,2,gl.FLOAT,false,0,0);
  const U=n=>gl.getUniformLocation(p,n),ur=U('r'),um=U('m'),ut=U('t');let x=-.9,y=.3,tx=x,ty=y,raf=0,last=0,seen=true,dead=false,W=0;
  const size=()=>{W=Math.max(1,cv.clientWidth);cv.width=W*.75;cv.height=Math.max(1,cv.clientHeight)*.75;gl.viewport(0,0,cv.width,cv.height);if(calm)draw(4000)};
  const draw=n=>{x+=(tx-x)*.05;y+=(ty-y)*.05;gl.uniform2f(ur,cv.width,cv.height);gl.uniform2f(um,x,y);gl.uniform1f(ut,n/1000+20);gl.drawArrays(gl.TRIANGLES,0,3)};
  const loop=n=>{raf=0;if(dead||!seen||document.hidden)return;raf=requestAnimationFrame(loop);if(n-last<32)return;last=n;draw(n)};
  const wake=()=>{if(!raf&&!calm&&!dead)raf=requestAnimationFrame(loop)};
  const ro=new ResizeObserver(size),io=new IntersectionObserver(e=>{seen=e[0].isIntersecting;wake()});ro.observe(cv);size();io.observe(cv);document.addEventListener('visibilitychange',wake);draw(0);cv.classList.add('on');
  cv.parentElement.onpointermove=e=>{const b=cv.getBoundingClientRect(),k=2.1/Math.min(b.width,b.height);tx=(e.clientX-b.left-b.width/2)*k;ty=-(e.clientY-b.top-b.height/2)*k};
  cv.addEventListener('webglcontextlost',()=>{dead=true;cv.classList.remove('on')});
  stopSilk=()=>{dead=true;ro.disconnect();io.disconnect();document.removeEventListener('visibilitychange',wake);gl.getExtension('WEBGL_lose_context')?.loseContext();stopSilk=()=>{}}};

/* ---------- نمایش ---------- */
let turn=0,prev='';
const render=async(top)=>{const n=++turn,w=where();$$('dialog[open]').forEach(d=>d.close());
  const P=$('#portal');if(DEMO&&P){const adm=w.v==='admin',was=!P.hidden;P.hidden=!adm;for(const s of['#head','#app','#foot'])$(s).hidden=adm;
    if(adm){stopSilk();document.title='پرتال';scrollTo(0,0);window.Portal.shopHref='#home';return window.Portal.mount(P)}if(was){window.Portal.unmount();await load();frame()}}
  if(w.v==='c'&&w.a!==prev.a||w.v==='all'&&prev.v&&!['all','p'].includes(prev.v)&&!list.focus)F={...F,size:'',color:''};
  let r;try{r=await(Object.hasOwn(V,w.v)?V[w.v](w.a,w.t,w):null)}catch(e){if(e?.status===undefined)console.error(e);r={title:'پیدا نشد',html:empty(e?.status===404||e?.status===401?'این سفارش پیدا نشد':'صفحه باز نشد',esc(e?.status!==undefined?e.message:'دوباره امتحان کنید.'),`<a class="btn" href="${to('track')}">پیگیری سفارش</a>`)}}
  if(n!==turn)return;r=r||{title:'پیدا نشد',html:empty('این صفحه پیدا نشد','شاید لباس از سایت برداشته شده باشد.')};
  const put=()=>{stopSilk();if(top)$('#toast').classList.remove('on');const a=$('#app');a.innerHTML=r.html;a.dataset.v=w.v;paint(a);r.after?.(a);document.title=(r.title?r.title+' | ':'')+(B.settings.shop.name||'شب شیرین');
    $$('#head nav a').forEach(x=>x.toggleAttribute('data-on',x.getAttribute('href')===(w.v==='c'?to('c',w.a):w.v==='all'?to('all'):'-')));if(top)scrollTo({top:0,behavior:'instant'})};
  const src=top&&prev&&w.v==='p'&&!calm?$(`.card[href="${CSS.escape(to('p',w.a))}"] .pic`):null;prev=w;
  if(top&&document.startViewTransition&&!calm&&!document.hidden){if(src)src.style.viewTransitionName='cloth';
    const t=document.startViewTransition(()=>{if(src)src.style.viewTransitionName='';put();const g=$('.gal');if(src&&g)g.style.viewTransitionName='cloth'});t.finished.catch(()=>{}).finally(()=>{const g=$('.gal');if(g)g.style.viewTransitionName=''});t.ready.catch(()=>{})}
  else put()};

document.addEventListener('click',e=>{const c=e.target.closest('[data-copy]');
  if(c){const done=()=>toast('کپی شد.');navigator.clipboard?.writeText(c.dataset.copy).then(done,()=>toast(c.dataset.copy))||toast(c.dataset.copy);return}
  const a=e.target.closest('[data-a],[data-skip]');
  if(a&&'skip'in a.dataset){e.preventDefault();const m=$('#app');m.tabIndex=-1;m.focus();return}
  if(a?.dataset.a==='bag'&&where().v!=='cart'&&where().v!=='checkout'){e.preventDefault();return openBag()}
  if(a?.dataset.a==='find'){list.focus=1;if(['all','c'].includes(where().v)){list.focus=0;$('#f-q').focus()}else go(to('all'));return}
  if(a?.dataset.a==='menu'){const d=$('#drawer');d.className='side start';d.innerHTML=`<div class="dh"><span class="logo"><i></i>${esc(B.settings.shop.name)}</span><button class="ib" data-x aria-label="بستن">${ico('x')}</button></div><nav class="mm"><a href="${to('all')}">همهٔ لباس‌ها</a>${B.categories.map(c=>`<a href="${to('c',c.slug)}">${esc(c.name)}</a>`).join('')}</nav><nav class="mm small"><a href="${to('track')}">پیگیری سفارش</a>${Object.entries(PAGES).map(([k,n])=>`<a href="${to(k)}">${n}</a>`).join('')}</nav>`;d.onclick=e=>{if(e.target===d||e.target.closest('[data-x],a'))d.close()};d.showModal();return}
  if(DEMO||e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  const l=e.target.closest('a[href^="/"]');if(l&&!l.target&&!/^\/(admin|setup|uploads)/.test(l.getAttribute('href'))){e.preventDefault();go(l.getAttribute('href'))}});
addEventListener(DEMO?'hashchange':'popstate',()=>render(DEMO));
load().then(()=>{frame();return render()}).catch(e=>{$('#app').innerHTML=empty('سایت باز نشد',esc(e?.message||'اینترنت را بررسی کنید.'),'<button class="btn" id="re">دوباره</button>');$('#re').onclick=()=>location.reload()});
}
