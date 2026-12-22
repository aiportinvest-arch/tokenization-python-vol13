# ch02_chain_synth.py - 가상 거래로 블록 사슬을 만들고, 고치는 방법에 따라 검증이 무엇을 잡고 무엇을 놓치는지 본다
import copy
import hashlib


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def digest(prev, b):  # ledger.js 와 같은 규칙: 이전 지문|번호|거래 ID들|시각
    return sha(f"{prev}|{b['n']}|{','.join(b['txs'])}|{b['t']}")


def build(groups, t0=399_600):
    blocks, prev = [], "0" * 64
    for i, txs in enumerate(groups, 1):
        b = dict(n=i, prev=prev, txs=list(txs), t=t0 + 12 * (i - 1))
        b["hash"] = prev = digest(prev, b)
        blocks.append(b)
    return blocks


def verify(blocks):  # 처음 어긋난 블록 번호, 이상이 없으면 0
    prev = "0" * 64
    for b in blocks:
        if b["prev"] != prev or b["hash"] != digest(prev, b):
            return b["n"]
        prev = b["hash"]
    return 0


def reseal(blocks, start):  # start 번 블록부터 지문을 모두 다시 만든다
    for i in range(start - 1, len(blocks)):
        blocks[i]["prev"] = blocks[i - 1]["hash"] if i else "0" * 64
        blocks[i]["hash"] = digest(blocks[i]["prev"], blocks[i])


chain = build([["a1"], ["b1", "b2"], [], ["d1"], ["e1"]])
records = {"b1": {"to": "친구", "amt": 100}}  # 거래 내용은 블록 밖의 표에 따로 있다
for b in chain:
    print(f"#{b['n']} 이전 {b['prev'][:8]}  지문 {b['hash'][:8]}  거래 {len(b['txs'])}건")
print("손대지 않은 사슬:", verify(chain))


def trial(name, fn):
    c = copy.deepcopy(chain)
    fn(c)
    print(f"{name} -> {verify(c)}, 끝 지문 {'그대로' if c[-1]['hash'] == chain[-1]['hash'] else '바뀜'}")


def one(c):
    c[1]["txs"].append("forged")


def one_and_hash(c):
    one(c)
    c[1]["hash"] = digest(c[1]["prev"], c[1])


def one_and_all(c):
    one(c)
    reseal(c, 2)


trial("#2 거래 목록에 한 줄 추가", one)
trial("#2 거래 순서 바꾸기", lambda c: c[1]["txs"].reverse())
trial("#2 를 고치고 #2 지문만 새로 계산", one_and_hash)
trial("#2 를 고치고 뒤까지 모두 새로 계산", one_and_all)
trial("#3 빈 블록을 빼기", lambda c: c.pop(2))
trial("마지막 블록을 잘라 내기", lambda c: c.pop())
records["b1"]["amt"] = 999
print("거래 표에서 b1 금액만 100 -> 999 ->", verify(chain), "(지문은 금액을 모른다)")

h1, h2 = sha("블록 하나"), sha("블록 하나.")
diff = bin(int(h1, 16) ^ int(h2, 16)).count("1")
print(f"점 하나 차이의 지문: {h1[:12]} / {h2[:12]}")
print(f"256비트 가운데 {diff}비트가 다르다")
