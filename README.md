# 토큰화, 투자와 송금으로 증거하라 — 파이썬 코드판 13권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 이 책이 묻는 것: 투자와 송금에서 바뀌는 것과 안 바뀌는 것 | ch01_round_trip.py, ch01_two_ledgers.py |
| `ch02/` | 2장 장부란 무엇인가: 블록·해시·서명 | ch02_chain_synth.py, ch02_screen_ledger.py, ch02_vectors.py |
| `ch03/` | 3장 같은 거래, 다섯 관점: 공개 체인과 허가형 체인 | ch03_chain_switch.py, ch03_token_rules.py |
| `ch04/` | 4장 송금 한 번 따라 하기 | ch04_fee_edge.py, ch04_states.py, ch04_wait_synth.py |
| `ch05/` | 5장 확정까지 얼마나 걸리나: 체인별 시간과 수수료 | ch05_epoch_synth.py, ch05_fee_table.py, ch05_toy_finality.py |
| `ch06/` | 6장 잘못 보냈을 때: 오류·지연·분실 복구 | ch06_scenes.py, ch06_screen_engine.py, ch06_vectors.py |
| `ch07/` | 7장 토큰화 펀드 지분 체험: 자격·청약·기준가 | ch07_edges.py, ch07_fund_cycle.py, ch07_nav_path.py, ch07_settle_order.py |
| `ch08/` | 8장 상환은 한 블록에 끝나지 않는다 | ch08_four_structures.py, ch08_gate.py, ch08_rule_synth.py, ch08_stuck.py |
| `ch09/` | 9장 수익률은 금리와 무엇이 다른가 | ch09_input_parse.py, ch09_sofr_diff.py, ch09_sofr_steps.py, ch09_yield_defs_synth.py |
| `ch10/` | 10장 은행 영업시간의 벽 | ch10_calendar_synth.py, ch10_vectors_offramp.py, ch10_wait_table.py |
| `ch11/` | 11장 1달러 약속 점검: 페그 | ch11_krw_layers.py, ch11_peg_screen.py, ch11_zones.py |
| `ch12/` | 12장 돈은 어느 장부에 있나: 공급과 체인 | ch12_failure_paths.py, ch12_replay_tables.py, ch12_totals_reconcile.py |
| `ch13/` | 13장 18개 상품 유형 한눈에 | ch13_basis_mean.py, ch13_types_table.py |
| `ch14/` | 14장 현금성·증권형: 국채·MMF, 예금 토큰, 스테이블코인, 주식·채권 | ch14_live_values.py, ch14_rules_synth.py, ch14_stale_check.py |
| `ch15/` | 15장 실물형·사모형·가상자산형 | ch15_detail_audit.py, ch15_split.py |
| `ch16/` | 16장 사모에 개인이 닿을 때 | ch16_gate.py, ch16_queue_synth.py, ch16_routes.py |
| `ch17/` | 17장 발행자·보관 네 질문과 변경 알림 | ch17_four_questions.py, ch17_log_summary.py, ch17_manual_gate_synth.py |
| `ch18/` | 18장 포트폴리오 칸으로 본 토큰화: 투자 수단과 송금 경로 | ch18_cell_table.py, ch18_exit_times_synth.py, ch18_vessel_path.py |
| `ch19/` | 19장 이 책으로 알 수 없는 것 | ch19_blank_count.py, ch19_build_gate.py, ch19_changed_vs_right_synth.py, ch19_lab_formulas.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(저자 환경 3.13), 표준 라이브러리. 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있어야 함).

```
pip install -r requirements.txt
python -B ch01/ch01_round_trip.py
```

- 이름에 `_synth` 가 붙은 스크립트는 다른 자료 없이 돕니다. 숫자는 스크립트가 만드는 토이·테스트 값이거나 설명용 가정입니다.
- 나머지 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `app/`, `pipeline/`, `test/`, `data/`, `toy/`, `vectors.json` 을 가진 폴더)를 지정해야 돕니다. 이 저장소에는 사이트 소스와 수집 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 테스트 값으로 돌린 연구·교육용 결과이며 투자·송금 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
