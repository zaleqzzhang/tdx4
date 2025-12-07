"""
Visualization tools for backtest results
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import List, Optional, Dict, Any
import numpy as np
from ..backtest.engine import BacktestResult
from ..strategies.base_strategy import Order, Signal

# Set up plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")


class BacktestVisualizer:
    """Visualization tools for backtest results"""

    def __init__(self, figsize: tuple = (12, 8)):
        self.figsize = figsize

    def plot_price_with_signals(self, data: pd.DataFrame, signals: List[Order],
                               title: str = "Price Chart with Trading Signals") -> plt.Figure:
        """
        Plot price chart with buy/sell signals

        Args:
            data: Price data DataFrame
            signals: List of trading signals
            title: Chart title

        Returns:
            Matplotlib figure
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize, sharex=True,
                                      gridspec_kw={'height_ratios': [3, 1]})

        # Plot price data
        ax1.plot(data.index, data['close'], label='Close Price', linewidth=1.5, color='black')

        # Add moving averages if available
        if 'SMA_20' in data.columns:
            ax1.plot(data.index, data['SMA_20'], label='SMA 20', linewidth=1, alpha=0.7)
        if 'SMA_50' in data.columns:
            ax1.plot(data.index, data['SMA_50'], label='SMA 50', linewidth=1, alpha=0.7)

        # Plot signals
        buy_signals = [s for s in signals if s.signal == Signal.BUY]
        sell_signals = [s for s in signals if s.signal == Signal.SELL]

        if buy_signals:
            buy_dates = [s.timestamp for s in buy_signals]
            buy_prices = [s.price for s in buy_signals]
            ax1.scatter(buy_dates, buy_prices, marker='^', color='green',
                       s=100, label='Buy Signal', zorder=5)

        if sell_signals:
            sell_dates = [s.timestamp for s in sell_signals]
            sell_prices = [s.price for s in sell_signals]
            ax1.scatter(sell_dates, sell_prices, marker='v', color='red',
                       s=100, label='Sell Signal', zorder=5)

        ax1.set_title(title)
        ax1.set_ylabel('Price')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # Volume subplot
        if 'volume' in data.columns:
            ax2.bar(data.index, data['volume'], color='blue', alpha=0.6, width=1)
            ax2.set_ylabel('Volume')
            ax2.set_xlabel('Date')
            ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        return fig

    def plot_portfolio_value(self, result: BacktestResult,
                           title: str = "Portfolio Value Over Time") -> plt.Figure:
        """
        Plot portfolio value over time

        Args:
            result: BacktestResult object
            title: Chart title

        Returns:
            Matplotlib figure
        """
        if not result.portfolio_history:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.text(0.5, 0.5, 'No portfolio history available',
                   ha='center', va='center', transform=ax.transAxes)
            return fig

        history_df = pd.DataFrame(result.portfolio_history)
        history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
        history_df = history_df.set_index('timestamp').sort_index()

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize, sharex=True,
                                      gridspec_kw={'height_ratios': [3, 1]})

        # Portfolio value
        ax1.plot(history_df.index, history_df['total_value'],
                label='Portfolio Value', linewidth=2, color='blue')
        ax1.axhline(y=result.initial_cash, color='red', linestyle='--',
                   alpha=0.7, label='Initial Capital')

        # Add drawdown periods
        cumulative = (1 + history_df['total_value'].pct_change().fillna(0)).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max

        ax1.fill_between(history_df.index, history_df['total_value'],
                        history_df['total_value'].where(drawdown < -0.05,
                        history_df['total_value'].min()),
                        where=(drawdown < -0.05), color='red', alpha=0.3,
                        label='Drawdown > 5%')

        ax1.set_title(title)
        ax1.set_ylabel('Portfolio Value ($)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

        # Daily returns
        daily_returns = history_df['total_value'].pct_change().fillna(0)
        ax2.plot(history_df.index, daily_returns, color='green', alpha=0.7)
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.5)
        ax2.fill_between(history_df.index, daily_returns, 0,
                        where=(daily_returns >= 0), color='green', alpha=0.3)
        ax2.fill_between(history_df.index, daily_returns, 0,
                        where=(daily_returns < 0), color='red', alpha=0.3)

        ax2.set_ylabel('Daily Return')
        ax2.set_xlabel('Date')
        ax2.grid(True, alpha=0.3)
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.1%}'))

        plt.tight_layout()
        return fig

    def plot_returns_distribution(self, result: BacktestResult,
                                title: str = "Returns Distribution") -> plt.Figure:
        """
        Plot histogram of daily returns

        Args:
            result: BacktestResult object
            title: Chart title

        Returns:
            Matplotlib figure
        """
        if not result.portfolio_history:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.text(0.5, 0.5, 'No portfolio history available',
                   ha='center', va='center', transform=ax.transAxes)
            return fig

        history_df = pd.DataFrame(result.portfolio_history)
        history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
        history_df = history_df.set_index('timestamp').sort_index()

        daily_returns = history_df['total_value'].pct_change().fillna(0).dropna()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=self.figsize)

        # Returns histogram
        ax1.hist(daily_returns, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
        ax1.axvline(daily_returns.mean(), color='red', linestyle='--',
                   label=f'Mean: {daily_returns.mean():.3%}')
        ax1.axvline(daily_returns.median(), color='green', linestyle='--',
                   label=f'Median: {daily_returns.median():.3%}')
        ax1.set_title('Daily Returns Distribution')
        ax1.set_xlabel('Daily Return')
        ax1.set_ylabel('Frequency')
        ax1.legend()
        ax1.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.1%}'))

        # Q-Q plot (simplified)
        sorted_returns = np.sort(daily_returns)
        normal_quantiles = np.random.normal(0, daily_returns.std(), len(sorted_returns))
        normal_quantiles = np.sort(normal_quantiles)

        ax2.scatter(normal_quantiles, sorted_returns, alpha=0.6, color='purple')
        # Add reference line
        min_val = min(normal_quantiles.min(), sorted_returns.min())
        max_val = max(normal_quantiles.max(), sorted_returns.max())
        ax2.plot([min_val, max_val], [min_val, max_val], 'r--', alpha=0.7)
        ax2.set_title('Q-Q Plot (vs Normal Distribution)')
        ax2.set_xlabel('Theoretical Normal Quantiles')
        ax2.set_ylabel('Sample Quantiles')
        ax2.grid(True, alpha=0.3)

        fig.suptitle(title)
        plt.tight_layout()
        return fig

    def plot_drawdown_chart(self, result: BacktestResult,
                           title: str = "Drawdown Analysis") -> plt.Figure:
        """
        Plot drawdown chart

        Args:
            result: BacktestResult object
            title: Chart title

        Returns:
            Matplotlib figure
        """
        if not result.portfolio_history:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.text(0.5, 0.5, 'No portfolio history available',
                   ha='center', va='center', transform=ax.transAxes)
            return fig

        history_df = pd.DataFrame(result.portfolio_history)
        history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
        history_df = history_df.set_index('timestamp').sort_index()

        # Calculate drawdown
        cumulative = (1 + history_df['total_value'].pct_change().fillna(0)).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max

        fig, ax = plt.subplots(figsize=self.figsize)

        ax.fill_between(history_df.index, drawdown * 100, 0,
                       color='red', alpha=0.3, label='Drawdown')
        ax.plot(history_df.index, drawdown * 100, color='red', linewidth=1)

        ax.set_title(title)
        ax.set_ylabel('Drawdown (%)')
        ax.set_xlabel('Date')
        ax.legend()
        ax.grid(True, alpha=0.3)

        # Add horizontal lines for reference
        ax.axhline(y=-5, color='orange', linestyle='--', alpha=0.7, label='-5%')
        ax.axhline(y=-10, color='red', linestyle='--', alpha=0.7, label='-10%')

        plt.tight_layout()
        return fig

    def plot_technical_indicators(self, data: pd.DataFrame,
                                 title: str = "Technical Indicators") -> plt.Figure:
        """
        Plot technical indicators

        Args:
            data: Price data with technical indicators
            title: Chart title

        Returns:
            Matplotlib figure
        """
        fig, axes = plt.subplots(3, 1, figsize=(self.figsize[0], self.figsize[1] * 1.2),
                                sharex=True)

        # Price and MAs
        axes[0].plot(data.index, data['close'], label='Close', linewidth=1.5)
        if 'SMA_20' in data.columns:
            axes[0].plot(data.index, data['SMA_20'], label='SMA 20', alpha=0.7)
        if 'EMA_12' in data.columns:
            axes[0].plot(data.index, data['EMA_12'], label='EMA 12', alpha=0.7)
        if 'EMA_26' in data.columns:
            axes[0].plot(data.index, data['EMA_26'], label='EMA 26', alpha=0.7)
        axes[0].set_title('Price & Moving Averages')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)

        # RSI
        if 'RSI' in data.columns:
            axes[1].plot(data.index, data['RSI'], color='purple', label='RSI')
            axes[1].axhline(y=70, color='red', linestyle='--', alpha=0.7, label='Overbought (70)')
            axes[1].axhline(y=30, color='green', linestyle='--', alpha=0.7, label='Oversold (30)')
            axes[1].set_title('RSI')
            axes[1].set_ylabel('RSI')
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)

        # Bollinger Bands
        if 'BB_upper' in data.columns and 'BB_lower' in data.columns:
            axes[2].plot(data.index, data['close'], label='Close', linewidth=1)
            axes[2].plot(data.index, data['BB_upper'], label='Upper Band', alpha=0.7)
            axes[2].plot(data.index, data['BB_middle'], label='Middle Band', alpha=0.7)
            axes[2].plot(data.index, data['BB_lower'], label='Lower Band', alpha=0.7)
            axes[2].fill_between(data.index, data['BB_upper'], data['BB_lower'],
                               alpha=0.1, color='blue')
            axes[2].set_title('Bollinger Bands')
            axes[2].legend()
            axes[2].grid(True, alpha=0.3)

        axes[-1].set_xlabel('Date')
        fig.suptitle(title)
        plt.tight_layout()
        return fig

    def save_figure(self, fig: plt.Figure, filename: str, dpi: int = 300):
        """Save figure to file"""
        fig.savefig(filename, dpi=dpi, bbox_inches='tight')
        plt.close(fig)
