# Tokenization: Prove It Through Investing and Transfers — code of the Python Code Edition, Volume 12

Author: Jason Lee. Experiment scripts and their output, one folder per chapter.

| Folder | Chapter | Scripts |
|---|---|---|
| `ch01/` | Chapter 1  What This Book Asks: What Changes and What Does Not in Investing and Transfers | 2 |
| `ch02/` | Chapter 2  What a Ledger Is: Blocks, Hashes and Signatures | 3 |
| `ch03/` | Chapter 3  One Transaction, Five Views: Public Chains and Permissioned Chains | 2 |
| `ch04/` | Chapter 4  Walking Through One Transfer | 3 |
| `ch05/` | Chapter 5  How Long Until Final: Time and Fees by Chain | 3 |
| `ch06/` | Chapter 6  When a Send Goes Wrong: Errors, Delays and Recovery | 3 |
| `ch07/` | Chapter 7  Trying Tokenized Fund Shares: Eligibility, Subscription and Price per Share | 4 |
| `ch08/` | Chapter 8  A Redemption Does Not Finish in One Block | 4 |
| `ch09/` | Chapter 9  How a Yield Differs from a Rate | 4 |
| `ch10/` | Chapter 10  The Wall of Bank Business Hours | 3 |
| `ch11/` | Chapter 11  Checking the One-Dollar Promise: The Peg | 3 |
| `ch12/` | Chapter 12  Which Ledger Is the Money On: Supply and Chains | 3 |
| `ch13/` | Chapter 13  The 18 Product Types at a Glance | 2 |
| `ch14/` | Chapter 14  Cash-Like and Securities Types: Treasuries and MMFs, Deposit Tokens, Stablecoins, Stocks and Bonds | 3 |
| `ch15/` | Chapter 15  Physical-backed, Private and Crypto-asset Types | 2 |
| `ch16/` | Chapter 16  When Individuals Reach Private Markets | 3 |
| `ch17/` | Chapter 17  Four Questions on Issuer and Custody, and Change Alerts | 3 |
| `ch18/` | Chapter 18  Tokenization Seen as Portfolio Boxes: Investment Vehicles and Transfer Routes | 3 |
| `ch19/` | Chapter 19  What This Book Cannot Tell You | 4 |

## Running

Python 3.10 or later; see requirements.txt. Some scripts also call Node.js.

```
python -B ch01/<script>.py
```

- Scripts that use synthetic data run on their own. Their numbers are made up by the script and are not real performance.
- Scripts that read the companion site's source need the environment variable `AIPORT_ROOT` (the site's source folder, not included here). Without it, read the saved output in `out/`.
- Educational material, not investment advice.

## License

MIT (LICENSE)
