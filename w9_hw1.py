import tkinter as tk
from tkinter import messagebox, ttk


class TodoApp:
    def __init__(self, root):
        self.root = root
        root.title("待辦事項管理")
        root.geometry("600x610")
        root.minsize(420, 400)
        root.option_add("*Font", ("Microsoft JhengHei", 12))

        container = ttk.Frame(root, padding=20)
        container.pack(fill=tk.BOTH, expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(2, weight=1)

        ttk.Label(container, text="請輸入待辦事項：").grid(
            row=0, column=0, sticky=tk.W, pady=(10, 8)
        )

        self.task_input = ttk.Entry(container)
        self.task_input.grid(row=1, column=0, sticky=tk.EW, pady=(0, 16))
        self.task_input.bind("<Return>", self.add_task)

        list_frame = ttk.Frame(container)
        list_frame.grid(row=2, column=0, sticky=tk.NSEW)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        self.task_list = tk.Listbox(
            list_frame, selectmode=tk.SINGLE, exportselection=False,
            activestyle="none", selectbackground="#0078d7",
            selectforeground="white",
        )
        self.task_list.grid(row=0, column=0, sticky=tk.NSEW)
        self.task_list.bind("<<ListboxSelect>>", self.update_delete_button)

        vertical_scroll = ttk.Scrollbar(
            list_frame, orient=tk.VERTICAL, command=self.task_list.yview
        )
        vertical_scroll.grid(row=0, column=1, sticky=tk.NS)
        horizontal_scroll = ttk.Scrollbar(
            list_frame, orient=tk.HORIZONTAL, command=self.task_list.xview
        )
        horizontal_scroll.grid(row=1, column=0, sticky=tk.EW)
        self.task_list.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set,
        )

        buttons = ttk.Frame(container)
        buttons.grid(row=3, column=0, sticky=tk.EW, padx=24, pady=24)
        for column in range(3):
            buttons.columnconfigure(column, weight=1)

        ttk.Button(buttons, text="新增", command=self.add_task).grid(
            row=0, column=0, sticky=tk.EW, padx=6
        )
        self.delete_button = ttk.Button(
            buttons, text="刪除選取", command=self.delete_task, state=tk.DISABLED
        )
        self.delete_button.grid(row=0, column=1, sticky=tk.EW, padx=6)
        ttk.Button(buttons, text="全部清除", command=self.clear_tasks).grid(
            row=0, column=2, sticky=tk.EW, padx=6
        )

        self.count_text = tk.StringVar(value="事項總數：0")
        ttk.Label(container, textvariable=self.count_text).grid(
            row=4, column=0, sticky=tk.W, pady=(0, 10)
        )
        self.task_input.focus_set()

    def add_task(self, event=None):
        task = self.task_input.get().strip()
        if not task:
            messagebox.showwarning("提醒", "請輸入非空白的待辦事項。", parent=self.root)
            self.task_input.focus_set()
            return

        self.task_list.insert(tk.END, task)
        self.task_list.see(tk.END)
        self.task_input.delete(0, tk.END)
        self.update_count()
        self.task_input.focus_set()

    def delete_task(self):
        selected = self.task_list.curselection()
        if not selected:
            return
        self.task_list.delete(selected[0])
        self.update_count()

    def clear_tasks(self):
        self.task_list.delete(0, tk.END)
        self.update_count()

    def update_count(self):
        self.count_text.set(f"事項總數：{self.task_list.size()}")
        self.update_delete_button()

    def update_delete_button(self, event=None):
        state = tk.NORMAL if self.task_list.curselection() else tk.DISABLED
        self.delete_button.configure(state=state)


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
