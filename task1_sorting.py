"""
Задание №1 — три сортировки: bubble sort (2 балла), merge sort (4 балла), quick sort (4 балла).

Каждая сортировка написана как ГЕНЕРАТОР: она сортирует список «на месте» и на каждом
важном шаге делает yield со словарём пометок {индекс: вид_пометки}. Благодаря этому
один и тот же код и сортирует, и даёт кадры для анимации.

Запуск:
    python task1_sorting.py          — окно с «гонкой» трёх сортировок
    python task1_sorting.py --cli    — консоль: числа в одной строке -> три отсортированных списка
"""
import random            # перемешивание массива для демонстрации
import sys               # чтение stdin и аргументов командной строки
import tkinter as tk     # окно и рисование

import common as ui     # общая тема оформления
import cartoon as art


# =====================================================================
#                              АЛГОРИТМЫ
# =====================================================================

def bubble_sort(a):
    """Пузырьковая сортировка, O(n^2): самые большие «всплывают» в конец."""
    n = len(a)                                           # длина массива
    for i in range(n - 1):                               # i-й проход ставит i-й максимум на место
        swapped = False                                  # были ли обмены на этом проходе
        done = {k: "done" for k in range(n - i, n)}      # хвост из i элементов уже отсортирован
        for j in range(n - 1 - i):                       # сравниваем соседей до начала хвоста
            yield {**done, j: "cmp", j + 1: "cmp"}       # кадр: сравниваем a[j] и a[j+1]
            if a[j] > a[j + 1]:                          # если пара стоит «не в том порядке»
                a[j], a[j + 1] = a[j + 1], a[j]          # меняем соседей местами
                swapped = True                           # запоминаем, что обмен был
                yield {**done, j: "swap", j + 1: "swap"}  # кадр: обмен
        if not swapped:                                  # обменов нет -> массив уже отсортирован
            break                                        # досрочный выход (ускорение)


def merge_sort(a, left=0, right=None):
    """Сортировка слиянием, O(n log n): делим пополам, сортируем половины, сливаем."""
    if right is None:                                    # при первом вызове сортируем весь массив
        right = len(a)
    if right - left <= 1:                                # 0 или 1 элемент — уже отсортировано
        return
    mid = (left + right) // 2                            # середина отрезка [left, right)
    yield from merge_sort(a, left, mid)                  # сортируем левую половину
    yield from merge_sort(a, mid, right)                 # сортируем правую половину
    left_part = a[left:mid]                              # копия левой (уже отсортированной) половины
    right_part = a[mid:right]                            # копия правой половины
    i = j = 0                                            # указатели на «головы» половин
    k = left                                             # куда писать следующий элемент в a
    shade = {x: "range" for x in range(left, right)}     # подсвечиваем весь сливаемый отрезок
    while i < len(left_part) and j < len(right_part):    # пока обе половины не пусты
        if left_part[i] <= right_part[j]:                # берём меньшую «голову» (<= даёт устойчивость)
            a[k] = left_part[i]                          # пишем элемент левой половины
            i += 1                                       # двигаем указатель левой половины
        else:
            a[k] = right_part[j]                         # пишем элемент правой половины
            j += 1                                       # двигаем указатель правой половины
        yield {**shade, k: "swap"}                       # кадр: записали значение в позицию k
        k += 1                                           # следующая позиция записи
    while i < len(left_part):                            # «хвост» левой половины (если остался)
        a[k] = left_part[i]                              # переписываем как есть
        i += 1
        yield {**shade, k: "swap"}
        k += 1
    while j < len(right_part):                           # «хвост» правой половины (если остался)
        a[k] = right_part[j]
        j += 1
        yield {**shade, k: "swap"}
        k += 1


def quick_sort(a, lo=0, hi=None):
    """Быстрая сортировка, в среднем O(n log n): раскладываем элементы вокруг опорного."""
    if hi is None:                                       # первый вызов — весь массив
        hi = len(a) - 1
    if lo > hi:                                          # пустой отрезок
        return
    if lo == hi:                                         # один элемент — он уже на своём месте
        yield {lo: "done"}
        return
    mid = (lo + hi) // 2                                 # берём опорный элемент из середины
    a[mid], a[hi] = a[hi], a[mid]                        # прячем опорный в конец отрезка
    pivot = a[hi]                                        # значение опорного элемента
    i = lo                                               # граница: левее i — элементы меньше опорного
    for j in range(lo, hi):                              # просматриваем весь отрезок кроме опорного
        yield {hi: "pivot", i: "swap", j: "cmp"}         # кадр: сравниваем a[j] с опорным
        if a[j] < pivot:                                 # элемент меньше опорного?
            a[i], a[j] = a[j], a[i]                      # отправляем его в «левую» часть
            yield {hi: "pivot", i: "swap", j: "swap"}    # кадр: обмен
            i += 1                                       # левая часть выросла на один элемент
    a[i], a[hi] = a[hi], a[i]                            # ставим опорный на его окончательное место
    yield {i: "done"}                                    # кадр: опорный элемент встал навсегда
    yield from quick_sort(a, lo, i - 1)                  # рекурсивно сортируем левую часть
    yield from quick_sort(a, i + 1, hi)                  # рекурсивно сортируем правую часть


def run(generator):
    """Прокручивает генератор до конца (нужно, когда анимация не нужна)."""
    for _ in generator:                                  # просто «съедаем» все кадры
        pass


ALGORITHMS = [                                           # список для окна и консоли
    ("Bubble sort  O(n²)", bubble_sort),
    ("Merge sort  O(n log n)", merge_sort),
    ("Quick sort  O(n log n)", quick_sort),
]


def cli():
    """Консольный режим: читаем числа из stdin и печатаем результат каждой сортировки."""
    numbers = list(map(int, sys.stdin.readline().split()))  # первая строка -> список чисел
    for name, algorithm in ALGORITHMS:                      # для каждой сортировки
        copy = list(numbers)                                # сортируем копию, а не оригинал
        run(algorithm(copy))                                # выполняем сортировку до конца
        print(f"{name.split('  ')[0]}: {' '.join(map(str, copy))}")  # печатаем результат


# =====================================================================
#                              ВИЗУАЛИЗАЦИЯ
# =====================================================================

MARK_COLORS = {                                          # вид пометки -> цвет столбика
    "cmp": ui.WARN,        # сравниваем
    "swap": ui.BAD,        # обмен / запись
    "pivot": ui.PURPLE,    # опорный элемент
    "range": "#94a3b8",    # сливаемый отрезок (merge sort)
    "done": ui.GOOD,       # элемент на своём месте
}


class SortPanel:
    """Одна «дорожка» гонки: холст со столбиками и подпись со счётчиком."""
    W, H = 380, 300                                      # размеры холста

    def __init__(self, parent, title, algorithm):
        self.algorithm = algorithm                       # функция-генератор сортировки
        self.frame = tk.Frame(parent, bg=ui.BG)          # рамка панели
        ui.make_label(self.frame, title, ui.TEXT, ui.FONT_B).pack()      # заголовок
        self.canvas = tk.Canvas(self.frame, width=self.W, height=self.H,
                                bg=ui.PANEL, highlightthickness=0)       # холст
        self.canvas.pack(pady=4)
        self.info = ui.make_label(self.frame, "", ui.MUTED)             # строка со счётчиком
        self.info.pack()
        self.data, self.generator = [], None             # данные и генератор (заполнит reset)
        self.marks, self.fixed = {}, set()               # текущие пометки и «готовые» индексы
        self.steps, self.finished = 0, True              # счётчик кадров и флаг завершения
        self.motion = art.SpringAnimator(self.canvas, self.draw)

    def reset(self, data):
        """Начинает сортировку заново на копии data."""
        self.motion.reset()
        self.data = list(data)                           # своя копия, чтобы панели не мешали друг другу
        self.generator = self.algorithm(self.data)       # запускаем генератор
        self.marks, self.fixed = {}, set()               # пометок пока нет
        self.steps, self.finished = 0, False
        self.draw()

    def step(self):
        """Один кадр сортировки (без перерисовки — её делает окно после пачки шагов)."""
        if self.finished:                                # уже закончили — ничего не делаем
            return
        try:
            self.marks = next(self.generator)            # берём следующий кадр
        except StopIteration:                            # сортировка закончилась
            self.finished = True
            self.marks = {}                              # убираем пометки
            self.fixed = set(range(len(self.data)))      # весь массив зелёный
            return
        self.steps += 1                                  # считаем кадры
        for index, kind in self.marks.items():           # запоминаем окончательно поставленные элементы
            if kind == "done":
                self.fixed.add(index)

    def draw(self):
        """Рисует человечков-столбики; перестановки пружинят на новое место."""
        canvas = self.canvas
        canvas.delete("all")
        art.stage(canvas, "Пружинная гонка", "каждый столбик — участник")
        count = len(self.data)
        if count == 0:
            return
        bar_width = self.W / count
        top = max(self.data) or 1
        for index, value in enumerate(self.data):
            target = (index + 0.5) * bar_width
            center = self.motion.to(value, target)
            height = max(12, value / top * (self.H - 64))
            kind = self.marks.get(index)
            if kind:
                color = MARK_COLORS[kind]
            elif index in self.fixed:
                color = art.MINT
            else:
                color = art.TEAL
            # Spring velocity adds a tiny squash-and-stretch hop as a bar changes places.
            bounce = min(7, abs(self.motion.velocity(value)) * 0.8)
            tilt = self.motion.velocity(value) / 18
            art.draw_bar_character(canvas, center - max(1.5, bar_width*0.42),
                                   self.H - height - bounce, center + max(1.5, bar_width*0.42),
                                   self.H - 30 + bounce, color, label=value, tilt=tilt,
                                   blink=(self.steps % 83 < 2))
        state = "финиш! ✨" if self.finished else "гонка идёт"
        self.info.config(text=f"кадров анимации: {self.steps}   {state}")
        if self.finished:
            art.draw_confetti(canvas, self.W/2, 48, scale=0.8, count=20, seed=self.steps)


class SortingWindow(tk.Toplevel):
    """Окно с тремя панелями: все алгоритмы сортируют ОДИН И ТОТ ЖЕ массив одновременно."""

    def __init__(self, master):
        super().__init__(master)
        ui.setup_window(self, "Задание 1 — гонка сортировок", 1220, 540)
        controls = tk.Frame(self, bg=ui.BG)
        controls.pack(fill="x", padx=12, pady=10)
        self.size_scale = tk.Scale(controls, from_=10, to=120, orient="horizontal",
                                   label="Размер массива", length=170,
                                   bg=ui.BG, fg=ui.TEXT, troughcolor=ui.PANEL, highlightthickness=0)
        self.size_scale.set(40)                          # по умолчанию 40 элементов
        self.size_scale.pack(side="left", padx=4)
        self.speed_scale = tk.Scale(controls, from_=1, to=20, orient="horizontal",
                                    label="Шагов за кадр", length=150,
                                    bg=ui.BG, fg=ui.TEXT, troughcolor=ui.PANEL, highlightthickness=0)
        self.speed_scale.set(2)
        self.speed_scale.pack(side="left", padx=4)
        ui.make_button(controls, "🔀 Перемешать (применить размер)", self.shuffle, ui.ACCENT).pack(side="left", padx=8)
        self.play_button = ui.make_button(controls, "▶ Старт", self.toggle, ui.GOOD)
        self.play_button.pack(side="left", padx=4)
        ui.make_label(self, "жёлтый — сравнение · красный — обмен/запись · фиолетовый — опорный · "
                            "серый фон — сливаемый отрезок · зелёный — на своём месте",
                      ui.MUTED).pack()
        board = tk.Frame(self, bg=ui.BG)
        board.pack(padx=12, pady=6)
        self.panels = []                                 # три панели
        for title, algorithm in ALGORITHMS:
            panel = SortPanel(board, title, algorithm)
            panel.frame.pack(side="left", padx=6)
            self.panels.append(panel)
        self.running, self.job = False, None             # состояние автопроигрывания
        self.bind("<Destroy>", self._on_destroy)         # снимаем таймер при закрытии
        self.shuffle()                                   # первое перемешивание

    def shuffle(self):
        """Создаёт новый случайный массив и отдаёт его копию каждой панели."""
        self.pause()
        data = list(range(1, self.size_scale.get() + 1))  # 1, 2, ..., n
        random.shuffle(data)                              # перемешиваем
        for panel in self.panels:
            panel.reset(data)

    def toggle(self):
        """Старт/пауза."""
        if self.running:
            self.pause()
            return
        if all(panel.finished for panel in self.panels):  # всё отсортировано — берём новый массив
            self.shuffle()
        self.running = True
        self.play_button.config(text="⏸ Пауза")
        self.tick()

    def pause(self):
        """Останавливает анимацию."""
        self.running = False
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None
        self.play_button.config(text="▶ Старт")

    def tick(self):
        """Один «кадр экрана»: несколько шагов у каждой панели, затем перерисовка."""
        if not self.running:
            return
        for _ in range(self.speed_scale.get()):           # сколько шагов делаем за кадр
            for panel in self.panels:
                panel.step()
        for panel in self.panels:                         # рисуем результат
            panel.draw()
        if all(panel.finished for panel in self.panels):  # все закончили — останавливаемся
            self.pause()
        else:
            self.job = self.after(20, self.tick)          # следующий кадр через 20 мс

    def _on_destroy(self, event):
        """При закрытии окна отменяем отложенный вызов."""
        if event.widget is self and self.job is not None:
            try:
                self.after_cancel(self.job)
            except tk.TclError:
                pass


if __name__ == "__main__":
    if "--cli" in sys.argv:                              # консольный режим
        cli()
    else:                                                # иначе — окно
        ui.run_standalone(SortingWindow)
