from app.services.brokers.base import BrokerAdapter


class SimulatedBroker(BrokerAdapter):
    name = "paper"

    async def place_order(self, order: dict) -> dict:
        return {"status": "accepted", "broker_order_id": f"SIM-{order['symbol']}-001"}

    async def close_all_positions(self) -> dict:
        return {"status": "closed"}


class ZerodhaBroker(SimulatedBroker):
    name = "zerodha"


class AngelOneBroker(SimulatedBroker):
    name = "angel_one"


class BinanceBroker(SimulatedBroker):
    name = "binance"


class InteractiveBrokersAdapter(SimulatedBroker):
    name = "interactive_brokers"


class MT5Broker(SimulatedBroker):
    name = "mt5"
