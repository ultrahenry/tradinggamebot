#!/usr/bin/env python3
"""
Trading Bot for RIT Simulation

This bot connects to the RIT REST API to place bid/ask orders
and maximize profits from bid-ask spreads via configurable strategies.
"""

import sys
import time
import logging
import requests
from typing import Dict, List, Optional
from abc import ABC, abstractmethod

# RIT API class
class RITAPI:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({'X-API-key': api_key})

    def get_case(self) -> Dict:
        resp = self.session.get(f"{self.base_url}/case")
        if resp.ok:
            return resp.json()
        else:
            raise Exception(f"Failed to get case: {resp.text}")

    def get_market_data(self, ticker: str) -> Dict:
        resp = self.session.get(f"{self.base_url}/securities/book", params={'ticker': ticker})
        if resp.ok:
            data = resp.json()
            # Assume data has 'bids' and 'asks' lists, sorted by price
            bids = data.get('bids', [])
            asks = data.get('asks', [])
            best_bid = bids[0]['price'] if bids else None
            best_ask = asks[0]['price'] if asks else None
            return {'bid': best_bid, 'ask': best_ask}
        else:
            raise Exception(f"Failed to get market data: {resp.text}")

    def place_order(self, ticker: str, order_type: str, quantity: int, action: str, price: Optional[float] = None) -> bool:
        params = {
            'ticker': ticker,
            'type': order_type,
            'quantity': quantity,
            'action': action
        }
        if price is not None:
            params['price'] = price
        resp = self.session.post(f"{self.base_url}/orders", params=params)
        return resp.ok

    def cancel_order(self, order_id: int) -> bool:
        resp = self.session.delete(f"{self.base_url}/orders/{order_id}")
        return resp.ok

# Strategy base class
class TradingStrategy(ABC):
    @abstractmethod
    def execute(self, api: RITAPI, market_data: Dict[str, Dict]) -> None:
        pass

# Market Making Strategy
class MarketMakingStrategy(TradingStrategy):
    def __init__(self, ticker: str, spread_threshold: float = 0.05, quantity: int = 10, offset: float = 0.01):
        self.ticker = ticker
        self.spread_threshold = spread_threshold
        self.quantity = quantity
        self.offset = offset

    def execute(self, api: RITAPI, market_data: Dict[str, Dict]) -> None:
        data = market_data.get(self.ticker)
        if not data:
            return
        bid = data['bid']
        ask = data['ask']
        if bid is None or ask is None:
            return
        spread = ask - bid
        if spread > self.spread_threshold:
            # Place limit buy at bid + offset, limit sell at ask - offset
            buy_price = bid + self.offset
            sell_price = ask - self.offset
            api.place_order(self.ticker, 'LIMIT', self.quantity, 'BUY', buy_price)
            api.place_order(self.ticker, 'LIMIT', self.quantity, 'SELL', sell_price)
            logging.info(f"Market Making: Placed orders for {self.ticker}: buy at {buy_price}, sell at {sell_price}")

# Arbitrage Strategy (for two tickers)
class ArbitrageStrategy(TradingStrategy):
    def __init__(self, ticker1: str, ticker2: str, quantity: int = 10):
        self.ticker1 = ticker1
        self.ticker2 = ticker2
        self.quantity = quantity

    def execute(self, api: RITAPI, market_data: Dict[str, Dict]) -> None:
        data1 = market_data.get(self.ticker1)
        data2 = market_data.get(self.ticker2)
        if not data1 or not data2:
            return
        bid1, ask1 = data1['bid'], data1['ask']
        bid2, ask2 = data2['bid'], data2['ask']
        if None in [bid1, ask1, bid2, ask2]:
            return

        # Check for arbitrage: if ask1 < bid2, buy ticker1 and sell ticker2
        if ask1 < bid2:
            api.place_order(self.ticker1, 'MARKET', self.quantity, 'BUY')
            api.place_order(self.ticker2, 'MARKET', self.quantity, 'SELL')
            logging.info(f"Arbitrage: Buy {self.ticker1} at {ask1}, Sell {self.ticker2} at {bid2}")
            time.sleep(0.1)
        # If ask2 < bid1, buy ticker2 and sell ticker1
        elif ask2 < bid1:
            api.place_order(self.ticker2, 'MARKET', self.quantity, 'BUY')
            api.place_order(self.ticker1, 'MARKET', self.quantity, 'SELL')
            logging.info(f"Arbitrage: Buy {self.ticker2} at {ask2}, Sell {self.ticker1} at {bid1}")
            time.sleep(0.1)

class TradingBot:
    def __init__(self, api: RITAPI, strategies: List[TradingStrategy]):
        self.api = api
        self.strategies = strategies

    def run(self):
        logging.info("Starting trading bot...")
        while True:
            try:
                case = self.api.get_case()
                tick = case['tick']
                if tick < 5 or tick > 295:  # Wait for case to start and end early
                    time.sleep(1)
                    continue

                # Get market data for all tickers
                market_data = {}
                for strategy in self.strategies:
                    if hasattr(strategy, 'ticker'):
                        if strategy.ticker not in market_data:
                            market_data[strategy.ticker] = self.api.get_market_data(strategy.ticker)
                    elif hasattr(strategy, 'ticker1') and hasattr(strategy, 'ticker2'):
                        if strategy.ticker1 not in market_data:
                            market_data[strategy.ticker1] = self.api.get_market_data(strategy.ticker1)
                        if strategy.ticker2 not in market_data:
                            market_data[strategy.ticker2] = self.api.get_market_data(strategy.ticker2)

                # Execute strategies
                for strategy in self.strategies:
                    strategy.execute(self.api, market_data)

                time.sleep(0.1)  # Adjust frequency
            except Exception as e:
                logging.error(f"Error: {e}")
                time.sleep(1)

def main():
    logging.basicConfig(level=logging.INFO)
    # TODO: Replace with actual API key and tickers
    api = RITAPI("http://localhost:9999/v1/", "YOUR_API_KEY")

    # Configure strategies - user can adjust these
    strategies = [
        MarketMakingStrategy("CRZY", spread_threshold=0.05, quantity=10, offset=0.01),
        ArbitrageStrategy("CRZY_A", "CRZY_M", quantity=10)
    ]

    bot = TradingBot(api, strategies)
    bot.run()

if __name__ == "__main__":
    main()