import requests
import streamlit as st
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime

URL = "https://rate.bot.com.tw/xrt?Lang=zh-TW"

def fetch_rates():
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        )
    }
    resp = requests.get(URL, headers=headers, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    rows = soup.select("table tbody tr")
    rates = []
    for row in rows:
        cols = [td.get_text(strip=True) for td in row.select("td")]
        if len(cols) < 5:
            continue
        rates.append({
            "幣別": cols[0],
            "現金買入": cols[1],
            "現金賣出": cols[2],
            "即期買入": cols[3],
            "即期賣出": cols[4],
        })
    return rates

st.title("台灣銀行即時匯率")

if st.button("查詢匯率"):
    with st.spinner("抓取中..."):
        try:
            rates = fetch_rates()
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            st.caption(f"查詢時間：{now}")
            df = pd.DataFrame(rates)
            st.dataframe(df, use_container_width=True, hide_index=True)
        except Exception as e:
            st.error(f"抓取失敗：{e}")
else:
    st.info("點擊上方按鈕查詢最新匯率")
