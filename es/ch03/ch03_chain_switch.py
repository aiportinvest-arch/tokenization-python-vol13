# ch03_chain_switch.py - ejecutar dos veces y comparar qué cambia de verdad en el libro el botón Cadena pública / con permisos
# Lee: AIPORT_ROOT/app/token.js (parte del libro), app/protocol_view.js (descripción de la cadena, tabla de funciones). Todo son valores de prueba
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch03/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),R=process.argv[1];
const src=fs.readFileSync(R+'/app/token.js','utf8'),pv=fs.readFileSync(R+'/app/protocol_view.js','utf8');
const core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const line=s=>pv.split('\n').find(x=>x.startsWith(s));
const fns=pv.slice(pv.indexOf('const FNS={'),pv.indexOf('const FNSEL'));
const load=()=>new Function(`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},
 setInterval=()=>{},renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`
 +core+line('const chainInfo=')+fns+
 ';return {S,L,bal,state,cong,FIN,feeNow,chainInfo,FNS,checkTransfer,ctl,mkKey,submitTx,transferNow,produceBlock,status}')();
(async()=>{const out={runs:[],order:[]};
 for(const chain of ['public','perm']){
  const M=load(),{S,L}=M;M.state.chain=chain;await M.mkKey('me');
  const go=(tok,to,amt)=>M.submitTx({kind:'transfer',to,tok,amt:amt*S,run(){M.transferNow(tok,'me',to,amt*S)}});
  const a=await go('tUSD','dave',10),b=await go('tSEC','dave',10);
  await M.produceBlock();let n=1;
  while(M.status(a.id)!=='finalized'){await go('tUSD','bob',1);await M.produceBlock();n++}
  const ci=M.chainInfo(),x=L.txs[a.id],y=L.txs[b.id];
  const fees=[0,1,2].map(i=>{M.cong.lvl=i;return M.feeNow()/S});M.state.mode=1;fees.push(M.feeNow()/S);
  out.runs.push({chain,nodes:ci.nodes,fin:M.FIN(),blocks:n,fees,tusd:x.status,fee:x.fee/S,
    tsec:y.status+' '+y.err,tsecCharged:JSON.stringify(y.bf)!==JSON.stringify(y.af)});
  if(chain==='public'){out.gas=M.FNS.transfer.gas;out.kinds=Object.keys(M.FNS).length;
   out.base=Math.round(x.fee*.8)/S;out.prio=Math.round(x.fee*.2)/S;
   const c=(l,...q)=>out.order.push([l,M.checkTransfer(...q)]);
   c('monto 0','tSEC','bob','dave',0);c('saldo corto + sin elegibilidad','tSEC','bob','dave',5*S);
   M.ctl.frozen.tSEC.add('dave');c('congelada + sin elegibilidad','tSEC','me','dave',5*S);
   M.ctl.paused.tSEC=true;c('pausa + congelada + sin elegibilidad','tSEC','me','dave',5*S)}}
 console.log(JSON.stringify(out))})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
d = json.loads(r.stdout)
pub, perm = d["runs"]
for label, k in (("Validadores dibujados", "nodes"), ("Bloques posteriores para la finalidad", "fin"), ("Bloques desde el envío hasta la finalidad", "blocks"),
                 ("Comisión (baja/normal/alta/retraso)", "fees"), ("tUSD 10 -> dirección fuera de la lista", "tusd"),
                 ("Comisión de esa transacción", "fee"), ("tSEC 10 -> dirección fuera de la lista", "tsec"), ("¿La fallida cambió algún saldo?", "tsecCharged")):
    print(f"{label}\n    pública {pub[k]} | con permisos {perm[k]}")
print("\nTabla de funciones:", d["kinds"], "entradas, gas de transfer", d["gas"], "unidades")
print(f"Comisión mostrada: {pub['fee']} = base {d['base']} + prioridad {d['prio']}")
print(f"Valor de una unidad de gas: {pub['fee'] / d['gas'] * 1e6:.3f} millonésimas de 1 tUSD")
print("\nOrden de revisión del libro de la pantalla")
for label, code in d["order"]:
    print(f"  {label} -> {code}")
