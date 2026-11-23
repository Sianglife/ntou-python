import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QButtonGroup, QLabel, QPushButton,
    QRadioButton, QStackedWidget, QVBoxLayout, QWidget,
)


# 每題依序存放題目、四個選項，以及正確選項的索引（0～3）。
QUESTIONS = [
    ("Python 使用哪個函式輸出文字？",
     ("input()", "print()", "len()", "type()"), 1),
    ("下列哪一個是 Python 的單行註解符號？",
     ("//", "/* */", "#", "<!-- -->"), 2),
    ("Python 串列的第一個元素索引是多少？",
     ("1", "0", "2", "-1"), 1),
    ("len('Python') 的結果是多少？",
     ("5", "7", "0", "6"), 3),
    ("下列哪個關鍵字用來定義函式？",
     ("def", "class", "for", "import"), 0),
]


class QuizWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python 選擇題測驗")
        self.resize(620, 350)
        self.setMinimumSize(480, 350)
        self.setFont(QFont("Microsoft JhengHei", 12))
        self.setStyleSheet("""
            QWidget { background-color: #1f1f1f; color: #eeeeee; }
            QRadioButton { spacing: 10px; padding: 5px; }
            QPushButton {
                background-color: #292929;
                border: 1px solid #383838;
                border-radius: 7px;
                padding: 5px 8px;
                min-height: 22px;
            }
            QPushButton:hover { background-color: #363636; }
            QPushButton:pressed { background-color: #454545; }
            QPushButton:focus { border: 1px solid #76b9ed; }
            QPushButton:disabled { color: #888888; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 18, 14, 12)
        layout.setSpacing(12)

        self.pages = QStackedWidget()
        layout.addWidget(self.pages, 1)

        self.quiz_page = QWidget()
        quiz_layout = QVBoxLayout(self.quiz_page)
        quiz_layout.setContentsMargins(0, 0, 0, 0)
        quiz_layout.setSpacing(8)

        self.question_label = QLabel()
        self.question_label.setWordWrap(True)
        quiz_layout.addWidget(self.question_label)

        self.answer_group = QButtonGroup(self)
        self.answer_buttons = []
        for index in range(4):
            button = QRadioButton()
            self.answer_group.addButton(button, index)
            self.answer_buttons.append(button)
            quiz_layout.addWidget(button)

        quiz_layout.addStretch()
        self.next_button = QPushButton("下一題（Next）")
        self.next_button.clicked.connect(self.next_question)
        quiz_layout.addWidget(self.next_button)
        self.answer_group.idToggled.connect(
            lambda _index, _checked: self.next_button.setEnabled(
                self.answer_group.checkedId() != -1
            )
        )
        self.pages.addWidget(self.quiz_page)

        self.result_page = QWidget()
        result_layout = QVBoxLayout(self.result_page)
        result_layout.setContentsMargins(0, 0, 0, 20)
        result_layout.addStretch()
        result_layout.addWidget(QLabel("測驗完成！"))
        result_layout.addStretch()
        self.result_label = QLabel()
        result_layout.addWidget(self.result_label)
        self.pages.addWidget(self.result_page)

        self.restart_button = QPushButton("重新開始")
        self.restart_button.clicked.connect(self.restart_quiz)
        layout.addWidget(self.restart_button)
        self.restart_quiz()

    def restart_quiz(self):
        self.question_index = 0
        self.correct_count = 0
        self.result_label.clear()
        self.pages.setCurrentWidget(self.quiz_page)
        self.show_question()

    def show_question(self):
        question, options, _ = QUESTIONS[self.question_index]
        self.question_label.setText(
            f"第 {self.question_index + 1} 題 / 共 {len(QUESTIONS)} 題\n{question}"
        )

        # 暫時取消互斥，才能清除上一題的選取狀態。
        self.answer_group.setExclusive(False)
        for index, button in enumerate(self.answer_buttons):
            button.setChecked(False)
            button.setText(f"{'ABCD'[index]}. {options[index]}")
        self.answer_group.setExclusive(True)

        is_last = self.question_index == len(QUESTIONS) - 1
        self.next_button.setText("完成測驗" if is_last else "下一題（Next）")
        self.next_button.setEnabled(False)
        self.answer_buttons[0].setFocus()

    def next_question(self):
        # 即使直接呼叫此方法，也不能跳過未作答的題目或重複計分。
        if self.question_index >= len(QUESTIONS):
            return
        selected = self.answer_group.checkedId()
        if selected == -1:
            return

        if selected == QUESTIONS[self.question_index][2]:
            self.correct_count += 1
        self.question_index += 1

        if self.question_index < len(QUESTIONS):
            self.show_question()
        else:
            self.show_result()

    def show_result(self):
        wrong_count = len(QUESTIONS) - self.correct_count
        self.result_label.setText(
            f"總分：{self.correct_count * 20} / {len(QUESTIONS) * 20}\n"
            f"答對題數：{self.correct_count}\n"
            f"答錯題數：{wrong_count}"
        )
        self.next_button.setEnabled(False)
        self.pages.setCurrentWidget(self.result_page)
        self.restart_button.setFocus()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = QuizWindow()
    window.show()
    sys.exit(app.exec())
