import math
import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QVBoxLayout, QWidget,
)


class Calculator(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('簡易計算機')
        self.resize(550, 235)
        self.setFont(QFont('Microsoft JhengHei', 12))
        self.setStyleSheet('''
            QWidget { background-color: #1f1f1f; color: #eeeeee; }
            QLineEdit, QPushButton {
                background-color: #292929;
                border: 1px solid #383838;
                border-radius: 7px;
                padding: 5px 8px;
                min-height: 22px;
            }
            QLineEdit { border-bottom: 1px solid #888888; }
            QLineEdit:focus { border-bottom: 2px solid #76b9ed; }
            QPushButton:hover { background-color: #363636; }
            QPushButton:pressed { background-color: #454545; }
            QPushButton:focus { border: 1px solid #76b9ed; }
        ''')

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 18, 12, 12)
        layout.setSpacing(12)

        inputs = QGridLayout()
        inputs.setHorizontalSpacing(12)
        inputs.setVerticalSpacing(12)
        self.first_input = QLineEdit('11')
        self.second_input = QLineEdit('16')
        for row, (text, field) in enumerate((
            ('第一個數字：', self.first_input),
            ('第二個數字：', self.second_input),
        )):
            label = QLabel(text)
            label.setBuddy(field)
            field.setAccessibleName(text)
            inputs.addWidget(label, row, 0)
            inputs.addWidget(field, row, 1)
        inputs.setColumnStretch(1, 1)
        layout.addLayout(inputs)

        operations = QHBoxLayout()
        operations.setSpacing(12)
        self.operation_buttons = {}
        for symbol in ('+', '−', '×', '÷'):
            button = QPushButton(symbol)
            button.clicked.connect(
                lambda checked=False, operation=symbol: self.calculate(operation)
            )
            operations.addWidget(button, 1)
            self.operation_buttons[symbol] = button
        layout.addLayout(operations)

        self.result_label = QLabel('計算結果：176')
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        self.clear_button = QPushButton('清除')
        self.clear_button.clicked.connect(self.clear)
        layout.addWidget(self.clear_button)

    def calculate(self, operation):
        try:
            first = float(self.first_input.text().strip())
            second = float(self.second_input.text().strip())
            if not all(math.isfinite(value) for value in (first, second)):
                raise ValueError
        except ValueError:
            self.result_label.setText('請輸入有效的數字')
            return

        if operation == '+':
            result = first + second
        elif operation == '−':
            result = first - second
        elif operation == '×':
            result = first * second
        elif operation == '÷':
            if second == 0:
                self.result_label.setText('錯誤：除數不能為 0')
                return
            result = first / second
        else:
            return

        if not math.isfinite(result):
            self.result_label.setText('錯誤：計算結果超出範圍')
            return
        self.result_label.setText(f'計算結果：{result:.12g}')

    def clear(self):
        self.first_input.clear()
        self.second_input.clear()
        self.result_label.setText('計算結果：')
        self.first_input.setFocus()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = Calculator()
    window.show()
    sys.exit(app.exec())
