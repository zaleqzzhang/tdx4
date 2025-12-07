"""
Configuration settings for Quant Backtest Framework
量化回测框架配置文件
"""

import os
from typing import Dict, Any

# Default settings
DEFAULT_CONFIG = {
    # Data settings
    'default_data_source': 'tushare',
    'default_start_date': '2023-01-01',
    'default_end_date': '2024-01-01',

    # Backtest settings
    'default_initial_cash': 100000.0,
    'default_commission_rate': 0.0003,

    # Strategy settings
    'default_strategies': {
        'moving_average': {
            'fast_period': 5,
            'slow_period': 20
        },
        'rsi': {
            'rsi_period': 14,
            'oversold_threshold': 30,
            'overbought_threshold': 70
        },
        'bollinger_bands': {
            'period': 20,
            'std_dev': 2.0
        }
    },

    # UI settings
    'chart_style': 'seaborn-v0_8',
    'default_chart_colors': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],

    # API settings (if using external services)
    'tushare_token': os.getenv('TUSHARE_TOKEN', 'c165ea66e926fffcb6e41c8e119ad4be6942f8fd9e81a51975333aad'),  # Set via environment variable
    'alpha_vantage_key': os.getenv('ALPHA_VANTAGE_KEY', ''),

    # Performance settings
    'max_data_points': 10000,  # Maximum data points to process
    'cache_data': True,  # Whether to cache downloaded data
    'cache_dir': '.quant_cache',

    # Logging settings
    'log_level': 'DEBUG',
    'log_file': 'quant_backtest.log'
}

def get_config(key: str = None) -> Any:
    """
    Get configuration value

    Args:
        key: Configuration key, if None returns all config

    Returns:
        Configuration value or full config dict
    """
    if key is None:
        return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.get(key)

def update_config(updates: Dict[str, Any]) -> None:
    """
    Update configuration settings

    Args:
        updates: Dictionary of settings to update
    """
    DEFAULT_CONFIG.update(updates)
