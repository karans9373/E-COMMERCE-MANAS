from collections import Counter


class LearningService:
    def summarize_trade_patterns(self, trades: list[dict]) -> dict:
        tags = Counter()
        pnl_by_setup: dict[str, float] = {}
        for trade in trades:
            setup = trade.get("setup", "unknown")
            tags.update(trade.get("tags", []))
            pnl_by_setup[setup] = pnl_by_setup.get(setup, 0.0) + trade.get("pnl", 0.0)

        best_setup = max(pnl_by_setup.items(), key=lambda item: item[1])[0] if pnl_by_setup else "unknown"
        return {
            "best_setup": best_setup,
            "common_tags": tags.most_common(5),
            "setup_pnl": pnl_by_setup,
        }


learning_service = LearningService()
