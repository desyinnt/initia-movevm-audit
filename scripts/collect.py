"""Initia: read the attacker's transactions from the archive node and the exit on Ethereum."""
import base64
import hashlib
from common import *

NODE = "https://rpc.initia.xyz"
ATTACKER = "init17grdjt3rqdha3xn6l0ew2560nrf249q6u407pe"
EVM = "0xf206d92e23036fd89a7afbf2e5534f98d2aa941a"
USDC_META = "0xed4aede44bd700d6d6143a203b2e92e0875eb6949999927cb4445dadfb9502a6"
TXS = ((24691796, 1), (24691977, 1), (24692431, 1), (24692484, 2), (24692571, 1), (24692580, 1))
ETH_TXS = ("0x13aefd1216b98c8a6d20fd8a786cde6e8f5bbd238699f9a46c94878f039bd4a0",
           "0x17b31d96eb362de0db0c39adc5ee1bd549ffe014a1789f89888ca2a55c915cb6",
           "0x3c7563ec5662bf99bcf8feb5cea855dd393cc04f6fd8e72d8d9e4edd6ce6dd36",
           "0xaaab3f8e68f3afd24535f2ab8be60da225ef8304fd6f633b3bc754805dd5f751",
           "0x9af9713622854410de3a0e8a6963f84d9f678961a271e2e8dadb89c250eb6961",
           "0x6d704239a35997b78782ecc382e4407e9451f50c8e307d32b8a8d6b43f58f77b")


def initia(item):
    h, i = item
    b = http(NODE + "/block?height=%d" % h)["result"]["block"]
    res = http(NODE + "/block_results?height=%d" % h)["result"]["txs_results"][i]
    ev = [(e["type"], {a["key"]: a["value"] for a in e["attributes"]}) for e in res["events"]]
    debits, last = [], None
    for t, a in ev:
        if a.get("type_tag") == "0x1::fungible_asset::WithdrawEvent" and a.get("metadata_addr") == USDC_META:
            last = int(a["amount"])
        elif a.get("type_tag") == "0x1::fungible_asset::WithdrawOwnerEvent" and last is not None:
            debits.append({"owner": a["owner"], "usdc": last / 1e6})
            last = None
    return {"height": h, "time": b["header"]["time"][:19], "code": res["code"],
            "tx": hashlib.sha256(base64.b64decode(b["data"]["txs"][i])).hexdigest().upper(),
            "actions": [a["action"] for t, a in ev if t == "message" and "action" in a],
            "sub_messages": sum(t == "submsg" for t, a in ev), "usdc_debits": debits,
            "ibc_transfers": [{"amount_usdc": int(a["amount"]) / 1e6, "receiver": a["receiver"]} for t, a in ev if t == "ibc_transfer"],
            "received": [a.get("packet_data") for t, a in ev if t == "recv_packet"]}


def ethereum(h):
    r = receipt("eth", h)
    n = int(r["blockNumber"], 16)
    mv = []
    for l in r["logs"]:
        if l["topics"][0] == TRANSFER and len(l["topics"]) == 3 and EVM in (addr(l["topics"][1]), addr(l["topics"][2])):
            s, d = token("eth", l["address"])
            mv.append({"token": s, "from": addr(l["topics"][1]), "to": addr(l["topics"][2]), "amount": int(l["data"], 16) / 10 ** d})
    return {"tx": h, "time": block_time("eth", n), "transfers": mv}


a = pmap(initia, TXS)
b = pmap(ethereum, ETH_TXS)
st = http(NODE + "/status")["result"]["sync_info"]
dai = int(call("eth", "0x6b175474e89094c44da98b954eedeac495271d0f", "0x70a08231" + pad(EVM)), 16) / 1e18
for x in a:
    print(x["time"], x["height"], x["tx"], x["actions"], "submsg", x["sub_messages"], "ibc", x["ibc_transfers"])
    for d in x["usdc_debits"]:
        print("    debit %.6f from %s" % (d["usdc"], d["owner"]))
for x in b:
    print(x["time"], x["tx"], [(m["token"], m["amount"], m["from"][:8] + ">" + m["to"][:8]) for m in x["transfers"]])
print("latest block", st["latest_block_height"], st["latest_block_time"], "| DAI still held", dai)
save("evidence.json", {"checked": utc(time.time()), "initia": a, "ethereum": b, "chain_tip": {k: st[k] for k in ("latest_block_height", "latest_block_time")}, "dai_balance_now": dai})
