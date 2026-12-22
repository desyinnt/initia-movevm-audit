# Initia L1: MoveVM caller impersonation (16 December 2026)

One transaction moved 3.47 million USDC out of accounts that never signed it. An independent review from public data, with a read-only script that reproduces the on-chain evidence.

| | |
|---|---|
| What happened | A module published by the attacker withdrew USDC from eight accounts in the same transaction and sent it out over IBC |
| Loss | 3,474,652.608567 USDC (measured) |
| Root cause | Per Initia, a MoveVM flaw that let the attacker act as any address. The exact defect is not public |
| Funds | Swapped to 3,474,627.27 DAI on Ethereum; not moved when checked |
| Response | The chain stopped 9 minutes 49 seconds after the theft, when the funds were already DAI |

- **[REPORT.md](REPORT.md)**: the full report, with timeline, evidence, root cause, findings and recommendations.
- **[evidence/](evidence/)**: the script's output (`evidence.json`, `run.log`).
- **[scripts/](scripts/)**: the script.

## Reproduce

Python 3.8 or later, standard library only. It takes about a minute.

```bash
python3 scripts/collect.py
```

The script only sends read requests to the Initia public RPC node and Ethereum public nodes. It signs and sends no transaction. Balances and other live values change over time, and free public nodes sometimes limit requests; if that happens, run it again.

## Notes

- The exploit module's bytecode and any steps for reproducing the call are deliberately left out.
- Times are UTC. The report marks which facts were measured on-chain and which were only reported by others.
- No claim is made about the identity of any person behind any address.
