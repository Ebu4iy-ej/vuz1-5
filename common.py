"""
common.py — общие элементы для всех пяти заданий:
цветовая тема, фабрики виджетов, вкладки и «проигрыватель» пошаговой анимации.
"""
import tkinter as tk  # tkinter — стандартная библиотека Python для окон (ставить ничего не нужно)

# ---------- Цветовая тема (тёмная) ----------
BG = "#0f172a"       # фон окон
PANEL = "#1e293b"    # «панели»: клетки, холсты, поля ввода
TEXT = "#e2e8f0"     # основной цвет текста
MUTED = "#64748b"    # приглушённый серый: линии и подписи
ACCENT = "#38bdf8"   # голубой акцент
GOOD = "#22c55e"     # зелёный: «верно / на месте»
BAD = "#ef4444"      # красный: «ошибка / удалить»
WARN = "#f59e0b"     # жёлтый: «обрабатывается сейчас»
PURPLE = "#a78bfa"   # фиолетовый: особая отметка
PINK = "#f472b6"     # розовый: рамка столицы
GOLD_DARK = "#78530f"  # тёмно-жёлтый: «уже найдено»
DARK = "#0b1220"     # почти чёрный: текст на ярких заливках

# ---------- Шрифты ----------
FONT = ("Helvetica", 10)            # обычный шрифт
FONT_B = ("Helvetica", 10, "bold")  # жирный шрифт
FONT_BIG = ("Helvetica", 16, "bold")  # крупный шрифт (буквы S и T у строк)
MONO = ("Courier", 11, "bold")      # моноширинный (для данных и чисел)
INF = float("inf")                  # «бесконечность»: расстояние до недостижимой вершины


def setup_window(window, title, width, height):
    """Задаёт окну заголовок, фон и размер (не больше размера экрана)."""
    window.title(title)                                   # заголовок окна
    window.configure(bg=BG)                               # фон окна
    width = min(width, window.winfo_screenwidth() - 40)   # не шире экрана
    height = min(height, window.winfo_screenheight() - 80)  # не выше экрана
    window.geometry(f"{width}x{height}+20+20")            # размер и позиция (20 px от угла)


def make_button(parent, text, command, color=ACCENT):
    """Плоская цветная кнопка."""
    return tk.Button(parent, text=text, command=command, bg=color, fg=DARK,
                     activebackground=TEXT, relief="flat", padx=12, pady=4,
                     font=FONT_B, cursor="hand2")


def make_label(parent, text="", color=TEXT, font=FONT, **options):
    """Подпись на фоне окна."""
    return tk.Label(parent, text=text, bg=BG, fg=color, font=font, **options)


def make_entry(parent, width, content=""):
    """Однострочное поле ввода с начальным текстом."""
    entry = tk.Entry(parent, width=width, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                     relief="flat", font=MONO)
    entry.insert(0, content)  # вставляем начальный текст в позицию 0
    return entry


def make_text(parent, width, height, content=""):
    """Многострочное поле (для входных/выходных данных)."""
    box = tk.Text(parent, width=width, height=height, bg=PANEL, fg=TEXT,
                  insertbackground=TEXT, relief="flat", font=MONO, padx=6, pady=6)
    box.insert("1.0", content)  # "1.0" = строка 1, символ 0
    return box


def set_text(box, content):
    """Заменяет всё содержимое многострочного поля."""
    box.delete("1.0", "end")    # стираем старое
    box.insert("1.0", content)  # пишем новое


def get_text(box):
    """Возвращает всё содержимое многострочного поля."""
    return box.get("1.0", "end")


def draw_cells(canvas, items, x, y, size, fills=None):
    """
    Рисует ряд квадратных клеток с подписями.
    items — что писать в клетках, (x, y) — левый верхний угол, size — сторона клетки,
    fills — словарь {индекс клетки: цвет заливки}.
    """
    fills = fills or {}                              # если заливок нет — пустой словарь
    font = ("Courier", max(6, int(size * 0.45)), "bold")  # шрифт подгоняем под размер клетки
    for index, item in enumerate(items):             # идём по всем клеткам
        left = x + index * size                      # левая граница клетки
        fill = fills.get(index, PANEL)               # цвет клетки (по умолчанию — панельный)
        canvas.create_rectangle(left, y, left + size, y + size, fill=fill, outline=MUTED)
        on_bright = fill not in (PANEL, GOLD_DARK)   # на ярком фоне текст делаем тёмным
        canvas.create_text(left + size / 2, y + size / 2, text=str(item),
                           fill=DARK if on_bright else TEXT, font=font)


class Tabs(tk.Frame):
    """Простые вкладки: ряд кнопок сверху и по одной «странице» под ними."""

    def __init__(self, master, names):
        super().__init__(master, bg=BG)                       # создаём рамку-контейнер
        bar = tk.Frame(self, bg=BG)                           # полоса с кнопками вкладок
        bar.pack(fill="x")
        body = tk.Frame(self, bg=BG)                          # область под страницы
        body.pack(fill="both", expand=True, pady=(8, 0))
        self.pages = {}                                       # название -> страница (Frame)
        self.buttons = {}                                     # название -> кнопка
        for name in names:                                    # для каждой вкладки
            self.pages[name] = tk.Frame(body, bg=BG)          # создаём страницу
            button = tk.Button(bar, text=name, relief="flat", font=FONT_B, padx=14, pady=6,
                               command=lambda n=name: self.show(n))  # n=name фиксирует значение
            button.pack(side="left", padx=(0, 4))
            self.buttons[name] = button
        self.show(names[0])                                   # показываем первую вкладку

    def show(self, name):
        """Показывает выбранную страницу и подсвечивает её кнопку."""
        for page in self.pages.values():                      # прячем все страницы
            page.pack_forget()
        self.pages[name].pack(fill="both", expand=True)       # показываем нужную
        for other, button in self.buttons.items():            # перекрашиваем кнопки
            active = other == name
            button.config(bg=ACCENT if active else PANEL, fg=DARK if active else TEXT)


class Player(tk.Frame):
    """
    Панель «Старт / Шаг / Сброс / Скорость» для пошаговой анимации алгоритма.
    Алгоритм — это генератор: каждый yield — один «кадр», который рисует render(state).
    """

    def __init__(self, master, make_steps, render, on_reset=None):
        super().__init__(master, bg=BG)
        self.make_steps = make_steps    # функция, возвращающая НОВЫЙ генератор шагов
        self.render = render            # функция, рисующая один кадр
        self.on_reset = on_reset        # функция, рисующая «пустое» состояние после сброса
        self.generator = None           # текущий генератор (None — ещё не начинали)
        self.running = False            # идёт ли автопроигрывание
        self.finished = False           # закончился ли генератор
        self.job = None                 # идентификатор отложенного вызова after()
        self.play_button = make_button(self, "▶ Старт", self.toggle, GOOD)
        self.play_button.pack(side="left", padx=2)
        make_button(self, "Шаг ▸", self.step_once, ACCENT).pack(side="left", padx=2)
        make_button(self, "↺ Сброс", self.reset, MUTED).pack(side="left", padx=2)
        self.speed = tk.Scale(self, from_=1, to=10, orient="horizontal", label="Скорость",
                              length=120, bg=BG, fg=TEXT, troughcolor=PANEL, highlightthickness=0)
        self.speed.set(5)               # средняя скорость
        self.speed.pack(side="left", padx=8)
        self.bind("<Destroy>", self._on_destroy)  # при закрытии окна отменяем таймер

    def delay(self):
        """Пауза между кадрами в миллисекундах: скорость 1 -> 1000 мс, 10 -> 100 мс."""
        return 1100 - self.speed.get() * 100

    def _advance(self):
        """Делает один шаг. Возвращает True, если кадр был, и False, если шаги кончились."""
        if self.generator is None or self.finished:   # начинаем (или начинаем заново)
            self.generator = self.make_steps()
            self.finished = False
        try:
            state = next(self.generator)              # просим у алгоритма следующий кадр
        except StopIteration:                         # алгоритм закончился
            self.finished = True
            self.pause()
            return False
        self.render(state)                            # рисуем кадр
        return True

    def step_once(self):
        """Кнопка «Шаг»: ровно один кадр."""
        self.pause()
        self._advance()

    def toggle(self):
        """Кнопка «Старт/Пауза»."""
        if self.running:
            self.pause()
        else:
            self.running = True
            self.play_button.config(text="⏸ Пауза")
            self._loop()

    def _loop(self):
        """Один тик автопроигрывания: кадр + запланировать следующий."""
        if not self.running:
            return
        if self._advance():
            self.job = self.after(self.delay(), self._loop)

    def pause(self):
        """Останавливает автопроигрывание."""
        self.running = False
        if self.job is not None:
            self.after_cancel(self.job)               # отменяем запланированный кадр
            self.job = None
        self.play_button.config(text="▶ Старт")

    def reset(self):
        """Кнопка «Сброс»: забываем генератор и рисуем исходное состояние."""
        self.pause()
        self.generator = None
        self.finished = False
        if self.on_reset:
            self.on_reset()

    def _on_destroy(self, event):
        """Если окно закрыли — не оставляем висящий таймер."""
        self.running = False
        if self.job is not None:
            try:
                self.after_cancel(self.job)
            except tk.TclError:
                pass


def run_standalone(window_class):
    """Запускает одно окно задания отдельно от главного меню."""
    root = tk.Tk()                                    # скрытый корневой объект Tk
    root.withdraw()                                   # самого корня не показываем
    window = window_class(root)                       # создаём окно задания (Toplevel)
    window.protocol("WM_DELETE_WINDOW", root.destroy)  # закрытие окна завершает программу
    root.mainloop()                                   # запускаем цикл обработки событий
