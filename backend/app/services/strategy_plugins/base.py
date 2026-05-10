from abc import ABC, abstractmethod


class StrategyPlugin(ABC):
    name: str

    @abstractmethod
    def describe(self) -> dict:
        raise NotImplementedError
