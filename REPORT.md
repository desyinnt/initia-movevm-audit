# Initia L1: MoveVM caller impersonation (16 December 2026)

Independent review from public data. Times are UTC. "Measured" means read from the chain by the script in this repository; "reported" means taken from a source in section 9.

## 1. Summary

At 12:46:56 on 16 December 2026 one transaction on Initia's layer 1 moved **3,474,652.608567 USDC** out of eight accounts that did not authorise it and sent the whole amount to Injective over IBC. Less than two minutes later the same 20-byte account received it as USDC on Ethereum, and by 12:52:11 it had been swapped to DAI. The chain stopped producing blocks at 12:56:45, nine minutes and 49 seconds after the theft.

Initia attributes the theft to a vulnerability in its MoveVM that let the attacker impersonate any on-chain address, and says the code had been audited and was unchanged since genesis. The on-chain record fits that description. The exact defect has not been published, and this report does not claim to have found it.

| | |
|---|---|
| Severity | Critical: any account, including governance, could be impersonated (per Initia) |
| Loss | 3,474,652.608567 USDC (measured) |
| Class | Broken caller authentication in the virtual machine |
| Attacker account | `init17grdjt3rqdha3xn6l0ew2560nrf249q6u407pe` = `0xf206d92e23036fd89a7afbf2e5534f98d2aa941a` |
| Status when checked (22 December) | Chain still at height 24,692,814; the DAI had not moved |

## 2. Timeline

| Time | Where | Event |
|---|---|---|
| 12:17:28 | Initia, 24691796 | Trial: 1.153 USDC to Injective over IBC |
| 12:24:21 | Initia, 24691977 | Trial: 1.042187 USDC to Injective |
| 12:41:37 | Initia, 24692431 | 13.723103 USDC arrives over IBC |
| 12:43:38 | Initia, 24692484 | Trial: 13.723103 USDC to Injective |
| 12:45:23 | Ethereum | The same 13.723103 USDC is minted to the attacker's account |
| **12:46:56** | **Initia, 24692571** | **Module published and executed in one transaction; 3,474,652.608567 USDC sent to Injective** |
| 12:48:35 | Ethereum | 3,474,652.608567 USDC minted to the attacker's account |
| 12:50:35 to 12:52:11 | Ethereum | Four swaps into 3,474,627.27 DAI |
| 12:56:45 | Initia, 24692814 | Last block |

The trials show the full exit route was tested with small amounts before the theft.

## 3. The theft transaction

Hash `B64042D2157C3ECD8D4CA0D2E36B82531970E000A56FDEB2B32663A0726C8F21`, two messages:

1. `MsgPublish`: a module published under the attacker's own address.
2. `MsgExecuteJSON`: one call into that module.

USDC debits in the transaction's events:

| Debited account | USDC |
|---|---:|
| `0x8fab978be089b9f3b0cc9334ae275583b5cdb3d0454f7596aca2734050f0d0e1` | 2,025,627.468755 |
| `0xfd6a07594842ac5d7501ff55243aff06e4f991f320828be05a4590970145e90a` | 1,449,025.039717 |
| Six other accounts together | 0.100095 |
| **Total** | **3,474,652.608567** |

The total equals the IBC transfer to the last unit, so nothing was left behind and nothing came from elsewhere. The two large accounts have 32-byte addresses, the form used by Move objects rather than ordinary wallets. We did not identify the applications behind them.

The transaction also produced two sub-messages. Initia says the attacker impersonated the governance address to lift the outbound rate limit on this USDC route. The sub-messages are consistent with that, but we did not decode them far enough to prove it.

## 4. Root cause

**Confirmed by the chain:** a module written by the attacker debited accounts that had not signed the transaction. In Move, moving assets out of an account requires a `signer` value or an equivalent capability that ordinary code cannot create. Code published in the same transaction obtained that authority for eight unrelated accounts.

**Stated by Initia:** the MoveVM let the attacker impersonate any address.

**Not known:** which part of the VM failed. No post-mortem had been found by 22 December.

This repository deliberately leaves out the module's bytecode and any steps for reproducing the call.

## 5. Findings

| # | Severity | Finding |
|---|---|---|
| 1 | Critical | The VM let untrusted code act as another account |
| 2 | High | The control meant to contain a theft, the outbound rate limit, could be lifted by the same identity system that had failed (reported) |
| 3 | High | A module could be published and used against third-party funds in one transaction, leaving no time to review it |
| 4 | Medium | Three small transfers along the exit route in 30 minutes raised no public alarm |
| 5 | Medium | The halt came after the funds had already become DAI on Ethereum |

## 6. Where the money went

All measured. The Ethereum transactions are `0x17b31d96eb362de0db0c39adc5ee1bd549ffe014a1789f89888ca2a55c915cb6` (mint), then `0x3c7563ec5662bf99bcf8feb5cea855dd393cc04f6fd8e72d8d9e4edd6ce6dd36`, `0xaaab3f8e68f3afd24535f2ab8be60da225ef8304fd6f633b3bc754805dd5f751`, `0x9af9713622854410de3a0e8a6963f84d9f678961a271e2e8dadb89c250eb6961` and `0x6d704239a35997b78782ecc382e4407e9451f50c8e307d32b8a8d6b43f58f77b` (swaps). USDC can be frozen by its issuer; DAI held in an ordinary wallet cannot, which probably explains the swap.

## 7. Recommendations

1. Treat signer creation as the VM's most sensitive operation. Add an invariant that every signer value traces back to a transaction signature or a registered capability, and enforce it at run time as well as in tests.
2. Fuzz the VM with hostile modules that combine publishing, nested calls, object ownership and message dispatch in one transaction.
3. Make rate limits independent of the identity layer: raising a limit should need a time delay that no single transaction can skip.
4. Hold large outbound transfers for a short period, so a halt can still stop them.
5. Consider a delay between publishing a module and letting it touch third-party assets.
6. Publish a post-mortem with the affected versions. Other chains that share this VM need it to judge their own exposure.

## 8. Limits of this review

- The exact VM defect is unknown to us.
- We did not identify the owners of the two large debited accounts.
- An earlier scan of blocks 24,691,714 to 24,692,814 missed 32 of 1,101 heights because the node did not answer, so another small trial could exist.
- No claim is made about who controls any address.

## 9. Sources

- Initia's statement, <https://x.com/initia/status/2133209890445463918>, read as quoted by BlockchainReporter
- BlockchainReporter, <https://blockchainreporter.net/initia-halted-third-time-usdc-exploit/>
- DefiLlama hacks list, <https://defillama.com/hacks>
- Initia public RPC node, <https://rpc.initia.xyz>, and Ethereum public nodes
