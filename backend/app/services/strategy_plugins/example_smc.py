from app.services.strategy_plugins.base import StrategyPlugin


class SMCConfluencePlugin(StrategyPlugin):
    name = "smc_confluence"

    def describe(self) -> dict:
        return {
            "name": self.name,
            "markets": ["equity", "forex", "indices", "commodities"],
            "features": [
                "liquidity sweep",
                "fair value gap",
                "break of structure",
                "multi-timeframe confluence",
            ],
        }
