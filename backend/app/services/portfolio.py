class PortfolioService:
    def current_exposure(self) -> float:
        return 1.8

    def mock_equity_curve(self) -> list[dict[str, float | int]]:
        equity = 100000
        curve = []
        for step in range(30):
            equity += 250 - (step % 5) * 40
            curve.append({"step": step + 1, "equity": round(equity, 2)})
        return curve


portfolio_service = PortfolioService()
