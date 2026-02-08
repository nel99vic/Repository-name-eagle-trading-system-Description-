"""
🦅 EAGLE Trading System - Aplicación Web Completa
Sistema de Trading 0DTE/1DTE/2DTE con GPT-4 Integration
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json
import numpy as np
from typing import Dict, List, Optional
import time

# Configuración de página
st.set_page_config(
    page_title="🦅 EAGLE Trading System",
    page_icon="🦅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1a472a;
        text-align: center;
        padding: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1976d2;
        color: white;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Estado de sesión
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.capital = 50000.0
    st.session_state.current_equity = 50000.0
    st.session_state.trades_history = []
    st.session_state.open_positions = []
    st.session_state.daily_pnl = 0.0
    st.session_state.current_drawdown = 0.0
    st.session_state.system_active = True
    st.session_state.paper_trading = True
    st.session_state.market_state = {
        'spy_price': 485.50,
        'vix': 14.2,
        'iv_rank': 58,
        'regime': 'BULL_LOW_VOL',
        'gex': 3.2,
        'timestamp': datetime.now()
    }

# Funciones auxiliares
def calculate_drawdown():
    if not st.session_state.trades_history:
        return 0.0
    equity_curve = [st.session_state.capital]
    for trade in st.session_state.trades_history:
        equity_curve.append(equity_curve[-1] + trade['pnl'])
    peak = max(equity_curve)
    current = equity_curve[-1]
    dd = (peak - current) / peak if peak > 0 else 0.0
    return dd

def get_performance_metrics():
    if not st.session_state.trades_history:
        return {
            'total_trades': 0,
            'win_rate': 0.0,
            'avg_win': 0.0,
            'avg_loss': 0.0,
            'profit_factor': 0.0,
            'sharpe': 0.0
        }
    trades = st.session_state.trades_history
    wins = [t['pnl'] for t in trades if t['pnl'] > 0]
    losses = [abs(t['pnl']) for t in trades if t['pnl'] < 0]
    win_rate = len(wins) / len(trades) if trades else 0
    avg_win = np.mean(wins) if wins else 0
    avg_loss = np.mean(losses) if losses else 0
    total_wins = sum(wins)
    total_losses = sum(losses)
    profit_factor = total_wins / total_losses if total_losses > 0 else 0
    returns = [t['pnl'] / st.session_state.capital for t in trades]
    sharpe = (np.mean(returns) / np.std(returns) * np.sqrt(252)) if len(returns) > 1 else 0
    return {
        'total_trades': len(trades),
        'win_rate': win_rate,
        'avg_win': avg_win,
        'avg_loss': avg_loss,
        'profit_factor': profit_factor,
        'sharpe': sharpe
    }

# Sidebar
st.sidebar.markdown("# 🦅 EAGLE System")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navegación",
    ["🏠 Dashboard", "📊 Market Analysis", "🎯 Estrategias", "⚡ Ejecutar Trade", "📚 Educación"]
)

st.sidebar.markdown("---")
if st.session_state.system_active:
    st.sidebar.success("✅ Sistema ACTIVO")
else:
    st.sidebar.error("⛔ Sistema PAUSADO")

if st.session_state.paper_trading:
    st.sidebar.info("📝 Paper Trading")

st.sidebar.metric("Capital", f"${st.session_state.current_equity:,.2f}")
st.sidebar.metric("Drawdown", f"{calculate_drawdown():.1%}")

# Dashboard
if page == "🏠 Dashboard":
    st.markdown('<p class="main-header">🦅 EAGLE Trading System</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💰 Capital", f"${st.session_state.current_equity:,.2f}")
    with col2:
        st.metric("📉 Drawdown", f"{calculate_drawdown():.2%}")
    with col3:
        metrics = get_performance_metrics()
        st.metric("🎯 Win Rate", f"{metrics['win_rate']:.1%}")
    with col4:
        st.metric("📊 Sharpe", f"{metrics['sharpe']:.2f}")
    
    st.markdown("---")
    st.markdown("### 📡 Estado del Mercado")
    
    col1, col2, col3, col4 = st.columns(4)
    ms = st.session_state.market_state
    with col1:
        st.metric("SPY", f"${ms['spy_price']:.2f}")
    with col2:
        st.metric("VIX", f"{ms['vix']:.2f}")
    with col3:
        st.metric("IV Rank", f"{ms['iv_rank']}%")
    with col4:
        st.metric("Régimen", ms['regime'])

elif page == "📊 Market Analysis":
    st.markdown('<p class="main-header">📊 Análisis de Mercado</p>', unsafe_allow_html=True)
    st.info("Análisis técnico, volatilidad y sentiment en desarrollo")

elif page == "🎯 Estrategias":
    st.markdown('<p class="main-header">🎯 Estrategias</p>', unsafe_allow_html=True)
    
    strategy = st.selectbox("Selecciona Estrategia", [
        "Credit Put Spread (0DTE)",
        "Iron Condor (0DTE)",
        "Bull Put Spread (1DTE)",
        "Iron Butterfly (2DTE)"
    ])
    
    if strategy == "Credit Put Spread (0DTE)":
        st.markdown("### 📉 Credit Put Spread (0DTE)")
        st.info("""
        **Concepto:** Vender put en soporte + comprar put más bajo
        
        **Condiciones:**
        - Timing: 10:00-14:30 ET
        - VIX: <20
        - Régimen: BULL_LOW_VOL
        - Delta: 0.15-0.25
        """)

elif page == "⚡ Ejecutar Trade":
    st.markdown('<p class="main-header">⚡ Ejecutar Trade</p>', unsafe_allow_html=True)
    
    if st.session_state.paper_trading:
        st.info("📝 Modo PAPER TRADING - Trades simulados")
    
    strategy_type = st.selectbox("Estrategia", ["Credit Put Spread", "Iron Condor"])
    
    col1, col2 = st.columns(2)
    with col1:
        short_strike = st.number_input("Short Strike", value=482.0)
        short_premium = st.number_input("Short Premium", value=0.75)
    with col2:
        long_strike = st.number_input("Long Strike", value=478.0)
        long_premium = st.number_input("Long Premium", value=0.15)
    
    contracts = st.number_input("Contratos", min_value=1, max_value=10, value=1)
    
    credit = (short_premium - long_premium) * contracts * 100
    max_loss = (abs(short_strike - long_strike) - (short_premium - long_premium)) * contracts * 100
    
    st.metric("Crédito Total", f"${credit:.2f}")
    st.metric("Riesgo Máximo", f"${max_loss:.2f}")
    
    if st.button("✅ EJECUTAR TRADE"):
        with st.spinner("Ejecutando..."):
            time.sleep(1)
            outcome = np.random.choice(['win', 'loss'], p=[0.70, 0.30])
            pnl = credit * 0.8 if outcome == 'win' else -max_loss * 0.5
            
            trade_record = {
                'timestamp': datetime.now(),
                'strategy': strategy_type,
                'contracts': contracts,
                'pnl': pnl,
                'outcome': outcome
            }
            
            st.session_state.trades_history.append(trade_record)
            st.session_state.current_equity += pnl
            
            if outcome == 'win':
                st.success(f"✅ Trade GANADOR! P&L: ${pnl:.2f}")
            else:
                st.error(f"❌ Trade PERDEDOR. P&L: ${pnl:.2f}")

elif page == "📚 Educación":
    st.markdown('<p class="main-header">📚 Centro Educativo</p>', unsafe_allow_html=True)
    
    topic = st.selectbox("Tema", [
        "Introducción a 0DTE/1DTE/2DTE",
        "Greeks Explicados",
        "Risk Management"
    ])
    
    if topic == "Introducción a 0DTE/1DTE/2DTE":
        st.markdown("""
        ### 🎓 ¿Qué es 0DTE/1DTE/2DTE?
        
        **0DTE** = Zero Days To Expiration
        **1DTE** = One Day To Expiration  
        **2DTE** = Two Days To Expiration
        
        **Características:**
        - Theta decay exponencial
        - Gamma risk extremo
        - Win rate 70-75% necesario
        """)

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    🦅 EAGLE Trading System v1.0
    <br><small>⚠️ Trading conlleva riesgo</small>
</div>
""", unsafe_allow_html=True)
