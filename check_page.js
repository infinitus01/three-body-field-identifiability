/* Logic test using a minimal DOM stub; no layout engine. */
const fs=require('fs'),assert=require('assert'),vm=require('vm')
const source=fs.readFileSync(process.argv[2]||'ThreeBody_R5.html','utf8'),body=source.split('<script>')[1].split('</script>')[0]
const els={};for(const [_,id] of source.matchAll(/\bid="([^"]+)"/g)){assert(!els[id]);els[id]={value:0}}
els.step.value=555;els.law.value='strict';els.sensitivity.value=5
const r={assert,console,document:{getElementById:x=>els[x]},setInterval:f=>{r.tick=f;return 1},clearInterval:x=>{}}
vm.runInNewContext(body+`
assert.equal($('gap').textContent,'0.00000000')
for(const mode of ['strict','local']){
  $('law').value=mode;$('law').onchange();$('full').onclick()
  for(let i=0;i<=555;i++){
    if(i)tick();assert.equal($('step').value,i)
    if(i<=360||mode==='strict')assert.equal($('gap').textContent,'0.00000000')
    for(const id of ['sky','edges','trace'])assert(!/NaN|undefined/.test($(id).innerHTML))
  }
  assert.equal(timer,0)
}
assert.equal($('gap').textContent,'0.03761522')
for(let i=0;i<S.length;i++){$('sensitivity').value=i;sens();assert.equal($('hits').textContent.split(' ')[0],S[i].hits)}
for(let i=0;i<W.length;i++){$('couple').value=i;waitPlot();assert(!/NaN|undefined/.test($('echo').innerHTML));if(i===0)assert($('answer').textContent.includes('無法估計'));else assert(Math.abs(W[i].estimate-W[i].k)<1e-7)}
$('now').onclick();assert.equal($('gap').textContent,'0.00000000')
console.log('PASS 1112 animation states, 8 amplitudes, 8 waiting sweeps')
`,r)
