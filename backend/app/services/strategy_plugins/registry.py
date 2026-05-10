from app.services.strategy_plugins.example_smc import SMCConfluencePlugin


class StrategyPluginRegistry:
    def __init__(self) -> None:
        self._plugins = {plugin.name: plugin for plugin in [SMCConfluencePlugin()]}

    def available(self) -> list[dict]:
        return [plugin.describe() for plugin in self._plugins.values()]


strategy_plugin_registry = StrategyPluginRegistry()
