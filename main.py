import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
from datetime import datetime

class TaskGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Task Generator")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Предопределённые задачи (название, категория)
        self.default_tasks = [
                    
            # Учёба (5 задач)
            ("Изучить новую библиотеку", "Учёба"),
            ("Решить задачу на алгоритмы", "Учёба"),
            ("Посмотреть обучающий видеоурок", "Учёба"),
            ("Прочитать главу из учебника", "Учёба"),
            ("Написать конспект", "Учёба"),
            
            # Работа (5 задач)
            ("Создать презентацию", "Работа"),
            ("Написать пост в блог", "Работа"),
            ("Ответить на рабочие письма", "Работа"),
            ("Провести анализ данных", "Работа"),
            ("Составить план на неделю", "Работа")        ]
        
        # Загрузка истории из файла
        self.history = self.load_history()
        self.current_filter = "Все"
        
        self.setup_ui()
        self.refresh_history_display()
    
    def setup_ui(self):
        # Рамка для генерации
        gen_frame = ttk.LabelFrame(self.root, text="Генератор задач", padding=10)
        gen_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.task_var = tk.StringVar()
        self.task_display = ttk.Entry(gen_frame, textvariable=self.task_var, 
                                      state="readonly", font=("Arial", 12))
        self.task_display.pack(fill=tk.X, pady=5)
        
        generate_btn = ttk.Button(gen_frame, text="🎲 Сгенерировать задачу", 
                                  command=self.generate_task)
        generate_btn.pack(pady=5)
        
        # Рамка для добавления новой задачи
        add_frame = ttk.LabelFrame(self.root, text="Добавить новую задачу", padding=10)
        add_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(add_frame, text="Название:").grid(row=0, column=0, sticky=tk.W)
        self.new_task_entry = ttk.Entry(add_frame, width=35)
        self.new_task_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(add_frame, text="Категория:").grid(row=1, column=0, sticky=tk.W)
        self.category_var = tk.StringVar(value="Учёба")
        category_menu = ttk.Combobox(add_frame, textvariable=self.category_var, 
                                     values=["Учёба", "Спорт", "Работа"], width=32)
        category_menu.grid(row=1, column=1, padx=5)
        
        add_btn = ttk.Button(add_frame, text="➕ Добавить", command=self.add_task)
        add_btn.grid(row=2, column=0, columnspan=2, pady=5)
        
        # Рамка для фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация истории", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(filter_frame, text="Показать задачи категории:").pack(side=tk.LEFT)
        self.filter_var = tk.StringVar(value="Все")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var, 
                                    values=["Все", "Учёба", "Спорт", "Работа"], 
                                    state="readonly", width=20)
        filter_combo.pack(side=tk.LEFT, padx=10)
        filter_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Рамка для истории
        history_frame = ttk.LabelFrame(self.root, text="История задач", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Список с прокруткой
        scrollbar = ttk.Scrollbar(history_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_listbox = tk.Listbox(history_frame, yscrollcommand=scrollbar.set,
                                          font=("Arial", 10), height=12)
        self.history_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_listbox.yview)
        
        # Кнопки управления историей
        btn_frame = ttk.Frame(history_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        
        clear_btn = ttk.Button(btn_frame, text="🗑 Очистить историю", command=self.clear_history)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        save_btn = ttk.Button(btn_frame, text="💾 Сохранить историю", command=self.save_history_to_file)
        save_btn.pack(side=tk.LEFT, padx=5)
    
    def generate_task(self):
        """Выбирает случайную задачу из всех доступных"""
        if not self.history:
            # Если истории нет, используем default_tasks
            available = self.default_tasks
        else:
            # Формируем список всех уникальных задач из истории
            unique_tasks = {(item['task'], item['category']) for item in self.history}
            available = list(unique_tasks) if unique_tasks else self.default_tasks
        
        if available:
            task, category = random.choice(available)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.history.append({
                'task': task,
                'category': category,
                'timestamp': timestamp
            })
            self.task_var.set(f"🔹 {task} (категория: {category})")
            self.save_history_to_file()
            self.refresh_history_display()
        else:
            messagebox.showwarning("Нет задач", "Добавьте задачи перед генерацией!")
    
    def add_task(self):
        """Добавляет новую задачу с проверкой на пустую строку"""
        new_task = self.new_task_entry.get().strip()
        category = self.category_var.get()
        
        # Проверка корректности ввода
        if not new_task:
            messagebox.showerror("Ошибка", "Название задачи не может быть пустым!")
            return
        
        # Проверка на дубликат
        for item in self.history:
            if item['task'] == new_task and item['category'] == category:
                messagebox.showwarning("Предупреждение", "Такая задача уже существует!")
                return
        
        # Добавляем новую задачу (без даты, она появится при генерации)
        self.new_task_entry.delete(0, tk.END)
        messagebox.showinfo("Успех", f"Задача '{new_task}' добавлена в категорию '{category}'!")
        # Можно добавить в историю сразу как предложение, но не будем загрязнять историю
        # Просто сохраним для будущей генерации, добавив в default_tasks
        self.default_tasks.append((new_task, category))
    
    def on_filter_change(self, event=None):
        """Обработчик изменения фильтра"""
        self.current_filter = self.filter_var.get()
        self.refresh_history_display()
    
    def refresh_history_display(self):
        """Обновляет отображение истории с учётом фильтра"""
        self.history_listbox.delete(0, tk.END)
        
        filtered_history = self.history
        if self.current_filter != "Все":
            filtered_history = [item for item in self.history if item['category'] == self.current_filter]
        
        if not filtered_history:
            self.history_listbox.insert(tk.END, "Нет задач в этой категории")
        else:
            for item in filtered_history:
                display_text = f"[{item['timestamp']}] {item['task']} — ({item['category']})"
                self.history_listbox.insert(tk.END, display_text)
    
    def clear_history(self):
        """Очищает всю историю"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history_to_file()
            self.refresh_history_display()
            self.task_var.set("")
            messagebox.showinfo("Готово", "История очищена!")
    
    def save_history_to_file(self):
        """Сохраняет историю в JSON файл"""
        try:
            with open("tasks_history.json", "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю: {e}")
    
    def load_history(self):
        """Загружает историю из JSON файла"""
        if os.path.exists("tasks_history.json"):
            try:
                with open("tasks_history.json", "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskGenerator(root)
    root.mainloop()

