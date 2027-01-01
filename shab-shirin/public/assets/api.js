/* ارتباط با سرور. نسخهٔ نمایشی همین رابط را در demo/mock.js دارد. */
window.API=(()=>{
  let csrf='';
  const send=async(method,path,body,form)=>{
    const h={Accept:'application/json'};if(method!=='GET'&&csrf)h['X-CSRF']=csrf;if(body!==undefined&&!form)h['Content-Type']='application/json';
    let r,d;
    try{r=await fetch(path,{method,headers:h,credentials:'same-origin',body:form||(body===undefined?undefined:JSON.stringify(body))})}
    catch{throw{status:0,code:'network',message:'ارتباط با سایت برقرار نشد. اینترنت را بررسی کنید و دوباره بزنید.'}}
    try{d=await r.json()}catch{d=null}
    if(!r.ok||d===null)throw{status:r.status,code:'server',message:'مشکلی پیش آمد. چند لحظه بعد دوباره امتحان کنید.',...(d?.error||{})};
    if(d.csrf)csrf=d.csrf;return d};
  return{demo:false,call:(m,p,b)=>send(m,p,b),upload:(p,blob,name)=>{const f=new FormData();f.append('file',blob,name);return send('POST',p,undefined,f)}};
})();
