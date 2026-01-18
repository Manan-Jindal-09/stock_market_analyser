# Quick Start Guide

## Installation Steps

1. **Install Python** (if not already installed)
   - Download from https://www.python.org/downloads/
   - Make sure to check "Add Python to PATH" during installation

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### Windows:
Double-click `run.bat` or run in command prompt:
```bash
streamlit run stock_analyzer.py
```

### Mac/Linux:
```bash
chmod +x run.sh
./run.sh
```

Or directly:
```bash
streamlit run stock_analyzer.py
```

## First Use

1. The application will open in your default web browser
2. In the sidebar, enter a stock symbol (e.g., "TCS")
3. Select the exchange (NSE or BSE)
4. Choose a time period
5. Click "Fetch & Analyze"
6. Wait for the analysis to complete
7. Explore all the sections:
   - Basic Price Statistics
   - Returns Analysis
   - Trading Recommendation
   - Trend Analysis
   - Risk Indicators
   - Risk-Reward Analysis
   - Interactive Charts
   - Export options

## Common Stock Symbols

- **TCS** - Tata Consultancy Services
- **RELIANCE** - Reliance Industries
- **INFY** - Infosys
- **HDFC** - HDFC Bank
- **ICICIBANK** - ICICI Bank
- **WIPRO** - Wipro
- **HCLTECH** - HCL Technologies
- **BHARTIARTL** - Bharti Airtel
- **SBIN** - State Bank of India
- **TATAMOTORS** - Tata Motors

## Troubleshooting

**Problem:** "Module not found" error
**Solution:** Run `pip install -r requirements.txt` again

**Problem:** Can't fetch stock data
**Solution:** 
- Check your internet connection
- Verify the stock symbol is correct
- Try a different time period
- Some stocks may not be available on the selected exchange

**Problem:** Charts not displaying
**Solution:**
- Refresh the browser
- Check browser console for errors
- Ensure all packages are installed correctly

**Problem:** PDF generation fails
**Solution:**
- Ensure you have write permissions
- Check if the reports directory exists
- Reinstall reportlab: `pip install reportlab --upgrade`

## Tips

1. **For better analysis:** Use longer time periods (1 year, 5 years) for more reliable indicators
2. **For day trading:** Use shorter periods (1 day, 1 week) for recent trends
3. **Compare stocks:** Run analysis for multiple stocks and compare recommendations
4. **Save reports:** Use the export features to save your analysis for future reference
5. **Risk assessment:** Always check the risk indicators before making trading decisions

## Need Help?

- Check the main README.md for detailed documentation
- Review the code comments in stock_analyzer.py
- Ensure all dependencies are correctly installed
