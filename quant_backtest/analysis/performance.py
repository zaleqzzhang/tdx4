"""
Performance analysis and metrics calculation
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from ..backtest.engine import BacktestResult
import warnings


class PerformanceAnalyzer:
    """Analyze backtest performance with detailed metrics"""

    def __init__(self, risk_free_rate: float = 0.02):
        self.risk_free_rate = risk_free_rate

    def analyze_result(self, result: BacktestResult) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of backtest results

        Args:
            result: BacktestResult object

        Returns:
            Dictionary with detailed performance metrics
        """
        if not result.portfolio_history:
            return {}

        # Convert portfolio history to DataFrame
        history_df = pd.DataFrame(result.portfolio_history)
        history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
        history_df = history_df.set_index('timestamp').sort_index()

        # Calculate returns
        history_df['daily_return'] = history_df['total_value'].pct_change().fillna(0)
        history_df['cumulative_return'] = (1 + history_df['daily_return']).cumprod() - 1

        analysis = {}

        # Basic metrics
        analysis.update(self._calculate_basic_metrics(history_df, result))

        # Risk metrics (pass analysis to access annualized_return)
        analysis.update(self._calculate_risk_metrics(history_df, analysis))

        # Trade analysis
        analysis.update(self._calculate_trade_metrics(result))

        # Benchmark comparison (if available)
        # analysis.update(self._calculate_benchmark_metrics(history_df, benchmark_data))

        # Monthly/annual breakdown
        analysis.update(self._calculate_periodic_returns(history_df))

        return analysis

    def _calculate_basic_metrics(self, history_df: pd.DataFrame,
                                result: BacktestResult) -> Dict[str, Any]:
        """Calculate basic performance metrics"""
        metrics = {}

        # Total return
        initial_value = result.initial_cash if hasattr(result, 'initial_cash') else history_df['total_value'].iloc[0]
        final_value = result.final_portfolio_value
        metrics['total_return'] = (final_value - initial_value) / initial_value

        # Annualized return
        if len(history_df) > 1:
            days = (history_df.index[-1] - history_df.index[0]).days
            if days > 0:
                metrics['annualized_return'] = (1 + metrics['total_return']) ** (365 / days) - 1
            else:
                metrics['annualized_return'] = 0.0
        else:
            metrics['annualized_return'] = 0.0

        # Total trading days
        metrics['total_days'] = len(history_df)

        # Best/worst day
        metrics['best_day'] = history_df['daily_return'].max()
        metrics['worst_day'] = history_df['daily_return'].min()

        # Average daily return
        metrics['avg_daily_return'] = history_df['daily_return'].mean()

        return metrics

    def _calculate_risk_metrics(self, history_df: pd.DataFrame, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate risk-related metrics"""
        metrics = {}

        # Volatility (annualized)
        daily_volatility = history_df['daily_return'].std()
        metrics['volatility'] = daily_volatility * np.sqrt(252)  # 252 trading days

        # Sharpe ratio
        excess_returns = history_df['daily_return'] - self.risk_free_rate / 252
        if excess_returns.std() > 0:
            metrics['sharpe_ratio'] = excess_returns.mean() / excess_returns.std() * np.sqrt(252)
        else:
            metrics['sharpe_ratio'] = 0.0

        # Sortino ratio (downside deviation)
        downside_returns = history_df['daily_return'][history_df['daily_return'] < 0]
        if len(downside_returns) > 0:
            downside_volatility = downside_returns.std() * np.sqrt(252)
            if downside_volatility > 0:
                metrics['sortino_ratio'] = (history_df['daily_return'].mean() * 252 - self.risk_free_rate) / downside_volatility
            else:
                metrics['sortino_ratio'] = 0.0
        else:
            metrics['sortino_ratio'] = float('inf')  # No downside risk

        # Maximum drawdown
        cumulative = (1 + history_df['daily_return']).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        metrics['max_drawdown'] = drawdown.min()

        # Calmar ratio
        annualized_return = analysis.get('annualized_return', 0.0)
        if abs(metrics['max_drawdown']) > 0:
            metrics['calmar_ratio'] = annualized_return / abs(metrics['max_drawdown'])
        else:
            metrics['calmar_ratio'] = float('inf')

        # Value at Risk (95% confidence)
        metrics['var_95'] = np.percentile(history_df['daily_return'], 5)

        # Expected shortfall (CVaR)
        var_95_returns = history_df['daily_return'][history_df['daily_return'] <= metrics['var_95']]
        metrics['expected_shortfall'] = var_95_returns.mean() if len(var_95_returns) > 0 else 0.0

        return metrics

    def _calculate_trade_metrics(self, result: BacktestResult) -> Dict[str, Any]:
        """Calculate trade-related metrics"""
        metrics = {}

        if not result.trades:
            return {
                'total_trades': 0,
                'win_rate': 0.0,
                'avg_win': 0.0,
                'avg_loss': 0.0,
                'profit_factor': 0.0,
                'avg_trade_duration': 0,
                'largest_win': 0.0,
                'largest_loss': 0.0
            }

        trades_df = pd.DataFrame(result.trades)

        # Basic trade counts
        metrics['total_trades'] = len(result.trades)

        # Calculate individual trade P&L
        # This is a simplified calculation - in reality you'd track entry/exit pairs
        buy_trades = trades_df[trades_df['signal'] == 'BUY']
        sell_trades = trades_df[trades_df['signal'] == 'SELL']

        if len(sell_trades) > 0:
            # Simplified: assume each sell closes a position
            # In a real system, you'd match buys and sells properly
            avg_sell_price = sell_trades['price'].mean()
            avg_buy_price = buy_trades['price'].mean() if len(buy_trades) > 0 else avg_sell_price

            # Mock P&L calculation (simplified)
            trade_pnls = []
            for _, sell_trade in sell_trades.iterrows():
                pnl = (sell_trade['price'] - avg_buy_price) * sell_trade['quantity']
                trade_pnls.append(pnl)

            if trade_pnls:
                winning_trades = [pnl for pnl in trade_pnls if pnl > 0]
                losing_trades = [pnl for pnl in trade_pnls if pnl < 0]

                metrics['win_rate'] = len(winning_trades) / len(trade_pnls)
                metrics['avg_win'] = np.mean(winning_trades) if winning_trades else 0.0
                metrics['avg_loss'] = abs(np.mean(losing_trades)) if losing_trades else 0.0
                metrics['profit_factor'] = (sum(winning_trades) / abs(sum(losing_trades))) if losing_trades else float('inf')
                metrics['largest_win'] = max(winning_trades) if winning_trades else 0.0
                metrics['largest_loss'] = min(losing_trades) if losing_trades else 0.0
            else:
                metrics.update({
                    'win_rate': 0.0,
                    'avg_win': 0.0,
                    'avg_loss': 0.0,
                    'profit_factor': 0.0,
                    'largest_win': 0.0,
                    'largest_loss': 0.0
                })
        else:
            metrics.update({
                'win_rate': 0.0,
                'avg_win': 0.0,
                'avg_loss': 0.0,
                'profit_factor': 0.0,
                'largest_win': 0.0,
                'largest_loss': 0.0
            })

        # Average trade duration (simplified)
        if len(trades_df) > 1:
            durations = trades_df['timestamp'].diff().dropna().dt.days
            metrics['avg_trade_duration'] = durations.mean()
        else:
            metrics['avg_trade_duration'] = 0

        return metrics

    def _calculate_periodic_returns(self, history_df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate monthly and annual returns"""
        metrics = {}

        # Monthly returns
        monthly_returns = history_df['total_value'].resample('M').last().pct_change()
        metrics['monthly_returns'] = monthly_returns.dropna().tolist()

        # Annual returns
        annual_returns = history_df['total_value'].resample('Y').last().pct_change()
        metrics['annual_returns'] = annual_returns.dropna().tolist()

        # Best/worst months
        if len(monthly_returns) > 0:
            metrics['best_month'] = monthly_returns.max()
            metrics['worst_month'] = monthly_returns.min()
            metrics['positive_months'] = (monthly_returns > 0).sum()
            metrics['total_months'] = len(monthly_returns)

        return metrics
