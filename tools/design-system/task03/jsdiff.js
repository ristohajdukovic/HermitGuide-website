// Compare the data constants of two builds' page scripts (evaluated values, not formatting)
const fs=require('fs'),path=require('path');
const [A,B]=process.argv.slice(2);
const names=['HG_INDEX','SENT','TOUR_F','F_GROUPS'];
let bad=0; const seen={};
for (const f of fs.readdirSync(path.join(A,'assets/js/pages'))) {
  const get=(dir)=>{const s=fs.readFileSync(path.join(dir,'assets/js/pages',f),'utf8');const o={};
    for(const n of names){const m=s.match(new RegExp('const '+n+' = ([\\s\\S]*?);\\n(?=const |class |\\[|function)'));if(m){try{o[n]=eval('('+m[1]+')')}catch(e){o[n]='ERR '+e}}}
    // the rest of the script with the data blocks removed and quotes normalised
    o.rest=s.replace(/const (HG_INDEX|SENT|TOUR_F|F_GROUPS|F_KEYS|TOUR_META|TH_KEYS) = [\s\S]*?;\n(?=const |class )/g,'').replace(/"/g,"'");
    return o;};
  const a=get(A),b=get(B);
  for(const n of names){ if(n in a||n in b){ const ja=JSON.stringify(a[n]),jb=JSON.stringify(b[n]); if(ja!==jb){bad++;
 const sa=Array.isArray(a[n])?JSON.stringify([...a[n]].map(x=>JSON.stringify(x)).sort()):ja, sb=Array.isArray(b[n])?JSON.stringify([...b[n]].map(x=>JSON.stringify(x)).sort()):jb;
 const key=n+(sa===sb?' same items, order: '+JSON.stringify((b[n]||[]).map(x=>x.title||x.name||x)):' items differ');
 if(!seen[key]){seen[key]=1;console.log('DATA',f,key); if(sa!==sb){ const A2=(a[n]||[]).map(x=>JSON.stringify(x)),B2=(b[n]||[]).map(x=>JSON.stringify(x)); console.log('   -',A2.filter(x=>!B2.includes(x)).join('\n   -').slice(0,900)); console.log('   +',B2.filter(x=>!A2.includes(x)).join('\n   +').slice(0,900));}}}}}
  if(a.rest!==b.rest){ const la=a.rest.split('\n'),lb=b.rest.split('\n'); const d=lb.filter(x=>!la.includes(x)); const r=la.filter(x=>!lb.includes(x));
    if(d.length||r.length){console.log('CODE',f,'-',r.length,'+',d.length); r.slice(0,3).forEach(x=>console.log('   -',x.slice(0,200))); d.slice(0,3).forEach(x=>console.log('   +',x.slice(0,200)));}}
}
console.log('data differences:',bad);
