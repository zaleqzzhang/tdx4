"""
Backtesting engine core
"""

import pandas as pd
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from ..strategies.base_strategy import BaseStrategy, Order, Signal
from ..data.data_processor import DataProcessor
from .portfolio import Portfolio

logger = logging.getLogger(__name__)


class BacktestResult:
    """Container for backtest results"""

    def __init__(self, initial_cash: float = 100000.0):
        self.initial_cash = initial_cash
        self.portfolio_history: List[Dict] = []
        self.trades: List[Dict] = []
        self.signals: List[Order] = []
        self.final_portfolio_value: float = 0.0
        self.total_return: float = 0.0
        self.annualized_return: float = 0.0
        self.volatility: float = 0.0
        self.sharpe_ratio: float = 0.0
        self.max_drawdown: float = 0.0
        self.win_rate: float = 0.0
        self.total_trades: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert results to dictionary"""
        return {
            'final_portfolio_value': self.final_portfolio_value,
            'total_return': self.total_return,
            'annualized_return': self.annualized_return,
            'volatility': self.volatility,
            'sharpe_ratio': self.sharpe_ratio,
            'max_drawdown': self.max_drawdown,
            'win_rate': self.win_rate,
            'total_trades': self.total_trades,
        }


class BacktestEngine:
    """Core backtesting engine"""

    def __init__(self, initial_cash: float = 100000.0,
                 commission_rate: float = 0.0003):
        self.initial_cash = initial_cash
        self.commission_rate = commission_rate
        self.portfolio = Portfolio(initial_cash, commission_rate)

    def run_backtest(self, strategy: BaseStrategy, data: pd.DataFrame,
                    start_date: Optional[str] = None,
                    end_date: Optional[str] = None) -> BacktestResult:
        """
        Run backtest for a strategy on given data

        Args:
            strategy: Trading strategy to backtest
            data: Market data DataFrame
            start_date: Backtest start date (YYYY-MM-DD)
            end_date: Backtest end date (YYYY-MM-DD)

        Returns:
            BacktestResult object with detailed results
        """
        # Reset strategy and portfolio
        strategy.reset()
        self.portfolio.reset()

        # Prepare data
        if data.empty:
            logger.warning("Empty data provided for backtest")
            return BacktestResult(self.initial_cash)

        # Filter date range if specified
        if start_date or end_date:
            data = self._filter_date_range(data, start_date, end_date)

        if data.empty:
            logger.warning("No data in specified date range")
            return BacktestResult(self.initial_cash)

        # Add technical indicators
        data = DataProcessor.add_technical_indicators(data)

        # Sort data by date
        data = data.sort_index()

        result = BacktestResult(self.initial_cash)
        trades = []

        # Process each trading day
        for current_date in data.index:
            current_data = data.loc[:current_date]

            # Get current prices
            current_prices = {}
            for symbol in data['symbol'].unique():
                symbol_data = data[data['symbol'] == symbol]
                if not symbol_data.empty and current_date in symbol_data.index:
                    current_prices[symbol] = symbol_data.loc[current_date, 'close']

            # Update portfolio prices
            self.portfolio.update_prices(current_prices, current_date)

            # Generate signals
            signals = strategy.generate_signals(current_data)

            # Execute orders
            for order in signals:
                if order.timestamp == current_date:
                    if order.symbol in current_prices:
                        success = self.portfolio.execute_order(order, current_prices[order.symbol])
                        if success:
                            # Record trade
                            trade = {
                                'timestamp': order.timestamp,
                                'symbol': order.symbol,
                                'signal': order.signal.name,
                                'quantity': order.quantity,
                                'price': order.price or current_prices[order.symbol],
                                'commission': abs(order.quantity * (order.price or current_prices[order.symbol]) * self.commission_rate)
                            }
                            trades.append(trade)
                            result.signals.append(order)

        # Compile results
        result.portfolio_history = self.portfolio.get_history()
        result.trades = trades
        result.final_portfolio_value = self.portfolio.get_portfolio_value()
        result.total_return = (result.final_portfolio_value - self.initial_cash) / self.initial_cash

        # Calculate performance metrics
        if result.portfolio_history:
            self._calculate_performance_metrics(result)

        result.total_trades = len(trades)

        return result

    def _filter_date_range(self, data: pd.DataFrame, start_date: Optional[str],
                          end_date: Optional[str]) -> pd.DataFrame:
        """Filter data by date range"""
        if not isinstance(data.index, pd.DatetimeIndex):
            return data

        mask = True
        if start_date:
            start = pd.to_datetime(start_date)
            mask = mask & (data.index >= start)
        if end_date:
            end = pd.to_datetime(end_date)
            mask = mask & (data.index <= end)

        return data[mask]

    def _calculate_performance_metrics(self, result: BacktestResult):
        """Calculate performance metrics from portfolio history"""
        history_df = pd.DataFrame(result.portfolio_history)
        if history_df.empty:
            return

        history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
        history_df = history_df.set_index('timestamp')
        history_df = history_df.sort_index()

        # Daily returns
        history_df['daily_return'] = history_df['total_value'].pct_change()

        # Annualized return
        if len(history_df) > 1:
            total_days = (history_df.index[-1] - history_df.index[0]).days
            if total_days > 0:
                result.annualized_return = (1 + result.total_return) ** (365 / total_days) - 1

        # Volatility (annualized)
        if len(history_df) > 1:
            daily_volatility = history_df['daily_return'].std()
            result.volatility = daily_volatility * (252 ** 0.5)  # 252 trading days

        # Sharpe ratio
        if result.volatility > 0:
            risk_free_rate = 0.02  # Assume 2% risk-free rate
            result.sharpe_ratio = (result.annualized_return - risk_free_rate) / result.volatility

        # Maximum drawdown
        cumulative = (1 + history_df['daily_return']).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        result.max_drawdown = drawdown.min()

        # Win rate from trades
        if result.trades:
            winning_trades = sum(1 for trade in result.trades
                                if trade['signal'] == 'SELL')  # Simplified: count sell trades as potential wins
            result.win_rate = winning_trades / len(result.trades) if result.trades else 0.0
