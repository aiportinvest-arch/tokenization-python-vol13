# ch02_screen_ledger.py - ejecutar en node el libro de la pantalla (token.js) y ver qué cambios detecta «Verificar enlaces de hash»
# Lee: AIPORT_ROOT/app/token.js, desde la sección del reloj simulado hasta antes de la interfaz de envío
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch02/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

# cambiar las funciones de dibujo por cascarones vacíos y ejecutar solo la parte del libro
JS = r"""
const src=require('fs').readFileSync(process.argv[1]+'/app/token.js','utf8');
const core=src.slice(src.indexOf('/* ---------- 모의 시계'),src.indexOf('/* ---------- 송금 UI'));
const head=`const S=1e6,fmt=x=>(x/S).toFixed(2),$=()=>({}),toast=()=>{},setInterval=()=>{},
 renderLedger=()=>{},refreshDyn=()=>{},state={chain:'public',mode:0,lost:false};`;
const M=new Function(head+core+
 ';return {S,L,bal,ADDR,clock,mkKey,submitTx,transferNow,produceBlock,verifyChain}')();
const {S,L,bal}=M,out={};
(async()=>{
  await M.mkKey('me');
  const send=(to,amt,req)=>M.submitTx({kind:'transfer',to,amt:amt*S,req,
    run(){M.transferNow('tUSD','me',to,amt*S)}});
  await send('bob',100,'a');await M.produceBlock();
  await send('carol',5,'b');await M.produceBlock();
  await send(M.ADDR.carol,7,'c');await M.produceBlock();      // la forma en que llama el botón de agregar transacción de prueba
  out.blocks=L.blocks.map(b=>[b.n,b.txs.length,b.hash.slice(0,8)]);
  out.clean=await M.verifyChain();
  const b=L.blocks[1],keep=b.txs.slice(),tx=L.txs[b.txs[0]];
  b.txs=b.txs.concat(['forged']);out.list=await M.verifyChain();b.txs=keep;
  out.restored=await M.verifyChain();
  tx.amt=500*S;out.amount=await M.verifyChain();tx.amt=5*S;
  tx.status='failed';out.status=await M.verifyChain();tx.status='included';
  bal.tUSD.bob+=900*S;out.balance=await M.verifyChain();bal.tUSD.bob-=900*S;
  out.carolName=bal.tUSD.carol/S;out.carolAddr=bal.tUSD[M.ADDR.carol]/S;
  out.sum=Object.values(bal.tUSD).reduce((a,c)=>a+c,0)/S;
  console.log(JSON.stringify(out));
})();
"""
r = subprocess.run(["node", "-e", JS, str(ROOT)], capture_output=True, text=True, encoding="utf-8", check=True)
d = json.loads(r.stdout)
for n, k, h in d["blocks"]:
    print(f"bloque #{n}  tx {k}  hash {h}")
print("cadena sin tocar ->", d["clean"])
print("forged en la lista de #2 ->", d["list"], "(igual que el botón de alteración)")
print("restaurada ->", d["restored"])
print("monto de la transacción de #2, 5 -> 500 ->", d["amount"])
print("estado de la transacción de #2 puesto en fallida ->", d["status"])
print("sumar 900 al saldo de bob ->", d["balance"])
print("Dinero recibido por carol: casilla del nombre", d["carolName"], "tUSD, casilla de la dirección", d["carolAddr"], "tUSD")
print("Total de todas las casillas:", d["sum"], "tUSD")
