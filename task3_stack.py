"""
Задание №3 — стек.
  1) Минимальное число удалений, чтобы скобочная последовательность стала правильной.
  2) Для каждого элемента — ближайший справа СТРОГО меньший (монотонный стек).

Важно про пример второй задачи: в ответе стоят ИНДЕКСЫ (с нуля), а не сами значения.
Для массива 1 2 3 2 1 4 2 5 3 1 ответ «-1 4 3 4 -1 6 9 8 9 -1» — например, для a[1]=2
ближайший меньший справа — a[4]=1, то есть индекс 4. Если такого нет — печатаем -1.

Запуск:
    python task3_stack.py                 — окно с визуализацией
    python task3_stack.py --cli brackets  — консоль, задача 1 (строка скобок)
    python task3_stack.py --cli smaller   — консоль, задача 2 (N, затем N чисел)
"""
import sys
import tkinter as tk

import common as ui


# =====================================================================
#                              АЛГОРИТМЫ
# =====================================================================

def min_removals(s):
    """
    Минимум удалений для получения ПСП. Скобки одного типа, поэтому стек из «(»
    можно заменить счётчиком его размера — это тот же алгоритм, но O(1) по памяти.
    """
    open_count = 0                          # сколько «(» ещё ждут пару (размер стека)
    extra_close = 0                         # сколько «)» не нашли пару — их придётся удалить
    for ch in s:                            # идём по строке слева направо
        if ch == "(":                       # открывающая скобка
            open_count += 1                 # «кладём в стек»
        elif ch == ")":                     # закрывающая скобка
            if open_count > 0:              # есть кому в пару
                open_count -= 1             # «снимаем со стека» — пара найдена
            else:                           # пары нет
                extra_close += 1            # эту «)» придётся удалить
    return open_count + extra_close         # лишние «(» (остались в стеке) + лишние «)»


def bracket_steps(s):
    """Тот же алгоритм со НАСТОЯЩИМ стеком индексов — для визуализации. Каждый yield — кадр-словарь."""
    stack = []                              # индексы «(», ждущих пару
    pairs = []                              # найденные пары (индекс «(», индекс «)»)
    bad = []                                # индексы «)» без пары
    for i, ch in enumerate(s):              # проходим по строке
        if ch == "(":
            stack.append(i)                 # кладём индекс в стек
            action = f"«(» в позиции {i}: кладём в стек"
        elif stack:                         # «)» и в стеке есть «(»
            j = stack.pop()                 # достаём парную «(»
            pairs.append((j, i))            # запоминаем пару
            action = f"«)» в позиции {i}: достаём из стека «(» №{j} — пара найдена"
        else:                               # «)» а стек пуст
            bad.append(i)                   # лишняя закрывающая
            action = f"«)» в позиции {i}: стек пуст — эту скобку придётся удалить"
        yield {"i": i, "action": action, "stack": list(stack), "pairs": list(pairs),
               "bad": list(bad), "final": False}
    yield {"i": len(s), "action": "Конец строки: «(» из стека тоже останутся без пары",
           "stack": list(stack), "pairs": list(pairs), "bad": list(bad), "final": True}


def nearest_smaller(a):
    """Для каждого i — индекс ближайшего справа элемента, строго меньшего a[i], иначе -1."""
    result = [-1] * len(a)                  # по умолчанию «не нашли»
    stack = []                              # индексы элементов, для которых ответ ещё не найден
    for i, x in enumerate(a):               # идём слева направо
        while stack and a[stack[-1]] > x:   # x строго меньше элемента на вершине стека?
            result[stack.pop()] = i         # тогда i — ответ для этого элемента; снимаем его со стека
        stack.append(i)                     # i сам ждёт своего меньшего справа
    return result                           # в стеке остались элементы без ответа (-1)


def nearest_smaller_steps(a):
    """Тот же алгоритм по шагам (для анимации)."""
    result = [-1] * len(a)
    stack = []
    for i, x in enumerate(a):
        while stack and a[stack[-1]] > x:
            j = stack.pop()                 # снимаем со стека индекс j
            result[j] = i                   # ответ для j найден
            yield {"i": i, "popped": j, "stack": list(stack), "result": list(result),
                   "text": f"a[{i}]={x} < a[{j}]={a[j]}  →  для индекса {j} ответ {i}, снимаем {j} со стека"}
        stack.append(i)                     # кладём текущий индекс
        yield {"i": i, "popped": None, "stack": list(stack), "result": list(result),
               "text": f"кладём индекс {i} (a[{i}]={x}) в стек"}
    yield {"i": len(a), "popped": None, "stack": list(stack), "result": list(result),
           "text": f"конец: для индексов {stack} в стеке меньшего справа нет → -1"}


def cli(mode):
    """Консольный режим."""
    if mode == "smaller":
        n = int(sys.stdin.readline())                           # первая строка — N
        a = list(map(int, sys.stdin.readline().split()))[:n]    # вторая — сами числа
        print(*nearest_smaller(a))                              # индексы через пробел
    else:
        print(min_removals(sys.stdin.readline().strip()))       # одно число


# =====================================================================
#                              ВИЗУАЛИЗАЦИЯ
# =====================================================================

class BracketsTab(tk.Frame):
    """Вкладка «Получение ПСП»: арки — найденные пары, внизу — стек."""
    W = 1240

    def __init__(self, master):
        super().__init__(master, bg=ui.BG)
        form = tk.Frame(self, bg=ui.BG)
        form.pack(anchor="w")
        ui.make_label(form, "Скобки:").pack(side="left")
        self.entry = ui.make_entry(form, 60, "())(()")           # пример из задания
        self.entry.pack(side="left", padx=8)
        ui.make_button(form, "Ответ", self.on_answer, ui.GOOD).pack(side="left")
        self.result = ui.make_label(self, "", ui.GOOD, ui.FONT_B)
        self.result.pack(anchor="w", pady=(8, 0))
        self.canvas = tk.Canvas(self, width=self.W, height=330, bg=ui.PANEL, highlightthickness=0)
        self.canvas.pack(pady=8)
        self.player = ui.Player(self, self.make_steps, self.render, self.clear)
        self.player.pack(anchor="w")
        self.text = ""

    def read(self):
        """Оставляем только круглые скобки (пробелы и прочее игнорируем)."""
        return "".join(ch for ch in self.entry.get() if ch in "()")

    def on_answer(self):
        self.result.config(text=f"Ответ: минимум удалений = {min_removals(self.read())}", fg=ui.GOOD)

    def clear(self):
        self.canvas.delete("all")
        self.result.config(text="")

    def make_steps(self):
        self.text = self.read()
        self.result.config(text="")
        return bracket_steps(self.text)

    def render(self, st):
        c, s = self.canvas, self.text
        c.delete("all")
        cell = max(10, min(36, (self.W - 60) // max(1, len(s))))  # клетка подстраивается под длину строки
        x0, y0 = 30, 150
        fills = {}
        for j, i in st["pairs"]:                                  # скобки из пар — зелёные
            fills[j] = fills[i] = ui.GOOD
        for b in st["bad"]:                                       # лишние «)» — красные
            fills[b] = ui.BAD
        for j in st["stack"]:                                     # «(» в стеке: жёлтые, в конце — красные
            fills[j] = ui.BAD if st["final"] else ui.WARN
        ui.draw_cells(c, s, x0, y0, cell, fills)
        for j, i in st["pairs"]:                                  # арка над каждой парой
            xj, xi = x0 + j * cell + cell / 2, x0 + i * cell + cell / 2
            height = min(110, 14 + (i - j) * cell * 0.35)         # чем дальше скобки, тем выше арка
            c.create_line(xj, y0, (xj + xi) / 2, y0 - height, xi, y0, smooth=True, fill=ui.GOOD, width=2)
        if not st["final"]:                                       # стрелка на обрабатываемом символе
            c.create_text(x0 + st["i"] * cell + cell / 2, y0 + cell + 12, text="▲", fill=ui.ACCENT, font=ui.FONT_B)
        c.create_text(x0, 230, anchor="w", fill=ui.MUTED, font=ui.FONT_B,
                      text="Стек (индексы «(»; вершина — справа):")
        ui.draw_cells(c, st["stack"], x0, 245, 34, {k: ui.WARN for k in range(len(st["stack"]))})
        total = len(st["bad"]) + (len(st["stack"]) if st["final"] else 0)
        c.create_text(x0, 20, anchor="w", fill=ui.TEXT, font=ui.FONT_B, text=st["action"])
        label = "ИТОГО удалить скобок: " if st["final"] else "лишних «)» пока: "
        c.create_text(x0, 50, anchor="w", fill=ui.GOOD if st["final"] else ui.MUTED, font=ui.FONT_B,
                      text=f"{label}{total}")


class SmallerTab(tk.Frame):
    """Вкладка «Ближайший меньший»: столбики, стек индексов и стрелки-ответы."""
    W, H = 1240, 400

    def __init__(self, master):
        super().__init__(master, bg=ui.BG)
        form = tk.Frame(self, bg=ui.BG)
        form.pack(anchor="w")
        ui.make_label(form, "Массив:").pack(side="left")
        self.entry = ui.make_entry(form, 60, "1 2 3 2 1 4 2 5 3 1")
        self.entry.pack(side="left", padx=8)
        ui.make_button(form, "Ответ", self.on_answer, ui.GOOD).pack(side="left")
        self.result = ui.make_label(self, "", ui.GOOD, ui.FONT_B)
        self.result.pack(anchor="w", pady=(8, 0))
        self.canvas = tk.Canvas(self, width=self.W, height=self.H, bg=ui.PANEL, highlightthickness=0)
        self.canvas.pack(pady=8)
        self.player = ui.Player(self, self.make_steps, self.render, self.clear)
        self.player.pack(anchor="w")
        self.values = []

    def read(self):
        """Разбираем числа; при ошибке возвращаем None."""
        try:
            return list(map(int, self.entry.get().split()))
        except ValueError:
            return None

    def on_answer(self):
        a = self.read()
        if not a:
            self.result.config(text="Введите числа через пробел", fg=ui.BAD)
            return
        self.result.config(text="Ответ: " + " ".join(map(str, nearest_smaller(a))), fg=ui.GOOD)

    def clear(self):
        self.canvas.delete("all")
        self.result.config(text="")

    def make_steps(self):
        a = self.read()
        if not a:
            self.result.config(text="Введите числа через пробел", fg=ui.BAD)
            return iter(())
        self.values = a
        self.result.config(text="")
        return nearest_smaller_steps(a)

    def render(self, st):
        c, a = self.canvas, self.values
        n = len(a)
        c.delete("all")
        left, base_y, top_y = 50, 230, 60
        slot = min(80, (self.W - 2 * left) / n)                   # ширина «слота» под один столбик
        lo, hi = min(a), max(a)
        tops = []                                                 # y верхушек столбиков (нужны стрелкам)
        for idx, value in enumerate(a):
            height = 14 + (value - lo) / ((hi - lo) or 1) * (base_y - top_y - 40)
            x = left + idx * slot + slot / 2                      # центр слота
            if idx == st["popped"]:
                color = ui.BAD                                    # только что снят со стека
            elif idx == st["i"]:
                color = ui.PURPLE                                 # текущий элемент
            elif idx in st["stack"]:
                color = ui.WARN                                   # ждёт ответа
            elif st["result"][idx] != -1:
                color = ui.GOOD                                   # ответ найден
            else:
                color = ui.ACCENT                                 # ещё не обработан
            c.create_rectangle(x - slot * 0.35, base_y - height, x + slot * 0.35, base_y, fill=color, outline="")
            tops.append(base_y - height)
            if slot >= 18:                                        # подписи, если хватает места
                c.create_text(x, base_y - height - 9, text=str(value), fill=ui.TEXT, font=ui.FONT_B)
            c.create_text(x, base_y + 12, text=str(idx), fill=ui.MUTED, font=ui.FONT)
            answer = st["result"][idx]
            c.create_text(x, base_y + 38, text=str(answer), font=ui.FONT_B,
                          fill=ui.GOOD if answer != -1 else ui.MUTED)
        c.create_text(8, base_y + 12, anchor="w", text="idx", fill=ui.MUTED, font=ui.FONT)
        c.create_text(8, base_y + 38, anchor="w", text="ans", fill=ui.MUTED, font=ui.FONT)
        for j, r in enumerate(st["result"]):                      # стрелки «j нашёл свой меньший r»
            if r != -1:
                xj, xr = left + j * slot + slot / 2, left + r * slot + slot / 2
                peak = min(tops[j], tops[r]) - 28
                c.create_line(xj, tops[j] - 22, (xj + xr) / 2, peak, xr, tops[r] - 22,
                              smooth=True, fill=ui.GOOD, width=2, arrow=tk.LAST)
        c.create_text(left, base_y + 70, anchor="w", fill=ui.MUTED, font=ui.FONT_B,
                      text="Стек (индексы элементов, ждущих меньшего справа; вершина — справа):")
        ui.draw_cells(c, st["stack"], left, base_y + 85, 34, {k: ui.WARN for k in range(len(st["stack"]))})
        c.create_text(left, 24, anchor="w", fill=ui.TEXT, font=ui.FONT_B, text=st["text"])


class StackWindow(tk.Toplevel):
    """Окно задания 3 с двумя вкладками."""

    def __init__(self, master):
        super().__init__(master)
        ui.setup_window(self, "Задание 3 — стек", 1300, 660)
        tabs = ui.Tabs(self, ["1. Получение ПСП", "2. Ближайший меньший"])
        tabs.pack(fill="both", expand=True, padx=12, pady=10)
        BracketsTab(tabs.pages["1. Получение ПСП"]).pack(fill="both", expand=True)
        SmallerTab(tabs.pages["2. Ближайший меньший"]).pack(fill="both", expand=True)


if __name__ == "__main__":
    if "--cli" in sys.argv:
        position = sys.argv.index("--cli") + 1
        cli(sys.argv[position] if position < len(sys.argv) else "brackets")
    else:
        ui.run_standalone(StackWindow)
