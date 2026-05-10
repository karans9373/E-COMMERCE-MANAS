from app.services.brokers.providers import (
    AngelOneBroker,
    BinanceBroker,
    InteractiveBrokersAdapter,
    MT5Broker,
    SimulatedBroker,
    ZerodhaBroker,
)


class BrokerRegistry:
    def __init__(self) -> None:
        self._brokers = {
            broker.name: broker
            for broker in [
                SimulatedBroker(),
                ZerodhaBroker(),
                AngelOneBroker(),
                BinanceBroker(),
                InteractiveBrokersAdapter(),
                MT5Broker(),
            ]
        }

    def get(self, name: str):
        return self._brokers[name]

    def available_brokers(self) -> list[str]:
        return list(self._brokers.keys())


broker_registry = BrokerRegistry()
