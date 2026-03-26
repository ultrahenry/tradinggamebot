# Trading Bot

A Python-based trading bot for the RIT (Rotman Interactive Trader) simulation that implements configurable trading strategies to maximize profits.

## Features

- **Modular Strategy System**: Easily add, remove, or modify trading strategies
- **Market Making**: Places limit orders inside the spread to capture bid-ask profits
- **Arbitrage**: Exploits price differences between related securities
- **Real-time Execution**: Monitors market data and executes trades during active case periods

## Strategies Included

1. **MarketMakingStrategy**: For single tickers
   - Parameters: ticker, spread_threshold, quantity, offset
   - Places buy orders above best bid, sell orders below best ask

2. **ArbitrageStrategy**: For pairs of tickers
   - Parameters: ticker1, ticker2, quantity
   - Executes arbitrage when ask of one < bid of the other

## Configuration

In `main.py`, modify the `strategies` list to adjust or add strategies:

```python
strategies = [
    MarketMakingStrategy("CRZY", spread_threshold=0.05, quantity=10, offset=0.01),
    ArbitrageStrategy("CRZY_A", "CRZY_M", quantity=10)
]
```

## Requirements

- Python 3.8+
- RIT Client installed and running
- Dependencies listed in requirements.txt

## Setup

1. Install RIT Client and start it
2. Update `main.py` with your API key and desired tickers/strategies
3. Install dependencies: `pip install -r requirements.txt`

## Running

1. Start a case in RIT Client
2. Run: `python main.py`

The bot will automatically start trading when tick >= 5 and stop before tick 295.

## Additional bots (case-based)

A new `bots/` folder includes six case-specific bot implementations and an orchestrator:
- `bots/base.py`: shared API and bot engine
- `bots/vwap_bot.py`: AT1 - VWAP Strategies
- `bots/relative_pe_bot.py`: EV1 - Relative PE Valuation
- `bots/principal_bot.py`: LT1 - Trading as a Principal
- `bots/illiquid_orders_bot.py`: LT2 - Orders in Illiquid Markets
- `bots/price_discovery_bot.py`: PD0 - Price Discovery
- `bots/asymmetric_info_bot.py`: PD2 - Asymmetric Information
- `bots/orchestrator.py`: single launcher with `--strategy` / `--ticker`

## Running the orchestrator

```bash
python bots/orchestrator.py --api-key YOUR_API_KEY --strategy vwap
```

Override ticker if needed:

```bash
python bots/orchestrator.py --api-key YOUR_API_KEY --strategy illiquid --ticker LT2
```

## Customization

You can create new strategy classes by inheriting from `TradingStrategy` and implementing the `execute` method. This gives you full flexibility to implement advanced algorithms based on the book strategies or your own ideas.