// マップのかんたんな点検（Node.js と Playwright が必要: npm i playwright → npx playwright install chromium）
//   node check.js                → いちばん上のフォルダの index.html（なければ nishifukuda-map.html）を点検
//   node check.js ほかの.html
// 点検すること: エラーが出ないか / 道がひとつながりか / 目じるしの位置（本物からのずれ）と、歩いて入れるか / 家が全部道に面しているか
//              建物の中（歩ける所がつながっているか、入口・階段・出口で切り替わるか）
//              先生との戦い（ぶつかると話しかけられるか、「辞める」だけ・「反抗する」だけで たおせるか、「共有する」は0ダメージか、「逃げる」で抜けられるか、やめるで終われるか）
//              音楽（曲の小節・パートの長さがそろっているか、音が大きすぎないか、「音を出す」で鳴って場所で曲が変わるか）
//              タイトル画面（はじめに出るか、押す前は歩けないか、「ゲームを始める」・Enter・A で始まるか）
//              大きな家の人（「辞める」「反抗する」は効かず、ふつうに戦うと負けて最初から（タイトル）になるか、「共有する」3回で勝ってエンドロールが流れるか、「タイトルに戻る」でタイトル・はじめの場所にもどるか）
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const top=path.join(__dirname,'..','..');
const html=process.argv[2]||['index.html','nishifukuda-map.html'].map(f=>path.join(top,f)).find(f=>fs.existsSync(f))||path.join(top,'index.html');
const tmp=path.join(path.dirname(html),'_check_tmp.html');
let s=fs.readFileSync(html,'utf8');
if(!s.includes('/* はじめる */'))throw new Error('HTML の形がちがいます');
s=s.replace('/* はじめる */','window.__t={LMS,LMT,N,W,H,at,NB,walk,P,K,LMI,X,isRoad,HOUSE,ROOMS,goTo,beaten,SONGS,BGM,notes,bgmNote,get room(){return room},get ui(){return ui},get title(){return title},titleShow,get roll(){return roll},nearestWalk};\n/* はじめる */');
fs.writeFileSync(tmp,s);
(async()=>{const b=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required']});const p=await b.newPage({viewport:{width:1280,height:900}});
 const errs=[];p.on('pageerror',e=>errs.push(String(e)));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));
 await p.goto('file://'+path.resolve(tmp).replace(/\\/g,'/'));await p.waitForTimeout(1000);
 console.log('エラー:',errs.length?errs:'なし');
 // タイトル画面: はじめに出ていて、押す前は歩けない。「ゲームを始める」・Enter・ゲーム機の A で始まる
 {const tv=()=>p.evaluate(()=>__t.title&&!document.getElementById('title').hidden),pos=()=>p.evaluate(()=>__t.P.x+','+__t.P.y),r=[];
  r.push('はじめに出ている '+(await tv()?'OK':'NG'));
  const a=await pos();await p.keyboard.down('ArrowUp');await p.waitForTimeout(400);await p.keyboard.up('ArrowUp');r.push('押す前は歩けない '+(await pos()===a&&await tv()?'OK':'NG'));
  for(const[how,f]of[['「ゲームを始める」',()=>p.click('#titleGo')],['Enter',()=>p.keyboard.press('Enter')],['ゲーム機の A',()=>p.click('#bA')]]){
   await p.evaluate(()=>__t.titleShow());await f();await p.waitForTimeout(400);
   r.push(how+'で始まる '+(await p.evaluate(()=>!__t.title&&document.getElementById('title').hidden&&document.getElementById('bA').textContent.includes('ズーム'))?'OK':'NG'))}
  console.log('タイトル画面: '+r.join(' / '))}
 console.log(await p.evaluate(()=>document.getElementById('stat').textContent));
 console.log(await p.evaluate(()=>{const{LMS,LMT,N,W,at,NB,walk,P}=__t;const seen=new Uint8Array(N),q=[];const s=at(P.x,P.y);seen[s]=1;q.push(s);
  while(q.length){const i=q.pop(),x=i%W,y=(i-x)/W;for(const[dx,dy]of NB){const j=at(x+dx,y+dy);if(j>=0&&!seen[j]&&walk(j)){seen[j]=1;q.push(j)}}}
  return LMS.map(L=>{const T=LMT[L.t];let tot=0,ok=0;for(let y=0;y<T.h;y++)for(let x=0;x<T.w;x++)if(T.walk(x,y)){tot++;if(seen[at(L.x0+x,L.y0+y)])ok++}
   const fake=(L.kd||'').includes('本物にはない');
   return `${L.n}（${fake?'ゲーム用・本物にはない':'本物 '+L.px+','+L.py} → 置いた所 ${L.x0},${L.y0}〜${L.x0+T.w-1},${L.y0+T.h-1}）: ${fake?'':'本物から '+Math.hypot(L.x0+T.w/2-L.px,L.y0+T.h/2-L.py).toFixed(1)+'マス / '}歩いて入れるマス ${ok}/${tot}`}).join('\n')}));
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
    const d=await p.evaluate(([r,ch])=>{const M=__t.ROOMS[r],P=__t.P;for(const[dx,dy,k]of[[-1,0,'ArrowLeft'],[1,0,'ArrowRight'],[0,-1,'ArrowUp'],[0,1,'ArrowDown']])if(M.at(P.x+dx,P.y+dy)===ch)return k;return null},[R2,ch2]);
    if(!d){res.push(`${R2} の「${ch2}」が着いた所のとなりにない（NG）`);continue}
    await step(d);res.push(`${R2} の「${ch2}」 → ${await area()}`)}}
  const ex2=await p.evaluate(r=>{const M=__t.ROOMS[r];for(let y=0;y<M.H;y++)for(let x=0;x<M.W;x++)if(M.at(x,y)==='E')return[x,y-1];return null},R);
  if(ex2){await p.evaluate(([r,x,y])=>__t.goTo(r,x,y,0),[R,ex2[0],ex2[1]]);await p.waitForTimeout(100);await step('ArrowDown');res.push(`${R} の出口 → ${await area()}`)}}
 console.log(res.join('\n'));
 console.log('エラー（建物の中を歩いたあと）:',errs.length?errs:'なし');
 // 先生と戦う: 1人ずつ、決めたコマンドだけを使って たおせるか（辞める はキー、反抗する はタップで操作）
 const state=()=>p.evaluate(()=>{const u=__t.ui;return u&&{k:u.k,mode:u.mode,typing:u.shown<u.text.length,ids:u.mode==='pick'?u.opts.map(o=>o[0]):null,sel:u.sel,me:u.me,hp:u.hp,max:u.max,text:u.text}});
 const TL=await p.evaluate(()=>Object.entries(__t.ROOMS).flatMap(([r,R])=>R.npcs.map((n,k)=>({r,k,id:n.id,cls:n.cls,name:n.name,hp:n.hp,boss:n.boss})).filter(T=>!T.boss)));
 const meet=async T=>{await p.evaluate(({r,k})=>{const R=__t.ROOMS[r];for(const m of R.npcs)m.next=1e12;const n=R.npcs[k],z=R.zones.find(z=>z[0]===n.cls);n.x=n.fx=z[1]+4;n.t=1;__t.goTo(r,n.x,n.y+1,3,{x:0,y:0})},T);
  await p.waitForTimeout(100);await p.keyboard.press('ArrowUp');await p.waitForTimeout(100);return state()};
 // 1回ぶん操作する: 文なら進める。えらぶ画面なら want(いまの様子) のコマンドを、キー（tap なら タップ）でえらぶ
 const act=async(want,tap)=>{const st=await state();if(!st)return null;
  if(st.mode==='msg'){if(tap)await p.click('#uiBox');else await p.keyboard.press('z');await p.waitForTimeout(30);return st}
  const id=want(st),t=st.ids.indexOf(id);
  if(tap)await p.click(`#uiCmds button[data-i="${t}"]`);
  else{if(t%2!==st.sel%2)await p.keyboard.press(t%2>st.sel%2?'ArrowRight':'ArrowLeft');if(t>>1!==st.sel>>1)await p.keyboard.press(t>>1>st.sel>>1?'ArrowDown':'ArrowUp');await p.keyboard.press('z')}
  await p.waitForTimeout(30);return{...st,picked:id}};
 const atStart=()=>p.evaluate(()=>__t.title&&!__t.roll&&!__t.ui&&!__t.room&&__t.beaten.size===0&&__t.at(__t.P.x,__t.P.y)===__t.nearestWalk(276,104)&&!document.getElementById('title').hidden);
 const bres=[`先生 ${TL.length}人: `+TL.map(T=>`${T.cls} ${T.name}（HP ${T.hp}）`).join('、')];
 const plans=[['quit','辞める','キー'],['rebel','反抗する','タップ']];
 for(let i=0;i<plans.length;i++){const T=TL[i],[cmd,label,how]=plans[i],tap=how==='タップ';
  const st0=await meet(T);if(!st0||st0.k!=='talk'){bres.push(`${T.name}: ぶつかっても話しかけられない（NG）`);continue}
  let turns=0,minMe=99,g=0;const used=new Set();
  while(g++<300){const st=await act(s=>s.k==='talk'?'fight':cmd,tap);if(!st)break;if(st.me!=null)minMe=Math.min(minMe,st.me);if(st.picked&&st.k==='battle'){used.add(st.picked);turns++}}
  const won=await p.evaluate(id=>__t.beaten.has(id)&&!__t.ui,T.id),only=[...used].every(u=>u===cmd);
  bres.push(`${T.cls} ${T.name}: 「${label}」だけで ${turns}回目に ${won&&only?'たおした':'たおせない（NG）'}（${how}・主人公のHP 最低 ${minMe}）`)}
 // 共有する は先生に効かない（0ダメージ）。逃げる で かならず戦いから抜けられる（先生は たおされていない）
 {const T=TL[plans.length];await meet(T);const seen=new Set();let phase='share',g=0,hp=null;
  while(g++<100){const st=await act(s=>s.k==='talk'?'fight':phase,false);if(!st)break;seen.add(st.text);if(st.k==='battle'&&st.mode==='pick'&&phase==='run')hp=[st.hp,st.max];if(st.picked==='share')phase='run'}
  const tx=[...seen].join('\n'),gone=await p.evaluate(id=>!__t.ui&&!__t.beaten.has(id),T.id);
  bres.push(`${T.name}に「共有する」: ${tx.includes('興味が ないようだ')&&tx.includes('0の ダメージ')&&hp&&hp[0]===hp[1]?'0ダメージ OK':'NG'} / 「逃げる」: ${tx.includes('影が薄くて 気づかれなかった。')&&gone?'戦いから抜ける OK':'NG'}`)}
 {const T=TL[plans.length+1],st0=await meet(T);await p.keyboard.press('ArrowRight');for(let j=0;j<3&&await state();j++){await p.keyboard.press('z');await p.waitForTimeout(50)}
  const ok=st0&&st0.k==='talk'&&await p.evaluate(id=>!__t.ui&&!__t.beaten.has(id),T.id);bres.push(`${T.name}に「やめる」: ${ok?'戦わずに終わる OK':'NG'}`)}
 {const n=await p.evaluate(()=>__t.beaten.size);const L=await p.evaluate(()=>{const L=__t.LMS.find(L=>__t.LMT[L.t].enter);const t=__t.LMT[L.t].enter.tiles[0];return[L.x0+t[0],L.y0+t[1]+1]});
  await p.evaluate(([x,y])=>__t.goTo(null,x,y,0),L);const m=await p.evaluate(()=>__t.beaten.size);bres.push(`校舎の外に出ると先生がもどる: ${n}人 → ${m}人 ${m===0?'OK':'NG'}`)}
 // 大きな家の人（にむしゅん）
 const boss=()=>p.evaluate(()=>{for(const[r,R]of Object.entries(__t.ROOMS))for(const n of R.npcs)if(n.boss)return{r,x:n.x,y:n.y,name:n.name,hp:n.hp,id:n.id};return null});
 const meetBoss=async B=>{await p.evaluate(B=>__t.goTo(B.r,B.x,B.y+1,3,{x:0,y:0}),B);await p.waitForTimeout(100);await p.keyboard.press('ArrowUp');await p.waitForTimeout(100);return state()};
 {const B=await boss();if(!B)bres.push('大きな家の人: いない（NG）');else{
  // (1) 「辞める」「反抗する」だけ → 0ダメージで、ガントバシーで負ける →「影に 帰った」→ 最初から（タイトル画面。たおした先生ももどる）
  await p.evaluate(()=>__t.beaten.add('（点検用）'));
  const st0=await meetBoss(B);const seen=new Set();let turns=0,g=0,minHp=99;
  while(g++<400){const st=await act(s=>s.k==='talk'?'fight':turns%2?'rebel':'quit',false);if(!st)break;seen.add(st.text);if(st.hp!=null)minHp=Math.min(minHp,st.hp);if(st.picked&&st.k==='battle')turns++}
  const tx=[...seen].join('\n'),lost=tx.includes('影に 帰った。')&&tx.includes('これじゃあ「レイヤもブラック」だよ');
  bres.push(`${B.name}（HP ${B.hp}）: ${st0&&st0.k==='talk'?'話しかけられる OK':'話しかけられない（NG）'} / 「辞める」「反抗する」は 効かない ${minHp===B.hp&&tx.includes('興味ないね')&&tx.includes('効かない')?'OK':'NG'} / ガントバシーで ${turns}回目に 負けて「影に 帰った」 ${lost?'OK':'NG'} / 最初から（タイトル画面・はじめの場所） ${await atStart()?'OK':'NG'}`);
  await p.keyboard.press('Enter');await p.waitForTimeout(400);
  // (2) 「共有する」だけ → 3回目で 特殊勝利 → エンドロール → とばす → 「タイトルに戻る」
  await meetBoss(B);const seen2=new Set();let sh=0;g=0;
  while(g++<300&&!await p.evaluate(()=>!!__t.roll)){const st=await act(s=>s.k==='talk'?'fight':'share',false);if(!st)break;seen2.add(st.text);if(st.picked==='share')sh++}
  const t2=[...seen2].join('\n'),rl=await p.evaluate(()=>!!__t.roll&&!document.getElementById('roll').hidden&&document.getElementById('rollIn').textContent);
  bres.push(`${B.name}に「共有する」だけ: ${sh}回目に ${t2.includes('一瞬 動揺した')&&t2.includes('人の心を 取り戻しそうだ')&&t2.includes('過去を 思い出した')&&rl?'特殊勝利して エンドロール OK':'NG'}`);
  const r=[];r.push('エンドロールの中身 '+(rl&&rl.includes('れいや')&&rl.includes('OpenStreetMap')&&rl.includes(B.name)?'OK':'NG'));
  await p.waitForTimeout(900);await p.keyboard.press('Enter');await p.waitForTimeout(200);r.push('とばす '+(await p.evaluate(()=>__t.roll&&__t.roll.end&&!document.getElementById('rollEnd').hidden)?'OK':'NG'));
  await p.click('#rollBack');await p.waitForTimeout(400);
  r.push('「タイトルに戻る」 '+(await atStart()?'OK':'NG'));
  await p.keyboard.press('Enter');await p.waitForTimeout(400);bres.push('エンドロール: '+r.join(' / '))}}
 console.log(bres.join('\n'));
 console.log('エラー（先生と戦ったあと）:',errs.length?errs:'なし');
 // 音楽: 曲のデータ（どの小節も8、lead・bass・drum の長さが同じ）と、音の大きさ（オフラインで1回分を鳴らして、いちばん大きい所が 1 より小さいか）
 console.log(await p.evaluate(async()=>{const out=[];for(const[k,S]of Object.entries(__t.SONGS)){
  const bars=S.lead.split('|').map(b=>__t.notes(b).reduce((a,x)=>a+x[1],0)),bass=S.bass?__t.notes(S.bass).reduce((a,x)=>a+x[1],0):S.roots.split(' ').reduce((a,r,i)=>a+S.bp[i%S.bp.length].reduce((x,y)=>x+y[1],0),0);
  const okLen=bass===S.L&&(S.drum.length===0||S.drum.length===S.L)&&(!S.loop||bars.every(n=>n===8));
  const spu=30/S.bpm,oc=new OfflineAudioContext(1,Math.ceil(44100*(S.L*spu+.5)),44100),o=oc.createGain();o.gain.value=.8;o.connect(oc.destination);
  for(let u=0;u<S.L;u++)for(const e of S.ev[u])__t.bgmNote(oc,o,S,e,u*spu+.05,spu);const a=(await oc.startRendering()).getChannelData(0);let pk=0;for(const v of a)pk=Math.max(pk,Math.abs(v));
  out.push(`曲「${S.name}」(${k}): ${(S.L*spu).toFixed(1)}秒${S.loop?'でくり返し':''}・長さ ${okLen?'OK':'NG'}・音の大きさのピーク ${pk.toFixed(2)} ${pk<1?'OK':'NG（割れる）'}`)}return out.join('\n')}));
 {const st=()=>p.evaluate(()=>__t.BGM.song||'なし'),r=[];await p.evaluate(()=>__t.goTo(null,__t.P.x,__t.P.y,0));
  r.push('はじめ '+await st());await p.click('#bS');await p.waitForTimeout(300);r.push('「音を出す」 '+await st());
  await p.evaluate(()=>__t.goTo('school2',20,10,0,{x:0,y:0}));await p.waitForTimeout(200);r.push('校舎の中 '+await st());
  const T=TL[TL.length-1],m0=await meet(T);await p.keyboard.press('z');await p.waitForTimeout(200);r.push('戦い '+await st());
  for(let i=0;i<120&&await p.evaluate(()=>__t.ui&&!__t.ui.won);i++){await p.keyboard.press('z');await p.waitForTimeout(30)}r.push('勝ち '+await st());
  for(let i=0;i<20&&await p.evaluate(()=>!!__t.ui);i++){await p.keyboard.press('z');await p.waitForTimeout(30)}await p.waitForTimeout(100);r.push('戦いのあと '+await st());
  {const L=await p.evaluate(()=>{const L=__t.LMS.find(L=>L.t==='bighouse');const t=__t.LMT[L.t].enter.tiles[0];return[L.x0+t[0],L.y0+t[1]+1]});
   await p.evaluate(([x,y])=>__t.goTo(null,x,y,3),L);await p.waitForTimeout(200);await step('ArrowUp');await p.waitForTimeout(200);r.push('大きな家の中 '+await st())}
  {const B=await boss();await meetBoss(B);
   for(let i=0;i<300&&!await p.evaluate(()=>!!__t.roll);i++)await act(s=>s.k==='talk'?'fight':'share',false);await p.waitForTimeout(300);r.push('エンドロール '+await st());
   await p.waitForTimeout(800);await p.keyboard.press('z');await p.waitForTimeout(150);await p.keyboard.press('z');await p.waitForTimeout(300);r.push('タイトル '+await st())}
  await p.click('#bS');await p.waitForTimeout(100);r.push('「音を消す」 '+await st());
  console.log('音楽の切り替え: '+r.join(' → '))}
 console.log('エラー（音楽のあと）:',errs.length?errs:'なし');
 await b.close();fs.unlinkSync(tmp)})();
