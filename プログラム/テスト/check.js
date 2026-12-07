// マップのかんたんな点検（Node.js と Playwright が必要: npm i playwright → npx playwright install chromium）
//   node check.js                → いちばん上のフォルダの index.html（なければ nishifukuda-map.html）を点検
//   node check.js ほかの.html
// 点検すること: エラーが出ないか / 道がひとつながりか / 目じるしの位置（本物からのずれ）と、歩いて入れるか / 家が全部道に面しているか
//              建物の中（歩ける所がつながっているか、入口・階段・出口で切り替わるか）
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const top=path.join(__dirname,'..','..');
const html=process.argv[2]||['index.html','nishifukuda-map.html'].map(f=>path.join(top,f)).find(f=>fs.existsSync(f))||path.join(top,'index.html');
const tmp=path.join(path.dirname(html),'_check_tmp.html');
let s=fs.readFileSync(html,'utf8');
if(!s.includes('/* はじめる */'))throw new Error('HTML の形がちがいます');
s=s.replace('/* はじめる */','window.__t={LMS,LMT,N,W,H,at,NB,walk,P,K,LMI,X,isRoad,HOUSE,ROOMS,goTo,get room(){return room}};\n/* はじめる */');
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
 // 建物の中: 歩ける所が全部つながっているか、階段・出口の行き先が歩けるか
 console.log(await p.evaluate(()=>{const{ROOMS,NB}=__t;const out=[];
  for(const[id,R]of Object.entries(ROOMS)){const st=[],seen=new Set();for(const w of Object.values(R.warps))if(w.to)st.push([w.x,w.y]);
   for(const R2 of Object.values(ROOMS))for(const w of Object.values(R2.warps))if(w.to===id)st.push([w.x,w.y]);
   const bad=[];for(const[k,w]of Object.entries(R.warps))if(w.to&&(!ROOMS[w.to].walk(w.x,w.y)||ROOMS[w.to].warps[ROOMS[w.to].at(w.x,w.y)]))bad.push(k);
   for(const[x,y]of st)seen.add(x+','+y);const q=[...st];while(q.length){const[x,y]=q.pop();for(const[dx,dy]of NB){const k=(x+dx)+','+(y+dy);if(!seen.has(k)&&R.walk(x+dx,y+dy)){seen.add(k);q.push([x+dx,y+dy])}}}
   let tot=0;for(let y=0;y<R.H;y++)for(let x=0;x<R.W;x++)if(R.walk(x,y))tot++;
   out.push(`${R.full}（${R.W}×${R.H}マス）: 歩けるマス ${seen.size}/${tot}${bad.length?' / 行き先がおかしい: '+bad.join(','):''}`)}
  return out.join('\n')}));
 // 本当にキーで歩いて、入る→2階→1階→外 と切り替わるか
 const area=()=>p.evaluate(()=>document.getElementById('area').textContent);
 const step=async k=>{await p.keyboard.down(k);await p.waitForTimeout(120);await p.keyboard.up(k);await p.waitForTimeout(350)};
 const res=[];
 for(const L of await p.evaluate(()=>__t.LMS.map((L,k)=>({k,n:L.n,e:__t.LMT[L.t].enter,x0:L.x0,y0:L.y0})).filter(L=>L.e))){
  const[ex,ey]=L.e.tiles[0];await p.evaluate(([x,y])=>__t.goTo(null,x,y,3),[L.x0+ex,L.y0+ey+1]);await p.waitForTimeout(100);
  await step('ArrowUp');res.push(`${L.n}の入口 → ${await area()}`);
  const R=await p.evaluate(()=>__t.room);
  for(const[ch,w]of await p.evaluate(r=>Object.entries(__t.ROOMS[r].warps),R)){
   if(!w.to)continue;
   const pos=await p.evaluate(([r,ch])=>{const M=__t.ROOMS[r];for(let y=0;y<M.H;y++)for(let x=0;x<M.W;x++)if(M.at(x,y)===ch)for(const[dx,dy,d]of[[1,0,1],[-1,0,2],[0,1,3],[0,-1,0]])if(M.walk(x+dx,y+dy)&&!M.warps[M.at(x+dx,y+dy)])return[x+dx,y+dy,d];return null},[R,ch]);
   await p.evaluate(([r,x,y])=>__t.goTo(r,x,y,0),[R,pos[0],pos[1]]);await p.waitForTimeout(100);
   await step(['ArrowDown','ArrowLeft','ArrowRight','ArrowUp'][pos[2]]);res.push(`${R} の「${ch}」 → ${await area()}`);
   const R2=await p.evaluate(()=>__t.room);
   for(const[ch2,w2]of await p.evaluate(r=>Object.entries(__t.ROOMS[r].warps),R2))if(w2.to===R){
    await step('ArrowLeft');res.push(`${R2} の「${ch2}」 → ${await area()}`)}}
  const ex2=await p.evaluate(r=>{const M=__t.ROOMS[r];for(let y=0;y<M.H;y++)for(let x=0;x<M.W;x++)if(M.at(x,y)==='E')return[x,y-1];return null},R);
  if(ex2){await p.evaluate(([r,x,y])=>__t.goTo(r,x,y,0),[R,ex2[0],ex2[1]]);await p.waitForTimeout(100);await step('ArrowDown');res.push(`${R} の出口 → ${await area()}`)}}
 console.log(res.join('\n'));
 console.log('エラー（建物の中を歩いたあと）:',errs.length?errs:'なし');
 await b.close();fs.unlinkSync(tmp)})();
