"""
Задание №2 — алгоритмы на строках.
  1) Поиск всех вхождений T в S — алгоритм Кнута–Морриса–Пратта (префикс-функция), O(|S| + |T|).
  2) Циклический сдвиг — T является сдвигом S, если T встречается в S+S; ищем тем же КМП.

Запуск:
    python task2_strings.py                     — окно с визуализацией
    python task2_strings.py --cli search        — консоль, задача 1 (две строки в stdin)
    python task2_strings.py --cli shift         — консоль, задача 2 (две строки в stdin)
"""
import sys
import math
import tkinter as tk

import common as ui
import cartoon as art


# =====================================================================
#                              АЛГОРИТМЫ
# =====================================================================

def prefix_function(s):
    """
    pi[i] — длина наибольшего собственного префикса s[:i+1], который одновременно
    является суффиксом s[:i+1]. Считается за O(len(s)).
    """
    pi = [0] * len(s)                       # результат; для первого символа всегда 0
    for i in range(1, len(s)):              # идём слева направо, начиная со второго символа
        k = pi[i - 1]                       # длина границы для предыдущей позиции
        while k > 0 and s[i] != s[k]:       # пока следующий символ не продолжает границу...
            k = pi[k - 1]                   # ...«откатываемся» к границе покороче
        if s[i] == s[k]:                    # если символ продолжает границу
            k += 1                          # граница стала на 1 длиннее
        pi[i] = k                           # записываем длину границы для позиции i
    return pi


def find_all(s, t):
    """Возвращает список индексов всех вхождений t в s (вхождения могут пересекаться)."""
    m = len(t)                              # длина образца
    combined = t + "#" + s                  # '#' нельзя встретить в строках -> граница не «перелезет» через неё
    pi = prefix_function(combined)          # префикс-функция склеенной строки
    # Если pi[i] == m, то на позиции i заканчивается вхождение t.
    # i в склейке соответствует индексу i-(m+1) в s, значит начало вхождения: i-(m+1)-m+1 = i-2m.
    return [i - 2 * m for i in range(m + 1, len(combined)) if pi[i] == m]


def cyclic_shift(s, t):
    """Минимальный сдвиг S вправо, дающий T, либо -1, если T — не циклический сдвиг S."""
    if len(s) != len(t):                    # разная длина — сдвигом быть не может
        return -1
    if s == t:                              # строки равны — сдвиг на 0
        return 0
    n = len(s)                              # длина строк
    # Если T == S[p:] + S[:p] (сдвиг ВЛЕВО на p), то T встречается в S+S начиная с p.
    starts = [p for p in find_all(s + s, t) if p < n]
    if not starts:                          # вхождений нет — не сдвиг
        return -1
    # Сдвиг влево на p == сдвиг вправо на n-p. Минимальный правый сдвиг даёт наибольшее p.
    return n - max(starts)


def kmp_steps(s, t):
    """
    То же, что find_all, но по шагам (для анимации). Каждый кадр — кортеж (вид, i, k):
      "match" — символ s[i] совпал, теперь совпало k символов образца;
      "fail"  — s[i] != t[k], образец «откатывается» по префикс-функции;
      "miss"  — s[i] не совпал даже с первым символом образца (k == 0);
      "found" — найдено полное вхождение, оно заканчивается в s[i].
    """
    pi = prefix_function(t)                 # префикс-функция образца
    k = 0                                   # сколько символов образца сейчас совпадает
    for i, ch in enumerate(s):              # идём по тексту
        while k > 0 and t[k] != ch:         # несовпадение при уже совпавших k символах
            yield ("fail", i, k)            # кадр: показываем несовпадение
            k = pi[k - 1]                   # откат: используем уже известное совпадение
        if t[k] == ch:                      # символы совпали
            k += 1                          # совпавшая часть выросла
            yield ("match", i, k)           # кадр: совпадение
        else:                               # k == 0 и символ не подошёл
            yield ("miss", i, 0)            # кадр: промах
        if k == len(t):                     # образец совпал целиком
            yield ("found", i, k)           # кадр: нашли вхождение
            k = pi[k - 1]                   # продолжаем (вхождения могут пересекаться)


def cli(mode):
    """Консольный режим: две строки из stdin."""
    s = sys.stdin.readline().strip()        # первая строка — S
    t = sys.stdin.readline().strip()        # вторая строка — T
    if mode == "shift":
        print(cyclic_shift(s, t))           # одно число
    else:
        print(*find_all(s, t))              # индексы через пробел


# =====================================================================
#                              ВИЗУАЛИЗАЦИЯ
# =====================================================================

class SearchTab(tk.Frame):
    """Вкладка «Поиск подстроки»: образец ползёт под текстом, как работает КМП."""
    CELL = 20            # сторона клетки
    MAX_VISUAL = 30      # длиннее строки не анимируем (не влезут на экран), но считаем быстро
    X0 = 40              # левый отступ ряда клеток

    def __init__(self, master):
        super().__init__(master, bg=ui.BG)
        form = tk.Frame(self, bg=ui.BG)                       # форма ввода
        form.pack(anchor="w")
        ui.make_label(form, "Строка S:").grid(row=0, column=0, sticky="w", pady=2)
        self.entry_s = ui.make_entry(form, 60, "ababbababa")  # пример из задания
        self.entry_s.grid(row=0, column=1, padx=8)
        ui.make_label(form, "Строка T:").grid(row=1, column=0, sticky="w", pady=2)
        self.entry_t = ui.make_entry(form, 60, "aba")
        self.entry_t.grid(row=1, column=1, padx=8)
        ui.make_button(form, "Найти все вхождения", self.on_find, ui.GOOD).grid(row=0, column=2, rowspan=2, padx=8)
        self.result = ui.make_label(self, "", ui.GOOD, ui.FONT_B)      # ответ задачи
        self.result.pack(anchor="w", pady=(8, 0))
        self.pi_label = ui.make_label(self, "", ui.MUTED, ui.MONO)     # префикс-функция образца
        self.pi_label.pack(anchor="w")
        self.canvas = tk.Canvas(self, width=1240, height=200, bg=ui.PANEL, highlightthickness=0)
        self.canvas.pack(pady=8)
        self.last_visual = None
        self.spring = art.SpringAnimator(self.canvas, self._spring_redraw)
        self.player = ui.Player(self, self.make_steps, self.render, self.clear)
        self.player.pack(anchor="w")
        self.s, self.t, self.pi, self.found = "", "", [], []   # текущие данные анимации

    def read(self):
        """Читает обе строки из полей ввода."""
        return self.entry_s.get().strip(), self.entry_t.get().strip()

    def on_find(self):
        """Быстрый ответ на задачу (работает для строк любой длины)."""
        s, t = self.read()
        if not s or not t:
            self.result.config(text="Введите обе строки", fg=ui.BAD)
            return
        positions = find_all(s, t)                             # сам алгоритм
        text = " ".join(map(str, positions)) if positions else "вхождений нет"
        self.result.config(text="Ответ: " + text, fg=ui.GOOD)
        if len(s) <= self.MAX_VISUAL and len(t) <= self.MAX_VISUAL:
            self.s, self.t = s, t                              # рисуем итоговую картинку со всеми вхождениями
            self.draw(positions, message="Все найденные вхождения подсвечены жёлтым")
        else:
            self.canvas.delete("all")
            self.canvas.create_text(20, 20, anchor="w", fill=ui.MUTED, font=ui.FONT,
                                    text=f"Строки длиннее {self.MAX_VISUAL} символов — только расчёт, без анимации")

    def clear(self):
        """Состояние после «Сброса»: пустой холст."""
        self.spring.reset()
        self.last_visual = None
        self.canvas.delete("all")
        self.result.config(text="")

    def _spring_redraw(self):
        if self.last_visual is not None:
            self.draw(*self.last_visual)

    def make_steps(self):
        """Готовит новую анимацию КМП по текущим строкам."""
        self.s, self.t = self.read()
        self.found = []                                        # найденные начала вхождений
        if not self.s or not self.t:
            self.result.config(text="Введите обе строки", fg=ui.BAD)
            return iter(())                                    # пустой «генератор»
        if len(self.s) > self.MAX_VISUAL or len(self.t) > self.MAX_VISUAL:
            self.result.config(text=f"Для анимации строки должны быть не длиннее {self.MAX_VISUAL} символов", fg=ui.BAD)
            return iter(())
        self.result.config(text="")
        self.pi = prefix_function(self.t)
        self.pi_label.config(text="π(T) = " + " ".join(map(str, self.pi)))
        return kmp_steps(self.s, self.t)

    def render(self, state):
        """Превращает кадр (вид, i, k) в параметры рисунка."""
        kind, i, k = state
        if kind in ("match", "found"):                         # совпало k символов, заканчивая на i
            start, matched, bad = i - k + 1, range(i - k + 1, i + 1), None
        elif kind == "fail":                                   # s[i] != t[k]; образец начинается с i-k
            start, matched, bad = i - k, range(i - k, i), i
        else:                                                  # "miss": образец «стоит» в позиции i
            start, matched, bad = i, range(0), i
        if kind == "found":
            self.found.append(start)                           # запоминаем найденное вхождение
        s, t = self.s, self.t
        if kind == "match":
            message = f"s[{i}]='{s[i]}' совпал с t[{k - 1}] → совпало символов: {k}"
        elif kind == "fail":
            message = (f"s[{i}]='{s[i]}' ≠ t[{k}]='{t[k]}' → сдвигаем образец: "
                       f"k = π[{k - 1}] = {self.pi[k - 1]} (повторно сравнивать уже совпавшее не нужно)")
        elif kind == "miss":
            message = f"s[{i}]='{s[i]}' ≠ t[0]='{t[0]}' → сдвиг образца на 1"
        else:
            message = f"НАЙДЕНО вхождение, начало в индексе {start}"
        bad_pattern = k if kind in ("fail", "miss") else None   # какая клетка образца не совпала
        self.draw(self.found, start, matched, bad, bad_pattern, message)

    def draw(self, found, start=None, matched=(), bad=None, bad_pattern=None, message=""):
        """Рисует строку S и движущийся поезд-образец T."""
        self.last_visual = (found, start, matched, bad, bad_pattern, message)
        c, s, t = self.canvas, self.s, self.t
        cell = max(self.CELL, min(40, 1150 // (len(s) + len(t))))
        c.delete("all")
        art.stage(c, "КМП: поезд ищет совпадение", "вагоны — символы образца")
        fills = {}
        for p in found:
            for q in range(p, p + len(t)):
                fills[q] = art.YELLOW
        for q in matched:
            fills[q] = art.MINT
        if bad is not None:
            fills[bad] = art.CORAL
        c.create_text(20, 77, text="S", fill=art.TEAL, font=ui.FONT_BIG)
        for q in range(len(s)):
            c.create_text(self.X0 + q * cell + cell / 2, 50, text=str(q),
                          fill="#758096", font=("Helvetica", 7))
        ui.draw_cells(c, s, self.X0, 60, cell, fills)
        if start is not None:
            pattern_fills = {q - start: art.MINT for q in matched}
            if bad_pattern is not None:
                pattern_fills[bad_pattern] = art.CORAL
            # Locomotive and coaches move horizontally under the text row.
            train_x = self.spring.to("train_x", self.X0 + start * cell)
            art.draw_train(c, train_x, 113, t, cell,
                           matched=range(len(matched)), bad=bad_pattern,
                           found=bool(found))
        c.create_text(20, 182, anchor="w", text=message, fill=art.INK,
                      font=("Helvetica", 9, "bold"), width=1190)


class ShiftTab(tk.Frame):
    """Вкладка «Циклический сдвиг»: строка S по очереди сдвигается вправо, пока не станет T."""
    CELL = 26
    MAX_VISUAL = 24      # длиннее строки не анимируем
    ROWS = 9             # сколько последних сдвигов показывать на экране

    def __init__(self, master):
        super().__init__(master, bg=ui.BG)
        form = tk.Frame(self, bg=ui.BG)
        form.pack(anchor="w")
        ui.make_label(form, "Строка S:").grid(row=0, column=0, sticky="w", pady=2)
        self.entry_s = ui.make_entry(form, 60, "zabcd")
        self.entry_s.grid(row=0, column=1, padx=8)
        ui.make_label(form, "Строка T:").grid(row=1, column=0, sticky="w", pady=2)
        self.entry_t = ui.make_entry(form, 60, "abcdz")
        self.entry_t.grid(row=1, column=1, padx=8)
        ui.make_button(form, "Найти сдвиг", self.on_find, ui.GOOD).grid(row=0, column=2, rowspan=2, padx=8)
        self.result = ui.make_label(self, "", ui.GOOD, ui.FONT_B)
        self.result.pack(anchor="w", pady=(8, 0))
        self.canvas = tk.Canvas(self, width=1240, height=380, bg=ui.PANEL, highlightthickness=0)
        self.canvas.pack(pady=8)
        self.last_state = None
        self.spring = art.SpringAnimator(self.canvas, self._spring_redraw)
        self.player = ui.Player(self, self.make_steps, self.render, self.clear)
        self.player.pack(anchor="w")
        self.s, self.t, self.history = "", "", []

    def read(self):
        return self.entry_s.get().strip(), self.entry_t.get().strip()

    def on_find(self):
        """Ответ на задачу через КМП (быстро, для любой длины)."""
        s, t = self.read()
        if not s or not t:
            self.result.config(text="Введите обе строки", fg=ui.BAD)
            return
        answer = cyclic_shift(s, t)
        if answer == -1:
            self.result.config(text="Ответ: -1  (T не является циклическим сдвигом S)", fg=ui.BAD)
        else:
            self.result.config(text=f"Ответ: {answer}", fg=ui.GOOD)

    def clear(self):
        self.spring.reset()
        self.last_state = None
        self.canvas.delete("all")
        self.result.config(text="")

    def _spring_redraw(self):
        if self.last_state is not None:
            self._draw_state(self.last_state)

    def make_steps(self):
        """Генератор кадров: перебираем сдвиги k = 0, 1, 2, ... пока не получится T."""
        self.s, self.t = self.read()
        self.history = []                                      # прошлые строки сдвигов
        if not self.s or not self.t or len(self.s) > self.MAX_VISUAL:
            self.result.config(text=f"Нужны две строки, длина не больше {self.MAX_VISUAL} для анимации", fg=ui.BAD)
            return iter(())
        self.result.config(text="")
        return self._shifts()

    def _shifts(self):
        s, t, n = self.s, self.t, len(self.s)
        if len(s) != len(t):                                   # длины разные — сдвигов не будет
            self.result.config(text="Длины строк разные → ответ -1", fg=ui.BAD)
            return
        for k in range(n):                                     # k — размер сдвига вправо
            shifted = s[n - k:] + s[:n - k] if k else s        # последние k символов переносим в начало
            yield (k, shifted, shifted == t)                   # кадр
            if shifted == t:                                   # нашли — это и есть минимальный сдвиг
                self.result.config(text=f"Ответ: {k}", fg=ui.GOOD)
                return
        self.result.config(text="Ответ: -1  (ни один сдвиг не равен T)", fg=ui.BAD)

    def render(self, state):
        """Update the carousel target; the spring animator handles the rotation between steps."""
        self.history.append(state)
        self.last_state = state
        self._draw_state(state)

    def _draw_state(self, state):
        k, shifted, ok = state
        c = self.canvas
        c.delete("all")
        art.stage(c, "Циклический сдвиг", "каждый шаг — один оборот карусели")
        target_angle = -2 * math.pi * k / max(1, len(self.s))
        angle = self.spring.to("angle", target_angle)
        art.draw_carousel(c, self.s, self.t, angle=angle, success=ok)
        c.create_text(24, 55, anchor="w", text=f"Сдвиг вправо: {k}",
                      fill=art.INK, font=("Helvetica", 12, "bold"))
        c.create_text(24, 78, anchor="w", text="Текущий результат: " + shifted,
                      fill=art.INK, font=("Courier", 11, "bold"))
        if ok:
            art.draw_mascot(c, 1090, 330, scale=0.72,
                            speech="Нашли нужное место!", confetti=True)


class StringsWindow(tk.Toplevel):
    """Окно задания 2 с двумя вкладками."""

    def __init__(self, master):
        super().__init__(master)
        ui.setup_window(self, "Задание 2 — алгоритмы на строках", 1300, 660)
        tabs = ui.Tabs(self, ["1. Поиск подстроки (КМП)", "2. Циклический сдвиг"])
        tabs.pack(fill="both", expand=True, padx=12, pady=10)
        SearchTab(tabs.pages["1. Поиск подстроки (КМП)"]).pack(fill="both", expand=True)
        ShiftTab(tabs.pages["2. Циклический сдвиг"]).pack(fill="both", expand=True)


if __name__ == "__main__":
    if "--cli" in sys.argv:
        cli(sys.argv[sys.argv.index("--cli") + 1] if len(sys.argv) > sys.argv.index("--cli") + 1 else "search")
    else:
        ui.run_standalone(StringsWindow)
