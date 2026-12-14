import yfinance as yf

import matplotlib.pyplot as plt

stock_data = yf.download('NVDA', start='2025-01-01', end='2025-12-01')

# print(stock_data.head())
print(stock_data['Volume'])

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 8), sharex=True)

# sub 1: close
ax1.plot(stock_data.index, stock_data['Close']['NVDA'], color="blue")
ax1.set_title('NVIDIA Close Price')
ax1.set_ylabel('Price')
ax1.grid(True)


# sub 2: Volume
ax2.bar(stock_data.index, stock_data['Volume']['NVDA'], color="green")
ax2.set_title('NVIDIA Volume')
ax2.set_ylabel('Volume')
ax2.set_xlabel('Date')
ax2.grid(True)

fig.suptitle('NVIDIA Historical Data')


plt.tight_layout()
plt.show()