"""比較 List、NumPy Array、Pandas Series 的庫存標價總值計算時間。

執行：python w11_perf_compare.py
只計時乘法與加總；讀檔、擴增、輸入結構建立及結果驗證均在計時外。
運算本身產生的暫存乘積屬於計算成本，保留在計時範圍內。
"""

import math
from pathlib import Path
import platform
import sys
import time

import numpy as np
import pandas as pd


DATASET_SIZES = (1_000, 10_000, 100_000, 1_000_000)
REPEATS = 10
BASE_DIR = Path(__file__).resolve().parent


def list_total(prices, stocks):
    return sum(price * stock for price, stock in zip(prices, stocks))


def numpy_total(prices, stocks):
    return (prices * stocks).sum()


def pandas_total(prices, stocks):
    return (prices * stocks).sum()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    books = pd.read_csv(BASE_DIR / "cleaned_books.csv", usecols=["price", "stock"])
    if books.empty:
        raise ValueError("清理後的書籍資料不可為空。")
    books = books.apply(pd.to_numeric, errors="raise")
    if not np.isfinite(books.to_numpy(dtype=np.float64)).all():
        raise ValueError("price 與 stock 必須是有限數值，且不可有缺失值。")
    if (books < 0).any().any() or (books["stock"] % 1 != 0).any():
        raise ValueError("價格與庫存不可為負數，庫存必須是整數。")

    print(f"Python {platform.python_version()} | NumPy {np.__version__} | Pandas {pd.__version__}")
    print(f"原始資料：{len(books):,} 筆；每種方法、每種規模各執行 {REPEATS} 次。")
    print("庫存標價總值 = sum(price × stock)，平均時間單位為毫秒（ms）。\n")

    summary_rows = []
    trial_rows = []
    for size in DATASET_SIZES:
        # 循環複製完整資料列並截取，確保三種方法使用相同的資料與順序。
        expanded = books.iloc[np.arange(size) % len(books)].reset_index(drop=True)
        prices_array = expanded["price"].to_numpy(dtype=np.float64, copy=True)
        stocks_array = expanded["stock"].to_numpy(dtype=np.int64, copy=True)
        prices_list = prices_array.tolist()
        stocks_list = stocks_array.tolist()
        prices_series = pd.Series(prices_array, dtype="float64", copy=True)
        stocks_series = pd.Series(stocks_array, dtype="int64", copy=True)

        # fsum 提供較精確的浮點參考值；不列入計時。
        expected = math.fsum(p * s for p, s in zip(prices_list, stocks_list))
        methods = [
            ("Python List", list_total, prices_list, stocks_list),
            ("NumPy Array", numpy_total, prices_array, stocks_array),
            ("Pandas Series", pandas_total, prices_series, stocks_series),
        ]
        timings = {name: [] for name, *_ in methods}
        for repeat in range(REPEATS):
            # 輪替執行順序，降低固定先後次序造成的影響。
            offset = repeat % len(methods)
            for name, calculate, prices, stocks in methods[offset:] + methods[:offset]:
                start = time.perf_counter()
                result = calculate(prices, stocks)
                elapsed = time.perf_counter() - start

                # 浮點加總順序可能不同；同時檢查數值誤差與小數點兩位金額。
                if not math.isclose(result, expected, rel_tol=1e-9, abs_tol=1e-6) or round(float(result), 2) != round(expected, 2):
                    raise AssertionError(f"{size:,} 筆 {name} 結果不一致：{result} != {expected}")
                timings[name].append(elapsed)
                trial_rows.append({
                    "dataset_size": size, "method": name, "run": repeat + 1,
                    "seconds": elapsed, "total_value": float(result),
                })

        for name, *_ in methods:
            summary_rows.append({
                "dataset_size": size, "method": name,
                "mean_ms": math.fsum(timings[name]) / REPEATS * 1000,
                "total_value": round(expected, 2),
            })

    summary = pd.DataFrame(summary_rows)
    comparison = summary.pivot(index="dataset_size", columns="method", values="mean_ms")
    comparison = comparison[["Python List", "NumPy Array", "Pandas Series"]]
    print(comparison.to_string(float_format=lambda value: f"{value:.6f}"))
    print("\n各資料規模的庫存標價總值（三種方法的 10 次結果均驗證通過）：")
    print(summary.drop_duplicates("dataset_size")[["dataset_size", "total_value"]]
          .to_string(index=False, float_format=lambda value: f"{value:,.2f}"))
    print("\n相對於 Python List 的加速倍數：")
    for size, row in comparison.iterrows():
        print(f"{size:>9,} 筆：NumPy {row['Python List'] / row['NumPy Array']:.2f} 倍；"
              f"Pandas {row['Python List'] / row['Pandas Series']:.2f} 倍")

    # 所有輸出與寫檔均在計時範圍外，保留 120 次原始計時供檢查。
    summary.to_csv(BASE_DIR / "performance_summary.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(trial_rows).to_csv(BASE_DIR / "performance_trials.csv", index=False, encoding="utf-8-sig")
    print("\n已輸出 performance_summary.csv、performance_trials.csv。")
    print("\n效率差異：")
    print("1. List 逐筆執行 Python 乘法與迭代，包含物件存取與型別處理成本。")
    print("2. NumPy 使用連續記憶體與底層向量化運算，通常在大量數值資料上較快。")
    print("3. Pandas 也使用底層陣列運算，但另有索引對齊、缺失值處理及 Series 包裝成本。")
    print("4. 三者均需處理全部資料，時間複雜度皆為 O(n)；小資料的固定成本占比較高，")
    print("   大資料則會受快取、記憶體頻寬與暫存陣列影響，時間不一定嚴格等比例成長。")
    print("5. 結果反映本機本次環境；實際排序與倍數可能隨版本及系統負載變動。")


if __name__ == "__main__":
    main()
