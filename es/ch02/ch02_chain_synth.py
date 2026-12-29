# ch02_chain_synth.py - crear una cadena de bloques con transacciones inventadas y ver qué detecta y qué no la verificación según el cambio
import copy
import hashlib


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def digest(prev, b):  # misma regla que ledger.js: hash anterior|número|IDs de transacción|hora
    return sha(f"{prev}|{b['n']}|{','.join(b['txs'])}|{b['t']}")


def build(groups, t0=399_600):
    blocks, prev = [], "0" * 64
    for i, txs in enumerate(groups, 1):
        b = dict(n=i, prev=prev, txs=list(txs), t=t0 + 12 * (i - 1))
        b["hash"] = prev = digest(prev, b)
        blocks.append(b)
    return blocks


def verify(blocks):  # número del primer bloque que no coincide, 0 si no hay ninguno
    prev = "0" * 64
    for b in blocks:
        if b["prev"] != prev or b["hash"] != digest(prev, b):
            return b["n"]
        prev = b["hash"]
    return 0


def reseal(blocks, start):  # rehacer todos los hashes desde el bloque número start
    for i in range(start - 1, len(blocks)):
        blocks[i]["prev"] = blocks[i - 1]["hash"] if i else "0" * 64
        blocks[i]["hash"] = digest(blocks[i]["prev"], blocks[i])


chain = build([["a1"], ["b1", "b2"], [], ["d1"], ["e1"]])
records = {"b1": {"to": "amigo", "amt": 100}}  # el contenido de la transacción está en una tabla fuera del bloque
for b in chain:
    print(f"#{b['n']} ant. {b['prev'][:8]}  hash {b['hash'][:8]}  tx {len(b['txs'])}")
print("Cadena sin tocar:", verify(chain))


def trial(name, fn):
    c = copy.deepcopy(chain)
    fn(c)
    print(f"{name} -> {verify(c)}, último hash {'igual' if c[-1]['hash'] == chain[-1]['hash'] else 'cambió'}")


def one(c):
    c[1]["txs"].append("forged")


def one_and_hash(c):
    one(c)
    c[1]["hash"] = digest(c[1]["prev"], c[1])


def one_and_all(c):
    one(c)
    reseal(c, 2)


trial("agregar una línea a la lista de #2", one)
trial("cambiar el orden en #2", lambda c: c[1]["txs"].reverse())
trial("editar #2 y recalcular solo el hash de #2", one_and_hash)
trial("editar #2 y recalcular todo lo posterior", one_and_all)
trial("quitar el bloque vacío #3", lambda c: c.pop(2))
trial("cortar el último bloque", lambda c: c.pop())
records["b1"]["amt"] = 999
print("Cambiar solo el monto de b1, 100 -> 999 ->", verify(chain), "(el hash no conoce montos)")

h1, h2 = sha("un bloque"), sha("un bloque.")
diff = bin(int(h1, 16) ^ int(h2, 16)).count("1")
print(f"Hashes de textos que difieren en un punto: {h1[:12]} / {h2[:12]}")
print(f"difieren {diff} de 256 bits")
