# ch02_chain_synth.py - build a block chain from made-up transactions and see what verification catches and misses for each way of editing
import copy
import hashlib


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def digest(prev, b):  # same rule as ledger.js: previous hash|number|transaction IDs|time
    return sha(f"{prev}|{b['n']}|{','.join(b['txs'])}|{b['t']}")


def build(groups, t0=399_600):
    blocks, prev = [], "0" * 64
    for i, txs in enumerate(groups, 1):
        b = dict(n=i, prev=prev, txs=list(txs), t=t0 + 12 * (i - 1))
        b["hash"] = prev = digest(prev, b)
        blocks.append(b)
    return blocks


def verify(blocks):  # number of the first block that does not match, 0 if none
    prev = "0" * 64
    for b in blocks:
        if b["prev"] != prev or b["hash"] != digest(prev, b):
            return b["n"]
        prev = b["hash"]
    return 0


def reseal(blocks, start):  # rebuild every hash from block number start on
    for i in range(start - 1, len(blocks)):
        blocks[i]["prev"] = blocks[i - 1]["hash"] if i else "0" * 64
        blocks[i]["hash"] = digest(blocks[i]["prev"], blocks[i])


chain = build([["a1"], ["b1", "b2"], [], ["d1"], ["e1"]])
records = {"b1": {"to": "friend", "amt": 100}}  # transaction content lives in a table outside the block
for b in chain:
    print(f"#{b['n']} prev {b['prev'][:8]}  hash {b['hash'][:8]}  tx {len(b['txs'])}")
print("Untouched chain:", verify(chain))


def trial(name, fn):
    c = copy.deepcopy(chain)
    fn(c)
    print(f"{name} -> {verify(c)}, last hash {'same' if c[-1]['hash'] == chain[-1]['hash'] else 'changed'}")


def one(c):
    c[1]["txs"].append("forged")


def one_and_hash(c):
    one(c)
    c[1]["hash"] = digest(c[1]["prev"], c[1])


def one_and_all(c):
    one(c)
    reseal(c, 2)


trial("add one entry to the #2 transaction list", one)
trial("swap the order in #2", lambda c: c[1]["txs"].reverse())
trial("edit #2 and recompute only #2's hash", one_and_hash)
trial("edit #2 and recompute everything after", one_and_all)
trial("remove empty block #3", lambda c: c.pop(2))
trial("cut off the last block", lambda c: c.pop())
records["b1"]["amt"] = 999
print("Change only b1's amount 100 -> 999 in the table ->", verify(chain), "(the hash does not know amounts)")

h1, h2 = sha("one block"), sha("one block.")
diff = bin(int(h1, 16) ^ int(h2, 16)).count("1")
print(f"Hashes of texts one period apart: {h1[:12]} / {h2[:12]}")
print(f"{diff} of 256 bits differ")
