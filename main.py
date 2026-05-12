import tkinter as tk
from tkinter import ttk, messagebox, StringVar
import json
import os
from datetime import datetime
import re


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("💰 Expense Tracker - Трекер расходов")
        self.root.geometry("900x650")
        self.root.resizable(True, True)

        # Цветовая схема
        self.colors = {
            'bg': '#f0f0f0',
            'primary': '#2196F3',
            'success': '#4CAF50',
            'danger': '#f44336',
            'warning': '#FF9800',
            'dark': '#333333'
        }

        # Данные
        self.expenses = []
        self.categories = ["Еда", "Транспорт", "Развлечения", "Здоровье",
                          "Коммунальные услуги", "Покупки", "Путешествия", "Другое"]

        # Загрузка данных
        self.load_data()

        # Создание интерфейса
        self.create_widgets()

        # Обновление таблицы
        self.refresh_table()

    def load_data(self):
        """Загрузка расходов из JSON файла"""
        if os.path.exists('expenses.json'):
            try:
                with open('expenses.json', 'r', encoding='utf-8') as f:
                    self.expenses = json.load(f)
            except Exception as e:
                print(f"Ошибка загрузки: {e}")
                self.expenses = []
        else:
            # Добавляем тестовые данные для демонстрации
            self.expenses = [
                {"amount": 450.50, "category": "Еда", "date": "2024-01-15", "description": "Продукты"},
                {"amount": 300.00, "category": "Транспорт", "date": "2024-01-16", "description": "Такси"},
                {"amount": 1200.00, "category": "Развлечения", "date": "2024-01-17", "description": "Кино и ужин"},
                {"amount": 2500.00, "category": "Покупки", "date": "2024-01-18", "description": "Одежда"},
                {"amount": 800.00, "category": "Еда", "date": "2024-01-19", "description": "Ресторан"}
            ]
            self.save_data()

    def save_data(self):
        """Сохранение расходов в JSON файл"""
        try:
            with open('expenses.json', 'w', encoding='utf-8') as f:
                json.dump(self.expenses, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")
            return False

    def create_widgets(self):
        """Создание всех виджетов интерфейса"""

        # Стиль для виджетов
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview', rowheight=25)
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))

        # Основной контейнер
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(2, weight=1)

        # ========== Рамка добавления расхода ==========
        add_frame = ttk.LabelFrame(main_container, text="➕ Добавить расход", padding="10")
        add_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Поля ввода
        ttk.Label(add_frame, text="Сумма (₽):", font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.amount_entry = ttk.Entry(add_frame, width=20, font=('Arial', 10))
        self.amount_entry.grid(row=0, column=1, padx=(0, 20), pady=5)

        ttk.Label(add_frame, text="Категория:", font=('Arial', 10)).grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.category_var = StringVar()
        self.category_combo = ttk.Combobox(add_frame, textvariable=self.category_var, values=self.categories, width=15, state='readonly')
        self.category_combo.grid(row=0, column=3, padx=(0, 20), pady=5)
        if self.categories:
            self.category_combo.set(self.categories[0])

        ttk.Label(add_frame, text="Дата (ГГГГ-ММ-ДД):", font=('Arial', 10)).grid(row=0, column=4, sticky=tk.W, padx=(0, 10))
        self.date_entry = ttk.Entry(add_frame, width=15, font=('Arial', 10))
        self.date_entry.grid(row=0, column=5, padx=(0, 20), pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        ttk.Label(add_frame, text="Описание:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        self.desc_entry = ttk.Entry(add_frame, width=60, font=('Arial', 10))
        self.desc_entry.grid(row=1, column=1, columnspan=5, sticky=(tk.W, tk.E), pady=(5, 0))

        # Кнопка добавления
        add_btn = tk.Button(add_frame, text="Добавить расход", bg=self.colors['success'], fg='white',
                           font=('Arial', 10, 'bold'), padx=20, pady=5, command=self.add_expense)
        add_btn.grid(row=2, column=0, columnspan=6, pady=(10, 0))

        # ========== Рамка фильтрации ==========
        filter_frame = ttk.LabelFrame(main_container, text="🔍 Фильтрация", padding="10")
        filter_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(filter_frame, text="Категория:", font=('Arial', 10)).grid(row=0, column=0, padx=(0, 10))
        self.filter_category = ttk.Combobox(filter_frame, values=["Все"] + self.categories, width=15, state='readonly')
        self.filter_category.grid(row=0, column=1, padx=(0, 20))
        self.filter_category.set("Все")
        self.filter_category.bind('<<ComboboxSelected>>', lambda e: self.refresh_table())

        ttk.Label(filter_frame, text="Дата от:", font=('Arial', 10)).grid(row=0, column=2, padx=(0, 10))
        self.filter_date_from = ttk.Entry(filter_frame, width=12)
        self.filter_date_from.grid(row=0, column=3, padx=(0, 10))

        ttk.Label(filter_frame, text="до:", font=('Arial', 10)).grid(row=0, column=4, padx=(0, 10))
        self.filter_date_to = ttk.Entry(filter_frame, width=12)
        self.filter_date_to.grid(row=0, column=5, padx=(0, 20))

        # Кнопки фильтрации
        filter_btn = tk.Button(filter_frame, text="Применить фильтр", bg=self.colors['primary'], fg='white',
                              font=('Arial', 9), command=self.refresh_table)
        filter_btn.grid(row=0, column=6, padx=(0, 10))

        reset_btn = tk.Button(filter_frame, text="Сбросить", bg=self.colors['warning'], fg='white',
                             font=('Arial', 9), command=self.reset_filters)
        reset_btn.grid(row=0, column=7)

        # ========== Рамка статистики ==========
        stats_frame = ttk.LabelFrame(main_container, text="📊 Статистика", padding="10")
        stats_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Период для подсчёта
        ttk.Label(stats_frame, text="Период подсчёта:", font=('Arial', 10, 'bold')).grid(row=0, column=0, padx=(0, 10))

        ttk.Label(stats_frame, text="от:", font=('Arial', 10)).grid(row=0, column=1, padx=(0, 10))
        self.stats_date_from = ttk.Entry(stats_frame, width=12)
        self.stats_date_from.grid(row=0, column=2, padx=(0, 10))

        ttk.Label(stats_frame, text="до:", font=('Arial', 10)).grid(row=0, column=3, padx=(0, 10))
        self.stats_date_to = ttk.Entry(stats_frame, width=12)
        self.stats_date_to.grid(row=0, column=4, padx=(0, 20))

        # Кнопка подсчёта
        calc_btn = tk.Button(stats_frame, text="Подсчитать сумму", bg=self.colors['primary'], fg='white',
                            font=('Arial', 9), command=self.calculate_sum)
        calc_btn.grid(row=0, column=5, padx=(0, 10))

        # Результат
        self.result_label = tk.Label(stats_frame, text="Сумма за период: 0.00 ₽", font=('Arial', 12, 'bold'),
                                     fg=self.colors['dark'])
        self.result_label.grid(row=0, column=6, padx=(10, 0))

        # ========== Таблица расходов ==========
        table_frame = ttk.LabelFrame(main_container, text="📋 Список расходов", padding="10")
        table_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        # Создание Treeview
        columns = ("ID", "Дата", "Категория", "Описание", "Сумма")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        # Настройка колонок
        self.tree.heading("ID", text="№")
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Описание", text="Описание")
        self.tree.heading("Сумма", text="Сумма (₽)")

        self.tree.column("ID", width=40, anchor="center")
        self.tree.column("Дата", width=100, anchor="center")
        self.tree.column("Категория", width=120, anchor="center")
        self.tree.column("Описание", width=350, anchor="w")
        self.tree.column("Сумма", width=100, anchor="e")

        # Добавление скроллбара
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # ========== Кнопки действий ==========
        action_frame = ttk.Frame(main_container)
        action_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 5))

        delete_btn = tk.Button(action_frame, text="🗑 Удалить выбранное", bg=self.colors['danger'], fg='white',
                              font=('Arial', 9), command=self.delete_expense)
        delete_btn.pack(side=tk.LEFT, padx=(0, 10))

        edit_btn = tk.Button(action_frame, text="✏ Редактировать", bg=self.colors['warning'], fg='white',
                            font=('Arial', 9), command=self.edit_expense)
        edit_btn.pack(side=tk.LEFT, padx=(0, 10))

        save_btn = tk.Button(action_frame, text="💾 Сохранить данные", bg=self.colors['success'], fg='white',
                            font=('Arial', 9), command=self.manual_save)
        save_btn.pack(side=tk.LEFT)

        # Информационная метка
        self.info_label = tk.Label(main_container, text="", font=('Arial', 9), fg='gray')
        self.info_label.grid(row=5, column=0, sticky=tk.W)

    def validate_amount(self, amount_str):
        """Проверка корректности суммы"""
        try:
            amount = float(amount_str)
            if amount <= 0:
                return False, "Сумма должна быть положительным числом"
            if amount > 999999999:
                return False, "Сумма слишком большая"
            return True, amount
        except ValueError:
            return False, "Введите корректное число"

    def validate_date(self, date_str):
        """Проверка корректности даты"""
        pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(pattern, date_str):
            return False, "Используйте формат ГГГГ-ММ-ДД"

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True, date_str
        except ValueError:
            return False, "Неверная дата"

    def add_expense(self):
        """Добавление нового расхода"""
        # Получение данных
        amount_str = self.amount_entry.get().strip()
        category = self.category_var.get()
        date_str = self.date_entry.get().strip()
        description = self.desc_entry.get().strip()

        # Валидация
        is_valid, amount_or_error = self.validate_amount(amount_str)
        if not is_valid:
            messagebox.showerror("Ошибка валидации", amount_or_error)
            return

        is_valid, date_or_error = self.validate_date(date_str)
        if not is_valid:
            messagebox.showerror("Ошибка валидации", date_or_error)
            return

        if not description:
            description = "Без описания"

        if len(description) > 100:
            messagebox.showerror("Ошибка", "Описание не должно превышать 100 символов")
            return

        # Добавление расхода
        expense = {
            "amount": amount_or_error,
            "category": category,
            "date": date_or_error,
            "description": description
        }

        self.expenses.append(expense)

        if self.save_data():
            messagebox.showinfo("Успех", "Расход успешно добавлен!")

            # Очистка полей
            self.amount_entry.delete(0, tk.END)
            self.desc_entry.delete(0, tk.END)
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

            # Обновление таблицы
            self.refresh_table()

    def delete_expense(self):
        """Удаление выбранного расхода"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления")
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить выбранный расход?"):
            # Получаем индекс из выделенного элемента
            for item in selected:
                item_values = self.tree.item(item)['values']
                expense_id = int(item_values[0]) - 1
                if 0 <= expense_id < len(self.expenses):
                    deleted = self.expenses.pop(expense_id)

            if self.save_data():
                messagebox.showinfo("Успех", "Расход удалён")
                self.refresh_table()

    def edit_expense(self):
        """Редактирование выбранного расхода"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для редактирования")
            return

        # Получаем данные выбранной записи
        item = selected[0]
        item_values = self.tree.item(item)['values']
        expense_id = int(item_values[0]) - 1

        if 0 <= expense_id < len(self.expenses):
            expense = self.expenses[expense_id]

            # Создаём окно редактирования
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Редактирование расхода")
            edit_window.geometry("400x300")
            edit_window.resizable(False, False)

            # Поля для редактирования
            ttk.Label(edit_window, text="Сумма (₽):", font=('Arial', 10)).pack(pady=(20, 5))
            amount_edit = ttk.Entry(edit_window, font=('Arial', 10))
            amount_edit.insert(0, str(expense['amount']))
            amount_edit.pack(pady=(0, 10))

            ttk.Label(edit_window, text="Категория:", font=('Arial', 10)).pack(pady=(0, 5))
            category_edit = ttk.Combobox(edit_window, values=self.categories, state='readonly')
            category_edit.set(expense['category'])
            category_edit.pack(pady=(0, 10))

            ttk.Label(edit_window, text="Дата (ГГГГ-ММ-ДД):", font=('Arial', 10)).pack(pady=(0, 5))
            date_edit = ttk.Entry(edit_window, font=('Arial', 10))
            date_edit.insert(0, expense['date'])
            date_edit.pack(pady=(0, 10))

            ttk.Label(edit_window, text="Описание:", font=('Arial', 10)).pack(pady=(0, 5))
            desc_edit = ttk.Entry(edit_window, font=('Arial', 10), width=40)
            desc_edit.insert(0, expense['description'])
            desc_edit.pack(pady=(0, 20))

            # Кнопка сохранения
            def save_edit():
                # Валидация
                is_valid, amount = self.validate_amount(amount_edit.get())
                if not is_valid:
                    messagebox.showerror("Ошибка", amount)
                    return

                is_valid, date = self.validate_date(date_edit.get())
                if not is_valid:
                    messagebox.showerror("Ошибка", date)
                    return

                # Обновление данных
                self.expenses[expense_id] = {
                    "amount": amount,
                    "category": category_edit.get(),
                    "date": date,
                    "description": desc_edit.get() if desc_edit.get() else "Без описания"
                }

                if self.save_data():
                    messagebox.showinfo("Успех", "Расход обновлён")
                    edit_window.destroy()
                    self.refresh_table()

            save_btn = tk.Button(edit_window, text="Сохранить", bg=self.colors['success'], fg='white',
                                font=('Arial', 10, 'bold'), command=save_edit)
            save_btn.pack(pady=(0, 20))

    def get_filtered_expenses(self):
        """Получение отфильтрованного списка расходов"""
        filtered = self.expenses.copy()

        # Фильтрация по категории
        category = self.filter_category.get()
        if category != "Все":
            filtered = [e for e in filtered if e['category'] == category]

        # Фильтрация по дате
        date_from = self.filter_date_from.get().strip()
        date_to = self.filter_date_to.get().strip()

        if date_from:
            try:
                from_date = datetime.strptime(date_from, "%Y-%m-%d")
                filtered = [e for e in filtered if datetime.strptime(e['date'], "%Y-%m-%d") >= from_date]
            except:
                pass

        if date_to:
            try:
                to_date = datetime.strptime(date_to, "%Y-%m-%d")
                filtered = [e for e in filtered if datetime.strptime(e['date'], "%Y-%m-%d") <= to_date]
            except:
                pass

        return filtered

    def refresh_table(self):
        """Обновление таблицы расходов"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получение отфильтрованных данных
        filtered = self.get_filtered_expenses()

        # Сортировка по дате (новые сверху)
        filtered.sort(key=lambda x: x['date'], reverse=True)

        # Добавление в таблицу
        for i, expense in enumerate(filtered, 1):
            self.tree.insert("", tk.END, values=(
                i,
                expense['date'],
                expense['category'],
                expense['description'][:50],
                f"{expense['amount']:,.2f}"
            ))

        # Обновление информации
        self.info_label.config(text=f"Всего записей: {len(filtered)} из {len(self.expenses)} | Последнее обновление: {datetime.now().strftime('%H:%M:%S')}")

    def calculate_sum(self):
        """Подсчёт суммы расходов за выбранный период"""
        date_from = self.stats_date_from.get().strip()
        date_to = self.stats_date_to.get().strip()

        if not date_from and not date_to:
            # Если период не указан, считаем все расходы
            total = sum(expense['amount'] for expense in self.expenses)
            period_text = "всех расходов"
        else:
            filtered = self.expenses.copy()

            # Фильтрация по дате
            if date_from:
                try:
                    from_date = datetime.strptime(date_from, "%Y-%m-%d")
                    filtered = [e for e in filtered if datetime.strptime(e['date'], "%Y-%m-%d") >= from_date]
                except:
                    messagebox.showerror("Ошибка", "Неверный формат начальной даты")
                    return

            if date_to:
                try:
                    to_date = datetime.strptime(date_to, "%Y-%m-%d")
                    filtered = [e for e in filtered if datetime.strptime(e['date'], "%Y-%m-%d") <= to_date]
                except:
                    messagebox.showerror("Ошибка", "Неверный формат конечной даты")
                    return

            total = sum(expense['amount'] for expense in filtered)

            period_text = f"{date_from if date_from else 'начало'} - {date_to if date_to else 'сегодня'}"

        # Отображение результата
        self.result_label.config(text=f"Сумма за {period_text}: {total:,.2f} ₽")

        # Дополнительная информация
        count = len(filtered) if 'filtered' in locals() else len(self.expenses)
        messagebox.showinfo("Результат подсчёта",
                           f"📊 Статистика за период:\n\n"
                           f"Период: {period_text}\n"
                           f"Количество расходов: {count}\n"
                           f"Общая сумма: {total:,.2f} ₽\n"
                           f"Средний расход: {(total/count) if count > 0 else 0:,.2f} ₽")

    def reset_filters(self):
        """Сброс фильтров"""
        self.filter_category.set("Все")
        self.filter_date_from.delete(0, tk.END)
        self.filter_date_to.delete(0, tk.END)
        self.refresh_table()

    def manual_save(self):
        """Ручное сохранение данных"""
        if self.save_data():
            messagebox.showinfo("Успех", "Данные успешно сохранены")


def main():
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()
