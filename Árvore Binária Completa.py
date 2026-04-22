
import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import dataclass
from collections import deque
from typing import Optional, List, Tuple, Dict


# =========================
# Estruturas de dados
# =========================

@dataclass
class Node:
    key: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None
    height: int = 1  # usado na AVL


class TreeBase:
    name = "Base"

    def insert(self, key: int):
        raise NotImplementedError

    def delete(self, key: int):
        raise NotImplementedError

    def search_path(self, key: int) -> Tuple[List[int], bool]:
        """Retorna (caminho_de_nos_visitados, encontrado)."""
        raise NotImplementedError

    def snapshot(self):
        """Retorna uma representação desenhável (raiz ou array)."""
        raise NotImplementedError

    def values(self) -> List[int]:
        raise NotImplementedError


class BSTree(TreeBase):
    name = "Árvore Binária de Busca"

    def __init__(self):
        self.root: Optional[Node] = None

    def insert(self, key: int):
        def _insert(node: Optional[Node], key: int) -> Node:
            if node is None:
                return Node(key)
            if key < node.key:
                node.left = _insert(node.left, key)
            elif key > node.key:
                node.right = _insert(node.right, key)
            else:
                # ignora duplicados
                pass
            return node

        self.root = _insert(self.root, key)

    def delete(self, key: int):
        def _min_value_node(node: Node) -> Node:
            current = node
            while current.left:
                current = current.left
            return current

        def _delete(node: Optional[Node], key: int) -> Optional[Node]:
            if node is None:
                return None
            if key < node.key:
                node.left = _delete(node.left, key)
            elif key > node.key:
                node.right = _delete(node.right, key)
            else:
                if node.left is None:
                    return node.right
                if node.right is None:
                    return node.left
                temp = _min_value_node(node.right)
                node.key = temp.key
                node.right = _delete(node.right, temp.key)
            return node

        self.root = _delete(self.root, key)

    def search_path(self, key: int) -> Tuple[List[int], bool]:
        path = []
        cur = self.root
        while cur:
            path.append(cur.key)
            if key == cur.key:
                return path, True
            cur = cur.left if key < cur.key else cur.right
        return path, False

    def snapshot(self):
        return self.root

    def values(self) -> List[int]:
        out = []

        def walk(n):
            if not n:
                return
            walk(n.left)
            out.append(n.key)
            walk(n.right)

        walk(self.root)
        return out


class AVLTree(BSTree):
    name = "Árvore AVL"

    def _height(self, node: Optional[Node]) -> int:
        return node.height if node else 0

    def _update_height(self, node: Node):
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _balance_factor(self, node: Optional[Node]) -> int:
        return self._height(node.left) - self._height(node.right) if node else 0

    def _rotate_right(self, y: Node) -> Node:
        x = y.left
        t2 = x.right if x else None
        x.right = y
        y.left = t2
        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x: Node) -> Node:
        y = x.right
        t2 = y.left if y else None
        y.left = x
        x.right = t2
        self._update_height(x)
        self._update_height(y)
        return y

    def insert(self, key: int):
        def _insert(node: Optional[Node], key: int) -> Node:
            if not node:
                return Node(key)
            if key < node.key:
                node.left = _insert(node.left, key)
            elif key > node.key:
                node.right = _insert(node.right, key)
            else:
                return node

            self._update_height(node)
            balance = self._balance_factor(node)

            # LL
            if balance > 1 and key < node.left.key:
                return self._rotate_right(node)
            # RR
            if balance < -1 and key > node.right.key:
                return self._rotate_left(node)
            # LR
            if balance > 1 and key > node.left.key:
                node.left = self._rotate_left(node.left)
                return self._rotate_right(node)
            # RL
            if balance < -1 and key < node.right.key:
                node.right = self._rotate_right(node.right)
                return self._rotate_left(node)

            return node

        self.root = _insert(self.root, key)

    def delete(self, key: int):
        def _min_value_node(node: Node) -> Node:
            current = node
            while current.left:
                current = current.left
            return current

        def _delete(node: Optional[Node], key: int) -> Optional[Node]:
            if not node:
                return None

            if key < node.key:
                node.left = _delete(node.left, key)
            elif key > node.key:
                node.right = _delete(node.right, key)
            else:
                if not node.left:
                    return node.right
                elif not node.right:
                    return node.left
                temp = _min_value_node(node.right)
                node.key = temp.key
                node.right = _delete(node.right, temp.key)

            if not node:
                return None

            self._update_height(node)
            balance = self._balance_factor(node)

            # LL
            if balance > 1 and self._balance_factor(node.left) >= 0:
                return self._rotate_right(node)
            # LR
            if balance > 1 and self._balance_factor(node.left) < 0:
                node.left = self._rotate_left(node.left)
                return self._rotate_right(node)
            # RR
            if balance < -1 and self._balance_factor(node.right) <= 0:
                return self._rotate_left(node)
            # RL
            if balance < -1 and self._balance_factor(node.right) > 0:
                node.right = self._rotate_right(node.right)
                return self._rotate_left(node)

            return node

        self.root = _delete(self.root, key)


class CompleteBinaryTree(TreeBase):
    name = "Árvore Binária Completa"

    def __init__(self):
        self.arr: List[int] = []

    def insert(self, key: int):
        if key not in self.arr:
            self.arr.append(key)

    def delete(self, key: int):
        try:
            self.arr.remove(key)
        except ValueError:
            pass

    def search_path(self, key: int) -> Tuple[List[int], bool]:
        # Busca em nível (linear), destacando nós visitados
        path = []
        for v in self.arr:
            path.append(v)
            if v == key:
                return path, True
        return path, False

    def snapshot(self):
        return list(self.arr)

    def values(self) -> List[int]:
        return list(self.arr)


class MaxHeap(TreeBase):
    name = "Heap Máximo"

    def __init__(self):
        self.arr: List[int] = []

    def insert(self, key: int):
        if key in self.arr:
            return
        self.arr.append(key)
        i = len(self.arr) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.arr[parent] >= self.arr[i]:
                break
            self.arr[parent], self.arr[i] = self.arr[i], self.arr[parent]
            i = parent

    def delete(self, key: int):
        if key not in self.arr:
            return
        i = self.arr.index(key)
        last = self.arr.pop()
        if i < len(self.arr):
            self.arr[i] = last
            self._heapify_down(i)
            self._heapify_up(i)

    def _heapify_down(self, i: int):
        n = len(self.arr)
        while True:
            l = 2 * i + 1
            r = 2 * i + 2
            largest = i
            if l < n and self.arr[l] > self.arr[largest]:
                largest = l
            if r < n and self.arr[r] > self.arr[largest]:
                largest = r
            if largest == i:
                break
            self.arr[i], self.arr[largest] = self.arr[largest], self.arr[i]
            i = largest

    def _heapify_up(self, i: int):
        while i > 0:
            p = (i - 1) // 2
            if self.arr[p] >= self.arr[i]:
                break
            self.arr[p], self.arr[i] = self.arr[i], self.arr[p]
            i = p

    def search_path(self, key: int) -> Tuple[List[int], bool]:
        # Busca linear no heap, com animação mostrando os nós visitados
        path = []
        for v in self.arr:
            path.append(v)
            if v == key:
                return path, True
        return path, False

    def snapshot(self):
        return list(self.arr)

    def values(self) -> List[int]:
        return list(self.arr)


# =========================
# Interface e visualização
# =========================

class TreeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Visualizador de Árvores Binárias")
        self.geometry("1200x800")
        self.minsize(1100, 720)

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.tree_map: Dict[str, TreeBase] = {
            "Árvore Binária de Busca": BSTree(),
            "Árvore AVL": AVLTree(),
            "Árvore Binária Completa": CompleteBinaryTree(),
            "Heap Máximo": MaxHeap(),
        }
        self.current_tree_name = tk.StringVar(value="Árvore Binária de Busca")
        self.current_tree = self.tree_map[self.current_tree_name.get()]

        self.search_value = tk.StringVar()
        self.insert_value = tk.StringVar()
        self.delete_value = tk.StringVar()
        self.status = tk.StringVar(value="Pronto.")
        self.animation_running = False
        self.highlight_key = None
        self.visited_keys = set()

        self._build_ui()
        self._draw()

    def _build_ui(self):
        top = ttk.Frame(self, padding=10)
        top.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(top, text="Tipo de árvore:").grid(row=0, column=0, padx=(0, 8), pady=4, sticky="w")
        self.tree_combo = ttk.Combobox(
            top,
            textvariable=self.current_tree_name,
            values=list(self.tree_map.keys()),
            state="readonly",
            width=28,
        )
        self.tree_combo.grid(row=0, column=1, padx=8, pady=4, sticky="w")
        self.tree_combo.bind("<<ComboboxSelected>>", self._on_tree_change)

        ttk.Label(top, text="Inserir (separe por vírgula):").grid(row=0, column=2, padx=(18, 8), pady=4, sticky="w")
        ttk.Entry(top, textvariable=self.insert_value, width=28).grid(row=0, column=3, padx=8, pady=4)

        ttk.Button(top, text="Inserir", command=self.on_insert).grid(row=0, column=4, padx=8, pady=4)
        ttk.Button(top, text="Remover", command=self.on_delete).grid(row=0, column=5, padx=8, pady=4)
        ttk.Button(top, text="Limpar", command=self.on_clear).grid(row=0, column=6, padx=8, pady=4)

        ttk.Label(top, text="Buscar valor:").grid(row=1, column=0, padx=(0, 8), pady=4, sticky="w")
        ttk.Entry(top, textvariable=self.search_value, width=20).grid(row=1, column=1, padx=8, pady=4, sticky="w")
        ttk.Button(top, text="Buscar com animação", command=self.on_search).grid(row=1, column=2, padx=8, pady=4, sticky="w")

        self.info_label = ttk.Label(top, text="Use a árvore selecionada para inserir, remover e buscar.")
        self.info_label.grid(row=1, column=3, columnspan=4, padx=8, pady=4, sticky="w")

        self.canvas = tk.Canvas(self, bg="#111827", highlightthickness=0)
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.canvas.bind("<Configure>", lambda _e: self._draw())

        bottom = ttk.Frame(self, padding=(10, 0, 10, 10))
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        ttk.Label(bottom, textvariable=self.status).pack(side=tk.LEFT, fill=tk.X, expand=True)

    def _on_tree_change(self, _event=None):
        self.current_tree = self.tree_map[self.current_tree_name.get()]
        self.highlight_key = None
        self.visited_keys = set()
        self.status.set(f"Árvore atual: {self.current_tree.name}")
        self._draw()

    def _parse_numbers(self, text: str) -> List[int]:
        nums = []
        for part in text.replace(";", ",").split(","):
            part = part.strip()
            if not part:
                continue
            nums.append(int(part))
        return nums

    def on_insert(self):
        if self.animation_running:
            return
        try:
            nums = self._parse_numbers(self.insert_value.get())
            if not nums:
                return
            for n in nums:
                self.current_tree.insert(n)
            self.status.set(f"Inseridos: {nums}")
            self.insert_value.set("")
            self._draw()
        except ValueError:
            messagebox.showerror("Erro", "Digite apenas números separados por vírgula.")

    def on_delete(self):
        if self.animation_running:
            return
        try:
            nums = self._parse_numbers(self.delete_value.get() or self.insert_value.get())
            # Se o campo de remover estiver vazio, tenta usar o primeiro valor da caixa de inserir? Não.
            # Preferimos uma pequena janela de prompt.
        except Exception:
            pass
        # prompt simples
        value = self._prompt_number("Remover", "Digite o valor que deseja remover:")
        if value is None:
            return
        self.current_tree.delete(value)
        self.status.set(f"Removido (se existia): {value}")
        self.highlight_key = None
        self.visited_keys = set()
        self._draw()

    def on_clear(self):
        if self.animation_running:
            return
        name = self.current_tree_name.get()
        if name == "Árvore Binária de Busca":
            self.tree_map[name] = BSTree()
        elif name == "Árvore AVL":
            self.tree_map[name] = AVLTree()
        elif name == "Árvore Binária Completa":
            self.tree_map[name] = CompleteBinaryTree()
        elif name == "Heap Máximo":
            self.tree_map[name] = MaxHeap()
        self.current_tree = self.tree_map[name]
        self.highlight_key = None
        self.visited_keys = set()
        self.status.set(f"{name} limpa.")
        self._draw()

    def on_search(self):
        if self.animation_running:
            return
        try:
            key = int(self.search_value.get().strip())
        except ValueError:
            messagebox.showerror("Erro", "Digite um número válido para a busca.")
            return

        path, found = self.current_tree.search_path(key)
        if not path:
            self.status.set("Árvore vazia.")
            self.highlight_key = None
            self.visited_keys = set()
            self._draw()
            return

        self.animation_running = True
        self.highlight_key = None
        self.visited_keys = set()
        self.status.set("Iniciando busca...")
        self._animate_path(path, key, found, 0)

    def _animate_path(self, path: List[int], key: int, found: bool, idx: int):
        if idx < len(path):
            self.visited_keys.add(path[idx])
            self.status.set(f"Visitando: {path[idx]}")
            self._draw()
            self.after(650, lambda: self._animate_path(path, key, found, idx + 1))
            return

        self.highlight_key = key if found else None
        self.status.set("Elemento encontrado!" if found else "Elemento não encontrado.")
        self._draw()
        self.animation_running = False

    def _canvas_size(self) -> tuple[int, int]:
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        if width <= 1 or height <= 1:
            self.update_idletasks()
            width = max(width, self.canvas.winfo_width(), self.winfo_width(), 1000)
            height = max(height, self.canvas.winfo_height(), self.winfo_height(), 700)
        return width, height

    def _prompt_number(self, title: str, prompt: str) -> Optional[int]:
        win = tk.Toplevel(self)
        win.title(title)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()

        result = {"value": None}

        ttk.Label(win, text=prompt, padding=10).pack(anchor="w")
        entry = ttk.Entry(win, width=25)
        entry.pack(padx=10, pady=(0, 10))
        entry.focus_set()

        btns = ttk.Frame(win, padding=(10, 0, 10, 10))
        btns.pack(fill=tk.X)

        def ok():
            try:
                result["value"] = int(entry.get().strip())
                win.destroy()
            except ValueError:
                messagebox.showerror("Erro", "Digite um número válido.", parent=win)

        def cancel():
            win.destroy()

        ttk.Button(btns, text="OK", command=ok).pack(side=tk.LEFT)
        ttk.Button(btns, text="Cancelar", command=cancel).pack(side=tk.LEFT, padx=8)

        win.bind("<Return>", lambda _e: ok())
        win.bind("<Escape>", lambda _e: cancel())

        self.wait_window(win)
        return result["value"]

    def _draw(self):
        self.canvas.delete("all")
        self.canvas.update_idletasks()

        snapshot = self.current_tree.snapshot()
        self.canvas.create_text(
            20, 20, anchor="nw",
            text=f"{self.current_tree.name}",
            fill="#e5e7eb",
            font=("Arial", 18, "bold")
        )

        if isinstance(self.current_tree, (CompleteBinaryTree, MaxHeap)):
            self._draw_array_tree(snapshot)
        else:
            self._draw_pointer_tree(snapshot)

        self._draw_legend()

    def _draw_legend(self):
        x = 20
        y = self.canvas.winfo_height() - 40
        if y < 50:
            y = 50
        self.canvas.create_rectangle(x, y, x + 16, y + 16, fill="#2563eb", outline="")
        self.canvas.create_text(x + 24, y + 8, anchor="w", text="Visitado", fill="#e5e7eb", font=("Arial", 10))
        self.canvas.create_rectangle(x + 110, y, x + 126, y + 16, fill="#22c55e", outline="")
        self.canvas.create_text(x + 134, y + 8, anchor="w", text="Encontrado", fill="#e5e7eb", font=("Arial", 10))
        self.canvas.create_rectangle(x + 250, y, x + 266, y + 16, fill="#f59e0b", outline="")
        self.canvas.create_text(x + 274, y + 8, anchor="w", text="Normal", fill="#e5e7eb", font=("Arial", 10))

    def _node_color(self, key: int) -> str:
        if self.highlight_key == key:
            return "#22c55e"  # verde
        if key in self.visited_keys:
            return "#2563eb"  # azul
        return "#f59e0b"  # laranja

    def _draw_node(self, x: int, y: int, key: int, radius: int = 22):
        color = self._node_color(key)
        self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill=color, outline="")
        self.canvas.create_text(x, y, text=str(key), fill="white", font=("Arial", 11, "bold"))

    def _draw_pointer_tree(self, root: Optional[Node]):
        if not root:
            width, height = self._canvas_size()
            self.canvas.create_text(
                width // 2,
                height // 2,
                text="Árvore vazia",
                fill="#9ca3af",
                font=("Arial", 18, "bold"),
            )
            return

        width = max(self._canvas_size()[0], 1000)
        start_x = width // 2
        start_y = 95
        x_gap = width // 4

        positions = {}

        def layout(node: Optional[Node], x: int, y: int, gap: int):
            if not node:
                return
            positions[node.key] = (x, y)
            if node.left:
                self.canvas.create_line(x, y + 22, x - gap, y + 80 - 22, fill="#6b7280", width=2)
                layout(node.left, x - gap, y + 80, max(gap // 2, 40))
            if node.right:
                self.canvas.create_line(x, y + 22, x + gap, y + 80 - 22, fill="#6b7280", width=2)
                layout(node.right, x + gap, y + 80, max(gap // 2, 40))

        layout(root, start_x, start_y, x_gap)

        def draw(node: Optional[Node]):
            if not node:
                return
            x, y = positions[node.key]
            self._draw_node(x, y, node.key)
            draw(node.left)
            draw(node.right)

        draw(root)

    def _draw_array_tree(self, arr: List[int]):
        if not arr:
            width, height = self._canvas_size()
            self.canvas.create_text(
                width // 2,
                height // 2,
                text="Estrutura vazia",
                fill="#9ca3af",
                font=("Arial", 18, "bold"),
            )
            return

        width = max(self._canvas_size()[0], 1000)
        level_height = 90
        radius = 22

        positions = {}
        for i, key in enumerate(arr):
            level = (i + 1).bit_length() - 1
            index_in_level = i - (2 ** level - 1)
            nodes_in_level = 2 ** level
            margin = 50
            usable = width - 2 * margin
            x = margin + usable * (index_in_level + 1) / (nodes_in_level + 1)
            y = 100 + level * level_height
            positions[i] = (x, y)

        for i, key in enumerate(arr):
            left = 2 * i + 1
            right = 2 * i + 2
            x, y = positions[i]
            if left < len(arr):
                lx, ly = positions[left]
                self.canvas.create_line(x, y + radius, lx, ly - radius, fill="#6b7280", width=2)
            if right < len(arr):
                rx, ry = positions[right]
                self.canvas.create_line(x, y + radius, rx, ry - radius, fill="#6b7280", width=2)

        for i, key in enumerate(arr):
            x, y = positions[i]
            self._draw_node(x, y, key, radius=radius)

    def run(self):
        self.mainloop()


if __name__ == "__main__":
    app = TreeApp()
    app.run()
