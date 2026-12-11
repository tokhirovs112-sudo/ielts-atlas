// Collect TRUE/FALSE/NOT GIVEN questions from the site's reading tests, with a short passage excerpt.
const fs=require("fs"),vm=require("vm");
const R=process.argv[2];
const norm=s=>String(s).replace(/[‘’]/g,"'").replace(/[“”]/g,'"').replace(/\s+/g," ").trim().toLowerCase();
const sentences=t=>t.replace(/\s+/g," ").match(/[^.!?]+[.!?]+["’”)]*\s*|[^.!?]+$/g).map(x=>x.trim()).filter(Boolean);
function excerpt(paras,ev,para){
  const all=paras.map(p=>p[1]);
  let i=-1,si=-1;
  const evn=norm(ev).replace(/[.…]+$/,"");
  const key=evn.split(" ").slice(0,7).join(" ");
  for(let k=0;k<all.length&&i<0;k++){const ss=sentences(all[k]);for(let j=0;j<ss.length;j++){if(norm(ss[j]).includes(key)){i=k;si=j;break}}}
  if(i<0)return null;
  const ss=sentences(all[i]);
  let a=Math.max(0,si-1),b=Math.min(ss.length,si+2),out=ss.slice(a,b);
  while(out.join(" ").split(" ").length>75&&out.length>1){ if(a<si){a++;out=ss.slice(a,b)} else {b--;out=ss.slice(a,b)} }
  return out.join(" ");
}
const items=[];
function add(src,page,title,paras,qs){
  for(const q of qs){
    const ok=Array.isArray(q.opts)?q.opts.map(o=>o[0]).join():"";
    const kind=q.type==="tf"||ok==="TRUE,FALSE,NOT GIVEN"?"TF":(q.type==="yn"||ok==="YES,NO,NOT GIVEN")?"YN":null;
    const tfng=!!kind;
    if(!tfng||!q.e||!q.why)continue;
    const ex=excerpt(paras,q.e,q.para);
    if(!ex){console.error("no excerpt",page,q.n);continue}
    items.push({src,page,title,n:q.n,kind,q:q.p,a:q.a,why:q.why,ex});
  }
}
for(const f of fs.readdirSync(R+"/js").filter(f=>/^(full-test-0\d|mock-0\d-reading)-data\.js$/.test(f))){
  const ctx={window:{}};vm.runInNewContext(fs.readFileSync(R+"/js/"+f,"utf8"),ctx);
  const d=ctx.window.ENGLISITY_FULL_TEST||Object.values(ctx.window)[0];
  const page=f.replace("-data.js",".html");
  for(const p of d.parts)add(page,page,p.title,p.paras,p.questions||(p.groups||[]).flatMap(g=>g.questions));
}
const SA=JSON.parse(fs.readFileSync("./standalone.json","utf8"));
for(const name of Object.keys(SA)){
  const js=fs.readFileSync(R+"/js/"+name+".js","utf8");
  const st0=js.indexOf("questions=[");if(st0<0)continue;const st=st0-6;
  // find the matching closing bracket
  let i=st+16,dep=0,inS=null;
  for(;i<js.length;i++){const ch=js[i];if(inS){if(ch==="\\"){i++;continue}if(ch===inS)inS=null;continue}if(ch==='"'||ch==="'"||ch==="`"){inS=ch;continue}if(ch==="[")dep++;else if(ch==="]"){dep--;if(!dep)break}}
  let qs;try{qs=vm.runInNewContext(js.slice(st+16,i+1))}catch(e){console.error("parse",name,e.message);continue}
  qs=qs.map(q=>name==="keeping-healthy-at-work"?{n:q.n,type:q.type,p:q.q,a:q.a,e:q.x,why:q.e}:Object.assign({},q,{type:q.type||q.t,p:typeof q.p==="string"?q.p:q.q,why:q.why||q.x}));
  add(name+".html",name+".html",SA[name].title,SA[name].paras.map((t,k)=>[String(k),t]),qs);
}
fs.writeFileSync("./qod-items.json",JSON.stringify(items,null,1));
const by={};items.forEach(x=>by[x.title]=(by[x.title]||0)+1);
console.log(items.length,"questions");console.log(by);
