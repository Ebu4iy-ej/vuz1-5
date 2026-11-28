"""
Задание №5 — графы.
  1) «ЕГЭ»: время доставки из столицы в каждый город — алгоритм Дейкстры (очередь с приоритетом).
  2) «Развиваем инфраструктуру»: площадка с наименьшим «максимальным расстоянием до остальных»
     (эксцентриситетом) — алгоритм Флойда–Уоршелла, N <= 100.

Дороги двусторонние (по примерам: во втором примере 1–2 и 2–3 дают ответ 2 только так).

Запуск:
    python task5_graphs.py                 — окно с визуализацией
    python task5_graphs.py --cli trucks    — консоль, задача 1
    python task5_graphs.py --cli school    — консоль, задача 2
"""
import heapq            # куча (очередь с приоритетом) для Дейкстры
import math             # косинус и синус для раскладки вершин по окружности
import random           # случайные графы для демонстрации
import sys
import tkinter as tk

import common as ui
import cartoon as art
from common import INF  # «бесконечность» — расстояние до недостижимой вершины


# =====================================================================
#                              АЛГОРИТМЫ
# =====================================================================

def parse_trucks(text):
    """
    Разбирает ввод задачи 1: «N M K C», затем K номеров городов, затем M дорог «U V T».
    Возвращает (n, capital, cities, adj, edges); adj[v] — список пар (сосед, время).
    """
    tokens = list(map(int, text.split()))              # все числа подряд, переводы строк не важны
    n, m, k, capital = tokens[:4]                      # первая строка
    cities = tokens[4:4 + k]                           # вторая строка — номера городов
    adj = [[] for _ in range(n + 1)]                   # список смежности (вершины с 1, ячейка 0 не используется)
    edges = []                                         # те же дороги списком (для рисования)
    position = 4 + k                                   # с этого места идут дороги
    for _ in range(m):
        u, v, t = tokens[position:position + 3]        # очередная дорога (нехватка чисел -> ValueError)
        position += 3
        if not (1 <= u <= n and 1 <= v <= n):          # номера вершин должны быть от 1 до N
            raise ValueError("вершина вне диапазона")
        adj[u].append((v, t))                          # дорога двусторонняя:
        adj[v].append((u, t))                          # добавляем в обе стороны
        edges.append((u, v, t))
    return n, capital, cities, adj, edges


def dijkstra_steps(n, adj, start):
    """
    Алгоритм Дейкстры по шагам. Списки в кадрах — «живые» (не копии), поэтому кадр нужно
    использовать сразу. dist[v] — лучшее известное время, done[v] — путь до v окончателен,
    parent[v] — откуда пришли (0 — ниоткуда).
    """
    dist = [INF] * (n + 1)                             # пока ни до кого не добрались
    done = [False] * (n + 1)                           # окончательно обработанные вершины
    parent = [0] * (n + 1)                             # дерево кратчайших путей
    dist[start] = 0                                    # до старта добираться 0
    heap = [(0, start)]                                # куча пар (расстояние, вершина)
    yield {"dist": dist, "done": done, "parent": parent, "current": None, "edge": None}
    while heap:
        d, v = heapq.heappop(heap)                     # вершина с наименьшим расстоянием
        if done[v]:                                    # устаревшая запись (до v нашли путь короче раньше)
            continue
        done[v] = True                                 # теперь dist[v] окончателен
        yield {"dist": dist, "done": done, "parent": parent, "current": v, "edge": None}
        for to, w in adj[v]:                           # пробуем улучшить соседей («релаксация»)
            if d + w < dist[to]:                       # через v путь короче?
                dist[to] = d + w                       # запоминаем лучшее расстояние
                parent[to] = v
                heapq.heappush(heap, (dist[to], to))   # кладём в кучу новую запись
                yield {"dist": dist, "done": done, "parent": parent, "current": v, "edge": (v, to)}
    yield {"dist": dist, "done": done, "parent": parent, "current": None, "edge": None}


def dijkstra(n, adj, start):
    """Кратчайшие расстояния от start до всех вершин (прокрутка генератора до конца)."""
    last = None
    for last in dijkstra_steps(n, adj, start):         # last — последний кадр
        pass
    return last["dist"]


def solve_trucks(n, capital, cities, adj):
    """Список пар (город, время), упорядоченный по времени (при равенстве — по номеру)."""
    dist = dijkstra(n, adj, capital)
    return sorted(((city, dist[city]) for city in cities), key=lambda pair: (pair[1], pair[0]))


def parse_school(text):
    """Разбирает ввод задачи 2: «N M», затем M дорог «u v w». Возвращает (n, edges)."""
    tokens = list(map(int, text.split()))
    n, m = tokens[:2]
    edges = [tuple(tokens[2 + 3 * i: 5 + 3 * i]) for i in range(m)]   # тройки (u, v, w)
    for edge in edges:                                 # проверяем, что каждая тройка полная и вершины в диапазоне
        if len(edge) != 3 or not (1 <= edge[0] <= n and 1 <= edge[1] <= n):
            raise ValueError("неверное описание дороги")
    return n, edges


def floyd_steps(n, edges):
    """
    Алгоритм Флойда–Уоршелла: dist[i][j] — кратчайший путь между i и j.
    Для k = 1..n пробуем идти «через вершину k». Кадр выдаётся после каждого k.
    """
    dist = [[INF] * (n + 1) for _ in range(n + 1)]     # матрица расстояний (индексы с 1)
    for v in range(1, n + 1):
        dist[v][v] = 0                                 # до себя — 0
    for u, v, w in edges:
        if w < dist[u][v]:                             # при кратных дорогах берём самую короткую
            dist[u][v] = dist[v][u] = w                # дорога двусторонняя
    yield {"k": 0, "dist": dist, "changed": set()}     # исходная матрица
    for k in range(1, n + 1):                          # k — промежуточная вершина
        changed = set()                                # какие ячейки улучшились на этом k
        row_k = dist[k]
        for i in range(1, n + 1):
            d_ik = dist[i][k]
            if d_ik == INF:                            # до k из i не добраться — улучшать нечем
                continue
            row_i = dist[i]
            for j in range(1, n + 1):
                candidate = d_ik + row_k[j]            # путь i -> k -> j
                if candidate < row_i[j]:               # он короче известного?
                    row_i[j] = candidate               # да — запоминаем
                    changed.add((i, j))
        yield {"k": k, "dist": dist, "changed": changed}


def eccentricities(dist, n):
    """ecc[v] — максимальное расстояние от v до остальных (индекс 0 не используется)."""
    return [0] + [max(dist[v][1:]) for v in range(1, n + 1)]


def best_site(n, edges):
    """Номер площадки с минимальным эксцентриситетом (при равенстве — наименьший номер) и все ecc."""
    last = None
    for last in floyd_steps(n, edges):
        pass
    ecc = eccentricities(last["dist"], n)
    best = min(range(1, n + 1), key=lambda v: (ecc[v], v))   # сравниваем пары (ecc, номер)
    return best, ecc


def cli(mode):
    """Консольный режим: весь ввод из stdin."""
    text = sys.stdin.read()
    if mode == "school":
        n, edges = parse_school(text)
        print(best_site(n, edges)[0])
    else:
        n, capital, cities, adj, _ = parse_trucks(text)
        for city, time in solve_trucks(n, capital, cities, adj):   # пара «город время» на каждой строке
            print(city, time)


# =====================================================================
#                              ВИЗУАЛИЗАЦИЯ
# =====================================================================

TRUCKS_SAMPLE = "5 4 5 1\n1 2 3 4 5\n1 2 1\n2 3 10\n3 4 100\n4 5 100\n"   # пример из задания
SCHOOL_SAMPLE = "3 2\n1 2 1\n2 3 2\n"                                      # пример из задания


def random_edges(n, weight_max):
    """Случайный СВЯЗНЫЙ граф: сначала остовное дерево, потом несколько лишних дорог."""
    edges = [(random.randint(1, v - 1), v, random.randint(1, weight_max)) for v in range(2, n + 1)]
    for _ in range(random.randint(2, n)):
        u, v = random.sample(range(1, n + 1), 2)
        edges.append((u, v, random.randint(1, weight_max)))
    return edges


def random_trucks_text():
    """Случайный тест для задачи 1 в формате ввода."""
    n = random.randint(6, 9)
    edges = random_edges(n, 20)
    cities = sorted(random.sample(range(1, n + 1), random.randint(3, n)))
    lines = [f"{n} {len(edges)} {len(cities)} {random.randint(1, n)}", " ".join(map(str, cities))]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    return "\n".join(lines) + "\n"


def random_school_text():
    """Случайный тест для задачи 2 в формате ввода."""
    n = random.randint(5, 8)
    edges = random_edges(n, 9)
    return "\n".join([f"{n} {len(edges)}"] + [f"{u} {v} {w}" for u, v, w in edges]) + "\n"


def circle_layout(n, width, height):
    """Вершины 1..n равномерно по окружности (первая — сверху)."""
    cx, cy = width / 2, height / 2
    radius = min(width, height) / 2 - 55
    return {v: (cx + radius * math.cos(2 * math.pi * (v - 1) / n - math.pi / 2),
                cy + radius * math.sin(2 * math.pi * (v - 1) / n - math.pi / 2))
            for v in range(1, n + 1)}


def draw_edges(canvas, positions, edges, tree=(), active=None):
    """Рисует дороги с весами. tree — рёбра дерева кратчайших путей, active — ребро, улучшаемое сейчас."""
    best = {}                                          # для пары вершин оставляем самую короткую дорогу
    for u, v, w in edges:
        if u != v:                                     # петли не рисуем
            key = (min(u, v), max(u, v))
            best[key] = min(best.get(key, w), w)
    for (u, v), w in best.items():
        (x1, y1), (x2, y2) = positions[u], positions[v]
        if (u, v) in tree:
            color, width = art.MINT, 6
        elif (u, v) == active:
            color, width = art.CORAL, 7
        else:
            color, width = "#b8b2a7", 3
        canvas.create_line(x1, y1, x2, y2, fill=color, width=width, capstyle=tk.ROUND)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2          # вес — посередине дороги
        canvas.create_rectangle(mx - 12, my - 9, mx + 12, my + 9, fill=art.WHITE, outline=art.INK, width=1)
        canvas.create_text(mx, my, text=str(w), fill=art.INK, font=("Helvetica", 9, "bold"))


def edge_key(u, v):
    """Ребро как упорядоченная пара — чтобы (2, 5) и (5, 2) считались одним ребром."""
    return (min(u, v), max(u, v))


class TrucksTab(tk.Frame):
    """Вкладка «ЕГЭ»: по графу «растёт» дерево кратчайших путей из столицы."""
    W, H = 800, 540

    def __init__(self, master):
        super().__init__(master, bg=ui.BG)
        left = tk.Frame(self, bg=ui.BG)                # левая колонка: ввод, кнопки, ответ
        left.pack(side="left", fill="y", padx=(0, 10))
        ui.make_label(left, "Ввод (формат из задания):", ui.MUTED).pack(anchor="w")
        self.input = ui.make_text(left, 30, 13, TRUCKS_SAMPLE)
        self.input.pack()
        row = tk.Frame(left, bg=ui.BG)
        row.pack(pady=6)
        ui.make_button(row, "Пример", self.load_sample, ui.MUTED).pack(side="left", padx=2)
        ui.make_button(row, "🎲 Случайный", self.load_random, ui.PURPLE).pack(side="left", padx=2)
        ui.make_button(row, "Решить", self.solve, ui.GOOD).pack(side="left", padx=2)
        self.player = ui.Player(left, self.make_steps, self.render, self.draw_idle)
        self.player.pack(anchor="w", pady=4)
        ui.make_label(left, "Ответ (город — время):", ui.MUTED).pack(anchor="w", pady=(6, 0))
        self.output = ui.make_text(left, 30, 8)
        self.output.pack()
        self.canvas = tk.Canvas(self, width=self.W, height=self.H, bg=ui.PANEL, highlightthickness=0)
        self.canvas.pack(side="left", anchor="n")
        self.last_state = None
        self.spring = art.SpringAnimator(self.canvas, self._spring_redraw)
        self.data = None
        self.load_sample()

    def parse(self):
        """Разбор ввода; при ошибке пишем сообщение и возвращаем None."""
        try:
            self.data = parse_trucks(ui.get_text(self.input))
            return self.data
        except (ValueError, IndexError):
            self.data = None
            ui.set_text(self.output, "Ошибка формата ввода")
            return None

    def load_sample(self):
        ui.set_text(self.input, TRUCKS_SAMPLE)
        self.player.reset()                            # сброс вызовет draw_idle

    def load_random(self):
        ui.set_text(self.input, random_trucks_text())
        self.player.reset()

    def draw_idle(self):
        """Рисует граф без расчётов (исходное состояние)."""
        ui.set_text(self.output, "")
        if self.parse():
            self.draw_graph(None)
        else:
            self.canvas.delete("all")

    def make_steps(self):
        if not self.parse():
            return iter(())
        n, capital, cities, adj, edges = self.data
        return dijkstra_steps(n, adj, capital)

    def render(self, state):
        self.draw_graph(state)

    def solve(self):
        """Печатает ответ в формате вывода и рисует итоговое дерево путей."""
        self.player.pause()
        if not self.parse():
            return
        n, capital, cities, adj, edges = self.data
        answer = solve_trucks(n, capital, cities, adj)
        ui.set_text(self.output, "\n".join(f"{city} {time}" for city, time in answer))
        last = None
        for last in dijkstra_steps(n, adj, capital):
            pass
        self.draw_graph(last)

    def _spring_redraw(self):
        if self.last_state is not None:
            self.draw_graph(self.last_state)

    def draw_graph(self, state):
        """Draw a road map with a bouncing exam truck travelling along Dijkstra's active road."""
        self.last_state = state
        c = self.canvas
        c.delete("all")
        art.stage(c, "Экзамен-доставка", "грузовик везёт задания по кратчайшему маршруту")
        n, capital, cities, adj, edges = self.data
        positions = circle_layout(n, self.W, self.H)
        tree, active = set(), None
        if state:
            for v in range(1, n + 1):
                if state["done"][v] and state["parent"][v]:
                    tree.add(edge_key(v, state["parent"][v]))
            if state["edge"]:
                active = edge_key(*state["edge"])
        draw_edges(c, positions, edges, tree, active)
        radius = 23
        for v in range(1, n + 1):
            x, y = positions[v]
            fill = art.WHITE
            if state:
                if state["current"] == v:
                    fill = art.YELLOW
                elif state["done"][v]:
                    fill = art.MINT
                elif state["dist"][v] < INF:
                    fill = art.SKY
            if v == capital:
                c.create_oval(x-radius-6, y-radius-6, x+radius+6, y+radius+6,
                              outline=art.CORAL, width=4)
            art.draw_node(c, x, y, radius, fill, v,
                          square=(v in cities),
                          mood="focused" if state and state["current"] == v else "happy")
            if state:
                d = state["dist"][v]
                label = "∞" if d == INF else str(d)
                c.create_text(x, y-radius-15, text=label, fill=art.INK,
                              font=("Helvetica", 9, "bold"))
        if active:
            (x1, y1), (x2, y2) = positions[active[0]], positions[active[1]]
            tx, ty = (x1+x2)/2, (y1+y2)/2
        else:
            tx, ty = positions[capital]
        tx = self.spring.to("truck_x", tx)
        ty = self.spring.to("truck_y", ty)
        hop = min(5, abs(self.spring.velocity("truck_x")) * 0.08)
        art.draw_truck(c, tx, ty-26-hop, scale=0.82)
        c.create_text(18, self.H-37, anchor="w", fill=art.INK, font=("Helvetica", 9, "bold"),
                      text="Квадрат — город   Круг — деревня   Коралловое кольцо — столица")
        c.create_text(18, self.H-18, anchor="w", fill=art.INK, font=("Helvetica", 9, "bold"),
                      text="Мятные дороги — окончательный маршрут   Коралловая — проверяемая")



class SchoolTab(tk.Frame):
    """Вкладка «Школа»: матрица расстояний Флойда–Уоршелла и поиск «центра» графа."""
    GW, GH = 460, 480        # размер холста с графом
    MW, MH = 450, 480        # размер холста с матрицей
    MAX_VISUAL = 12          # матрицу рисуем только для небольших графов

    def __init__(self, master):
        super().__init__(master, bg=ui.BG)
        left = tk.Frame(self, bg=ui.BG)
        left.pack(side="left", fill="y", padx=(0, 10))
        ui.make_label(left, "Ввод (формат из задания):", ui.MUTED).pack(anchor="w")
        self.input = ui.make_text(left, 26, 13, SCHOOL_SAMPLE)
        self.input.pack()
        row = tk.Frame(left, bg=ui.BG)
        row.pack(pady=6)
        ui.make_button(row, "Пример", self.load_sample, ui.MUTED).pack(side="left", padx=2)
        ui.make_button(row, "🎲 Случайный", self.load_random, ui.PURPLE).pack(side="left", padx=2)
        ui.make_button(row, "Решить", self.solve, ui.GOOD).pack(side="left", padx=2)
        self.player = ui.Player(left, self.make_steps, self.render, self.draw_idle)
        self.player.pack(anchor="w", pady=4)
        ui.make_label(left, "Ответ:", ui.MUTED).pack(anchor="w", pady=(6, 0))
        self.output = ui.make_label(left, "", ui.GOOD, ui.FONT_B, justify="left", wraplength=250)
        self.output.pack(anchor="w")
        self.graph = tk.Canvas(self, width=self.GW, height=self.GH, bg=ui.PANEL, highlightthickness=0)
        self.graph.pack(side="left", anchor="n", padx=(0, 8))
        self.matrix = tk.Canvas(self, width=self.MW, height=self.MH, bg=ui.PANEL, highlightthickness=0)
        self.matrix.pack(side="left", anchor="n")
        self.data = None
        self.load_sample()

    def parse(self):
        try:
            self.data = parse_school(ui.get_text(self.input))
            return self.data
        except (ValueError, IndexError):
            self.data = None
            self.output.config(text="Ошибка формата ввода", fg=ui.BAD)
            return None

    def load_sample(self):
        ui.set_text(self.input, SCHOOL_SAMPLE)
        self.player.reset()

    def load_random(self):
        ui.set_text(self.input, random_school_text())
        self.player.reset()

    def draw_idle(self):
        """Исходное состояние: только граф, матрица пустая."""
        self.output.config(text="")
        self.matrix.delete("all")
        if self.parse():
            self.draw_graph(None, None, None)
        else:
            self.graph.delete("all")

    def solve(self):
        """Ответ задачи (для любого N <= 100) и итоговые картинки."""
        self.player.pause()
        if not self.parse():
            return
        n, edges = self.data
        best, ecc = best_site(n, edges)
        self.output.config(text=f"{best}", fg=ui.GOOD)
        if n <= self.MAX_VISUAL:
            last = None
            for last in floyd_steps(n, edges):
                pass
            self.render(last)
        else:
            self.matrix.delete("all")
            self.matrix.create_text(10, 20, anchor="w", fill=ui.MUTED, font=ui.FONT,
                                    text=f"N > {self.MAX_VISUAL}: матрицу не рисуем, только ответ")

    def make_steps(self):
        if not self.parse():
            return iter(())
        n, edges = self.data
        if n > self.MAX_VISUAL:
            self.output.config(text=f"Для анимации нужно N ≤ {self.MAX_VISUAL}. Нажмите «Решить».", fg=ui.BAD)
            return iter(())
        return floyd_steps(n, edges)

    def render(self, state):
        """Кадр Флойда: граф + матрица. На последнем кадре дописываем эксцентриситеты и ответ."""
        n, edges = self.data
        final = state["k"] == n
        ecc = best = None
        if final:                                      # все k перебраны — можно выбирать площадку
            ecc = eccentricities(state["dist"], n)
            best = min(range(1, n + 1), key=lambda v: (ecc[v], v))
            self.output.config(text=f"{best}   (эксцентриситеты: {ecc[1:]})", fg=ui.GOOD)
        self.draw_graph(state, ecc, best)
        self.draw_matrix(state, ecc, best)

    def draw_graph(self, state, ecc, best):
        c = self.graph
        c.delete("all")
        art.stage(c, "Школьная сеть", "ищем площадку с кратчайшими расстояниями")
        n, edges = self.data
        positions = circle_layout(n, self.GW, self.GH)
        draw_edges(c, positions, edges)
        for v in range(1, n + 1):
            x, y = positions[v]
            fill = art.WHITE
            if state and state["k"] == v and ecc is None:
                fill = art.YELLOW
            if best == v:
                fill = art.MINT
            art.draw_node(c, x, y, 20, fill, v,
                          mood="focused" if state and state["k"] == v else "happy")
            if ecc:
                label = "∞" if ecc[v] == INF else str(ecc[v])
                c.create_text(x, y+34, text=f"ecc={label}", fill=art.INK,
                              font=("Helvetica", 8, "bold"))
        c.create_text(12, self.GH-14, anchor="w", fill=art.INK,
                      font=("Helvetica", 8, "bold"),
                      text="Жёлтая — промежуточная вершина   Мятная — лучшая площадка")
        if best is not None:
            x, y = positions[best]
            art.draw_confetti(c, x, y-28, scale=0.7, count=14, seed=best)


    def draw_matrix(self, state, ecc, best):
        m = self.matrix
        m.delete("all")
        art.stage(m, "Матрица расстояний", f"k = {state['k']}")
        n, dist = self.data[0], state["dist"]
        size = min(38, (self.MW - 40) // (n + 2))
        x0, y0 = 20, 60
        m.create_text(20, 37, anchor="w", fill=art.INK, font=("Helvetica", 9, "bold"),
                      text="Исходная матрица" if state["k"] == 0 else f"После шага k = {state['k']}")
        for i in range(1, n + 1):
            m.create_text(x0+i*size+size/2, y0+size/2, text=str(i), fill=art.INK, font=ui.FONT_B)
            m.create_text(x0+size/2, y0+i*size+size/2, text=str(i), fill=art.INK, font=ui.FONT_B)
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                value = dist[i][j]
                fill = art.YELLOW if (i, j) in state["changed"] else art.WHITE
                if best == i and (i, j) not in state["changed"]:
                    fill = art.MINT
                left, top = x0+j*size, y0+i*size
                m.create_rectangle(left, top, left+size, top+size,
                                   fill=fill, outline=art.INK, width=1)
                m.create_text(left+size/2, top+size/2,
                              text="∞" if value == INF else str(value),
                              fill=art.INK, font=("Courier", max(7, size//3), "bold"))
        if ecc:
            left = x0+(n+1)*size
            m.create_text(left+size/2, y0+size/2, text="max", fill=art.INK, font=ui.FONT_B)
            for i in range(1, n+1):
                top = y0+i*size
                m.create_rectangle(left, top, left+size, top+size,
                                   outline=art.INK, width=1,
                                   fill=art.MINT if i == best else art.WHITE)
                m.create_text(left+size/2, top+size/2,
                              text="∞" if ecc[i] == INF else str(ecc[i]),
                              fill=art.INK, font=ui.FONT_B)



class GraphsWindow(tk.Toplevel):
    """Окно задания 5 с двумя вкладками."""

    def __init__(self, master):
        super().__init__(master)
        ui.setup_window(self, "Задание 5 — графы", 1320, 700)
        names = ["1. ЕГЭ: грузовики (Дейкстра)", "2. Школа (Флойд–Уоршелл)"]
        tabs = ui.Tabs(self, names)
        tabs.pack(fill="both", expand=True, padx=12, pady=10)
        TrucksTab(tabs.pages[names[0]]).pack(fill="both", expand=True)
        SchoolTab(tabs.pages[names[1]]).pack(fill="both", expand=True)


if __name__ == "__main__":
    if "--cli" in sys.argv:
        position = sys.argv.index("--cli") + 1
        cli(sys.argv[position] if position < len(sys.argv) else "trucks")
    else:
        ui.run_standalone(GraphsWindow)
