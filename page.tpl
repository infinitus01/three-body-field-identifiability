<!doctype html><html lang="zh-Hant"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>三體 R5｜只搬星星，能數出幾層宇宙？</title>
<style>
*{box-sizing:border-box}body{background:radial-gradient(ellipse at 75% 0,#10324a,transparent 48%),#061122;color:#eff5ff;margin:0;font:16px/1.65 system-ui,'Microsoft JhengHei',sans-serif;--teal:#65e3cf;--gold:#ffbf78;--pink:#ff8aae;--line:#284159}
main{max-width:1024px;padding:34px 22px 40px;margin:auto}h1,h2{line-height:1.3;letter-spacing:.02em;margin:.35em 0}h1{font-size:clamp(28px,5vw,43px)}h2{font-size:clamp(21px,4vw,27px)}p{margin:.6em 0;color:#bed1e5}b{color:white}.eyebrow{color:#93d5ff;font:bold .82rem/1.5 monospace;letter-spacing:.12em}
section{padding:23px 0;margin:13px 0;border-top:1px solid var(--line)}.cards,.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.cards{display:grid;grid-template-columns:repeat(2,1fr)}
.pane,.block{border:1px solid var(--line);border-radius:16px;background:#0d1e32;min-width:0;overflow:hidden}.block{padding:14px 19px}.pane header,.sub{display:flex;align-items:center;justify-content:space-between;padding:10px 16px;gap:4px;flex-wrap:wrap}.pane header{font-weight:700}.pane:first-child,.a{color:var(--teal)}.pane:nth-child(2),.b{color:var(--gold)}
button,select{background:#152c44;color:#dcecff;padding:8px 14px;font:inherit;font-size:15px;border:1px solid #395772;border-radius:10px;cursor:pointer;min-height:42px}select{max-width:100%}button:hover,button:focus,select:focus{border-color:var(--teal)}.primary{background:var(--teal);border-color:var(--teal);color:#092333;font-weight:bold}strong{color:var(--pink)}.mono,output{font-family:ui-monospace,Consolas,monospace;font-variant-numeric:tabular-nums}.sub,small{font-size:14px;color:#a7bfd6}svg{width:100%;display:block}.grow{margin-left:auto}input{width:100%;accent-color:var(--teal);height:26px;margin:12px 0 0;cursor:pointer}.labels{display:grid;grid-template-columns:360fr 195fr;margin:0 5px 14px;color:#94aec8;font-size:13px}.labels div{position:relative}.labels span{position:absolute;left:0;transform:translateX(-50%);color:var(--teal)}.right{text-align:right}.pad{margin:14px 0}.figure{padding:8px 12px;background:#071626;border:1px solid var(--line);border-radius:12px}.cap{color:#a9bfd0;font-size:14px}.value{font:bold 1.4em/1.6 monospace}.block p{margin:.3em 0}.tag{letter-spacing:.12em}.chart{height:165px;width:100%}.num{color:#87dafa}#clock{min-width:100px;text-align:right}
@media(max-width:620px){main{padding:22px 13px}body{font-size:15px}.pane header,.sub{padding:8px 9px;font-size:13px}.pane header span{display:block}.block{padding:10px 12px}button,select{font-size:14px;padding:7px 9px}.row{gap:6px}.cards{gap:6px}.value{font-size:1.12em}.tag{letter-spacing:.08em}.chart{height:142px}.cap{font-size:13px}}
.chart{height:auto}.main{display:grid;grid-template-columns:1.05fr 1fr;gap:16px;align-items:center}
#sky{background:#08182c}.ct{padding:9px 12px;background:#0d2036;border-radius:10px}
table{width:100%;text-align:right;font:14px/2 ui-monospace,monospace;font-variant-numeric:tabular-nums;border-collapse:collapse}
th{font-weight:400;color:#abbdd1}th:first-child,td:first-child{text-align:left}tr{border-bottom:1px solid #263b51}
@media(max-width:660px){.main{grid-template-columns:1fr}main{padding-top:24px}table{font-size:12.5px}}
</style><main>
<div class="eyebrow">THREE BODY　/　R5　　　魔法陣實驗室</div>
<h1>只搬星星，能數出幾層宇宙？</h1>
<p>三個場從完全同步開始。這次封住所有直接通往場的入口，只給魔法陣三顆能移動的星，量測只有三條排序後的邊長。</p>
<section>
<div class="row"><div class="eyebrow">01　/　單場與三層</div><select id="law" class="grow" aria-label="三層接收的訊號"><option value="strict">原規則 · 三層接收相同訊號</option><option value="local">改規則 · 各層再感受對邊變化</option></select></div>
<div class="main pad">
<div class="pane"><svg viewBox="0 0 420 300" id="sky" role="img" aria-label="兩個模型的三角形位置疊圖"></svg><div class="sub"><b class="a">● 單場</b><b class="b">◯ 三層</b><span>位置原比例</span></div></div>
<div><div class="row"><b id="phase"></b><output id="time" class="grow"></output></div>
<table><thead><tr><th>邊長</th><th class="a">單場</th><th class="b">三層</th><th>絕對差</th></tr></thead><tbody id="edges"></tbody></table>
<div class="row pad">最大邊長差 <strong class="value grow" id="gap"></strong></div>
<svg viewBox="0 0 420 136" id="trace" role="img" aria-label="釋放後最大邊長差"></svg>
</div></div>
<input id="step" type="range" min="0" max="555" value="555" aria-label="模擬時間">
<div class="labels"><div>−2.781　準備</div><div class="right"><span>0　放手</span>+0.65</div></div>
<div class="row"><button id="full" class="primary">從頭播放</button><button id="now">放手瞬間</button><button id="play">重播未來</button><button id="last">看終點</button></div>
<p id="note"></p>
<div class="block"><b>四拍歷史保留整體大小，只改三角形形狀</b><p>每拍 0.695198，依序伸縮、反向、伸縮、反向。放手時三顆星的位置、速度和質量都相同，示範組改規則後的加速度與單場差距小於 3 × 10⁻⁹。未來段按畫格放慢，兩種模型共用同一把尺。</p></div>
</section>
<section><div class="eyebrow">02　/　同一宇宙，兩段過去</div>
<h2>移動星星的方式留下痕跡了嗎？</h2>
<p>比較原歷史與形變方向完全相反的歷史。調整各層對自身對邊變化的感應係數 ε。ε = 0 會回到原規則。這項調整用來比較不同模型，法陣沒有修改規則的權限。</p>
<div class="block"><div class="row"><span id="eps" class="a mono"></span><b class="grow" id="hits"></b></div>
<input type="range" id="sensitivity" min="0" max="7" value="5" aria-label="選擇感應係數">
<div class="row cap"><span>ε = 0</span><span class="grow">ε = 0.12</span></div>
<div id="numbers"></div>
</div><p class="cap">96 個新三角形，釋放後 66 個時點中任一最大差大於 10⁻⁵ 就記為可分辨。滑桿對應八個實測參數，間距非線性。第一節播放單場與三層，這裡比較同一模型中的相反歷史。</p>
</section>
<section><div class="eyebrow">03　/　讓時間多走幾步</div><h2>等多久才放手，也是一種實驗</h2>
<p>把三角形保持原形、繼續等速轉動，在不同時間鬆手。每個點來自一對反向準備。切換參數，看代表大小和形狀的兩種反應，會不會跟著等待時間出現不同節奏。</p>
<div class="row pad"><label>模型　<select id="couple"></select></label><span id="answer" class="mono grow a"></span></div>
<div class="figure"><div class="row"><b class="a">● 整體脹縮</b><b class="b">● 只改形狀</b><span class="cap grow">各自依幅度正規化</span></div>
<svg viewBox="0 0 640 215" id="echo" role="img" aria-label="九種等待長度下的訊號曲線"></svg>
<small>縱軸取初始最短邊的平方對時間二階導數差。估計頻率時用三條邊的完整向量。這項診斷允許放手時的加速度有差異。</small></div>
<p id="explain"></p><p class="cap">原規則缺少形狀訊號，因此層間強度無法估計。改規則後，若已知這兩個振動模式的形式，強度可由兩個角頻率的平方差估計。這無法驗明實際層數。</p>
</section><small>R5　·　無因次三體模擬　·　離線資料重播　·　星體位置僅供讀者核對</small>
</main><script>
const {m,S,W}=__R5__,$=x=>document.getElementById(x),C=['#65e3cf','#ffbf78'],n6=x=>x.toFixed(6);
function dist(p){return [[0,1],[1,2],[0,2]].map(([i,j])=>Math.hypot(...p[i].map((a,r)=>a-p[j][r]))).sort((a,b)=>a-b)}
const xy=v=>[210+114*v[0],150-114*v[1]],line=(p,c,w=2)=>'<polyline stroke-width="'+w+'" fill="none" stroke="'+c+'" points="'+p.join(' ')+'"/>',dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>',txt=(x,y,t)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" font-size="14" fill="#a7bfd6">'+t+'</text>';
let timer=0;
function render(){
 const j=+$('step').value-360,k=$('law').value,t=j<0?m.past_t[j+360]:m.t[j],P=['single',k].map(v=>j<0?m.past[j+360]:m[v][j]),D=P.map(dist),V=m[k+'_gap'];
 let bg=[50,95,140].map(r=>'<circle cx="210" cy="150" r="'+r+'" stroke="#1f354d" fill="none"/>').join('');
 P.forEach((p,b)=>{let v=p.map(xy);bg+='<polygon points="'+v.join(' ')+'" fill="'+C[b]+'" fill-opacity=".04" stroke="'+C[b]+'" stroke-width="2" '+(b?'stroke-dasharray="5 6"':'')+'/>';for(let [x,y] of v)bg+=b?'<circle cx="'+x+'" cy="'+y+'" r="9" fill="none" stroke="'+C[b]+'" stroke-width="2"/>':dot(x,y,5,C[b])});
 $('sky').innerHTML=bg;$('phase').textContent=j<0?'準備第 '+(1+Math.floor((j+360)/90))+' 拍':j?'自由演化':'放手瞬間';$('time').textContent='t = '+t.toFixed(4);
 $('edges').innerHTML=D[0].map((d,i)=>'<tr><td>'+['短','中','長'][i]+'</td><td>'+n6(d)+'</td><td>'+n6(D[1][i])+'</td><td>'+n6(Math.abs(d-D[1][i]))+'</td></tr>').join('');
 const b=Math.max(j,0);$('gap').textContent=V[b].toFixed(8);const pt=(z,i)=>[58+334*i/195,101-85*z/.04];
 $('trace').innerHTML=[0,.02,.04].map(v=>line([[58,pt(v,0)[1]],[392,pt(v,0)[1]]],'#31506a',1)+txt(27,pt(v,0)[1]+4,v.toFixed(2))).join('')+line(V.slice(0,b+1).map(pt),'#ff8aae',2.5)+dot(...pt(V[b],b),4,'#ff8aae')+txt(58,126,'0')+txt(219,126,'放手後時間')+txt(392,126,'0.65');
 $('play').textContent=timer?'暫停':j===195?'重播未來':'播放';
 $('note').textContent=k==='strict'?'原規則下，每一層接收相同輸入。512 段同時改變形狀與大小的測試中，三層的輸出也都與單場重合。':'改規則後，每一層還能感受對邊平方長度佔比的變化率，讓三角形變形留下不同的場變化率。';
}
function stop(){clearInterval(timer);timer=0;render()}
function play(){if(timer){stop();return}if(+$('step').value===555)$('step').value=360;timer=setInterval(()=>{$('step').value=+$('step').value+1;if(+$('step').value===555)stop();else render()},24);render()}
$('step').oninput=stop;$('play').onclick=play;$('full').onclick=()=>{stop();$('step').value=0;play()};$('now').onclick=()=>{$('step').value=360;stop()};$('last').onclick=()=>{$('step').value=555;stop()};$('law').onchange=render;
function sens(){let v=S[+$('sensitivity').value];$('eps').textContent='ε = '+v.eps;$('hits').textContent=v.hits+' / 96 可分辨';$('numbers').innerHTML='<div style="margin:12px 0;border-radius:6px;overflow:hidden;background:#284159"><div style="height:10px;background:#65e3cf;width:'+v.hits/96*100+'%"></div></div>峰值中位數　<output>'+v.median.toExponential(4)+'</output>'}
$('sensitivity').oninput=sens;
$('couple').innerHTML=W.map((v,i)=>'<option value="'+i+'">'+(v.kind==='strict'?'原規則 · K = 5':'改規則 · K = '+v.k)+'</option>').join('');
function waitPlot(){let v=W[+$('couple').value],p='';
 for(let i=0;i<9;i++)p+=txt(54+i*68,201,(i*v.step).toFixed(2));
 for(let h of [1,0,-1])p+=line([[54,95-74*h],[598,95-74*h]],'#345069',1)+txt(23,100-74*h,h);
 [v.size,v.shape].forEach((Y,j)=>{let f=Y.map(a=>a[0]),am=Math.max(...f.map(Math.abs))||1,a=f.map((y,i)=>[54+i*68,95-74*y/am]);p+=line(a,C[j],2.5)+a.map(([x,y])=>dot(x,y,5,C[j])).join('')});
 $('echo').innerHTML=p;$('answer').textContent=v.estimate===null?'K 無法估計':'估計 K = '+v.estimate.toFixed(6);
 $('explain').textContent=v.estimate===null?'只看得到整體脹縮的回應。即使 K 設為 5，程式也沒有足夠資料讀出它。':'兩種角頻率分別為 '+v.omega.toFixed(5)+'、'+v.nu.toFixed(5)+'。'+(v.k===0?'層間耦合為零時，形狀依然能留下痕跡。':'直接拿最佳拍長當半週期，在部分設定會算錯。')}
$('couple').onchange=waitPlot;render();sens();waitPlot();
</script></html>
