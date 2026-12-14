import yfinance as yf

import numpy as np
import matplotlib.pyplot as plt

stock_data = yf.download('NVDA', start='2025-01-01', end='2025-12-01')

# print(stock_data.head())
print(stock_data['Close'])

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 8))

ax1.plot(stock_data['Close'])

plt.tight_layout()
plt.show()