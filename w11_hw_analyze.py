import sys
import pandas as pd

# Windows 終端機使用 UTF-8，才能完整顯示書名及英鎊符號。
sys.stdout.reconfigure(encoding='utf-8')

df = pd.read_csv('./raw_books.csv',)

df['stock'] = df['stock'].apply(lambda x: x[
        (x.find('(') + 1)
        :
        (x[(x.find('(') + 1):].find(' ')) + (x.find('(') + 1)
    ]).astype('int')

# 擷取數字，避免原始資料的貨幣符號亂碼影響轉換。
df['price'] = df['price'].str.extract(r'(\d+(?:\.\d+)?)', expand=False).astype('float')

df['title'] = df['title'].apply(lambda x: x.strip())

df.to_csv('cleaned_books.csv')

# print(df)

# 1. 書籍商品數量及分類數量（每筆資料代表一種商品）。
print('\n1. 商城書籍及分類數量')
print(f'書籍：{len(df)} 本')
print(f'分類：{df["category"].nunique()} 種')

# 2. 價格統計，標準差採用 pandas 預設的樣本標準差。
print('\n2. 所有書籍的價格統計')
print(f'平均價格：£{df["price"].mean():.2f}')
print(f'中位數：£{df["price"].median():.2f}')
print(f'最高價格：£{df["price"].max():.2f}')
print(f'最低價格：£{df["price"].min():.2f}')
print(f'樣本標準差：£{df["price"].std(ddof=1):.2f}')

# 庫存標價總值 = 每本書價格 × 庫存數量。
df['stock_value'] = df['price'] * df['stock']
category_analysis = df.groupby('category').agg(
    book_count=('title', 'size'),
    average_price=('price', 'mean'),
    average_rating=('rating', 'mean'),
    stock_value=('stock_value', 'sum')
)

# 3. 各分類的商品數量、平均價格及平均評價。
print('\n3. 各書籍分類統計（價格單位：£；評價單位：星）')
print(category_analysis[['book_count', 'average_price', 'average_rating']]
      .to_string(float_format=lambda x: f'{x:.2f}'))

# 4. 平均價格最高的五種分類，以未四捨五入的平均值排序。
print('\n4. 平均價格最高的五種書籍分類（£）')
print(category_analysis.sort_values('average_price', ascending=False, kind='stable')
      .head(5)[['average_price']].to_string(float_format=lambda x: f'{x:.2f}'))

# 5. 平均評價最高的五種分類，同分時依分類名稱排列。
print('\n5. 平均評價最高的五種書籍分類（星）')
print(category_analysis.sort_values('average_rating', ascending=False, kind='stable')
      .head(5)[['average_rating']].to_string(float_format=lambda x: f'{x:.2f}'))

# 6. 價格低於 £20 且至少四星，完整列出符合條件的書籍。
affordable_books = df.loc[
    (df['price'] < 20) & (df['rating'] >= 4),
    ['title', 'category', 'price', 'rating']
].sort_values(['price', 'title'])
print(f'\n6. 價格低於 £20 且評價至少四星的書籍，共 {len(affordable_books)} 本')
print(affordable_books.to_string(index=False, float_format=lambda x: f'{x:.2f}'))

# 7. 商城所有書籍的庫存標價總值。
print('\n7. 商城所有書籍的庫存標價總值')
print(f'£{df["stock_value"].sum():,.2f}')

# 8. 各分類的庫存標價總值。
print('\n8. 各書籍分類的庫存標價總值（£）')
print(category_analysis[['stock_value']].to_string(float_format=lambda x: f'{x:.2f}'))

# 9. 匯出分類統計，保留分類欄位，使用方便 Excel 開啟的 UTF-8 BOM。
category_analysis.to_csv('category_analysis.csv', encoding='utf-8-sig', float_format='%.2f')
print('\n9. 已儲存分類統計至 category_analysis.csv')




