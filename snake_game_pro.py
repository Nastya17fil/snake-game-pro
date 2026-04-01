import tkinter as tk
import random
import json
import os
from tkinter import messagebox, ttk

# Константы игры
WIDTH = 700
HEIGHT = 600
CELL_SIZE = 20
GRID_WIDTH = WIDTH // CELL_SIZE  # 35
GRID_HEIGHT = HEIGHT // CELL_SIZE  # 30

# Файл для сохранения рекордов
RECORDS_FILE = "snake_records.json"


class SnakeGamePro:
    """Продвинутая версия игры Змейка"""

    def __init__(self, root):
        self.root = root
        self.root.title("🐍 Snake Pro")
        self.root.geometry(f"{WIDTH + 220}x{HEIGHT + 30}")
        self.root.resizable(False, False)

        # Настройки игры
        self.current_theme = "dark"
        self.difficulty = "normal"  # easy, normal, hard, extreme
        self.difficulty_settings = {
            "easy": 150,  # медленно
            "normal": 100,  # нормально
            "hard": 70,  # быстро
            "extreme": 40  # молния
        }
        self.game_running = False
        self.after_id = None
        self.wall_mode = "wrap"  # "wrap" (телепортация) или "die" (смерть)
        self.paused = False

        # Настройки цветов змейки
        self.snake_color = "green"
        self.snake_colors = {
            "green": {"body": "#a6e3a1", "head": "#89b4fa"},
            "blue": {"body": "#89b4fa", "head": "#74c7ec"},
            "red": {"body": "#f38ba8", "head": "#eba0ac"},
            "purple": {"body": "#cba6f7", "head": "#9399b2"},
            "orange": {"body": "#fab387", "head": "#f9e2af"}
        }

        # Настройки цветов фона
        self.bg_theme = "dark"
        self.bg_themes = {
            "dark": {"bg": "#181825", "grid": "#313244", "text": "#cdd6f4"},
            "light": {"bg": "#ffffff", "grid": "#e0e0e0", "text": "#2e2e2e"},
            "blue": {"bg": "#0a1628", "grid": "#1e3a5f", "text": "#89b4fa"},
            "green": {"bg": "#1a2e1a", "grid": "#2d4a2d", "text": "#a6e3a1"},
            "gray": {"bg": "#2e2e2e", "grid": "#454545", "text": "#cdd6f4"}
        }

        # Игровые переменные
        self.snake = []
        self.direction = "Right"
        self.next_direction = "Right"
        self.score = 0
        self.food = [10, 10]
        self.high_scores = self.load_records()

        # Настройка интерфейса
        self.setup_ui()
        self.apply_theme()
        self.new_game()

    def load_records(self):
        """Загрузка рекордов из файла"""
        if os.path.exists(RECORDS_FILE):
            try:
                with open(RECORDS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {"easy": 0, "normal": 0, "hard": 0, "extreme": 0}

    def save_records(self):
        """Сохранение рекордов в файл"""
        try:
            with open(RECORDS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.high_scores, f, ensure_ascii=False, indent=2)
        except:
            pass

    def update_high_score(self):
        """Обновление рекорда"""
        if self.score > self.high_scores[self.difficulty]:
            self.high_scores[self.difficulty] = self.score
            self.save_records()
            self.high_score_label.config(text=f"🏆 Рекорд: {self.high_scores[self.difficulty]}")
            return True
        return False

    def setup_ui(self):
        """Настройка интерфейса"""
        # Основной контейнер
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая панель - игровое поле
        left_panel = tk.Frame(main_container)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Правая панель - управление и статистика
        right_panel = tk.Frame(main_container, width=230)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_panel.pack_propagate(False)

        # === Заголовок ===
        title_label = tk.Label(right_panel, text="🐍 SNAKE PRO",
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=5)

        # === Секция счёта ===
        score_frame = tk.Frame(right_panel)
        score_frame.pack(fill=tk.X, pady=5)

        self.score_label = tk.Label(score_frame, text="0",
                                   font=("Arial", 28, "bold"))
        self.score_label.pack()

        tk.Label(score_frame, text="очков", font=("Arial", 9)).pack()

        self.high_score_label = tk.Label(right_panel, text="🏆 Рекорд: 0",
                                        font=("Arial", 10))
        self.high_score_label.pack(pady=2)

        ttk.Separator(right_panel, orient='horizontal').pack(fill=tk.X, pady=5)

        # === Уровень сложности ===
        tk.Label(right_panel, text="⚡ Сложность",
                 font=("Arial", 11, "bold")).pack(pady=3)

        self.difficulty_var = tk.StringVar(value="normal")
        difficulty_frame = tk.Frame(right_panel)
        difficulty_frame.pack()

        difficulties = [
            ("🍃 Лёгкий", "easy"),
            ("⚡ Норм.", "normal"),
            ("🔥 Сложн.", "hard"),
            ("💀 Экстр.", "extreme")
        ]

        for text, value in difficulties:
            rb = tk.Radiobutton(difficulty_frame, text=text, value=value,
                               variable=self.difficulty_var,
                               command=self.change_difficulty,
                               font=("Arial", 9))
            rb.pack(anchor=tk.W, padx=5)

        ttk.Separator(right_panel, orient='horizontal').pack(fill=tk.X, pady=5)

        # === Режим стен ===
        tk.Label(right_panel, text="🧱 Стены",
                 font=("Arial", 11, "bold")).pack(pady=3)

        self.wall_var = tk.StringVar(value="wrap")
        wall_frame = tk.Frame(right_panel)
        wall_frame.pack()

        wall_modes = [
            ("🔄 Телепорт.", "wrap"),
            ("💀 Смерть", "die")
        ]

        for text, value in wall_modes:
            rb = tk.Radiobutton(wall_frame, text=text, value=value,
                               variable=self.wall_var,
                               command=self.change_wall_mode,
                               font=("Arial", 9))
            rb.pack(anchor=tk.W, padx=5)

        ttk.Separator(right_panel, orient='horizontal').pack(fill=tk.X, pady=5)

        # === Внешний вид ===
        tk.Label(right_panel, text="🎨 Внешний вид",
                 font=("Arial", 11, "bold")).pack(pady=3)

        snake_row = tk.Frame(right_panel)
        snake_row.pack(fill=tk.X, pady=2)
        tk.Label(snake_row, text="Змейка:", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)

        self.snake_color_var = tk.StringVar(value="🟢 Зелёный")
        snake_menu = ttk.Combobox(snake_row, textvariable=self.snake_color_var,
                                 values=["🟢 Зелёный", "🔵 Синий", "🔴 Красный",
                                         "🟣 Фиолет.", "🟠 Оранж."],
                                 state="readonly", width=10)
        snake_menu.pack(side=tk.RIGHT, padx=5)
        snake_menu.bind("<<ComboboxSelected>>", lambda e: self.change_snake_color())

        bg_row = tk.Frame(right_panel)
        bg_row.pack(fill=tk.X, pady=2)
        tk.Label(bg_row, text="Фон:", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)

        self.bg_theme_var = tk.StringVar(value="🌙 Тёмный")
        bg_menu = ttk.Combobox(bg_row, textvariable=self.bg_theme_var,
                              values=["🌙 Тёмный", "☀️ Светлый", "🔵 Синий",
                                      "🟢 Зелёный", "⬜ Серый"],
                              state="readonly", width=10)
        bg_menu.pack(side=tk.RIGHT, padx=5)
        bg_menu.bind("<<ComboboxSelected>>", lambda e: self.change_bg_theme())

        ttk.Separator(right_panel, orient='horizontal').pack(fill=tk.X, pady=5)

        # === Управление ===
        tk.Label(right_panel, text="🎮 Управление",
                 font=("Arial", 11, "bold")).pack(pady=3)

        controls_label = tk.Label(right_panel,
                                  text="⬆️⬇️⬅️➡️ движение\nSpace - пауза",
                                  font=("Arial", 9), justify=tk.CENTER)
        controls_label.pack()

        ttk.Separator(right_panel, orient='horizontal').pack(fill=tk.X, pady=5)

        # === Кнопки ===
        btn_frame = tk.Frame(right_panel)
        btn_frame.pack(fill=tk.X, pady=5)

        self.theme_btn = tk.Button(btn_frame, text="🌙",
                                  command=self.toggle_theme, width=10)
        self.theme_btn.pack(side=tk.LEFT, padx=2)

        self.new_game_btn = tk.Button(btn_frame, text="🔄",
                                     command=self.new_game, width=10)
        self.new_game_btn.pack(side=tk.RIGHT, padx=2)

        # === Игровое поле ===
        self.canvas = tk.Canvas(left_panel, width=WIDTH, height=HEIGHT,
                                highlightthickness=2, highlightbackground="gray")
        self.canvas.pack()

        # Привязка клавиш
        self.root.bind("<KeyPress>", self.on_key_press)

        # Фокус на окне
        self.canvas.focus_set()
        self.canvas.bind("<Button-1>", lambda e: self.canvas.focus_set())

    def apply_theme(self):
        """Применение текущей темы"""
        if self.current_theme == "dark":
            bg_color = "#1e1e2e"
            fg_color = "#cdd6f4"
            widget_bg = "#313244"
            self.theme_btn.configure(text="☀️ Светлая тема", bg="#313244", fg="#cdd6f4")
            self.new_game_btn.configure(bg="#313244", fg="#cdd6f4")
            self.canvas.configure(bg="#181825")
        else:
            bg_color = "#f5f5f5"
            fg_color = "#2e2e2e"
            widget_bg = "#e0e0e0"
            self.theme_btn.configure(text="🌙 Тёмная тема", bg="#e0e0e0", fg="#2e2e2e")
            self.new_game_btn.configure(bg="#e0e0e0", fg="#2e2e2e")
            self.canvas.configure(bg="#ffffff")

        self.root.configure(bg=bg_color)

        # Обновление цветов всех виджетов на правой панели
        for widget in [self.root] + list(self.root.winfo_children()):
            try:
                widget.configure(bg=bg_color, fg=fg_color)
            except:
                pass

        # Перерисовка поля
        if hasattr(self, 'snake') and self.snake:
            self.draw_game()

    def toggle_theme(self):
        """Переключение темы"""
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme()

    def change_difficulty(self):
        """Изменение уровня сложности"""
        self.difficulty = self.difficulty_var.get()
        self.high_score_label.config(text=f"🏆 Рекорд: {self.high_scores[self.difficulty]}")
        if self.game_running:
            # Перезапуск игры с новой сложностью
            self.new_game()

    def change_wall_mode(self):
        """Изменение режима стен"""
        self.wall_mode = self.wall_var.get()

    def change_snake_color(self):
        """Изменение цвета змейки"""
        color_map = {
            "🟢 Зелёный": "green",
            "🔵 Синий": "blue",
            "🔴 Красный": "red",
            "🟣 Фиолет.": "purple",
            "🟠 Оранж.": "orange"
        }
        self.snake_color = color_map.get(self.snake_color_var.get(), "green")
        if hasattr(self, 'snake') and self.snake:
            self.draw_game()

    def change_bg_theme(self):
        """Изменение цвета фона"""
        theme_map = {
            "🌙 Тёмный": "dark",
            "☀️ Светлый": "light",
            "🔵 Синий": "blue",
            "🟢 Зелёный": "green",
            "⬜ Серый": "gray"
        }
        self.bg_theme = theme_map.get(self.bg_theme_var.get(), "dark")
        bg_colors = self.bg_themes[self.bg_theme]
        self.canvas.configure(bg=bg_colors["bg"])
        if hasattr(self, 'snake') and self.snake:
            self.draw_game()

    def new_game(self):
        """Начать новую игру"""
        # Остановка текущей игры
        if self.after_id:
            self.root.after_cancel(self.after_id)

        # Инициализация змейки
        self.snake = [
            [GRID_WIDTH // 2, GRID_HEIGHT // 2],
            [GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2],
            [GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2]
        ]
        self.direction = "Right"
        self.next_direction = "Right"
        self.score = 0

        # Обновление рекорда на экране
        self.high_score_label.config(text=f"🏆 Рекорд: {self.high_scores[self.difficulty]}")

        # Генерация еды
        self.generate_food()

        # Флаг игры
        self.game_running = True

        # Обновление счёта
        self.update_score()

        # Отрисовка
        self.draw_game()

        # Запуск игрового цикла
        self.game_loop()

    def generate_food(self):
        """Генерация еды в случайной позиции"""
        while True:
            food_x = random.randint(0, GRID_WIDTH - 1)
            food_y = random.randint(0, GRID_HEIGHT - 1)
            if [food_x, food_y] not in self.snake:
                self.food = [food_x, food_y]
                break

    def update_score(self):
        """Обновление счёта на экране"""
        self.score_label.config(text=str(self.score))

    def draw_game(self):
        """Отрисовка игрового поля"""
        if not hasattr(self, 'snake') or not self.snake:
            return

        self.canvas.delete("all")

        if self.paused:
            self.draw_pause_overlay()
            return

        # Определение цветов на основе настроек
        snake_color = self.snake_colors[self.snake_color]["body"]
        snake_head_color = self.snake_colors[self.snake_color]["head"]
        bg_colors = self.bg_themes[self.bg_theme]
        grid_color = bg_colors["grid"]
        food_color = "#f38ba8"

        # Отрисовка сетки
        for x in range(0, WIDTH, CELL_SIZE):
            self.canvas.create_line(x, 0, x, HEIGHT, fill=grid_color, width=1)
        for y in range(0, HEIGHT, CELL_SIZE):
            self.canvas.create_line(0, y, WIDTH, y, fill=grid_color, width=1)

        # Отрисовка змейки
        for i, segment in enumerate(self.snake):
            x1 = segment[0] * CELL_SIZE
            y1 = segment[1] * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE

            if i == 0:
                # Голова с градиентом
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=snake_head_color, outline="")
                # Рисуем глаза
                eye_size = CELL_SIZE // 5
                if self.direction == "Right":
                    self.canvas.create_oval(x2 - eye_size * 2, y1 + eye_size, x2 - eye_size, y1 + eye_size * 2,
                                            fill="white")
                    self.canvas.create_oval(x2 - eye_size * 2, y2 - eye_size * 2, x2 - eye_size, y2 - eye_size,
                                            fill="white")
                    self.canvas.create_oval(x2 - eye_size * 1.5, y1 + eye_size * 1.2, x2 - eye_size * 0.7,
                                            y1 + eye_size * 1.8, fill="black")
                    self.canvas.create_oval(x2 - eye_size * 1.5, y2 - eye_size * 1.8, x2 - eye_size * 0.7,
                                            y2 - eye_size * 1.2, fill="black")
                elif self.direction == "Left":
                    self.canvas.create_oval(x1 + eye_size, y1 + eye_size, x1 + eye_size * 2, y1 + eye_size * 2,
                                            fill="white")
                    self.canvas.create_oval(x1 + eye_size, y2 - eye_size * 2, x1 + eye_size * 2, y2 - eye_size,
                                            fill="white")
                    self.canvas.create_oval(x1 + eye_size * 1.2, y1 + eye_size * 1.2, x1 + eye_size * 1.8,
                                            y1 + eye_size * 1.8, fill="black")
                    self.canvas.create_oval(x1 + eye_size * 1.2, y2 - eye_size * 1.8, x1 + eye_size * 1.8,
                                            y2 - eye_size * 1.2, fill="black")
                elif self.direction == "Up":
                    self.canvas.create_oval(x1 + eye_size, y1 + eye_size, x1 + eye_size * 2, y1 + eye_size * 2,
                                            fill="white")
                    self.canvas.create_oval(x2 - eye_size * 2, y1 + eye_size, x2 - eye_size, y1 + eye_size * 2,
                                            fill="white")
                    self.canvas.create_oval(x1 + eye_size * 1.2, y1 + eye_size * 1.2, x1 + eye_size * 1.8,
                                            y1 + eye_size * 1.8, fill="black")
                    self.canvas.create_oval(x2 - eye_size * 1.8, y1 + eye_size * 1.2, x2 - eye_size * 1.2,
                                            y1 + eye_size * 1.8, fill="black")
                else:
                    self.canvas.create_oval(x1 + eye_size, y2 - eye_size * 2, x1 + eye_size * 2, y2 - eye_size,
                                            fill="white")
                    self.canvas.create_oval(x2 - eye_size * 2, y2 - eye_size * 2, x2 - eye_size, y2 - eye_size,
                                            fill="white")
                    self.canvas.create_oval(x1 + eye_size * 1.2, y2 - eye_size * 1.8, x1 + eye_size * 1.8,
                                            y2 - eye_size * 1.2, fill="black")
                    self.canvas.create_oval(x2 - eye_size * 1.8, y2 - eye_size * 1.2, x2 - eye_size * 1.2,
                                            y2 - eye_size * 1.2, fill="black")
            else:
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=snake_color, outline="")

        # Отрисовка еды с анимацией
        fx = self.food[0] * CELL_SIZE
        fy = self.food[1] * CELL_SIZE
        self.canvas.create_oval(fx + 2, fy + 2, fx + CELL_SIZE - 2, fy + CELL_SIZE - 2,
                                fill=food_color, outline="")
        self.canvas.create_oval(fx + 5, fy + 5, fx + CELL_SIZE - 5, fy + CELL_SIZE - 5,
                                fill="#ffb3ba", outline="")

        # Звёздочка на еде
        center_x = fx + CELL_SIZE // 2
        center_y = fy + CELL_SIZE // 2
        self.canvas.create_text(center_x, center_y, text="★", fill="yellow",
                                font=("Arial", 12), tags="star")

    def draw_pause_overlay(self):
        """Отрисовка оверлея паузы"""
        bg_colors = self.bg_themes[self.bg_theme]
        overlay_color = bg_colors["bg"]
        text_color = bg_colors["text"]

        # Рисуем затемнённый фон
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=overlay_color, stipple="gray50")
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 20,
                                text="⏸ ПАУЗА", font=("Arial", 36, "bold"),
                                fill=text_color)
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 30,
                                text="Нажмите Space для продолжения",
                                font=("Arial", 14),
                                fill=text_color)

    def handle_wall_collision(self, head):
        """Обработка столкновения со стенами"""
        if self.wall_mode == "wrap":
            # Телепортация на противоположную сторону
            if head[0] < 0:
                head[0] = GRID_WIDTH - 1
            elif head[0] >= GRID_WIDTH:
                head[0] = 0
            if head[1] < 0:
                head[1] = GRID_HEIGHT - 1
            elif head[1] >= GRID_HEIGHT:
                head[1] = 0
            return False  # Нет смерти
        else:
            # Смерть при столкновении
            return (head[0] < 0 or head[0] >= GRID_WIDTH or
                    head[1] < 0 or head[1] >= GRID_HEIGHT)

    def move_snake(self):
        """Движение змейки"""
        self.direction = self.next_direction

        # Новая голова
        head = self.snake[0].copy()
        if self.direction == "Up":
            head[1] -= 1
        elif self.direction == "Down":
            head[1] += 1
        elif self.direction == "Left":
            head[0] -= 1
        elif self.direction == "Right":
            head[0] += 1

        # Проверка столкновения со стенами
        if self.handle_wall_collision(head):
            return "wall_death"

        # Проверка столкновения с едой
        if head == self.food:
            self.score += 10
            self.update_score()
            self.snake.insert(0, head)
            self.generate_food()

            # Проверка рекорда
            if self.score > self.high_scores[self.difficulty]:
                self.high_score_label.config(text=f"🏆 Рекорд: {self.score}")
            return "ate"
        else:
            self.snake.insert(0, head)
            self.snake.pop()

            # Проверка столкновения с собой
            if self.snake[0] in self.snake[1:]:
                return "self_death"
            return "ok"

    def game_loop(self):
        """Основной игровой цикл"""
        if not self.game_running:
            return

        if self.paused:
            self.after_id = self.root.after(100, self.game_loop)
            return

        result = self.move_snake()

        if result in ["wall_death", "self_death"]:
            self.game_over()
            return

        self.draw_game()

        # Задержка в зависимости от сложности
        delay = self.difficulty_settings[self.difficulty]
        self.after_id = self.root.after(delay, self.game_loop)

    def game_over(self):
        """Завершение игры"""
        self.game_running = False

        # Проверка рекорда
        is_record = self.update_high_score()

        message = f"🐍 Ваш счёт: {self.score}\n"
        if is_record:
            message += "🎉 НОВЫЙ РЕКОРД! 🎉\n"

        result = messagebox.askyesno(
            "Игра окончена!",
            f"{message}\nХотите сыграть ещё раз?",
            parent=self.root
        )

        if result:
            self.new_game()
        else:
            bg_colors = self.bg_themes[self.bg_theme]
            fg_color = bg_colors["text"]
            self.canvas.delete("all")
            self.canvas.create_text(WIDTH // 2, HEIGHT // 2,
                                    text=f"ИГРА ОКОНЧЕНА\nСчёт: {self.score}",
                                    font=("Arial", 24, "bold"),
                                    fill=fg_color,
                                    justify=tk.CENTER)

    def on_key_press(self, event):
        """Обработка нажатия клавиш"""
        if not self.game_running:
            return

        key = event.keysym

        if key == "space":
            self.paused = not self.paused
            self.draw_game()
            return

        if self.paused:
            return

        if key == "Up" and self.direction != "Down":
            self.next_direction = "Up"
        elif key == "Down" and self.direction != "Up":
            self.next_direction = "Down"
        elif key == "Left" and self.direction != "Right":
            self.next_direction = "Left"
        elif key == "Right" and self.direction != "Left":
            self.next_direction = "Right"


if __name__ == "__main__":
    root = tk.Tk()
    game = SnakeGamePro(root)
    root.mainloop()