// マップのかんたんな点検（Node.js と Playwright が必要: npm i playwright → npx playwright install chromium）
//   node check.js                → いちばん上のフォルダの index.html（なければ nishifukuda-map.html）を点検
//   node check.js ほかの.html
// 点検すること: エラーが出ないか / 道がひとつながりか / 目じるしの位置（本物からのずれ）と、歩いて入れるか / 家が全部道に面しているか
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const top=path.join(__dirname,'..','..');
const html=process.argv[2]||['index.html','nishifukuda-map.html'].map(f=>path.join(top,f)).find(f=>fs.existsSync(f))||path.join(top,'index.html');
const tmp=path.join(path.dirname(html),'_check_tmp.html');
let s=fs.readFileSync(html,'utf8');
if(!s.includes('/* はじめる */'))throw new Error('HTML の形がちがいます');
s=s.replace('/* はじめる */','window.__t={LMS,LMT,N,W,H,at,NB,walk,P,K,LMI,X,isRoad,HOUSE};\n/* はじめる */');
fs.writeFileSync(tmp,s);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:900}});
 const errs=[];p.on('pageerror',e=>errs.push(String(e)));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));
 await p.goto('file://'+path.resolve(tmp).replace(/\\/g,'/'));await p.waitForTimeout(1000);
 console.log('エラー:',errs.length?errs:'なし');
 console.log(await p.evaluate(()=>document.getElementById('stat').textContent));
 console.log(await p.evaluate(()=>{const{LMS,LMT,N,W,at,NB,walk,P}=__t;const seen=new Uint8Array(N),q=[];const s=at(P.x,P.y);seen[s]=1;q.push(s);
  while(q.length){const i=q.pop(),x=i%W,y=(i-x)/W;for(const[dx,dy]of NB){const j=at(x+dx,y+dy);if(j>=0&&!seen[j]&&walk(j)){seen[j]=1;q.push(j)}}}
  return LMS.map(L=>{const T=LMT[L.t];let tot=0,ok=0;for(let y=0;y<T.h;y++)for(let x=0;x<T.w;x++)if(T.walk(x,y)){tot++;if(seen[at(L.x0+x,L.y0+y)])ok++}
   return `${L.n}（本物 ${L.px},${L.py} → 置いた所 ${L.x0},${L.y0}〜${L.x0+T.w-1},${L.y0+T.h-1}）: 本物から ${Math.hypot(L.x0+T.w/2-L.px,L.y0+T.h/2-L.py).toFixed(1)}マス / 歩いて入れるマス ${ok}/${tot}`}).join('\n')}));
 console.log(await p.evaluate(()=>{const{K,X,W,H,at,isRoad,HOUSE}=__t;let n=0,bad=0;const rd=(x,y)=>x>=0&&y>=0&&x<W&&y<H&&isRoad(at(x,y));
  for(let y=0;y<H-1;y++)for(let x=0;x<W-1;x++){const i=at(x,y);if(K[i]!==HOUSE||(X[i]>>2)!==0)continue;n++;
   if(!((rd(x,y-1)&&rd(x+1,y-1))||(rd(x,y+2)&&rd(x+1,y+2))||(rd(x-1,y)&&rd(x-1,y+1))||(rd(x+2,y)&&rd(x+2,y+1))))bad++}
  return `家 ${n}軒（道に面していない家 ${bad}軒）`}));
 await b.close();fs.unlinkSync(tmp)})();
