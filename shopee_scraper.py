import csv
import time
import json
from playwright.sync_api import sync_playwright

KEYWORD = "HTC U11 主機板"
OUTPUT_FILE = "shopee_htc_u11.csv"
MAX_PAGES = 5  # 最多抓幾頁

def scrape_shopee():
    all_items = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # headless=False 可看到瀏覽器動作
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/122.0.0.0 Safari/537.36"
            )
        )
        page = context.new_page()

        # 攔截 API 回應
        api_responses = []

        def handle_response(response):
            if "search_items" in response.url and response.status == 200:
                try:
                    data = response.json()
                    api_responses.append(data)
                except Exception:
                    pass

        page.on("response", handle_response)

        print(f"搜尋關鍵字：{KEYWORD}")

        for page_num in range(MAX_PAGES):
            newest = page_num * 50
            url = (
                f"https://shopee.tw/search?keyword={KEYWORD}"
                f"&newest={newest}&sortBy=relevancy"
            )
            print(f"  抓取第 {page_num + 1} 頁...")
            api_responses.clear()

            page.goto(url, wait_until="networkidle", timeout=30000)
            time.sleep(2)  # 等待 API 回應完成

            if not api_responses:
                print("  未攔截到 API 資料，結束。")
                break

            data = api_responses[-1]
            items_raw = data.get("items", [])
            if not items_raw:
                print("  沒有更多商品，結束。")
                break

            for item in items_raw:
                info = item.get("item_basic", {})
                name      = info.get("name", "")
                price_min = info.get("price_min", 0) / 100000
                price_max = info.get("price_max", 0) / 100000
                sold      = info.get("historical_sold", 0)
                rating    = round(info.get("item_rating", {}).get("rating_star", 0), 2)
                shop_id   = info.get("shopid", "")
                item_id   = info.get("itemid", "")
                link      = f"https://shopee.tw/product/{shop_id}/{item_id}"

                all_items.append({
                    "商品名稱": name,
                    "最低價格(TWD)": int(price_min),
                    "最高價格(TWD)": int(price_max),
                    "累計銷量": sold,
                    "評分": rating,
                    "商品連結": link,
                })

            print(f"  本頁取得 {len(items_raw)} 筆，累計 {len(all_items)} 筆")

            total = data.get("total_count", 0)
            if newest + 50 >= total:
                break

            time.sleep(1.5)

        browser.close()

    return all_items


def main():
    items = scrape_shopee()

    if not items:
        print("未取得任何資料。")
        input("\n按下 Enter 鍵關閉視窗...")
        return

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=items[0].keys())
        writer.writeheader()
        writer.writerows(items)

    print(f"\n完成！共 {len(items)} 筆資料已存至 {OUTPUT_FILE}")
    input("\n按下 Enter 鍵關閉視窗...")


if __name__ == "__main__":
    main()
