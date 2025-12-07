"""
Strategy factory for creating trading strategies
"""

from typing import Dict, Any, Type
from .base_strategy import BaseStrategy
from .ma_strategy import MovingAverageStrategy
from .rsi_strategy import RSIStrategy
from .bollinger_strategy import BollingerBandsStrategy
from .sentiment_strategy import SentimentStrategy


class StrategyFactory:
    """Factory class for creating trading strategies"""

    _strategies = {
        'moving_average': MovingAverageStrategy,
        'rsi': RSIStrategy,
        'bollinger_bands': BollingerBandsStrategy,
        'sentiment': SentimentStrategy,
    }

    @classmethod
    def create_strategy(cls, strategy_type: str, **kwargs) -> BaseStrategy:
        """
        Create a strategy instance

        Args:
            strategy_type: Type of strategy ('moving_average', 'rsi', 'bollinger_bands')
            **kwargs: Strategy-specific parameters

        Returns:
            Strategy instance

        Raises:
            ValueError: If strategy type is not supported
        """
        if strategy_type not in cls._strategies:
            available = list(cls._strategies.keys())
            raise ValueError(f"Unsupported strategy type: {strategy_type}. "
                           f"Available types: {available}")

        strategy_class = cls._strategies[strategy_type]
        return strategy_class(**kwargs)

    @classmethod
    def list_strategies(cls) -> Dict[str, Type[BaseStrategy]]:
        """List all available strategies"""
        return cls._strategies.copy()

    @classmethod
    def get_strategy_info(cls, strategy_type: str) -> Dict[str, Any]:
        """Get information about a specific strategy"""
        if strategy_type not in cls._strategies:
            return {}

        strategy_class = cls._strategies[strategy_type]

        # Get default parameters from strategy init
        import inspect
        sig = inspect.signature(strategy_class.__init__)
        params = {}
        for name, param in sig.parameters.items():
            if name != 'self' and name != 'parameters':
                params[name] = param.default if param.default != param.empty else None

        return {
            'name': strategy_type,
            'class': strategy_class.__name__,
            'parameters': params,
            'description': strategy_class.__doc__.strip() if strategy_class.__doc__ else ""
        }
