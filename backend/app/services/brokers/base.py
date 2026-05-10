from abc import ABC, abstractmethod


class BrokerAdapter(ABC):
    name: str

    @abstractmethod
    async def place_order(self, order: dict) -> dict:
        raise NotImplementedError

    @abstractmethod
    async def close_all_positions(self) -> dict:
        raise NotImplementedError
