"""
Portfolio and position management
"""

import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime
from ..strategies.base_strategy import Order, Signal


class Position:
    """Represents a trading position"""

    def __init__(self, symbol: str, quantity: float, entry_price: float,
                 entry_date: datetime):
        self.symbol = symbol
        self.quantity = quantity
        self.entry_price = entry_price
        self.entry_date = entry_date
        self.current_price = entry_price

    @property
    def market_value(self) -> float:
        """Current market value of the position"""
        return self.quantity * self.current_price

    @property
    def unrealized_pnl(self) -> float:
        """Unrealized profit/loss"""
        return self.quantity * (self.current_price - self.entry_price)

    @property
    def side(self) -> str:
        """Position side: 'long' or 'short'"""
        return 'long' if self.quantity > 0 else 'short'


class Portfolio:
    """Portfolio management class"""

    def __init__(self, initial_cash: float = 100000.0,
                 commission_rate: float = 0.0003):  # 0.03% commission
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.positions: Dict[str, Position] = {}
        self.commission_rate = commission_rate

        # Track portfolio history
        self.history: List[Dict] = []

    def execute_order(self, order: Order, current_price: float) -> bool:
        """
        Execute a trading order

        Args:
            order: Order to execute
            current_price: Current market price

        Returns:
            True if order was executed successfully
        """
        execution_price = order.price if order.price else current_price

        if order.signal == Signal.BUY:
            # Calculate total cost including commission
            cost = order.quantity * execution_price
            commission = cost * self.commission_rate
            total_cost = cost + commission

            if total_cost > self.cash:
                return False  # Insufficient funds

            # Execute buy order
            self.cash -= total_cost

            if order.symbol in self.positions:
                # Add to existing position
                existing_pos = self.positions[order.symbol]
                total_quantity = existing_pos.quantity + order.quantity
                total_cost_basis = (existing_pos.quantity * existing_pos.entry_price +
                                  order.quantity * execution_price)
                avg_price = total_cost_basis / total_quantity

                self.positions[order.symbol] = Position(
                    order.symbol, total_quantity, avg_price, order.timestamp
                )
            else:
                # New position
                self.positions[order.symbol] = Position(
                    order.symbol, order.quantity, execution_price, order.timestamp
                )

        elif order.signal == Signal.SELL:
            if order.symbol not in self.positions:
                return False  # No position to sell

            position = self.positions[order.symbol]
            if abs(order.quantity) > abs(position.quantity):
                return False  # Insufficient position size

            # Calculate proceeds
            proceeds = order.quantity * execution_price
            commission = abs(proceeds) * self.commission_rate
            net_proceeds = proceeds - commission

            self.cash += net_proceeds

            # Update position
            remaining_quantity = position.quantity - order.quantity
            if abs(remaining_quantity) < 1e-6:  # Close position
                del self.positions[order.symbol]
            else:
                position.quantity = remaining_quantity

        return True

    def update_prices(self, prices: Dict[str, float], timestamp: datetime):
        """
        Update current prices for all positions

        Args:
            prices: Dictionary of symbol -> price
            timestamp: Current timestamp
        """
        for symbol, price in prices.items():
            if symbol in self.positions:
                self.positions[symbol].current_price = price

        # Record portfolio snapshot
        self._record_snapshot(timestamp)

    def _record_snapshot(self, timestamp: datetime):
        """Record current portfolio state"""
        total_value = self.cash
        for position in self.positions.values():
            total_value += position.market_value

        snapshot = {
            'timestamp': timestamp,
            'cash': self.cash,
            'total_value': total_value,
            'positions': {
                symbol: {
                    'quantity': pos.quantity,
                    'entry_price': pos.entry_price,
                    'current_price': pos.current_price,
                    'market_value': pos.market_value,
                    'unrealized_pnl': pos.unrealized_pnl
                }
                for symbol, pos in self.positions.items()
            }
        }

        self.history.append(snapshot)

    def get_portfolio_value(self) -> float:
        """Get current total portfolio value"""
        total_value = self.cash
        for position in self.positions.values():
            total_value += position.market_value
        return total_value

    def get_positions(self) -> Dict[str, Position]:
        """Get current positions"""
        return self.positions.copy()

    def get_history(self) -> List[Dict]:
        """Get portfolio history"""
        return self.history.copy()

    def reset(self):
        """Reset portfolio to initial state"""
        self.cash = self.initial_cash
        self.positions = {}
        self.history = []
