import requests
import csv
from bs4 import BeautifulSoup
from datetime import datetime

OUTPUT_FILE = "exchange_rate.csv"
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

def main():
    print("正在抓取台灣銀行匯率...")
    rates = fetch_rates()

    if not rates:
        print("未取得任何資料，請確認網路連線。")
        input("\n按下 Enter 鍵關閉視窗...")
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rates[0].keys())
        writer.writeheader()
        writer.writerows(rates)

    print(f"查詢時間：{now}")
    print(f"共 {len(rates)} 種幣別，已存至 {OUTPUT_FILE}\n")
    for r in rates:
        print(f"  {r['幣別']:20s} 即期買入: {r['即期買入']:>8s}  即期賣出: {r['即期賣出']:>8s}")

    input("\n按下 Enter 鍵關閉視窗...")

if __name__ == "__main__":
    main()
