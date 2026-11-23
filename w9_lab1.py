import math
import tkinter as tk
from tkinter import ttk


class TemperatureConverter(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('溫度轉換器')
        self.configure(background='#f0f0f0')
        self.option_add('*Font', ('Microsoft JhengHei', 12))

        self.temperature = tk.StringVar(value='30')
        self.mode = tk.StringVar(value='c_to_f')
        self.result = tk.StringVar()

        content = tk.Frame(self, background='#f0f0f0', padx=30, pady=28)
        content.grid(sticky='nsew')
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)

        tk.Label(content, text='請輸入溫度：', background='#f0f0f0').grid(
            row=0, column=0, sticky='w'
        )
        self.entry = ttk.Entry(content, textvariable=self.temperature, width=32)
        self.entry.grid(row=1, column=0, sticky='ew', pady=(8, 18))

        for row, text, value in (
            (2, '攝氏 → 華氏', 'c_to_f'),
            (3, '華氏 → 攝氏', 'f_to_c'),
        ):
            tk.Radiobutton(
                content, text=text, variable=self.mode, value=value,
                background='#f0f0f0', activebackground='#f0f0f0',
                command=self.convert,
            ).grid(row=row, column=0, sticky='w')

        buttons = tk.Frame(content, background='#f0f0f0')
        buttons.grid(row=4, column=0, pady=(24, 22))
        ttk.Button(buttons, text='轉換', command=self.convert, width=11).grid(
            row=0, column=0, padx=(0, 10)
        )
        ttk.Button(buttons, text='清除', command=self.clear, width=11).grid(
            row=0, column=1, padx=(10, 0)
        )

        self.result_label = tk.Label(
            content, textvariable=self.result, background='#f0f0f0', anchor='w'
        )
        self.result_label.grid(row=5, column=0, sticky='w')

        self.bind('<Return>', lambda event: self.convert())
        self.bind('<Escape>', lambda event: self.clear())
        self.convert()
        self.entry.focus_set()

    def convert(self):
        try:
            temperature = float(self.temperature.get().strip())
            if self.mode.get() == 'c_to_f':
                converted = temperature * 9 / 5 + 32
                unit = '°F'
            else:
                converted = (temperature - 32) * 5 / 9
                unit = '°C'
            if not math.isfinite(converted):
                raise ValueError
        except ValueError:
            self.result.set('請輸入有效的溫度數字')
            self.result_label.configure(foreground='#b00020')
            return

        self.result.set(f'轉換結果：{converted:.2f} {unit}')
        self.result_label.configure(foreground='black')

    def clear(self):
        self.temperature.set('')
        self.result.set('')
        self.result_label.configure(foreground='black')
        self.entry.focus_set()


if __name__ == '__main__':
    app = TemperatureConverter()
    app.mainloop()
