"""
Задание №4 — двоичное дерево поиска (BST).
  1) Вывести в порядке возрастания все вершины, у которых ровно один ребёнок.
  2) Проверить, сбалансировано ли дерево (высоты поддеревьев любой вершины отличаются не более чем на 1).

Последовательность чисел оканчивается нулём; 0 в дерево не входит. Повторы игнорируются.
Все обходы написаны БЕЗ рекурсии (на явном стеке), чтобы вырожденное дерево из
тысяч чисел (например, 1 2 3 4 ...) не приводило к ошибке «слишком глубокая рекурсия».

Запуск:
    python task4_tree.py                  — окно с визуализацией
    python task4_tree.py --cli branches   — консоль, задача 1
    python task4_tree.py --cli balance    — консоль, задача 2
"""
import sys
import tkinter as tk

import common as ui
import cartoon as art


# =====================================================================
#                              АЛГОРИТМЫ
# =====================================================================

class Node:
    """Вершина дерева: ключ и две ссылки на детей (None — ребёнка нет)."""
    __slots__ = ("key", "left", "right")      # экономим память: других полей у вершины не будет

    def __init__(self, key):
        self.key = key                        # число, хранящееся в вершине
        self.left = None                      # левый ребёнок (ключи меньше)
        self.right = None                     # правый ребёнок (ключи больше)


def parse_sequence(text):
    """Читает числа из текста до первого нуля (числа могут быть в нескольких строках)."""
    keys = []
    for token in text.split():                # разбиваем по пробелам и переводам строк
        value = int(token)
        if value == 0:                        # ноль — конец последовательности
            break
        keys.append(value)
    return keys


def insert(root, key):
    """
    Вставляет key в дерево. Возвращает (корень, путь, новая_вершина):
    путь — вершины, через которые прошли; новая_вершина — None, если такой ключ уже был.
    """
    if root is None:                          # дерево пустое — новая вершина становится корнем
        node = Node(key)
        return node, [], node
    path = []                                 # вершины, по которым спускаемся
    current = root                            # начинаем с корня
    while True:
        path.append(current)
        if key == current.key:                # такой ключ уже есть — дубликаты не добавляем
            return root, path, None
        if key < current.key:                 # меньше — идём влево
            if current.left is None:          # свободное место найдено
                current.left = Node(key)
                return root, path, current.left
            current = current.left
        else:                                 # больше — идём вправо
            if current.right is None:
                current.right = Node(key)
                return root, path, current.right
            current = current.right


def build_tree(keys):
    """Строит дерево, вставляя ключи по очереди."""
    root = None
    for key in keys:
        root, _, _ = insert(root, key)
    return root


def single_child_nodes(root):
    """Ключи вершин, у которых ровно один ребёнок, по возрастанию."""
    result = []
    stack = [root] if root is not None else []     # явный стек вместо рекурсии
    while stack:
        node = stack.pop()
        if (node.left is None) != (node.right is None):   # ровно один из детей есть (XOR)
            result.append(node.key)
        if node.left is not None:
            stack.append(node.left)
        if node.right is not None:
            stack.append(node.right)
    return sorted(result)                          # порядок обхода произвольный — сортируем


def compute_heights(root):
    """Словарь {вершина: высота её поддерева}. Высота пустого дерева 0, листа 1."""
    if root is None:
        return {}
    order, stack = [], [root]                      # order — вершины в порядке «родитель раньше детей»
    while stack:
        node = stack.pop()
        order.append(node)
        if node.left is not None:
            stack.append(node.left)
        if node.right is not None:
            stack.append(node.right)
    heights = {}
    for node in reversed(order):                   # в обратном порядке дети идут РАНЬШЕ родителя
        left = heights[node.left] if node.left is not None else 0
        right = heights[node.right] if node.right is not None else 0
        heights[node] = 1 + max(left, right)       # высота = 1 + большая из высот детей
    return heights


def unbalanced_nodes(root, heights=None):
    """Вершины, у которых высоты левого и правого поддеревьев различаются больше чем на 1."""
    heights = heights if heights is not None else compute_heights(root)
    bad = []
    for node in heights:
        left = heights[node.left] if node.left is not None else 0
        right = heights[node.right] if node.right is not None else 0
        if abs(left - right) > 1:
            bad.append(node)
    return bad


def is_balanced(root):
    """Дерево сбалансировано, если «плохих» вершин нет."""
    return not unbalanced_nodes(root)


def cli(mode):
    """Консольный режим: читаем ВСЕ числа из stdin."""
    root = build_tree(parse_sequence(sys.stdin.read()))
    if mode == "balance":
        print("YES" if is_balanced(root) else "NO")
    else:
        for key in single_child_nodes(root):       # каждая вершина — на своей строке, как в примере
            print(key)


# =====================================================================
#                              ВИЗУАЛИЗАЦИЯ
# =====================================================================

def layout(root):
    """
    Координаты вершин: x — номер вершины при симметричном обходе (слева направо),
    y — глубина. Возвращает {вершина: (x_index, depth)}.
    """
    positions = {}
    stack = []                                     # пары (вершина, глубина)
    current, depth, counter = root, 0, 0
    while stack or current is not None:
        while current is not None:                 # спускаемся максимально влево
            stack.append((current, depth))
            current, depth = current.left, depth + 1
        current, depth = stack.pop()               # берём самую левую необработанную
        positions[current] = (counter, depth)      # её x — очередной номер
        counter += 1
        current, depth = current.right, depth + 1  # затем идём в правое поддерево
    return positions


class TreeWindow(tk.Toplevel):
    """Окно задания 4: пошаговая вставка и две проверки (ветки / баланс)."""
    W, H = 1200, 430

    def __init__(self, master):
        super().__init__(master)
        ui.setup_window(self, "Задание 4 — двоичное дерево поиска", 1250, 700)
        form = tk.Frame(self, bg=ui.BG)
        form.pack(anchor="w", padx=12, pady=(10, 0))
        ui.make_label(form, "Числа (0 — конец):").pack(side="left")
        self.entry = ui.make_entry(form, 60, "7 3 2 1 9 5 4 6 8 0")      # пример из задания
        self.entry.pack(side="left", padx=8)
        ui.make_button(form, "Вершины с одним ребёнком", lambda: self.analyse("branches"),
                       ui.PURPLE).pack(side="left", padx=4)
        ui.make_button(form, "Сбалансировано ли?", lambda: self.analyse("balance"),
                       ui.GOOD).pack(side="left", padx=4)
        self.result = ui.make_label(self, "", ui.TEXT, ui.FONT_B)
        self.result.pack(anchor="w", padx=12, pady=6)
        self.canvas = tk.Canvas(self, width=self.W, height=self.H, bg=ui.PANEL, highlightthickness=0)
        self.canvas.pack(padx=12)
        self.last_draw = None
        self.spring = art.SpringAnimator(self.canvas, self._spring_redraw)
        self.player = ui.Player(self, self.make_steps, self.render, self.clear)
        self.player.pack(anchor="w", padx=12, pady=8)
        ui.make_label(self, "Анимация показывает вставку чисел по одному: жёлтый — путь поиска, зелёный — новая вершина. "
                            "Кнопки сверху показывают итоговое дерево и ответ.", ui.MUTED).pack(anchor="w", padx=12)
        self.keys = []

    def clear(self):
        self.spring.reset()
        self.last_draw = None
        self.canvas.delete("all")
        self.result.config(text="")

    def _spring_redraw(self):
        if self.last_draw is not None:
            self.draw(*self.last_draw)

    def make_steps(self):
        """Генератор: после каждой вставки отдаём текущее дерево."""
        self.keys = parse_sequence(self.entry.get())
        self.result.config(text="" if self.keys else "Дерево пустое")
        return self._insertions()

    def _insertions(self):
        root = None
        for key in self.keys:
            root, path, new = insert(root, key)
            yield {"root": root, "path": path, "new": new, "key": key}

    def render(self, st):
        """Кадр анимации вставки."""
        if st["new"] is None:
            text = f"Вставляем {st['key']}: такой ключ уже есть — пропускаем"
        else:
            way = " → ".join(str(node.key) for node in st["path"]) or "корень"
            text = f"Вставляем {st['key']}: путь поиска {way}"
        self.result.config(text=text, fg=ui.TEXT)
        self.draw(st["root"], path=st["path"], new=st["new"])

    def analyse(self, mode):
        """Строит итоговое дерево и показывает ответ выбранной задачи."""
        self.player.pause()
        keys = parse_sequence(self.entry.get())
        root = build_tree(keys)
        if root is None:
            self.clear()
            self.result.config(text="Дерево пустое", fg=ui.BAD)
            return
        if mode == "branches":
            answer = single_child_nodes(root)
            text = "Вершины с одним ребёнком: " + (" ".join(map(str, answer)) if answer else "таких нет")
            self.result.config(text=text, fg=ui.PURPLE)
        else:
            ok = is_balanced(root)
            self.result.config(text="Ответ: YES — дерево сбалансировано" if ok
                               else "Ответ: NO — есть вершина, где высоты поддеревьев различаются больше чем на 1",
                               fg=ui.GOOD if ok else ui.BAD)
        self.draw(root, mode=mode)

    def draw(self, root, path=(), new=None, mode=None):
        """Draw the BST as a cartoon tree whose characters spring into place."""
        self.last_draw = (root, path, new, mode)
        c = self.canvas
        c.delete("all")
        art.stage(c, "Дерево решений", "каждая вершина — персонаж")
        if root is None:
            return
        positions = layout(root)
        count = len(positions)
        max_depth = max(d for _, d in positions.values())
        dx = min(66, (self.W - 60) / max(count - 1, 1))
        dy = min(76, (self.H - 135) / max(max_depth, 1))
        radius = max(6, min(19, dx / 2 - 2))
        offset = (self.W - (count - 1) * dx) / 2
        point = {}
        for node, (x, depth) in positions.items():
            px = offset + x * dx
            target_y = 58 + depth * dy
            py = self.spring.to(("tree-node", node.key), target_y, seed=14)
            point[node] = (px, py)
        heights = compute_heights(root) if mode == "balance" else {}
        bad = set(unbalanced_nodes(root, heights)) if mode == "balance" else set()
        on_path = set(path)
        for node, (x, y) in point.items():
            for child in (node.left, node.right):
                if child is not None:
                    cx, cy = point[child]
                    c.create_line(x, y, cx, cy, fill=art.INK, width=4,
                                  capstyle=tk.ROUND, smooth=True)
                    c.create_oval((x + cx) / 2 - 3, (y + cy) / 2 - 3,
                                  (x + cx) / 2 + 3, (y + cy) / 2 + 3,
                                  fill=art.YELLOW, outline=art.INK, width=1)
        for node, (x, y) in point.items():
            if node is new:
                fill = art.MINT
            elif node in on_path:
                fill = art.YELLOW
            elif mode == "branches" and (node.left is None) != (node.right is None):
                fill = art.LAVENDER
            elif mode == "balance":
                fill = art.CORAL if node in bad else art.MINT
            else:
                fill = art.TEAL
            art.draw_node(c, x, y, radius, fill, node.key,
                          mood="focused" if node in on_path else "happy")
            if mode == "balance" and radius >= 10:
                c.create_text(x, y + radius + 13, text=f"h={heights[node]}",
                              fill=art.INK, font=("Helvetica", 8, "bold"))
        if new is not None:
            vx, vy = point[new]
            if abs(self.spring.velocity(("tree-node", new.key))) < 0.6:
                art.draw_confetti(c, vx, vy - radius - 12, scale=0.55,
                                  count=10, seed=new.key)



if __name__ == "__main__":
    if "--cli" in sys.argv:
        position = sys.argv.index("--cli") + 1
        cli(sys.argv[position] if position < len(sys.argv) else "branches")
    else:
        ui.run_standalone(TreeWindow)
