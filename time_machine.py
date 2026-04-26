import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- 页面基础配置 ---
st.set_page_config(page_title="💸 股市时光机 - 扎心模拟器", layout="centered")

st.markdown("<h1 style='text-align: center; color: #FF4B4B;'>💸 股市时光机：如果当初...</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>一个专门用来扎心和发朋友圈的装逼神器</p>", unsafe_allow_html=True)
st.divider()

# --- 侧边栏：参数输入 ---
with st.sidebar:
    st.header("⚙️ 设定时光机参数")
    
    # 股票代码输入
    ticker_input = st.text_input("输入股票代码 (如 AAPL, TSLA, 600519.SS)", value="600519.SS")
    st.caption("提示：A股沪市请加 .SS (如 600519.SS)，深市请加 .SZ (如 000001.SZ)")
    
    # 投资金额
    invest_amount = st.number_input("假设买入本金 (元)", min_value=1000, value=100000, step=1000)
    
    # 买入日期
    buy_date = st.date_input("买入日期", value=pd.to_datetime("2015-01-01"))
    
    # 模式选择
    mode = st.radio("选择你的扎心模式：", 
                    ["📉 卖飞模式：当初拿住就好了", "🎢 站岗模式：当初卖了就好了"])
    
    if mode == "📉 卖飞模式：当初拿住就好了":
        action_date = st.date_input("实际卖出日期 (手贱的那天)", value=pd.to_datetime("2016-01-01"))
        st.caption("模拟：你在这一天卖了，如果拿到今天能赚多少？")
    else:
        action_date = st.date_input("完美逃顶日期 (幻想的那天)", value=pd.to_datetime("2021-02-18"))
        st.caption("模拟：如果你在这一天最高点卖了，相比死扛到现在，能少亏/多赚多少？")
        
    run_btn = st.button("🚀 启动时光机，计算扎心伤害", use_container_width=True)

# --- 核心逻辑与展示 ---
if run_btn:
    with st.spinner('正在连接量子服务器拉取历史数据...'):
        try:
            # 拉取数据
            ticker = yf.Ticker(ticker_input)
            df = ticker.history(start=buy_date, end=datetime.today())
            
            if df.empty:
                st.error("找不到该股票的数据，请检查代码是否正确（A股记得加后缀）。")
                st.stop()
                
            # 获取关键日期的价格 (向前填充以防选到周末)
            buy_price = df['Close'].iloc[0]
            current_price = df['Close'].iloc[-1]
            
            # 找到离 action_date 最近的交易日价格
            action_datetime = pd.to_datetime(action_date).tz_localize(df.index.tz)
            if action_datetime in df.index:
                action_price = df.loc[action_datetime, 'Close']
            else:
                # 找最近的日期
                closest_date = df.index[df.index.searchsorted(action_datetime) - 1]
                action_price = df.loc[closest_date, 'Close']
                action_datetime = closest_date

            # 计算股份数
            shares = invest_amount / buy_price

            # 初始化图表
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df.index, y=df['Close'], mode='lines', name='收盘价', line=dict(color='gray', width=2)))
            
            # 添加买入点标记
            fig.add_trace(go.Scatter(x=[df.index[0]], y=[buy_price], mode='markers+text', 
                                     marker=dict(color='green', size=12, symbol='star'),
                                     text=['🟢 买入点'], textposition="bottom center", name='买入点'))

            st.subheader(f"📊 {ticker_input} 扎心战报")
            
            # --- 模式 1：卖飞模式 ---
            if mode == "📉 卖飞模式：当初拿住就好了":
                actual_return = shares * action_price
                if_held_return = shares * current_price
                missed_profit = if_held_return - actual_return
                
                col1, col2, col3 = st.columns(3)
                col1.metric("如果拿到现在的总资产", f"¥{if_held_return:,.2f}", f"{(current_price/buy_price - 1)*100:.2f}%")
                col2.metric("你手贱卖出时的资产", f"¥{actual_return:,.2f}")
                col3.metric("💔 你错过了", f"¥{missed_profit:,.2f}", "-血亏")
                
                # 图表标记
                fig.add_trace(go.Scatter(x=[action_datetime], y=[action_price], mode='markers+text', 
                                         marker=dict(color='red', size=10), text=['🔴 实际卖出点'], textposition="top center", name='手贱点'))
                fig.add_trace(go.Scatter(x=[df.index[-1]], y=[current_price], mode='markers+text', 
                                         marker=dict(color='gold', size=12, symbol='star'), text=['🌟 如果拿到今天'], textposition="top left", name='今日价格'))

                st.error(f"**系统评价**：你这一波操作，硬生生把一辆保时捷操作成了一辆爱玛电动车！你错过的钱，够买 **{int(missed_profit/8000)}** 部 iPhone 15 Pro Max！")

            # --- 模式 2：站岗模式 ---
            else:
                top_return = shares * action_price
                current_return = shares * current_price
                lost_money = top_return - current_return
                
                col1, col2, col3 = st.columns(3)
                col1.metric("如果在完美逃顶日的资产", f"¥{top_return:,.2f}", f"{(action_price/buy_price - 1)*100:.2f}%")
                col2.metric("死扛到现在的真实资产", f"¥{current_return:,.2f}")
                col3.metric("😭 蒸发的利润", f"¥{lost_money:,.2f}", "-格局太大")

                # 图表标记
                fig.add_trace(go.Scatter(x=[action_datetime], y=[action_price], mode='markers+text', 
                                         marker=dict(color='gold', size=12, symbol='star'), text=['🌟 完美逃顶想卖点'], textposition="top center", name='逃顶点'))
                fig.add_trace(go.Scatter(x=[df.index[-1]], y=[current_price], mode='markers+text', 
                                         marker=dict(color='blue', size=10), text=['🔵 现在的死扛点'], textposition="bottom left", name='今日价格'))

                st.warning(f"**系统评价**：当初叫你走你不走，非要说自己做的是‘价值投资’！你吐出去的利润，够你每天喝星巴克连续喝 **{int(lost_money/30)}** 天！")

            # 渲染图表
            fig.update_layout(title="K线历史走势（眼泪的轨迹）", xaxis_title="日期", yaxis_title="价格 (等效于法币)", template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"拉取数据时出现干扰信号！错误信息: {e}")