{
const $=s=>document.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const fa=n=>Number(n).toLocaleString('fa-IR');
const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,6);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- داده‌ها ---------- */
const PIC={gown:'img/gown.webp',sequin:'img/sequin.webp',velvet:'img/velvet.webp',velvetBlue:'img/velvet-blue.webp',
  chiffon:'img/chiffon.webp',coat:'img/coat.webp',coatWine:'img/coat-wine.webp',coatBlack:'img/coat-black.webp'};
const src=i=>PIC[i.img]||i.img;
const sample=()=>({
  cats:[{id:'night',name:'لباس شب'},{id:'party',name:'پیراهن مجلسی'},{id:'coat',name:'مانتو و پالتو'}],
  items:[
    ['gown','night','لباس شب ساتن اناری','ساتن سنگین با گلدوزی روی بالاتنه و آستین. دامن دنباله‌دار.','۳۸، ۴۰، ۴۲'],
    ['velvet','party','پیراهن مخمل سبز','مخمل نرم، آستین بلند، یقه گرد. قد تا روی زمین.','۳۶، ۳۸، ۴۰، ۴۲'],
    ['coat','coat','پالتو پشمی شتری','پالتو بلند با کمربند سرخود و برش ایستاده روی شانه.','۳۸، ۴۰، ۴۲، ۴۴'],
    ['sequin','night','لباس شب پولکی شامپاینی','پولک ریز روی آستر کشی، یقه ایستاده، دامن ماهی.','۳۶، ۳۸، ۴۰'],
    ['chiffon','party','پیراهن حریر گلدوزی','حریر بادمجانی با گل‌های برجسته روی آستین و دامن.','۳۸، ۴۰، ۴۲، ۴۴'],
    ['coatWine','coat','پالتو پشمی زرشکی','همان برش بلند، در رنگ زرشکی.','۳۸، ۴۰، ۴۲'],
    ['velvetBlue','party','پیراهن مخمل آبی','مخمل آبی کاربنی، آستین بلند، ساده و بدون تزئین.','۳۶، ۳۸، ۴۰'],
    ['coatBlack','coat','پالتو پشمی مشکی','پالتو مشکی برای هر روز و هر مهمانی.','۴۰، ۴۲، ۴۴']
  ].map(([img,cat,name,desc,sizes])=>({id:img,img,cat,name,desc,sizes,price:'',sold:false,show:true})),
  shop:{phone:'',insta:'',address:'',hours:''}
});

/* تنها جایی که باید برای نسخهٔ اصلی به سرور وصل شود همین store است */
const store={
  db:null,
  open(){return new Promise((ok,no)=>{const r=indexedDB.open('shab-shirin',1);
    r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>ok(this.db=r.result);r.onerror=()=>no(r.error)})},
  async load(){await this.open();return new Promise((ok,no)=>{const r=this.db.transaction('kv').objectStore('kv').get('state');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)})},
  save(v){return new Promise((ok,no)=>{if(!this.db)return no();const t=this.db.transaction('kv','readwrite');t.objectStore('kv').put(v,'state');t.oncomplete=ok;t.onerror=t.onabort=()=>no(t.error)})}
};
let S=sample(), filter='all', tab='photos', pFilter='all', upCat='night', inside=false;
try{inside=sessionStorage.getItem('shab-in')==='1'}catch{}
const catName=id=>S.cats.find(c=>c.id===id)?.name||'بدون دسته';
const save=()=>store.save(S).catch(()=>toast('ذخیره نشد. حافظهٔ مرورگر در دسترس نیست یا پر شده است.'));

let tt;
const toast=(msg,label,fn)=>{const t=$('#toast');t.textContent=msg;
  if(label){const b=document.createElement('button');b.textContent=label;b.onclick=()=>{t.classList.remove('on');fn()};t.append(b)}
  t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),label?8000:4200)};
const morph=fn=>document.startViewTransition&&!calm&&!document.hidden?document.startViewTransition(fn):(fn(),null);

/* ---------- سایت ---------- */
const drawSite=()=>{
  if(filter!=='all'&&!S.cats.some(c=>c.id===filter))filter='all';
  $('#cats').innerHTML=[{id:'all',name:'همه'},...S.cats].map(c=>`<button data-c="${esc(c.id)}" aria-pressed="${c.id===filter}"><i class="moon"></i>${esc(c.name)}</button>`).join('');
  const list=S.items.filter(i=>i.show&&(filter==='all'||i.cat===filter));
  $('#grid').innerHTML=list.map(i=>`<button class="card" data-i="${esc(i.id)}"><span class="pic"><img src="${esc(src(i))}" alt="" loading="lazy" decoding="async" width="900" height="1200">${i.sold?'<span class="sold">فروخته شد</span>':''}</span><b>${esc(i.name)}</b><small>${esc(catName(i.cat))}</small></button>`).join('')||'<p class="none">هنوز لباسی در این دسته نیست.</p>';
  const s=S.shop,row=(t,v,href)=>`<div><dt>${t}</dt><dd class="${v?'':'blank'}">${v?(href?`<a href="${esc(href)}" dir="ltr">${esc(v)}</a>`:esc(v)):'در پرتال وارد می‌شود'}</dd></div>`;
  $('#info').innerHTML=row('نشانی',s.address)+row('ساعت کار',s.hours)+row('واتساپ',s.phone,wa())+row('اینستاگرام',s.insta,'https://instagram.com/'+encodeURIComponent(s.insta.replace(/^@/,'')));
};
const latin=v=>v.replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
const wa=text=>{const n=latin(S.shop.phone).replace(/\D/g,'').replace(/^00/,'').replace(/^0/,'98');return n?'https://wa.me/'+n+(text?'?text='+encodeURIComponent(text):''):''};
const ask=text=>{const u=wa(text);if(!u)return toast('شمارهٔ واتساپ هنوز در پرتال وارد نشده است.');
  const a=document.createElement('a');a.href=u;a.target='_blank';a.rel='noopener';a.click()};

$('#cats').onclick=e=>{const b=e.target.closest('button');if(!b||b.dataset.c===filter)return;
  const cards=()=>$$('.card').forEach(c=>c.style.viewTransitionName='c-'+CSS.escape(c.dataset.i));
  cards();filter=b.dataset.c;const t=morph(()=>{drawSite();cards()});
  const end=()=>$$('.card').forEach(c=>c.style.viewTransitionName='');t?t.finished.finally(end):end();
  $(`#cats [data-c="${CSS.escape(filter)}"]`)?.focus({preventScroll:true})};
$('#grid').onclick=e=>{const c=e.target.closest('.card');if(c)openLook(c)};
$('#fit').onclick=()=>ask('سلام، برای پرو در مزون شب شیرین وقت می‌خواستم.');

const openLook=card=>{
  const i=S.items.find(x=>x.id===card.dataset.i),d=$('#look'),im=card.querySelector('img');if(!i)return;
  const sizes=(i.sizes||'').split(/[،,]/).map(s=>s.trim()).filter(Boolean);
  d.innerHTML=`<button class="x" aria-label="بستن">×</button><div class="in"><div class="zoom"><img src="${esc(src(i))}" alt="${esc(i.name)}"><div class="lens"></div></div>
  <div class="txt"><small>${esc(catName(i.cat))}</small><h3>${esc(i.name)}</h3><p>${esc(i.desc)}</p>
  ${sizes.length?`<div class="sizes" aria-label="سایزها">${sizes.map(s=>`<span>${esc(s)}</span>`).join('')}</div>`:''}
  <p>${i.sold?'این لباس فروخته شده است.':i.price?esc(i.price):'قیمت را از مزون بپرسید.'}</p>
  <button class="btn red">پرسیدن در واتساپ</button><span class="hint">برای دیدن جنس پارچه، روی عکس حرکت کنید.</span></div></div>`;
  d.querySelector('.x').onclick=()=>d.close();
  d.querySelector('.btn').onclick=()=>ask(`سلام، دربارهٔ «${i.name}» سؤال داشتم.`);
  lens(d.querySelector('.zoom'));
  im.style.viewTransitionName='dress';
  const t=morph(()=>{im.style.viewTransitionName='';d.showModal();d.querySelector('.zoom img').style.viewTransitionName='dress'});
  const end=()=>{im.style.viewTransitionName='';const z=d.querySelector('.zoom img');if(z)z.style.viewTransitionName=''};
  t?t.finished.finally(end):end();
};
/* ذره‌بین به شکل ماه: همان عکس، ۲٫۴ برابر */
const lens=z=>{const l=z.querySelector('.lens'),im=z.querySelector('img'),K=2.4,R=85;
  const move=e=>{const r=z.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;
    if(!im.naturalWidth)return;
    const s=Math.max(r.width/im.naturalWidth,r.height/im.naturalHeight),w=im.naturalWidth*s,h=im.naturalHeight*s;
    const py=parseFloat(getComputedStyle(im).objectPosition.split(' ')[1])/100,ox=(r.width-w)/2,oy=(r.height-h)*py;
    if(!l.style.backgroundImage)l.style.backgroundImage=`url("${im.src}")`;
    l.style.backgroundSize=`${w*K}px ${h*K}px`;l.style.backgroundPosition=`${R-(x-ox)*K}px ${R-(y-oy)*K}px`;
    l.style.transform=`translate(${x-R}px,${y-R}px)`;l.classList.add('on')};
  z.onpointermove=z.onpointerdown=move;z.onpointerleave=z.onpointercancel=()=>l.classList.remove('on')};
for(const d of [$('#look'),$('#edit')])d.addEventListener('click',e=>{if(e.target===d)d.close()});

/* ---------- ساتن زنده: یک شیدر کوچک روی همان عکس ---------- */
const satin=()=>{
  const im=$('#heroImg'),cv=$('#satin');if(calm)return;
  const gl=cv.getContext('webgl',{alpha:false,antialias:false,powerPreference:'low-power'});if(!gl)return;
  const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o};
  const p=gl.createProgram();
  gl.attachShader(p,sh(gl.VERTEX_SHADER,'attribute vec2 a;varying vec2 v;void main(){v=a*vec2(.5,-.5)+.5;gl_Position=vec4(a,0.,1.);}'));
  gl.attachShader(p,sh(gl.FRAGMENT_SHADER,`precision highp float;varying vec2 v;uniform sampler2D s;uniform vec2 box,m;uniform float t;
  void main(){
    const float A=1.791;float b=box.x/box.y;vec2 k=b<A?vec2(b/A,1.):vec2(1.,A/b);
    vec2 u=v*k+(1.-k)*vec2(.15,.5);
    u=(u-.5)*.985+.5+m*.005;
    vec3 c0=texture2D(s,u).rgb;float red=smoothstep(.06,.2,c0.r-max(c0.g,c0.b));
    float cloth=smoothstep(.52,.86,u.y)*smoothstep(.12,.42,u.x)*(1.-smoothstep(.62,.72,u.x));
    vec2 d=vec2(sin(u.x*24.-t*1.1+u.y*9.)*.0026,sin(u.x*17.-t*1.25+u.y*5.)*.0052)*cloth;
    float sea=smoothstep(.553,.565,u.y)*(1.-smoothstep(.645,.665,u.y))*(1.-smoothstep(.11,.15,u.x)*(1.-smoothstep(.40,.45,u.x)));
    d.x+=(sin(u.y*430.+t*2.1)+sin(u.y*190.-t*1.3))*.0016*sea;
    vec3 c=texture2D(s,u+d).rgb;
    float sheen=pow(.5+.5*sin(u.x*15.+u.y*8.-t*.75),7.);
    c+=c*red*sheen*.55*smoothstep(.4,.7,u.y);
    c+=c*sea*smoothstep(.22,.5,c.r)*(.5+.5*sin(u.x*90.+u.y*300.+t*1.7))*.6;
    float r=distance(u*vec2(A,1.),vec2(.2453*A,.338));
    c+=vec3(.95,.6,.68)*.075*(1.+sin(t*.6))*(1.-smoothstep(.2,.62,r))*(1.-red);
    gl_FragColor=vec4(c,1.);}`));
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))return;gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.bindAttribLocation(p,0,'a');gl.vertexAttribPointer(gl.getAttribLocation(p,'a'),2,gl.FLOAT,false,0,0);
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  for(const [k,v] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);
  try{gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,im)}catch{return}
  const U=n=>gl.getUniformLocation(p,n),ub=U('box'),um=U('m'),ut=U('t');
  const size=()=>{const d=Math.min(devicePixelRatio||1,1.5);cv.width=cv.clientWidth*d;cv.height=cv.clientHeight*d;gl.viewport(0,0,cv.width,cv.height)};
  new ResizeObserver(size).observe(cv);size();
  let seen=true,raf=0,tx=0,ty=0,x=0,y=0,last=0;
  const frame=n=>{raf=0;if(!seen||document.hidden)return;raf=requestAnimationFrame(frame);
    if(n-last<30)return;last=n; /* حداکثر حدود ۳۰ فریم، برای باتری گوشی */
    x+=(tx-x)*.06;y+=(ty-y)*.06;gl.uniform2f(ub,cv.width,cv.height);gl.uniform2f(um,x,y);gl.uniform1f(ut,n/1000);gl.drawArrays(gl.TRIANGLES,0,3);cv.classList.add('on')};
  const go=()=>{if(!raf)raf=requestAnimationFrame(frame)};
  const io=new IntersectionObserver(e=>{seen=e[0].isIntersecting;if(seen)go()});io.observe(cv);
  document.addEventListener('visibilitychange',go);
  cv.addEventListener('webglcontextlost',()=>{seen=false;cv.classList.remove('on')});
  $('.hero').addEventListener('pointermove',e=>{tx=e.clientX/innerWidth*2-1;ty=e.clientY/innerHeight*2-1});
};

/* ---------- پرتال ---------- */
const P=$('#portal');
const drawPortal=()=>{
  if(!inside){P.innerHTML=`<div class="bar"><a class="logo" href="#home"><i class="moon"></i>شب شیرین</a><a href="#home">برگشت به سایت</a></div>
    <div class="login"><h2>ورود به پرتال</h2><p>رمز نسخهٔ نمایشی: ۱۴۰۵</p><form id="login"><label>رمز<input id="pin" inputmode="numeric" autocomplete="off"></label><button class="btn red">ورود</button></form></div>`;return}
  const body={photos:photosHtml,cats:catsHtml,shop:shopHtml}[tab]();
  P.innerHTML=`<div class="bar"><a class="logo" href="#home"><i class="moon"></i>پرتال شب شیرین</a><div><a href="#gallery">دیدن سایت</a><button data-a="out">خروج</button></div></div>
  <main class="wrap"><div class="tabs" role="tablist">${[['photos','عکس‌ها'],['cats','دسته‌ها'],['shop','اطلاعات مزون']].map(([k,n])=>`<button role="tab" data-tab="${k}" aria-selected="${k===tab}">${n}</button>`).join('')}</div>${body}</main>`;
};
const opts=v=>S.cats.map(c=>`<option value="${esc(c.id)}"${c.id===v?' selected':''}>${esc(c.name)}</option>`).join('');
const photosHtml=()=>{
  if(!S.cats.some(c=>c.id===upCat))upCat=S.cats[0].id;
  if(pFilter!=='all'&&!S.cats.some(c=>c.id===pFilter))pFilter='all';
  const list=S.items.filter(i=>pFilter==='all'||i.cat===pFilter);
  return `<div class="drop" id="drop"><div><h3>گذاشتن عکس تازه</h3><p>اول دسته را انتخاب کنید، بعد یک یا چند عکس.</p><div class="chips">${S.cats.map(c=>`<button data-up="${esc(c.id)}" aria-pressed="${c.id===upCat}">${esc(c.name)}</button>`).join('')}</div></div>
    <button class="btn red" data-a="pick">انتخاب عکس</button><input type="file" id="files" accept="image/*" multiple hidden></div>
  <div class="chips sort">${[{id:'all',name:'همه'},...S.cats].map(c=>`<button data-pf="${esc(c.id)}" aria-pressed="${c.id===pFilter}">${esc(c.name)} ${fa(c.id==='all'?S.items.length:S.items.filter(i=>i.cat===c.id).length)}</button>`).join('')}</div>
  <div class="items">${list.map(i=>`<article class="item${i.show?'':' off'}" draggable="true" data-i="${esc(i.id)}"><button class="thumb" data-a="edit" aria-label="ویرایش ${esc(i.name)}"><img src="${esc(src(i))}" alt="" loading="lazy" draggable="false"></button>
    <div><h3>${esc(i.name)}</h3><select id="cat-${esc(i.id)}" aria-label="دستهٔ ${esc(i.name)}">${opts(i.cat)}</select>
    <div class="acts"><button data-a="edit">ویرایش</button><button data-a="show">${i.show?'پنهان کن':'نشان بده'}</button><button data-a="first">ببر اول</button><button class="del" data-a="del">حذف</button></div></div></article>`).join('')||'<p>این دسته هنوز عکسی ندارد.</p>'}</div>`};
const catsHtml=()=>`<div class="pane"><p>نام دسته را همین‌جا عوض کنید. تغییر فوراً در سایت دیده می‌شود.</p>
  ${S.cats.map(c=>{const n=S.items.filter(i=>i.cat===c.id).length;return `<div class="row"><input id="name-${esc(c.id)}" data-cat="${esc(c.id)}" value="${esc(c.name)}" aria-label="نام دسته" maxlength="40"><span>${fa(n)} عکس</span><button data-delcat="${esc(c.id)}">حذف</button></div>`}).join('')}
  <form class="add" id="addcat"><input id="newcat" placeholder="دستهٔ تازه، مثلاً شومیز" aria-label="نام دستهٔ تازه" maxlength="40"><button class="btn red">اضافه کن</button></form></div>`;
const shopHtml=()=>`<form class="pane" id="shop"><label>نشانی<input id="s-address" value="${esc(S.shop.address)}"></label><label>ساعت کار<input id="s-hours" value="${esc(S.shop.hours)}"></label>
  <div class="two"><label>شمارهٔ واتساپ<input id="s-phone" inputmode="tel" dir="ltr" value="${esc(S.shop.phone)}"></label><label>نام کاربری اینستاگرام<input id="s-insta" dir="ltr" value="${esc(S.shop.insta)}"></label></div>
  <button class="btn red">ذخیره</button><div class="acts"><button type="button" class="del" data-a="reset">برگرداندن همه‌چیز به نمونهٔ اول</button></div></form>`;
const commit=()=>{save();drawPortal();drawSite()};

const shrink=async f=>{
  const b=await createImageBitmap(f,{imageOrientation:'from-image'}),k=Math.min(1,1200/b.width,1600/b.height);
  const c=document.createElement('canvas');c.width=Math.round(b.width*k);c.height=Math.round(b.height*k);
  c.getContext('2d').drawImage(b,0,0,c.width,c.height);b.close();
  const w=c.toDataURL('image/webp',.82);return w.startsWith('data:image/webp')?w:c.toDataURL('image/jpeg',.84)};
const upload=async files=>{
  const cat=upCat,made=[];let bad=0;toast('در حال آماده کردن عکس‌ها…');
  for(const f of files){try{made.push({id:uid(),img:await shrink(f),cat,name:'لباس تازه',desc:'',sizes:'',price:'',sold:false,show:true})}catch{bad++}}
  if(made.length){S.items.unshift(...made);pFilter=cat;commit()}
  toast((made.length?`${fa(made.length)} عکس به «${catName(cat)}» اضافه شد. `:'')+(bad?`${fa(bad)} فایل باز نشد؛ عکس JPG یا PNG بفرستید.`:''));
  if(made.length===1)openEdit(made[0])};

const openEdit=i=>{
  const d=$('#edit');let img=i.img;
  d.innerHTML=`<button class="x" aria-label="بستن">×</button><div class="in"><div class="side"><img src="${esc(src(i))}" alt=""><button type="button" id="swap">عوض کردن عکس</button><input type="file" id="swapfile" accept="image/*" hidden></div>
  <form id="ef"><label>نام لباس<input id="e-name" value="${esc(i.name)}" maxlength="80"></label><label>دسته<select id="e-cat">${opts(i.cat)}</select></label><label>توضیح<textarea id="e-desc" rows="3">${esc(i.desc)}</textarea></label>
  <div class="two"><label>سایزها<input id="e-sizes" value="${esc(i.sizes)}" placeholder="۳۸، ۴۰، ۴۲"></label><label>قیمت<input id="e-price" value="${esc(i.price)}" placeholder="خالی: از مزون بپرسید"></label></div>
  <label class="tick"><input type="checkbox" id="e-sold"${i.sold?' checked':''}>فروخته شد</label><button class="btn red">ذخیره</button></form></div>`;
  d.querySelector('.x').onclick=()=>d.close();
  $('#swap').onclick=()=>$('#swapfile').click();
  $('#swapfile').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{img=await shrink(f);d.querySelector('.side img').src=img}catch{toast('این فایل باز نشد؛ عکس JPG یا PNG بفرستید.')}};
  $('#ef').onsubmit=e=>{e.preventDefault();const v=k=>$('#e-'+k).value.trim();
    Object.assign(i,{img,name:v('name')||'بدون نام',cat:v('cat'),desc:v('desc'),sizes:v('sizes'),price:v('price'),sold:$('#e-sold').checked});d.close();commit();toast('ذخیره شد.')};
  d.showModal()};

P.addEventListener('submit',e=>{e.preventDefault();
  if(e.target.id==='login'){if(latin($('#pin').value.trim())!=='1405')return toast('رمز درست نیست.');inside=true;try{sessionStorage.setItem('shab-in','1')}catch{}drawPortal()}
  if(e.target.id==='addcat'){const n=$('#newcat').value.trim();if(!n)return $('#newcat').focus();S.cats.push({id:uid(),name:n});commit();toast(`دستهٔ «${n}» اضافه شد.`)}
  if(e.target.id==='shop'){for(const k of ['address','hours','phone','insta'])S.shop[k]=$('#s-'+k).value.trim();commit();toast('ذخیره شد.')}});
P.addEventListener('change',e=>{const t=e.target;
  if(t.id==='files'&&t.files.length)return upload([...t.files]);
  if(t.dataset.cat){const c=S.cats.find(x=>x.id===t.dataset.cat);c.name=t.value.trim()||c.name;t.value=c.name;save();drawSite();return toast('نام دسته عوض شد.')}
  const it=t.closest('.item');if(it&&t.tagName==='SELECT')moveTo(it.dataset.i,t.value)});
const moveTo=(id,cat)=>{const i=S.items.find(x=>x.id===id);if(!i||i.cat===cat)return;const old=i.cat;i.cat=cat;commit();toast(`به «${catName(cat)}» رفت.`,'برگردان',()=>{i.cat=old;commit()})};
P.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.tab){tab=d.tab;return drawPortal()}
  if(d.up){upCat=d.up;return drawPortal()}
  if(d.pf){pFilter=d.pf;return drawPortal()}
  if(d.delcat){const n=S.items.filter(i=>i.cat===d.delcat).length;
    if(n)return toast(`این دسته ${fa(n)} عکس دارد. اول عکس‌ها را به دستهٔ دیگر ببرید.`);
    if(S.cats.length===1)return toast('دست‌کم یک دسته لازم است.');
    const at=S.cats.findIndex(c=>c.id===d.delcat),[c]=S.cats.splice(at,1);commit();return toast(`«${c.name}» حذف شد.`,'برگردان',()=>{S.cats.splice(at,0,c);commit()})}
  if(d.a==='out'){inside=false;try{sessionStorage.removeItem('shab-in')}catch{}return drawPortal()}
  if(d.a==='pick')return $('#files').click();
  if(d.a==='reset'){const old=S;S=sample();commit();return toast('نمونهٔ اول برگشت.','برگردان',()=>{S=old;commit()})}
  const id=b.closest('.item')?.dataset.i,at=S.items.findIndex(x=>x.id===id),i=S.items[at];if(!i)return;
  if(d.a==='edit')openEdit(i);
  if(d.a==='show'){i.show=!i.show;commit();toast(i.show?'در سایت دیده می‌شود.':'از سایت پنهان شد.')}
  if(d.a==='first'){S.items.splice(at,1);S.items.unshift(i);commit();toast('اول گالری نشست.')}
  if(d.a==='del'){S.items.splice(at,1);commit();toast(`«${i.name}» حذف شد.`,'برگردان',()=>{S.items.splice(at,0,i);commit()})}});
/* کشیدن عکس روی نام دسته، یا رها کردن فایل روی کادر */
let drag=null;
P.addEventListener('dragstart',e=>{drag=e.target.closest?.('.item')?.dataset.i||null;if(drag)e.dataTransfer.setData('text/plain',drag)});
P.addEventListener('dragend',()=>drag=null);
P.addEventListener('dragover',e=>{e.preventDefault();$$('.over',P).forEach(x=>x.classList.remove('over'));
  const t=drag?e.target.closest('[data-pf]:not([data-pf=all])'):$('#drop');t?.classList.add('over')});
P.addEventListener('drop',e=>{e.preventDefault();$$('.over',P).forEach(x=>x.classList.remove('over'));
  if(drag){const t=e.target.closest('[data-pf]:not([data-pf=all])');if(t)moveTo(drag,t.dataset.pf);drag=null;return}
  if(inside&&tab==='photos'&&e.dataTransfer.files.length)upload([...e.dataTransfer.files])});

/* ---------- شروع ---------- */
const route=()=>{const p=location.hash==='#portal';for(const d of $$('dialog[open]'))d.close();
  const was=!P.hidden;P.hidden=!p;$('#site').hidden=p;
  if(p){drawPortal();scrollTo(0,0)}else if(was){drawSite();const t=document.getElementById(location.hash.slice(1));t?t.scrollIntoView():scrollTo(0,0)}};
addEventListener('hashchange',route);
drawSite();route();
store.load().then(v=>{if(v){S=v;drawSite();if(!P.hidden)drawPortal()}}).catch(()=>{});
const im=$('#heroImg');$('#visitImg').src=im.src;
im.decode().then(satin,()=>{});
}
