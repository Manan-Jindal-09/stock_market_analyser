# Stock Analyzer - Comprehensive Stock Analysis Tool

A powerful web application built with Python and Streamlit that fetches live stock data from NSE (National Stock Exchange) and BSE (Bombay Stock Exchange), performs comprehensive technical analysis, and provides actionable trading recommendations.

## Features

### 📊 Data Fetching
- Fetch live stock data from both NSE and BSE
- Support for multiple time periods: 1 Day, 1 Week, 1 Month, 6 Months, 1 Year, 5 Years
- Automatic data saving to CSV format

### 📈 Basic Price Statistics
- Current Price
- Highest Price
- Lowest Price
- Average Price
- Opening Price
- Volume Analysis

### 💰 Returns Calculator
- Total Return (Percentage and Amount)
- Daily Returns
- Annualized Volatility
- Return Distribution Analysis

### 🔧 Technical Indicators
- **Moving Averages**: SMA 20, SMA 50, EMA 12, EMA 26
- **RSI (Relative Strength Index)**: Momentum indicator
- **MACD (Moving Average Convergence Divergence)**: Trend-following indicator
- **Bollinger Bands**: Volatility indicator

### 📊 Trend Detection
- Automatic trend identification (Uptrend, Downtrend, Sideways)
- Strong trend detection based on multiple indicators

### ⚠️ Risk Analysis
- Risk Level Assessment (High/Medium/Low)
- Volatility Analysis
- Maximum Drawdown
- Sharpe Ratio
- Risk-Reward Ratio

### 🎯 Trading Recommendations
- **BUY/SELL/HOLD** recommendations based on multiple technical indicators
- Detailed reasoning for each recommendation
- Risk-adjusted suggestions

### 📊 Visualizations
- Interactive price charts with moving averages
- Bollinger Bands visualization
- RSI indicator charts
- MACD charts with histogram
- Volume analysis
- Price distribution histograms
- Returns distribution analysis

### 📄 Report Generation
- Export data to CSV
- Generate comprehensive PDF reports
- Download analysis summaries

## Installation

1. **Clone or download this repository**

2. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the Streamlit application:**
   ```bash
   streamlit run stock_analyzer.py
   ```

2. **The application will open in your browser automatically**

3. **Enter stock information:**
   - Enter the stock symbol (e.g., TCS, RELIANCE, INFY, HDFC)
   - Select the exchange (NSE or BSE)
   - Choose the time period for analysis

4. **Click "Fetch & Analyze"** to get comprehensive analysis

5. **View results:**
   - Basic price statistics
   - Returns analysis
   - Trading recommendations
   - Trend analysis
   - Risk indicators
   - Interactive charts
   - Technical indicators

6. **Export data:**
   - Save raw data to CSV
   - Generate PDF reports
   - Download CSV summaries

## Example Stock Symbols

### NSE Stocks:
- TCS (Tata Consultancy Services)
- RELIANCE (Reliance Industries)
- INFY (Infosys)
- HDFC (HDFC Bank)
- ICICIBANK (ICICI Bank)
- WIPRO (Wipro)
- HCLTECH (HCL Technologies)

### BSE Stocks:
- Use the same symbols but select BSE as the exchange

## Features Breakdown

### Technical Indicators Explained

1. **Moving Averages (MA)**
   - Simple Moving Average (SMA): Average price over a period
   - Exponential Moving Average (EMA): Weighted average giving more importance to recent prices

2. **RSI (Relative Strength Index)**
   - Range: 0-100
   - Above 70: Overbought (potential sell signal)
   - Below 30: Oversold (potential buy signal)

3. **MACD (Moving Average Convergence Divergence)**
   - Shows relationship between two moving averages
   - Bullish when MACD crosses above signal line
   - Bearish when MACD crosses below signal line

4. **Bollinger Bands**
   - Upper and lower bands around price
   - Price near upper band: Potential overbought
   - Price near lower band: Potential oversold

### Recommendation Logic

The system uses a scoring mechanism based on:
- RSI levels (oversold/overbought)
- MACD signals (bullish/bearish crossover)
- Price position relative to moving averages
- Bollinger Band position
- Overall trend direction
- Risk level

**Scoring:**
- Score ≥ 3: **BUY** recommendation
- Score ≤ -3: **SELL** recommendation
- Otherwise: **HOLD** recommendation

## File Structure

```
analyser/
├── stock_analyzer.py      # Main application file
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── saved_data/          # Directory for saved CSV files (created automatically)
└── reports/             # Directory for PDF reports (created automatically)
```

## Requirements

- Python 3.7 or higher
- All packages listed in `requirements.txt`

## Notes

- Stock data is fetched in real-time using Yahoo Finance API
- For NSE stocks, the symbol is automatically appended with `.NS`
- For BSE stocks, the symbol is automatically appended with `.BO`
- Some stocks may not be available on both exchanges
- Internet connection is required for fetching live data

## Troubleshooting

1. **If data fetch fails:**
   - Verify the stock symbol is correct
   - Check your internet connection
   - Try a different time period
   - Some stocks may not be available on the selected exchange

2. **If charts don't display:**
   - Ensure all dependencies are installed
   - Check browser console for errors

3. **If PDF generation fails:**
   - Ensure reportlab is properly installed
   - Check write permissions in the reports directory

## Disclaimer

This tool is for educational and informational purposes only. Stock trading involves risk, and past performance does not guarantee future results. Always do your own research and consult with financial advisors before making investment decisions. The recommendations provided by this tool are based on technical analysis only and should not be considered as financial advice.

## License

This project is open source and available for educational purposes.
