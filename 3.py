from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Callable

# --- 1. Singleton Logger (з Завдання 3.1) ---
class SingletonMeta(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Logger(metaclass=SingletonMeta):
    def log(self, level, message):
        print(f"[{level}] {datetime.now().strftime('%H:%M:%S')} - {message}")

# --- 2. MVC та Патерни (з Завдання 3.2) ---

class EventEmitter:
    def __init__(self): self._listeners = {}
    def on(self, event, callback): self._listeners.setdefault(event, []).append(callback)
    def emit(self, event, *args):
        for cb in self._listeners.get(event, []): cb(*args)

@dataclass
class Task:
    title: str; priority: int; deadline: datetime; completed: bool = False

class TaskModel(EventEmitter):
    def __init__(self):
        super().__init__()
        self._tasks = []
    
    def add_task(self, title, priority, deadline):
        task = Task(title, priority, deadline)
        self._tasks.append(task)
        self.emit("task_added", task)

class TaskView:
    def show_message(self, message): print(f"VIEW: {message}")

class TaskController:
    def __init__(self, model, view):
        self._model = model
        self._view = view
        self._logger = Logger() # Використовуємо Singleton Logger
        
        # Підписка на події з логуванням через Singleton Logger
        self._model.on("task_added", lambda t: self._logger.log("INFO", f"Додано нове завдання: {t.title}"))
        self._model.on("task_added", lambda t: self._view.show_message(f"Задача {t.title} успішно створена"))

    def add_task(self, title, priority, deadline):
        self._model.add_task(title, priority, deadline)

# --- 3. Демонстрація роботи ---

def main():
    model = TaskModel()
    view = TaskView()
    ctrl = TaskController(model, view)
    
    # Створення завдань ініціює подію, яка обробляється і View, і Logger
    ctrl.add_task("Інтегроване завдання", 1, datetime.now())

if __name__ == "__main__":
    main()