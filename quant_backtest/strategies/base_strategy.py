"""
Base strategy interface and abstract classes
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from enum import Enum
import pandas as pd


class Signal(Enum):
    """Trading signals"""
    BUY = 1
    SELL = -1
    HOLD = 0


class OrderType(Enum):
    """Order types"""
    MARKET = "market"
    LIMIT = "limit"


class Order:
    """Trading order representation"""

    def __init__(self, symbol: str, signal: Signal, quantity: float,
                 price: Optional[float] = None, order_type: OrderType = OrderType.MARKET,
                 timestamp: Optional[pd.Timestamp] = None):
        self.symbol = symbol
        self.signal = signal
        self.quantity = quantity
        self.price = price
        self.order_type = order_type
        self.timestamp = timestamp

    def __repr__(self):
        return f"Order({self.symbol}, {self.signal.name}, qty={self.quantity}, price={self.price})"


class BaseStrategy(ABC):
    """
    Abstract base class for trading strategies

    All strategies must implement the generate_signals method
    """

    def __init__(self, name: str, parameters: Optional[Dict[str, Any]] = None):
        self.name = name
        self.parameters = parameters or {}
        self.position = {}  # Current positions: symbol -> quantity

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> List[Order]:
        """
        Generate trading signals based on market data

        Args:
            data: Market data DataFrame with OHLCV and technical indicators

        Returns:
            List of Order objects representing trading signals
        """
        pass

    def update_position(self, symbol: str, quantity: float):
        """
        Update current position for a symbol

        Args:
            symbol: Stock symbol
            quantity: Position quantity (positive for long, negative for short)
        """
        self.position[symbol] = quantity

    def get_position(self, symbol: str) -> float:
        """
        Get current position for a symbol

        Args:
            symbol: Stock symbol

        Returns:
            Current position quantity
        """
        return self.position.get(symbol, 0.0)

    def reset(self):
        """Reset strategy state"""
        self.position = {}

    def get_parameters(self) -> Dict[str, Any]:
        """Get strategy parameters"""
        return self.parameters.copy()

    def set_parameters(self, parameters: Dict[str, Any]):
        """Set strategy parameters"""
        self.parameters.update(parameters)
