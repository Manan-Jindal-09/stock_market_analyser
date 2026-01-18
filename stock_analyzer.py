"""
Stock Analysis Application
Fetches live stock data from NSE and BSE, performs technical analysis,
and provides buy/sell/hold recommendations.
"""

import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
from ta.trend import MACD, SMAIndicator, EMAIndicator
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands
import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Stock Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .buy-signal {
        color: #00cc00;
        font-weight: bold;
    }
    .sell-signal {
        color: #ff0000;
        font-weight: bold;
    }
    .hold-signal {
        color: #ffaa00;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

class StockAnalyzer:
    def __init__(self):
        self.data = None
        self.symbol = None
        self.exchange = None
        
    def fetch_stock_data(self, symbol, exchange, period):
        """Fetch stock data from NSE or BSE"""
        try:
            # Map period to yfinance period
            period_map = {
                "1 Day": "1d",
                "1 Week": "5d",
                "1 Month": "1mo",
                "6 Months": "6mo",
                "1 Year": "1y",
                "5 Years": "5y"
            }
            
            # For NSE stocks, add .NS suffix, for BSE add .BO
            if exchange == "NSE":
                ticker = f"{symbol}.NS"
            else:
                ticker = f"{symbol}.BO"
            
            # Calculate start date based on period
            period_days = {
                "1 Day": 1,
                "1 Week": 7,
                "1 Month": 30,
                "6 Months": 180,
                "1 Year": 365,
                "5 Years": 1825
            }
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=period_days[period])
            
            # Fetch data
            stock = yf.Ticker(ticker)
            data = stock.history(start=start_date, end=end_date)
            
            if data.empty:
                # Try without exchange suffix
                stock = yf.Ticker(symbol)
                data = stock.history(start=start_date, end=end_date)
            
            if data.empty:
                st.error(f"Could not fetch data for {symbol}. Please check the symbol.")
                return None
                
            self.data = data
            self.symbol = symbol
            self.exchange = exchange
            return data
            
        except Exception as e:
            st.error(f"Error fetching data: {str(e)}")
            return None
    
    def calculate_basic_stats(self):
        """Calculate basic price statistics"""
        if self.data is None or self.data.empty:
            return None
        
        stats = {
            'Current Price': self.data['Close'].iloc[-1],
            'Highest Price': self.data['High'].max(),
            'Lowest Price': self.data['Low'].min(),
            'Average Price': self.data['Close'].mean(),
            'Opening Price': self.data['Open'].iloc[0],
            'Volume': self.data['Volume'].iloc[-1],
            'Average Volume': self.data['Volume'].mean()
        }
        return stats
    
    def calculate_returns(self):
        """Calculate returns"""
        if self.data is None or self.data.empty:
            return None
        
        returns = {
            'Total Return': ((self.data['Close'].iloc[-1] - self.data['Close'].iloc[0]) / self.data['Close'].iloc[0]) * 100,
            'Total Return Amount': self.data['Close'].iloc[-1] - self.data['Close'].iloc[0],
            'Daily Returns': self.data['Close'].pct_change().dropna(),
            'Volatility': self.data['Close'].pct_change().std() * np.sqrt(252) * 100  # Annualized
        }
        return returns
    
    def calculate_indicators(self):
        """Calculate technical indicators"""
        if self.data is None or self.data.empty:
            return None
        
        close = self.data['Close']
        
        # Moving Averages
        sma_20 = SMAIndicator(close=close, window=20)
        sma_50 = SMAIndicator(close=close, window=50)
        ema_12 = EMAIndicator(close=close, window=12)
        ema_26 = EMAIndicator(close=close, window=26)
        
        # RSI
        rsi = RSIIndicator(close=close, window=14)
        
        # MACD
        macd = MACD(close=close)
        
        # Bollinger Bands
        bb = BollingerBands(close=close, window=20, window_dev=2)
        
        indicators = {
            'SMA_20': sma_20.sma_indicator(),
            'SMA_50': sma_50.sma_indicator(),
            'EMA_12': ema_12.ema_indicator(),
            'EMA_26': ema_26.ema_indicator(),
            'RSI': rsi.rsi(),
            'MACD': macd.macd(),
            'MACD_Signal': macd.macd_signal(),
            'MACD_Histogram': macd.macd_diff(),
            'BB_Upper': bb.bollinger_hband(),
            'BB_Middle': bb.bollinger_mavg(),
            'BB_Lower': bb.bollinger_lband()
        }
        
        return indicators
    
    def detect_trend(self, indicators):
        """Detect trend direction"""
        if indicators is None or self.data is None:
            return None
        
        close = self.data['Close']
        sma_20 = indicators['SMA_20']
        sma_50 = indicators['SMA_50']
        rsi = indicators['RSI']
        
        # Get latest values
        current_price = close.iloc[-1]
        sma_20_current = sma_20.iloc[-1] if not pd.isna(sma_20.iloc[-1]) else current_price
        sma_50_current = sma_50.iloc[-1] if not pd.isna(sma_50.iloc[-1]) else current_price
        rsi_current = rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50
        
        # Trend detection logic
        if current_price > sma_20_current > sma_50_current:
            if rsi_current > 50:
                trend = "Strong Uptrend"
            else:
                trend = "Uptrend"
        elif current_price < sma_20_current < sma_50_current:
            if rsi_current < 50:
                trend = "Strong Downtrend"
            else:
                trend = "Downtrend"
        else:
            trend = "Sideways"
        
        return trend
    
    def calculate_risk_indicators(self, returns):
        """Calculate risk indicators"""
        if returns is None or self.data is None:
            return None
        
        close = self.data['Close']
        daily_returns = returns['Daily Returns']
        
        # Calculate various risk metrics
        risk_metrics = {
            'Volatility (Annualized)': returns['Volatility'],
            'Max Drawdown': ((close.cummax() - close) / close.cummax()).max() * 100,
            'Sharpe Ratio': (daily_returns.mean() / daily_returns.std()) * np.sqrt(252) if daily_returns.std() > 0 else 0,
            'Beta': 1.0,  # Simplified, would need market data for actual beta
            'Risk Level': 'Medium'
        }
        
        # Determine risk level
        volatility = risk_metrics['Volatility (Annualized)']
        if volatility > 30:
            risk_metrics['Risk Level'] = 'High'
        elif volatility < 15:
            risk_metrics['Risk Level'] = 'Low'
        else:
            risk_metrics['Risk Level'] = 'Medium'
        
        return risk_metrics
    
    def generate_recommendation(self, indicators, trend, risk_metrics, returns):
        """Generate buy/sell/hold recommendation"""
        if indicators is None or trend is None:
            return None, None
        
        close = self.data['Close']
        rsi = indicators['RSI']
        macd = indicators['MACD']
        macd_signal = indicators['MACD_Signal']
        sma_20 = indicators['SMA_20']
        bb_upper = indicators['BB_Upper']
        bb_lower = indicators['BB_Lower']
        
        # Get latest values
        current_price = close.iloc[-1]
        rsi_current = rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50
        macd_current = macd.iloc[-1] if not pd.isna(macd.iloc[-1]) else 0
        macd_signal_current = macd_signal.iloc[-1] if not pd.isna(macd_signal.iloc[-1]) else 0
        sma_20_current = sma_20.iloc[-1] if not pd.isna(sma_20.iloc[-1]) else current_price
        bb_upper_current = bb_upper.iloc[-1] if not pd.isna(bb_upper.iloc[-1]) else current_price
        bb_lower_current = bb_lower.iloc[-1] if not pd.isna(bb_lower.iloc[-1]) else current_price
        
        # Scoring system
        score = 0
        reasons = []
        
        # RSI signals
        if rsi_current < 30:
            score += 2
            reasons.append("RSI indicates oversold condition")
        elif rsi_current > 70:
            score -= 2
            reasons.append("RSI indicates overbought condition")
        elif 30 <= rsi_current <= 50:
            score += 1
            reasons.append("RSI in neutral to bullish zone")
        
        # MACD signals
        if macd_current > macd_signal_current:
            score += 1
            reasons.append("MACD bullish crossover")
        else:
            score -= 1
            reasons.append("MACD bearish signal")
        
        # Price vs Moving Average
        if current_price > sma_20_current:
            score += 1
            reasons.append("Price above 20-day SMA")
        else:
            score -= 1
            reasons.append("Price below 20-day SMA")
        
        # Bollinger Bands
        if current_price < bb_lower_current:
            score += 1
            reasons.append("Price near lower Bollinger Band (potential bounce)")
        elif current_price > bb_upper_current:
            score -= 1
            reasons.append("Price near upper Bollinger Band (potential reversal)")
        
        # Trend
        if "Uptrend" in trend:
            score += 1
            reasons.append(f"Trend: {trend}")
        elif "Downtrend" in trend:
            score -= 1
            reasons.append(f"Trend: {trend}")
        
        # Risk consideration
        if risk_metrics and risk_metrics['Risk Level'] == 'High':
            score -= 1
            reasons.append("High risk level")
        
        # Generate recommendation
        if score >= 3:
            recommendation = "BUY"
            recommendation_class = "buy-signal"
        elif score <= -3:
            recommendation = "SELL"
            recommendation_class = "sell-signal"
        else:
            recommendation = "HOLD"
            recommendation_class = "hold-signal"
        
        return recommendation, reasons
    
    def calculate_risk_reward(self, returns):
        """Calculate risk-reward ratio"""
        if returns is None or self.data is None:
            return None
        
        close = self.data['Close']
        daily_returns = returns['Daily Returns']
        
        # Calculate potential upside and downside
        current_price = close.iloc[-1]
        high_price = close.max()
        low_price = close.min()
        
        # Potential reward (distance to recent high)
        potential_reward = ((high_price - current_price) / current_price) * 100
        
        # Potential risk (distance to recent low)
        potential_risk = ((current_price - low_price) / current_price) * 100
        
        # Risk-reward ratio
        risk_reward_ratio = potential_reward / potential_risk if potential_risk > 0 else 0
        
        return {
            'Potential Reward (%)': potential_reward,
            'Potential Risk (%)': potential_risk,
            'Risk-Reward Ratio': risk_reward_ratio,
            'Assessment': 'Good' if risk_reward_ratio > 2 else 'Fair' if risk_reward_ratio > 1 else 'Poor'
        }
    
    def save_data(self, filename=None):
        """Save fetched data to CSV"""
        if self.data is None or self.data.empty:
            return None
        
        if filename is None:
            filename = f"{self.symbol}_{self.exchange}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        # Create data directory if it doesn't exist
        os.makedirs('saved_data', exist_ok=True)
        filepath = os.path.join('saved_data', filename)
        
        self.data.to_csv(filepath)
        return filepath
    
    def create_visualizations(self, indicators):
        """Create interactive visualizations"""
        if self.data is None or indicators is None:
            return None
        
        close = self.data['Close']
        dates = self.data.index
        
        # Create subplots
        fig = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            subplot_titles=('Price with Moving Averages & Bollinger Bands', 
                          'RSI', 
                          'MACD', 
                          'Volume'),
            row_heights=[0.4, 0.2, 0.2, 0.2]
        )
        
        # Price and Moving Averages
        fig.add_trace(
            go.Scatter(x=dates, y=close, name='Close Price', line=dict(color='blue')),
            row=1, col=1
        )
        
        if not indicators['SMA_20'].isna().all():
            fig.add_trace(
                go.Scatter(x=dates, y=indicators['SMA_20'], name='SMA 20', line=dict(color='orange', dash='dash')),
                row=1, col=1
            )
        
        if not indicators['SMA_50'].isna().all():
            fig.add_trace(
                go.Scatter(x=dates, y=indicators['SMA_50'], name='SMA 50', line=dict(color='red', dash='dash')),
                row=1, col=1
            )
        
        # Bollinger Bands
        if not indicators['BB_Upper'].isna().all():
            fig.add_trace(
                go.Scatter(x=dates, y=indicators['BB_Upper'], name='BB Upper', 
                          line=dict(color='gray', width=1), showlegend=False),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=dates, y=indicators['BB_Lower'], name='BB Lower', 
                          line=dict(color='gray', width=1), fill='tonexty', 
                          fillcolor='rgba(128,128,128,0.1)', showlegend=False),
                row=1, col=1
            )
        
        # RSI
        if not indicators['RSI'].isna().all():
            fig.add_trace(
                go.Scatter(x=dates, y=indicators['RSI'], name='RSI', line=dict(color='purple')),
                row=2, col=1
            )
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        
        # MACD
        if not indicators['MACD'].isna().all():
            fig.add_trace(
                go.Scatter(x=dates, y=indicators['MACD'], name='MACD', line=dict(color='blue')),
                row=3, col=1
            )
            fig.add_trace(
                go.Scatter(x=dates, y=indicators['MACD_Signal'], name='Signal', line=dict(color='red')),
                row=3, col=1
            )
            fig.add_trace(
                go.Bar(x=dates, y=indicators['MACD_Histogram'], name='Histogram'),
                row=3, col=1
            )
        
        # Volume
        fig.add_trace(
            go.Bar(x=dates, y=self.data['Volume'], name='Volume', marker_color='lightblue'),
            row=4, col=1
        )
        
        fig.update_layout(height=1000, showlegend=True, title_text=f"{self.symbol} ({self.exchange}) - Technical Analysis")
        fig.update_xaxes(title_text="Date", row=4, col=1)
        
        return fig

def generate_pdf_report(analyzer, stats, returns, indicators, trend, risk_metrics, recommendation, reasons, risk_reward):
    """Generate PDF report"""
    try:
        filename = f"report_{analyzer.symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        os.makedirs('reports', exist_ok=True)
        filepath = os.path.join('reports', filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title = Paragraph(f"Stock Analysis Report: {analyzer.symbol} ({analyzer.exchange})", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Basic Statistics
        story.append(Paragraph("Basic Price Statistics", styles['Heading2']))
        stats_data = [['Metric', 'Value']]
        for key, value in stats.items():
            if isinstance(value, float):
                stats_data.append([key, f"{value:.2f}"])
            else:
                stats_data.append([key, str(value)])
        
        stats_table = Table(stats_data)
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 12))
        
        # Returns
        story.append(Paragraph("Returns Analysis", styles['Heading2']))
        returns_data = [['Metric', 'Value']]
        returns_data.append(['Total Return (%)', f"{returns['Total Return']:.2f}"])
        returns_data.append(['Total Return Amount', f"{returns['Total Return Amount']:.2f}"])
        returns_data.append(['Volatility (Annualized %)', f"{returns['Volatility']:.2f}"])
        
        returns_table = Table(returns_data)
        returns_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(returns_table)
        story.append(Spacer(1, 12))
        
        # Recommendation
        story.append(Paragraph("Recommendation", styles['Heading2']))
        story.append(Paragraph(f"<b>Action: {recommendation}</b>", styles['Normal']))
        story.append(Paragraph("Reasons:", styles['Heading3']))
        for reason in reasons:
            story.append(Paragraph(f"• {reason}", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Risk Analysis
        if risk_metrics:
            story.append(Paragraph("Risk Analysis", styles['Heading2']))
            risk_data = [['Metric', 'Value']]
            for key, value in risk_metrics.items():
                if isinstance(value, float):
                    risk_data.append([key, f"{value:.2f}"])
                else:
                    risk_data.append([key, str(value)])
            
            risk_table = Table(risk_data)
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(risk_table)
            story.append(Spacer(1, 12))
        
        # Risk-Reward
        if risk_reward:
            story.append(Paragraph("Risk-Reward Analysis", styles['Heading2']))
            rr_data = [['Metric', 'Value']]
            for key, value in risk_reward.items():
                if isinstance(value, float):
                    rr_data.append([key, f"{value:.2f}"])
                else:
                    rr_data.append([key, str(value)])
            
            rr_table = Table(rr_data)
            rr_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(rr_table)
        
        doc.build(story)
        return filepath
    except Exception as e:
        st.error(f"Error generating PDF: {str(e)}")
        return None

def main():
    st.markdown('<h1 class="main-header">📈 Stock Analyzer</h1>', unsafe_allow_html=True)
    st.markdown("### Analyze stocks from NSE and BSE with comprehensive technical indicators")
    
    # Sidebar for inputs
    with st.sidebar:
        st.header("Stock Input")
        symbol = st.text_input("Enter Stock Symbol", value="TCS", help="Enter stock symbol like TCS, RELIANCE, INFY, etc.")
        exchange = st.selectbox("Select Exchange", ["NSE", "BSE"])
        period = st.selectbox("Select Time Period", ["1 Day", "1 Week", "1 Month", "6 Months", "1 Year", "5 Years"])
        
        fetch_button = st.button("Fetch & Analyze", type="primary", use_container_width=True)
    
    if fetch_button:
        if not symbol:
            st.error("Please enter a stock symbol")
            return
        
        with st.spinner(f"Fetching data for {symbol} from {exchange}..."):
            analyzer = StockAnalyzer()
            data = analyzer.fetch_stock_data(symbol.upper(), exchange, period)
        
        if data is not None and not data.empty:
            # Calculate all metrics
            with st.spinner("Calculating indicators and metrics..."):
                stats = analyzer.calculate_basic_stats()
                returns = analyzer.calculate_returns()
                indicators = analyzer.calculate_indicators()
                trend = analyzer.detect_trend(indicators)
                risk_metrics = analyzer.calculate_risk_indicators(returns)
                recommendation, reasons = analyzer.generate_recommendation(indicators, trend, risk_metrics, returns)
                risk_reward = analyzer.calculate_risk_reward(returns)
            
            # Display results
            st.success(f"Data fetched successfully! Analyzing {symbol}...")
            
            # Basic Statistics
            st.header("📊 Basic Price Statistics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Current Price", f"₹{stats['Current Price']:.2f}")
            with col2:
                st.metric("Highest Price", f"₹{stats['Highest Price']:.2f}")
            with col3:
                st.metric("Lowest Price", f"₹{stats['Lowest Price']:.2f}")
            with col4:
                st.metric("Average Price", f"₹{stats['Average Price']:.2f}")
            
            # Returns
            st.header("💰 Returns Analysis")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                return_color = "normal" if returns['Total Return'] >= 0 else "inverse"
                st.metric("Total Return", f"{returns['Total Return']:.2f}%", delta=f"{returns['Total Return']:.2f}%")
            with col2:
                st.metric("Total Return Amount", f"₹{returns['Total Return Amount']:.2f}")
            with col3:
                st.metric("Volatility (Annualized)", f"{returns['Volatility']:.2f}%")
            with col4:
                st.metric("Current Volume", f"{stats['Volume']:,.0f}")
            
            # Recommendation
            st.header("🎯 Trading Recommendation")
            recommendation_class_map = {
                "BUY": "buy-signal",
                "SELL": "sell-signal",
                "HOLD": "hold-signal"
            }
            st.markdown(f'<p class="{recommendation_class_map.get(recommendation, "hold-signal")}" style="font-size: 2rem;">{recommendation}</p>', unsafe_allow_html=True)
            
            st.subheader("Analysis Reasons:")
            for reason in reasons:
                st.write(f"• {reason}")
            
            # Trend Detection
            st.header("📈 Trend Analysis")
            trend_color = "green" if "Uptrend" in trend else "red" if "Downtrend" in trend else "orange"
            st.markdown(f'<p style="font-size: 1.5rem; color: {trend_color};">{trend}</p>', unsafe_allow_html=True)
            
            # Risk Indicators
            st.header("⚠️ Risk Indicators")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                risk_level_color = {"High": "red", "Medium": "orange", "Low": "green"}.get(risk_metrics['Risk Level'], "gray")
                st.metric("Risk Level", risk_metrics['Risk Level'])
            with col2:
                st.metric("Volatility", f"{risk_metrics['Volatility (Annualized)']:.2f}%")
            with col3:
                st.metric("Max Drawdown", f"{risk_metrics['Max Drawdown']:.2f}%")
            with col4:
                st.metric("Sharpe Ratio", f"{risk_metrics['Sharpe Ratio']:.2f}")
            
            # Risk-Reward Analysis
            st.header("⚖️ Risk-Reward Analysis")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Potential Reward", f"{risk_reward['Potential Reward (%)']:.2f}%")
            with col2:
                st.metric("Potential Risk", f"{risk_reward['Potential Risk (%)']:.2f}%")
            with col3:
                st.metric("Risk-Reward Ratio", f"{risk_reward['Risk-Reward Ratio']:.2f}")
            with col4:
                assessment_color = {"Good": "green", "Fair": "orange", "Poor": "red"}.get(risk_reward['Assessment'], "gray")
                st.metric("Assessment", risk_reward['Assessment'])
            
            # Technical Indicators Summary
            st.header("🔧 Technical Indicators Summary")
            rsi_current = indicators['RSI'].iloc[-1] if not pd.isna(indicators['RSI'].iloc[-1]) else 50
            macd_current = indicators['MACD'].iloc[-1] if not pd.isna(indicators['MACD'].iloc[-1]) else 0
            macd_signal_current = indicators['MACD_Signal'].iloc[-1] if not pd.isna(indicators['MACD_Signal'].iloc[-1]) else 0
            
            col1, col2, col3 = st.columns(3)
            with col1:
                rsi_status = "Overbought" if rsi_current > 70 else "Oversold" if rsi_current < 30 else "Neutral"
                st.metric("RSI", f"{rsi_current:.2f}", rsi_status)
            with col2:
                macd_status = "Bullish" if macd_current > macd_signal_current else "Bearish"
                st.metric("MACD", f"{macd_current:.2f}", macd_status)
            with col3:
                sma_20_current = indicators['SMA_20'].iloc[-1] if not pd.isna(indicators['SMA_20'].iloc[-1]) else stats['Current Price']
                st.metric("SMA 20", f"₹{sma_20_current:.2f}")
            
            # Visualizations
            st.header("📊 Interactive Charts")
            fig = analyzer.create_visualizations(indicators)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            # Additional Charts
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Price Distribution")
                fig_dist = px.histogram(
                    x=analyzer.data['Close'],
                    nbins=50,
                    title="Price Distribution",
                    labels={'x': 'Price (₹)', 'y': 'Frequency'}
                )
                st.plotly_chart(fig_dist, use_container_width=True)
            
            with col2:
                st.subheader("Daily Returns Distribution")
                fig_returns = px.histogram(
                    x=returns['Daily Returns'],
                    nbins=50,
                    title="Daily Returns Distribution",
                    labels={'x': 'Daily Return (%)', 'y': 'Frequency'}
                )
                st.plotly_chart(fig_returns, use_container_width=True)
            
            # Data Export and Report Generation
            st.header("💾 Export Data & Reports")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("Save Data to CSV"):
                    filepath = analyzer.save_data()
                    if filepath:
                        st.success(f"Data saved to: {filepath}")
                        with open(filepath, 'rb') as f:
                            st.download_button("Download CSV", f.read(), file_name=os.path.basename(filepath), mime="text/csv")
            
            with col2:
                if st.button("Generate PDF Report"):
                    pdf_path = generate_pdf_report(analyzer, stats, returns, indicators, trend, risk_metrics, recommendation, reasons, risk_reward)
                    if pdf_path:
                        st.success(f"PDF report generated: {pdf_path}")
                        with open(pdf_path, 'rb') as f:
                            st.download_button("Download PDF", f.read(), file_name=os.path.basename(pdf_path), mime="application/pdf")
            
            with col3:
                # CSV Report
                report_data = {
                    'Metric': ['Current Price', 'Highest Price', 'Lowest Price', 'Average Price', 
                              'Total Return %', 'Volatility %', 'Risk Level', 'Trend', 'Recommendation',
                              'RSI', 'Risk-Reward Ratio'],
                    'Value': [
                        f"₹{stats['Current Price']:.2f}",
                        f"₹{stats['Highest Price']:.2f}",
                        f"₹{stats['Lowest Price']:.2f}",
                        f"₹{stats['Average Price']:.2f}",
                        f"{returns['Total Return']:.2f}%",
                        f"{returns['Volatility']:.2f}%",
                        risk_metrics['Risk Level'],
                        trend,
                        recommendation,
                        f"{rsi_current:.2f}",
                        f"{risk_reward['Risk-Reward Ratio']:.2f}"
                    ]
                }
                df_report = pd.DataFrame(report_data)
                csv_report = df_report.to_csv(index=False)
                st.download_button("Download CSV Report", csv_report, file_name=f"report_{symbol}_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")
            
            # Summary
            st.header("📝 Analysis Summary")
            summary = f"""
            **Stock:** {symbol} ({exchange})
            
            **Current Status:** The stock is currently trading at ₹{stats['Current Price']:.2f}, showing a {returns['Total Return']:.2f}% return over the selected period.
            
            **Trend:** {trend}
            
            **Recommendation:** {recommendation} - Based on technical analysis, the stock shows {', '.join(reasons[:3])}.
            
            **Risk Assessment:** {risk_metrics['Risk Level']} risk level with {risk_metrics['Volatility (Annualized)']:.2f}% annualized volatility.
            
            **Risk-Reward:** {risk_reward['Assessment']} risk-reward ratio of {risk_reward['Risk-Reward Ratio']:.2f}, indicating potential reward of {risk_reward['Potential Reward (%)']:.2f}% vs risk of {risk_reward['Potential Risk (%)']:.2f}%.
            """
            st.markdown(summary)

if __name__ == "__main__":
    main()
