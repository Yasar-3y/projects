import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

def analyze_portfolio(tickers, days=90):
    print(f"Fetching live market data for the last {days} days...")
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Download stock data
    portfolio_data = pd.DataFrame()
    for ticker in tickers:
        stock = yf.download(ticker, start=start_date, end=end_date, progress=False)
        portfolio_data[ticker] = stock['Close']
    
    # Calculate daily returns and volatility (risk)
    daily_returns = portfolio_data.pct_change().dropna()
    volatility = daily_returns.std() * 100 
    
    print("\n--- PORTFOLIO RISK ANALYSIS ---")
    for ticker in tickers:
        print(f"{ticker} Volatility (Risk): {volatility[ticker]:.2f}%")
        
    # Plot the normalized performance
    normalized_data = (portfolio_data / portfolio_data.iloc[0]) * 100
    
    plt.figure(figsize=(10, 6))
    for ticker in tickers:
        plt.plot(normalized_data.index, normalized_data[ticker], label=ticker, linewidth=2)
        
    plt.title('Portfolio Performance (Normalized to 100)', fontsize=14)
    plt.xlabel('Date')
    plt.ylabel('Growth (%)')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    print("\nVisualizing data... Close the graph window to end the script.")
    plt.show()

if __name__ == "__main__":
    # You can change these to any company tickers you want!
    my_portfolio = ['AAPL', 'MSFT', 'RELIANCE.NS', 'TCS.NS']
    analyze_portfolio(my_portfolio)