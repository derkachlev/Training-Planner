import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os

DATA_FILE = "data.json"

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("800x500")

        # Данные
        self.trainings = []
        self.load_data()

        # Виджеты ввода
        input_frame = ttk.LabelFrame(root, text="Добавить тренировку", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Тип тренировки:").grid(row=0, column=2, padx=5, pady=5)
        self.type_combo = ttk.Combobox(input_frame, values=["Бег", "Велосипед", "Плавание", "Силовая", "Йога"], width=12)
        self.type_combo.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Длительность (мин):").grid(row=0, column=4, padx=5, pady=5)
        self.duration_entry = ttk.Entry(input_frame, width=10)
        self.duration_entry.grid(row=0, column=5, padx=5, pady=5)

        self.add_btn = ttk.Button(input_frame, text="Добавить тренировку", command=self.add_training)
        self.add_btn.grid(row=0, column=6, padx=10, pady=5)

        # Фильтры
        filter_frame = ttk.LabelFrame(root, text="Фильтры", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Фильтр по типу:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_type = ttk.Combobox(filter_frame, values=["Все", "Бег", "Велосипед", "Плавание", "Силовая", "Йога"], width=12)
        self.filter_type.set("Все")
        self.filter_type.grid(row=0, column=1, padx=5, pady=5)
        self.filter_type.bind("<<ComboboxSelected>>", self.apply_filter)

        ttk.Label(filter_frame, text="Фильтр по дате (ГГГГ-ММ-ДД):").grid(row=0, column=2, padx=5, pady=5)
        self.filter_date = ttk.Entry(filter_frame, width=15)
        self.filter_date.grid(row=0, column=3, padx=5, pady=5)
        self.filter_date.bind("<KeyRelease>", self.apply_filter)

        self.clear_filter_btn = ttk.Button(filter_frame, text="Сбросить фильтры", command=self.clear_filters)
        self.clear_filter_btn.grid(row=0, column=4, padx=10, pady=5)

        # Таблица
        columns = ("id", "date", "type", "duration")
        self.tree = ttk.Treeview(root, columns=columns, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип")
        self.tree.heading("duration", text="Длительность (мин)")
        self.tree.column("id", width=50)
        self.tree.column("date", width=120)
        self.tree.column("type", width=150)
        self.tree.column("duration", width=120)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Кнопка удаления
        self.delete_btn = ttk.Button(root, text="Удалить выбранную тренировку", command=self.delete_training)
        self.delete_btn.pack(pady=5)

        # Обновить таблицу
        self.refresh_table()

    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def add_training(self):
        date = self.date_entry.get().strip()
        training_type = self.type_combo.get()
        duration = self.duration_entry.get().strip()

        if not date or not training_type or not duration:
            messagebox.showerror("Ошибка", "Заполните все поля!")
            return

        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return

        try:
            duration_min = float(duration)
            if duration_min <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом!")
            return

        new_id = max([t["id"] for t in self.trainings], default=0) + 1
        self.trainings.append({
            "id": new_id,
            "date": date,
            "type": training_type,
            "duration": duration_min
        })
        self.save_data()
        self.refresh_table()
        self.clear_inputs()

    def delete_training(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите тренировку для удаления")
            return
        item = self.tree.item(selected[0])
        training_id = item["values"][0]
        self.trainings = [t for t in self.trainings if t["id"] != training_id]
        self.save_data()
        self.refresh_table()

    def clear_inputs(self):
        self.date_entry.delete(0, tk.END)
        self.type_combo.set("")
        self.duration_entry.delete(0, tk.END)

    def apply_filter(self, event=None):
        self.refresh_table()

    def clear_filters(self):
        self.filter_type.set("Все")
        self.filter_date.delete(0, tk.END)
        self.refresh_table()

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        filtered = self.trainings[:]

        # Фильтр по типу
        selected_type = self.filter_type.get()
        if selected_type != "Все":
            filtered = [t for t in filtered if t["type"] == selected_type]

        # Фильтр по дате
        date_filter = self.filter_date.get().strip()
        if date_filter:
            filtered = [t for t in filtered if t["date"] == date_filter]

        for t in filtered:
            self.tree.insert("", tk.END, values=(t["id"], t["date"], t["type"], t["duration"]))

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.trainings, f, indent=4, ensure_ascii=False)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.trainings = json.load(f)
            except:
                self.trainings = []
        else:
            self.trainings = []

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()