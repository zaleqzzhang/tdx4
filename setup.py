from setuptools import setup, find_packages

setup(
    name="quant-backtest",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        'pandas>=1.5.0',
        'numpy>=1.21.0',
        'matplotlib>=3.5.0',
        'seaborn>=0.11.0',
        'yfinance>=0.1.70',
        'tushare>=1.2.85',
        'click>=8.0.0',
        'tabulate>=0.9.0',
        'python-dateutil>=2.8.0',
        'pytz>=2021.3',
        'streamlit>=1.28.0',
        'plotly>=5.15.0'
    ],
    entry_points={
        'console_scripts': [
            'quant-backtest=quant_backtest.cli:main',
            'quant-backtest-web=run_web:main',
        ],
    },
    author="Quant Trader",
    description="A quantitative strategy backtesting framework",
    python_requires=">=3.8",
)
