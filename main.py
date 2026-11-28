"""
main.py — главное меню: пять кнопок, каждая открывает визуализацию своего задания.
Запуск:  python main.py
"""
import random
import tkinter as tk

import common as ui
import cartoon as art
from task1_sorting import SortingWindow       # задание 1: сортировки
from task2_strings import StringsWindow       # задание 2: строки
from task3_stack import StackWindow           # задание 3: стек
from task4_tree import TreeWindow             # задание 4: деревья
from task5_graphs import GraphsWindow         # задание 5: графы

TASKS = [                                     # (заголовок, описание, класс окна, цвет кнопки)
    ("1 · Сортировки", "Bubble / Merge / Quick — гонка на одном массиве", SortingWindow, ui.ACCENT),
    ("2 · Строки", "Поиск подстроки (КМП) и циклический сдвиг", StringsWindow, ui.GOOD),
    ("3 · Стек", "Правильная скобочная последовательность, ближайший меньший", StackWindow, ui.WARN),
    ("4 · Деревья", "BST: вершины с одним ребёнком, баланс", TreeWindow, ui.PURPLE),
    ("5 · Графы", "Дейкстра (ЕГЭ) и Флойд–Уоршелл (школа)", GraphsWindow, ui.PINK),
]


class Launcher(tk.Tk):
    """Главное окно с декоративной анимацией «падающих столбиков» и кнопками заданий."""
    W, H = 760, 560

    def __init__(self):
        super().__init__()
        ui.setup_window(self, "Алгоритмы и структуры данных — визуализации", self.W, self.H)
        self.canvas = tk.Canvas(self, width=self.W, height=self.H, bg=ui.BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)                       # холст на всё окно
        self.bars = [self.new_bar(random.uniform(0, self.H)) for _ in range(38)]   # фоновые столбики
        self.frame_count = 0
        self.windows = []                                                # открытые окна заданий
        self.canvas.create_text(self.W / 2, 62, text="Алгоритмы и структуры данных",
                                fill=ui.TEXT, font=("Helvetica", 26, "bold"))
        self.canvas.create_text(self.W / 2, 100, text="выберите задание — откроется визуализация",
                                fill=ui.MUTED, font=ui.FONT)
        for index, (title, description, window_class, color) in enumerate(TASKS):
            card = tk.Frame(self.canvas, bg=ui.PANEL)                    # «карточка» задания
            button = ui.make_button(card, title, lambda cls=window_class: self.open(cls), color)
            button.config(width=16, font=("Helvetica", 12, "bold"))
            button.pack(side="left", padx=10, pady=10)
            ui.make_label(card, description, ui.TEXT).pack(side="left", padx=10)
            card.config(bg=ui.PANEL)
            for child in card.winfo_children()[1:]:
                child.config(bg=ui.PANEL)                                # подпись на фоне карточки
            self.canvas.create_window(self.W / 2, 175 + index * 70, window=card, width=620)
        self.animate()                                                   # запускаем фон

    def new_bar(self, y):
        """Создаёт фоновый столбик: [id фигуры, x, y, ширина, высота, скорость]."""
        x = random.uniform(0, self.W)
        width = random.uniform(5, 14)
        height = random.uniform(20, 90)
        color = random.choice([ui.ACCENT, ui.GOOD, ui.WARN, ui.PURPLE, ui.PINK])
        shape = self.canvas.create_rectangle(x, y, x + width, y + height, fill=color, outline="", stipple="gray25")
        self.canvas.tag_lower(shape)                                     # прячем под кнопки и текст
        return [shape, x, y, width, height, random.uniform(0.6, 2.2)]

    def animate(self):
        """Мягкое движение фона, мигание талисмана и его короткие реплики."""
        for bar in self.bars:
            bar[2] += bar[5]
            if bar[2] > self.H:
                self.canvas.delete(bar[0])
                bar[:] = self.new_bar(-100)
            else:
                self.canvas.coords(bar[0], bar[1], bar[2], bar[1] + bar[3], bar[2] + bar[4])
        self.frame_count += 1
        phrases = ("Разбираем по шагам!", "Без магии — только алгоритмы!", "Проверим каждое движение!")
        phrase = phrases[(self.frame_count // 110) % len(phrases)]
        art.draw_mascot(self.canvas, self.W - 54, 138, scale=0.52,
                        speech=phrase, blink=(self.frame_count % 95 < 3),
                        tag="menu-mascot")
        self.after(30, self.animate)

    def open(self, window_class):
        """Открывает окно задания поверх главного."""
        self.windows.append(window_class(self))


if __name__ == "__main__":
    Launcher().mainloop()
