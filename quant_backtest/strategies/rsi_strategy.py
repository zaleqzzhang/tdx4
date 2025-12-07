"""
RSI (Relative Strength Index) Strategy
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from .base_strategy import BaseStrategy, Signal, Order, OrderType


class RSIStrategy(BaseStrategy):
    """
    RSI-based trading strategy

    Buy when RSI < oversold_threshold
    Sell when RSI > overbought_threshold
    """

    def __init__(self, rsi_period: int = 14, oversold_threshold: float = 30,
                 overbought_threshold: float = 70, parameters: Optional[Dict[str, Any]] = None):
        name = f"RSI_{rsi_period}_{oversold_threshold}_{overbought_threshold}"
        super().__init__(name, parameters)
        self.rsi_period = rsi_period
        self.oversold_threshold = oversold_threshold
        self.overbought_threshold = overbought_threshold

    def _calculate_rsi(self, prices: pd.Series, period: int) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def generate_signals(self, data: pd.DataFrame) -> List[Order]:
        """
        Generate signals based on RSI levels

        Args:
            data: Market data with OHLCV

        Returns:
            List of trading orders
        """
        if data.empty:
            return []

        signals = []
        symbol = data['symbol'].iloc[0] if 'symbol' in data.columns else 'UNKNOWN'

        # Calculate RSI if not already present
        if 'RSI' not in data.columns:
            data = data.copy()
            data['RSI'] = self._calculate_rsi(data['close'], self.rsi_period)

        rsi = data['RSI']

        # Generate signals
        for idx in data.index:
            if pd.isna(rsi.loc[idx]):
                continue

            current_position = self.get_position(symbol)
            current_rsi = rsi.loc[idx]

            if current_rsi <= self.oversold_threshold and current_position <= 0:
                # Buy signal - oversold
                order = Order(
                    symbol=symbol,
                    signal=Signal.BUY,
                    quantity=100,  # Fixed quantity for simplicity
                    price=data.loc[idx, 'close'],
                    timestamp=idx
                )
                signals.append(order)
                self.update_position(symbol, current_position + 100)

            elif current_rsi >= self.overbought_threshold and current_position > 0:
                # Sell signal - overbought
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
