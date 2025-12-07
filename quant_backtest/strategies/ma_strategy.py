"""
Moving Average Crossover Strategy
"""

import pandas as pd
from typing import List, Dict, Any, Optional
from .base_strategy import BaseStrategy, Signal, Order, OrderType


class MovingAverageStrategy(BaseStrategy):
    """
    Moving Average Crossover Strategy

    Generates buy signals when fast MA crosses above slow MA
    Generates sell signals when fast MA crosses below slow MA
    """

    def __init__(self, fast_period: int = 5, slow_period: int = 20,
                 parameters: Optional[Dict[str, Any]] = None):
        name = f"MA_{fast_period}_{slow_period}"
        super().__init__(name, parameters)
        self.fast_period = fast_period
        self.slow_period = slow_period

    def generate_signals(self, data: pd.DataFrame) -> List[Order]:
        """
        Generate signals based on MA crossover

        Args:
            data: Market data with OHLCV

        Returns:
            List of trading orders
        """
        if data.empty:
            return []

        signals = []
        symbol = data['symbol'].iloc[0] if 'symbol' in data.columns else 'UNKNOWN'

        # Calculate moving averages if not already present
        if f'SMA_{self.fast_period}' not in data.columns:
            data = data.copy()
            data[f'SMA_{self.fast_period}'] = data['close'].rolling(window=self.fast_period).mean()
            data[f'SMA_{self.slow_period}'] = data['close'].rolling(window=self.slow_period).mean()

        # Generate crossover signals
        fast_ma = data[f'SMA_{self.fast_period}']
        slow_ma = data[f'SMA_{self.slow_period}']

        # Find crossover points
        prev_fast = fast_ma.shift(1)
        prev_slow = slow_ma.shift(1)

        # Bullish crossover: fast MA crosses above slow MA
        bullish_cross = (fast_ma > slow_ma) & (prev_fast <= prev_slow)

        # Bearish crossover: fast MA crosses below slow MA
        bearish_cross = (fast_ma < slow_ma) & (prev_fast >= prev_slow)

        # Generate orders
        for idx in data.index:
            current_position = self.get_position(symbol)

            if bullish_cross.loc[idx] and current_position <= 0:
                # Buy signal
                order = Order(
                    symbol=symbol,
                    signal=Signal.BUY,
                    quantity=100,  # Fixed quantity for simplicity
                    price=data.loc[idx, 'close'],
                    timestamp=idx
                )
                signals.append(order)
                self.update_position(symbol, current_position + 100)

            elif bearish_cross.loc[idx] and current_position > 0:
                # Sell signal
                order = Order(
                    symbol=symbol,
                    signal=Signal.SELL,
                    quantity=current_position,
                    price=data.loc[idx, 'close'],
                    timestamp=idx
                )
                signals.append(order)
                self.update_position(symbol, 0)

        return signals
