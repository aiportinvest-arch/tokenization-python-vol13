# Recorta la parte de firma y libro del motor de la pantalla (token.js), la corre tal cual en node y revisa si de verdad se descuenta la comisión de una transacción fallida.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch06/out/.")
    sys.exit(2)
src = (Path(os.environ["AIPORT_ROOT"]) / "app/token.js").read_text(encoding="utf-8")
a = src.index("/* ---------- 서명(WebCrypto")
b = src.index("/* ---------- 송금 UI")
part = src[a:b].replace("setInterval(()=>{produceBlock()},3000);", "")

JS = r"""
const S=1e6,state={chain:'public',mode:0,lost:false},clock={t:4*86400+15*3600};let FEE_NOW=400000;
const rng=()=>0.9,feeNow=()=>FEE_NOW,none=()=>{};const toast=none,renderLedger=none,renderClock=none,refreshDyn=none;
""" + part + r"""
(async()=>{const out=[];
const one=async(name,o)=>{const u=bal.tUSD.me,f=bal.tUSD.FEES;let r;try{r=await submitTx(o)}catch(e){out.push([name,'no se pudo firmar',e.code,'-',0,0]);return}
 if(!r.rejected&&!r.dup)await produceBlock();const t=L.txs[r.id];
 out.push([name,r.dup?'duplicada':t.status,t.err,t.block,(t.fee||0)/S,(bal.tUSD.FEES-f)/S,(bal.tUSD.me-u)/S])};
await mkKey('me');
const tr=(tok,to,n,x={})=>({kind:'transfer',to,tok,amt:n*S,req:'r'+Math.random(),run(){transferNow(tok,'me',to,n*S)},...x});
await one('tUSD 100 -> dirección fuera de la lista',tr('tUSD','dave',100));
await one('tSEC 10 -> dirección fuera de la lista',tr('tSEC','dave',10));
await one('tUSD 5000 (más que el saldo)',tr('tUSD','bob',5000));
await one('contenido alterado tras firmar',tr('tUSD','bob',100,{tamper:true}));
const same=tr('tUSD','bob',50,{req:'same'});await one('tUSD 50, ID de solicitud same',same);await one('reenvío con el mismo ID',same);
state.lost=true;await one('enviar con la clave perdida',tr('tUSD','bob',1));
state.lost=false;for(let i=0;i<2;i++)await produceBlock();
console.log(JSON.stringify({out,bal:bal.tUSD,blocks:L.blocks.length,sig:[L.sigOk,L.sigTot],chain:await verifyChain()}))})();"""
r = subprocess.run(["node", "-"], input=JS.encode("utf-8"), capture_output=True)
if r.returncode:
    sys.exit(r.stderr.decode("utf-8", "replace")[-400:])
d = json.loads(r.stdout.decode("utf-8"))
print("escena | estado | motivo | bloque | comisión anotada | comisión cobrada de verdad")
for row in d["out"]:
    name, st, err, blk, fee, got = row[:6]
    print(f"- {name} | {st} | {err or '-'} | {blk or '-'} | {fee:.2f} | {got:.2f}")
print("mis tUSD", d["bal"]["me"] / 1e6, "| tUSD en la dirección fuera de la lista", d["bal"]["dave"] / 1e6, "| cuenta de comisiones", d["bal"]["FEES"] / 1e6)
print("verificación de firmas", f"{d['sig'][0]}/{d['sig'][1]}", "| bloques", d["blocks"], "| revisión de la cadena de hashes (0 = bien)", d["chain"])
