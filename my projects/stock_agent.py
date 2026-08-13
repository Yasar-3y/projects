import yfinance as yf
from datetime import datetime

class StockAnalysisAgent:
    def __init__(self, ticker_symbol):
        self.ticker_symbol = ticker_symbol.upper()
        self.memory_log = []

    def log(self, action: str, detail: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {action}: {detail}"
        self.memory_log.append(entry)
        print(entry)

    def run(self):
        self.log("THOUGHT", f"Initializing Autonomous Stock Market Agent for ticker: {self.ticker_symbol}")
        self.log("ACTION", f"Connecting to market data feed to fetch historical prices for {self.ticker_symbol}...")
        
        try:
            stock = yf.Ticker(self.ticker_symbol)
            hist = stock.history(period="3mo")
            
            if hist.empty:
                self.log("ERROR", f"No data found for ticker '{self.ticker_symbol}'. Please verify the symbol.")
                return self.memory_log
            
            current_price = hist['Close'].iloc[-1]
            currency_symbol = "₹" if "NS" in self.ticker_symbol or "BO" in self.ticker_symbol else "$"
            self.log("OBSERVATION", f"Fetched latest close price: {currency_symbol}{current_price:.2f}")
            
            # Technical Indicators: 20-day and 50-day Simple Moving Averages (SMA)
            self.log("THOUGHT", "Calculating technical indicators (20-day and 50-day Simple Moving Averages)...")
            sma_20 = hist['Close'].rolling(window=20).mean().iloc[-1]
            sma_50 = hist['Close'].rolling(window=50).mean().iloc[-1]
            
            self.log("OBSERVATION", f"20-Day SMA: {currency_symbol}{sma_20:.2f} | 50-Day SMA: {currency_symbol}{sma_50:.2f}")
            
            # Heuristic decision logic for momentum trading
            self.log("THOUGHT", "Evaluating trend momentum and generating trading signal...")
            if current_price > sma_20 and sma_20 > sma_50:
                signal = "STRONG BUY (Bullish Trend Momentum)"
            elif current_price < sma_20 and sma_20 < sma_50:
                signal = "STRONG SELL (Bearish Trend Downturn)"
            else:
                signal = "HOLD / NEUTRAL (Market Consolidation Phase)"
            
            summary = f"Analysis complete for {self.ticker_symbol}. Recommended Action: {signal}"
            self.log("FINAL_ANSWER", summary)
            return self.memory_log
            
        except Exception as e:
            self.log("ERROR", f"Failed to retrieve or process market data: {str(e)}")
            return self.memory_log

if __name__ == "__main__":
    print("📈 ==================================================")
    print("📈 Autonomous Stock Technical Analysis Agent Active")
    print("📈 ==================================================\n")
    
    # You can change this ticker to any stock (e.g., 'AAPL', 'TSLA', 'RELIANCE.NS', 'TCS.NS')
    target_ticker = "TCS.NS" 
    
    agent = StockAnalysisAgent(target_ticker)
    agent.run()