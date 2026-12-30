
import json
import urllib.request
from decimal import Decimal
from pathlib import Path

STATE = Path("state.json")
START_CASH = Decimal("300000")
TAKE_PROFIT = Decimal("0.05")
STOP_LOSS = Decimal("0.03")

def get_price():
    url = "https://api1.tabdeal.org/r/api/v1/depth?symbol=SOLIRT&limit=5"
    request = urllib.request.Request(
        url, headers={"User-Agent": "paper-trader"}
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read())

    bid = Decimal(str(data["bids"][0][0]))
    ask = Decimal(str(data["asks"][0][0]))
    return (bid + ask) / 2

def main():
    price = get_price()

    if STATE.exists():
        state = json.loads(STATE.read_text())
    else:
        state = {
            "cash": str(START_CASH),
            "quantity": "0",
            "entry": None
        }

    cash = Decimal(state["cash"])
    quantity = Decimal(state["quantity"])

    if quantity == 0:
        quantity = cash / price
        state["cash"] = "0"
        state["quantity"] = str(quantity)
        state["entry"] = str(price)
        print("PAPER BUY at:", price)

    else:
        entry = Decimal(state["entry"])
        change = (price - entry) / entry
        print("Price:", price, "Change:", f"{change:.2%}")

        if change >= TAKE_PROFIT or change <= -STOP_LOSS:
            cash = quantity * price
            state["cash"] = str(cash)
            state["quantity"] = "0"
            state["entry"] = None
            print("PAPER SELL at:", price)
            print("Virtual balance:", cash)

    STATE.write_text(json.dumps(state, indent=2))

if __name__ == "__main__":
    main()
