"""
Bollinger Bands Strategy
"""

import pandas as pd
from typing import List, Dict, Any, Optional
from .base_strategy import BaseStrategy, Signal, Order, OrderType


class BollingerBandsStrategy(BaseStrategy):
    """
    Bollinger Bands Mean Reversion Strategy

    Buy when price touches lower band
    Sell when price touches upper band
    """

    def __init__(self, period: int = 20, std_dev: float = 2.0,
                 parameters: Optional[Dict[str, Any]] = None):
        name = f"BB_{period}_{std_dev}"
        super().__init__(name, parameters)
        self.period = period
        self.std_dev = std_dev

    def generate_signals(self, data: pd.DataFrame) -> List[Order]:
        """
        Generate signals based on Bollinger Bands

        Args:
            data: Market data with OHLCV

        Returns:
            List of trading orders
        """
        if data.empty:
            return []

        signals = []
        symbol = data['symbol'].iloc[0] if 'symbol' in data.columns else 'UNKNOWN'

        # Calculate Bollinger Bands if not already present
        if 'BB_middle' not in data.columns:
            data = data.copy()
            data['BB_middle'] = data['close'].rolling(window=self.period).mean()
            data['BB_std'] = data['close'].rolling(window=self.period).std()
            data['BB_upper'] = data['BB_middle'] + (data['BB_std'] * self.std_dev)
            data['BB_lower'] = data['BB_middle'] - (data['BB_std'] * self.std_dev)

        # Generate signals based on price touching bands
        close = data['close']
        upper_band = data['BB_upper']
        lower_band = data['BB_lower']

        for idx in data.index:
            if pd.isna(upper_band.loc[idx]) or pd.isna(lower_band.loc[idx]):
                continue

            current_position = self.get_position(symbol)
            current_price = close.loc[idx]

            # Buy when price touches lower band (oversold)
            if current_price <= lower_band.loc[idx] and current_position <= 0:
                order = Order(
                    symbol=symbol,
                    signal=Signal.BUY,
                    quantity=100,  # Fixed quantity for simplicity
                    price=current_price,
                    timestamp=idx
                )
                signals.append(order)
                self.update_position(symbol, current_position + 100)

            # Sell when price touches upper band (overbought)
            elif current_price >= upper_band.loc[idx] and current_position > 0:
                order = Order(
                    symbol=symbol,
                    signal=Signal.SELL,
                    quantity=current_position,
                    price=current_price,
                    timestamp=idx
                )
                signals.append(order)
                self.update_position(symbol, 0)

        return signals
