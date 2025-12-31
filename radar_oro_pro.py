import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time

# 1. Configuración de Interfaz
st.set_page_config(page_title="Gold Sniper Final", layout="wide")
st.markdown("<style>.stApp {background-color: #0b0e14; color: white;}</style>", unsafe_allow_html=True)

# 2. Funciones de Apoyo
def play_alarm():
    audio_url = "https://www.soundjay.com/buttons/sounds/button-3.mp3"
    st.components.v1.html(f'<audio autoplay><source src="{audio_url}" type="audio/mp3"></audio>', height=0)

def get_rsi(series, window=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

# 3. Sidebar y Estado
with st.sidebar:
    st.markdown("### 🏹 Radar de Oro")
    alarma_on = st.toggle("🔔 Alarma Sonora", value=True)
    if st.button("🚨 REINICIAR"):
        st.rerun()

if 'last_sig' not in st.session_state:
    st.session_state.last_sig = "ANALIZANDO"

dashboard = st.empty()

# 4. Bucle Principal
while True:
    with dashboard.container():
        try:
            # Descarga segura de Yahoo Finance
            df = yf.download(tickers="PAXG-USD", period="2d", interval="5m", progress=False)
            
            if not df.empty:
                df = df.dropna()
                df['RSI'] = get_rsi(df['Close'])
                p_actual = float(df['Close'].iloc[-1])
                rsi_val = float(df['RSI'].iloc[-1])
                
                # Definición de señales
                if rsi_val < 31:
                    modo, col = "COMPRA", "#28a745"
                elif rsi_val > 69:
                    modo, col = "VENTA", "#dc3545"
                else:
                    modo, col = "ANALIZANDO", "#f39c12"

                if alarma_on and modo != "ANALIZANDO" and modo != st.session_state.last_sig:
                    play_alarm()
                st.session_state.last_sig = modo

                # Visualización Superior
                c1, c2 = st.columns([1, 2])
                with c1:
                    st.markdown(f'<div style="background:#1c202a; padding:20px; border-radius:10px; border: 1px solid {col};"><h3>ORO {modo}</h3><h1 style="font-size:45px;">{p_actual:,.2f}</h1></div>', unsafe_allow_html=True)
                with c2:
                    st.markdown(f'<div style="background:{col}20; padding:20px; border-radius:10px; border: 2px solid {col};"><h2>{modo} CONFIRMADA</h2><p>RSI: {rsi_val:.1f}</p></div>', unsafe_allow_html=True)

                # 5. Gráfico de Velas (CORREGIDO: Paréntesis cerrados)
                fig = make_subplots(rows=1, cols=1)
                fig.add_trace(go.Candlestick(
                    x=df.index, 
                    open=df['Open'], 
                    high=df['High'], 
                    low=df['Low'], 
                    close=df['Close'], 
                    name="Precio"
                ))
                fig.update_layout(template="plotly_dark", height=400, margin=dict(t=0,b=0,l=0,r=0), xaxis_rangeslider_visible=False)
                st.plotly_chart(fig, use_container_width=True, key=f"g_{int(time.time())}")
        
        except Exception as e:
            st.warning(f"Reconectando... {e}")
            
    time.sleep(60) # Pausa de 1 minuto para evitar bloqueo del navegador