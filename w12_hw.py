"""執行前安裝：pip install pandas matplotlib openpyxl
用法：python population_analysis.py [Excel 路徑]
"""
from pathlib import Path
import re
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator


# 產生5歲一組
AGE_GROUPS = [f'{a}～{a + 4}' for a in range(0, 100, 5)] + ['100+']


def clean(value):
    return re.sub(r'\s+', '', str(value)).replace('台', '臺')


def parse_rows(rows, year):
    """每區域依序有計、男、女三列；區域名稱可能位於合併儲存格中央。"""
    records = []
    block = []
    for row in rows:
        sex_columns = [i for i, value in enumerate(row) if clean(value) in ('計', '男', '女')]
        if not sex_columns:
            continue
        sex_col = sex_columns[0]
        sex = clean(row[sex_col])
        numbers = pd.to_numeric(
            pd.Series(row[sex_col + 1:], dtype=object).astype(str)
            .str.strip().replace({'-': '0', '－': '0'}).str.replace(',', '', regex=False),
            errors='coerce',
        ).dropna().to_numpy(dtype=np.int64)
        if len(numbers) != 27:
            raise ValueError(f'{year} 年 {sex} 列：預期 27 個人口欄位，實際 {len(numbers)}')
        region = ''.join(clean(v) for v in row[:sex_col] if pd.notna(v))
        # numbers：總人口、0 歲、1～4 小計、1 歲、2 歲、3 歲、4 歲、5～9、…、100+
        ages = np.r_[numbers[1] + numbers[2], numbers[7:]]
        if ages.sum() != numbers[0] or numbers[3:7].sum() != numbers[2]:
            raise ValueError(f'{year} 年人口加總不符')
        block.append((region, sex, ages))
        if len(block) == 3:
            if [r[1] for r in block] != ['計', '男', '女']:
                raise ValueError('性別列順序不是計、男、女')
            name = next((r[0] for r in block if r[0]), '')
            if not name:
                raise ValueError('缺少區域名稱')
            for _, gender, values in block:
                records.append({'年份': year, '縣市': name, '性別': gender,
                                **dict(zip(AGE_GROUPS, values))})
            block = []
    if block:
        raise ValueError('資料尾端有不完整的區域')
    return records


def load_excel(filename):
    records = []
    sheets = pd.read_excel(filename, sheet_name=None, header=None)
    for name, sheet in sheets.items():
        match = re.fullmatch(r'(10[3-9]|11[0-3])(?:年)?', str(name).strip())
        if match:
            records.extend(parse_rows(sheet.values.tolist(), int(match[1])))
    if not records:
        raise ValueError('找不到 103～113 年工作表，請檢查工作表名稱')
    return pd.DataFrame(records)


def draw(data, output_dir='output'):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'Noto Sans CJK TC', 'Arial Unicode MS', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    # 只選 22 縣市，排除總計、臺灣省與福建省。
    counties = data[data['縣市'].str.endswith(('縣', '市'))].copy()
    for year in range(103, 114):
        part = counties[(counties['年份'] == year) & (counties['性別'] == '計')]
        if len(part) != 22 or part['縣市'].nunique() != 22:
            raise ValueError(f'{year} 年縣市數目不等於 22')
        for sex in ('計', '男', '女'):
            national = data[(data['年份'] == year) & (data['縣市'] == '總計') & (data['性別'] == sex)]
            summed = counties[(counties['年份'] == year) & (counties['性別'] == sex)][AGE_GROUPS].sum()
            if len(national) != 1 or not np.array_equal(summed.to_numpy(), national[AGE_GROUPS].iloc[0].to_numpy()):
                raise ValueError(f'{year} 年 {sex}：縣市加總與全國總計不符')

    latest = counties[counties['年份'] == 113].groupby('性別')[AGE_GROUPS].sum()
    total = counties[counties['性別'] == '計'].copy()
    total['0～14歲人口'] = total[AGE_GROUPS[:3]].sum(axis=1)
    total['65歲以上人口'] = total[AGE_GROUPS[13:]].sum(axis=1)
    if (total['0～14歲人口'] == 0).any():
        raise ValueError('0～14 歲人口不可為零')
    total['老化指數'] = total['65歲以上人口'] / total['0～14歲人口'] * 100
    trend = total.pivot(index='年份', columns='縣市', values='老化指數').sort_index()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(19, 10), gridspec_kw={'width_ratios': [1, 1.5]})
    fig.suptitle('臺灣人口結構與老化趨勢分析', fontsize=20, fontweight='bold')

    y = np.arange(len(AGE_GROUPS))
    ax1.barh(y, -latest.loc['男'].to_numpy(), color='#5E97BC', label='男性', height=0.82)
    ax1.barh(y, latest.loc['女'].to_numpy(), color='#F18B7E', label='女性', height=0.82)
    ax1.set_yticks(y, AGE_GROUPS)
    limit = latest.loc[['男', '女']].to_numpy().max() * 1.12
    ax1.set_xlim(-limit, limit)
    ax1.xaxis.set_major_locator(MultipleLocator(250000))
    ax1.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{abs(x) / 10000:g}'))
    ax1.axvline(0, color='#555555', linewidth=1)
    ax1.set(title='臺灣人口金字塔（113 年底）', xlabel='人口數（萬人）', ylabel='年齡組（歲）')
    ax1.legend(loc='upper right')
    ax1.grid(axis='x', alpha=0.2)
    ax1.set_axisbelow(True)

    colors = plt.get_cmap('tab20').colors
    for i, city in enumerate(trend.columns):
        ax2.plot(trend.index, trend[city], color=colors[i % 20],
                 linestyle='-' if i < 20 else '--', marker='o', markersize=3,
                 linewidth=1.6, label=city)
    ax2.set(title='各縣市老化指數趨勢（103～113 年）', xlabel='年份（民國）', ylabel='老化指數（%）')
    ax2.set_xticks(range(103, 114))
    ax2.grid(alpha=0.2)
    ax2.legend(loc='upper left', bbox_to_anchor=(1.01, 1), fontsize=10, frameon=False)
    fig.text(0.52, 0.025, '老化指數＝65 歲以上人口 ÷ 0～14 歲人口 × 100%', fontsize=11)
    fig.tight_layout(rect=[0, 0.05, 1, 0.95])
    fig.savefig(output / 'taiwan_population.png', dpi=200, bbox_inches='tight')
    latest.to_csv(output / 'population_113.csv', encoding='utf-8-sig')
    trend.to_csv(output / 'aging_index_103_113.csv', encoding='utf-8-sig', float_format='%.4f')
    return fig, trend


if __name__ == '__main__':
    filename = './縣市人口按性別及五齡組.xlsx'
    figure, aging = draw(load_excel(filename))
    plt.show()
