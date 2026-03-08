import tkinter as tk
from tkinter import messagebox
import ctypes
from ctypes import wintypes

try:
    import winsound
except ImportError:
    winsound = None


BOARD_SIZE = 15
CELL_SIZE = 32
PADDING = 30
STONE_RADIUS = 12
OUTER_PAD = 8
HEADER_PAD_X = 10
HEADER_PAD_Y = 5
CARD_PAD = 8
INFO_PAD_X = 8
INFO_PAD_Y = 6
BUTTON_PAD_X = 5
BUTTON_PAD_Y = 3
BOARD_COLOR = "#d9a85f"
LINE_COLOR = "#2f3b20"
BLACK_STONE = "#1c1f1a"
WHITE_STONE = "#d7e3b5"
HIGHLIGHT_COLOR = "#ff6b35"
APP_BG = "#a9c47f"
PANEL_BG = "#d7e3b5"
CARD_BG = "#87986a"
TITLE_COLOR = "#24301b"
TEXT_COLOR = "#24301b"
BUTTON_BG = "#c7d36f"
BUTTON_ACTIVE_BG = "#f2a65a"
MODE_BG = "#d7e3b5"
STAR_COLOR = "#24301b"
BORDER_COLOR = "#24301b"
BOARD_INNER_COLOR = "#b9c98b"
PIXEL_FONT = "Consolas"
PVP_MODE = "pvp"
PVE_MODE = "pve"
EASY_LEVEL = "easy"
NORMAL_LEVEL = "normal"
HARD_LEVEL = "hard"


class GomokuGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("五子棋大挑戰")
        self.root.resizable(False, False)
        self.root.configure(bg=APP_BG)

        self.outer_frame = tk.Frame(root, bg=APP_BG)
        self.outer_frame.pack(padx=OUTER_PAD, pady=OUTER_PAD)

        self.header_frame = tk.Frame(
            self.outer_frame,
            bg=PANEL_BG,
            padx=HEADER_PAD_X,
            pady=HEADER_PAD_Y,
            highlightbackground=BORDER_COLOR,
            highlightthickness=3,
            bd=0,
        )
        self.header_frame.pack(fill=tk.X, pady=(0, 6))

        self.title_label = tk.Label(
            self.header_frame,
            text="五子棋大挑戰",
            font=(PIXEL_FONT, 16, "bold"),
            bg=PANEL_BG,
            fg=TITLE_COLOR,
        )
        self.title_label.pack()

        self.subtitle_label = tk.Label(
            self.header_frame,
            text="2P MODE / VS CPU",
            font=(PIXEL_FONT, 9, "bold"),
            bg=PANEL_BG,
            fg=TEXT_COLOR,
        )
        self.subtitle_label.pack_forget()

        self.board_shell = tk.Frame(
            self.outer_frame,
            bg=CARD_BG,
            padx=CARD_PAD,
            pady=CARD_PAD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=3,
            bd=0,
        )
        self.board_shell.pack()

        canvas_size = PADDING * 2 + CELL_SIZE * (BOARD_SIZE - 1)
        self.canvas = tk.Canvas(
            self.board_shell,
            width=canvas_size,
            height=canvas_size,
            bg=BOARD_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()

        self.info_var = tk.StringVar(value="你是黑子，請先下棋！")
        self.info_panel = tk.Frame(
            self.outer_frame,
            bg=MODE_BG,
            padx=INFO_PAD_X,
            pady=INFO_PAD_Y,
            highlightbackground=BORDER_COLOR,
            highlightthickness=3,
            bd=0,
        )
        self.info_panel.pack(fill=tk.X, pady=(6, 6))

        self.info_label = tk.Label(
            self.info_panel,
            textvariable=self.info_var,
            font=(PIXEL_FONT, 11, "bold"),
            bg=MODE_BG,
            fg=TEXT_COLOR,
        )
        self.info_label.pack()

        self.button_frame = tk.Frame(self.outer_frame, bg=APP_BG)
        self.button_frame.pack(pady=(0, 5))

        self.restart_button = tk.Button(
            self.button_frame,
            text="重新開始",
            font=(PIXEL_FONT, 10, "bold"),
            command=self.confirm_reset_game,
            width=9,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.restart_button.pack(side=tk.LEFT, padx=4)

        self.pve_button = tk.Button(
            self.button_frame,
            text="人機對戰",
            font=(PIXEL_FONT, 10, "bold"),
            command=lambda: self.set_game_mode(PVE_MODE),
            width=9,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.pve_button.pack(side=tk.LEFT, padx=4)

        self.pvp_button = tk.Button(
            self.button_frame,
            text="雙人對戰",
            font=(PIXEL_FONT, 10, "bold"),
            command=lambda: self.set_game_mode(PVP_MODE),
            width=9,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.pvp_button.pack(side=tk.LEFT, padx=4)

        self.undo_button = tk.Button(
            self.button_frame,
            text="悔棋",
            font=(PIXEL_FONT, 10, "bold"),
            command=self.undo_move,
            width=9,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.undo_button.pack(side=tk.LEFT, padx=4)

        self.redo_button = tk.Button(
            self.button_frame,
            text="重做",
            font=(PIXEL_FONT, 10, "bold"),
            command=self.redo_move,
            width=9,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.redo_button.pack(side=tk.LEFT, padx=4)

        self.sound_button = tk.Button(
            self.button_frame,
            text="音效開",
            font=(PIXEL_FONT, 10, "bold"),
            command=self.toggle_sound,
            width=9,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.sound_button.pack(side=tk.LEFT, padx=4)

        self.rule_button = tk.Button(
            self.button_frame,
            text="遊戲說明",
            font=(PIXEL_FONT, 10, "bold"),
            command=self.show_rules,
            width=9,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.rule_button.pack(side=tk.LEFT, padx=4)

        self.footer_frame = tk.Frame(self.outer_frame, bg=APP_BG)
        self.footer_frame.pack(fill=tk.X)

        self.difficulty_frame = tk.Frame(self.footer_frame, bg=APP_BG)
        self.difficulty_frame.pack(side=tk.LEFT, padx=(10, 0))

        self.difficulty_title = tk.Label(
            self.difficulty_frame,
            text="CPU LEVEL",
            font=(PIXEL_FONT, 9, "bold"),
            bg=APP_BG,
            fg=TITLE_COLOR,
        )
        self.difficulty_title.pack(side=tk.LEFT, padx=(0, 8))

        self.easy_button = tk.Button(
            self.difficulty_frame,
            text="EASY",
            font=(PIXEL_FONT, 9, "bold"),
            command=lambda: self.set_difficulty(EASY_LEVEL),
            width=7,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.easy_button.pack(side=tk.LEFT, padx=3)

        self.normal_button = tk.Button(
            self.difficulty_frame,
            text="NORMAL",
            font=(PIXEL_FONT, 9, "bold"),
            command=lambda: self.set_difficulty(NORMAL_LEVEL),
            width=8,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.normal_button.pack(side=tk.LEFT, padx=3)

        self.hard_button = tk.Button(
            self.difficulty_frame,
            text="HARD",
            font=(PIXEL_FONT, 9, "bold"),
            command=lambda: self.set_difficulty(HARD_LEVEL),
            width=7,
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=TEXT_COLOR,
            relief=tk.RAISED,
            bd=3,
            padx=BUTTON_PAD_X,
            pady=BUTTON_PAD_Y,
            cursor="hand2",
        )
        self.hard_button.pack(side=tk.LEFT, padx=3)

        self.mode_var = tk.StringVar(value="目前模式：人機對戰")

        self.mode_label = tk.Label(
            self.footer_frame,
            textvariable=self.mode_var,
            font=(PIXEL_FONT, 9, "bold"),
            bg=APP_BG,
            fg=TITLE_COLOR,
        )
        self.mode_label.pack(side=tk.LEFT)

        self.tip_label = tk.Label(
            self.footer_frame,
            text="TIP: 先擋四連, 再找連三",
            font=(PIXEL_FONT, 9, "bold"),
            bg=APP_BG,
            fg=TEXT_COLOR,
        )
        self.tip_label.pack(side=tk.RIGHT)

        self.canvas.bind("<Button-1>", self.handle_click)

        self.board = []
        self.current_player = 1
        self.game_over = False
        self.last_move = None
        self.ai_thinking = False
        self.ai_after_id = None
        self.game_mode = PVE_MODE
        self.difficulty = NORMAL_LEVEL
        self.move_history = []
        self.redo_history = []
        self.winning_line = None
        self.sound_enabled = True

        self.reset_game()
        self.center_window()

    def center_window(self) -> None:
        self.root.update_idletasks()
        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()

        if self.root.tk.call("tk", "windowingsystem") == "win32":
            rect = wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0)
            work_width = rect.right - rect.left
            work_height = rect.bottom - rect.top
            pos_x = rect.left + (work_width - window_width) // 2
            pos_y = rect.top + (work_height - window_height) // 2
        else:
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            pos_x = (screen_width - window_width) // 2
            pos_y = (screen_height - window_height) // 2

        self.root.geometry(f"{window_width}x{window_height}+{pos_x}+{pos_y}")

    def confirm_reset_game(self) -> None:
        should_reset = messagebox.askyesno("重新開始", "確定要重新開始這一局嗎？")
        if should_reset:
            self.reset_game()

    def reset_game(self) -> None:
        self.board = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.current_player = 1
        self.game_over = False
        self.last_move = None
        self.ai_thinking = False
        if self.ai_after_id is not None:
            self.root.after_cancel(self.ai_after_id)
            self.ai_after_id = None
        self.move_history = []
        self.redo_history = []
        self.winning_line = None
        self.info_var.set(self.get_start_message())
        self.update_mode_label()
        self.update_action_buttons()
        self.update_sound_button()
        self.draw_board()

    def set_game_mode(self, mode: str) -> None:
        self.game_mode = mode
        self.reset_game()

    def set_difficulty(self, difficulty: str) -> None:
        self.difficulty = difficulty
        self.update_difficulty_buttons()
        if self.game_mode == PVE_MODE:
            difficulty_text = self.get_difficulty_text()
            description = self.get_difficulty_description(difficulty)
            self.info_var.set(f"CPU 難度已切換為 {difficulty_text}。{description}")

    def toggle_sound(self) -> None:
        self.sound_enabled = not self.sound_enabled
        self.update_sound_button()
        self.info_var.set("已開啟音效。" if self.sound_enabled else "已靜音。")

    def update_mode_label(self) -> None:
        mode_text = "VS CPU" if self.game_mode == PVE_MODE else "2P MODE"
        self.mode_var.set(f"MODE: {mode_text}")
        self.update_mode_buttons()
        self.update_difficulty_buttons()

    def update_mode_buttons(self) -> None:
        self.set_button_style(self.pve_button, self.game_mode == PVE_MODE)
        self.set_button_style(self.pvp_button, self.game_mode == PVP_MODE)
        state = tk.DISABLED if self.is_game_started() else tk.NORMAL
        self.pve_button.configure(state=state)
        self.pvp_button.configure(state=state)

    def update_difficulty_buttons(self) -> None:
        self.set_button_style(self.easy_button, self.difficulty == EASY_LEVEL)
        self.set_button_style(self.normal_button, self.difficulty == NORMAL_LEVEL)
        self.set_button_style(self.hard_button, self.difficulty == HARD_LEVEL)

        state = tk.NORMAL if self.game_mode == PVE_MODE and not self.is_game_started() else tk.DISABLED
        for button in (self.easy_button, self.normal_button, self.hard_button):
            button.configure(state=state)

    def update_action_buttons(self) -> None:
        restart_state = tk.NORMAL if self.is_game_started() else tk.DISABLED
        undo_state = tk.NORMAL if self.can_undo() else tk.DISABLED
        redo_state = tk.NORMAL if self.can_redo() else tk.DISABLED
        self.restart_button.configure(state=restart_state)
        self.undo_button.configure(state=undo_state)
        self.redo_button.configure(state=redo_state)

    def update_sound_button(self) -> None:
        self.sound_button.configure(text="音效開" if self.sound_enabled else "靜音中")

    def is_game_started(self) -> bool:
        return bool(self.move_history)

    def can_undo(self) -> bool:
        return bool(self.move_history)

    def can_redo(self) -> bool:
        return bool(self.redo_history)

    def set_button_style(self, button: tk.Button, active: bool) -> None:
        if active:
            button.configure(bg=BUTTON_ACTIVE_BG, activebackground=BUTTON_ACTIVE_BG, relief=tk.SUNKEN)
        else:
            button.configure(bg=BUTTON_BG, activebackground=BUTTON_ACTIVE_BG, relief=tk.RAISED)

    def get_difficulty_text(self) -> str:
        mapping = {
            EASY_LEVEL: "EASY",
            NORMAL_LEVEL: "NORMAL",
            HARD_LEVEL: "HARD",
        }
        return mapping[self.difficulty]

    def get_difficulty_description(self, difficulty: str | None = None) -> str:
        level = self.difficulty if difficulty is None else difficulty
        mapping = {
            EASY_LEVEL: "簡單：比較隨機，適合新手熟悉規則。",
            NORMAL_LEVEL: "普通：攻守平衡，推薦先玩這個。",
            HARD_LEVEL: "困難：更會封鎖與布局，挑戰性最高。",
        }
        return mapping[level]

    def get_start_message(self) -> str:
        if self.game_mode == PVE_MODE:
            return f"你是黑子，請先下棋！CPU: {self.get_difficulty_text()}"
        return "黑子先手，請點一下棋盤開始！"

    def show_rules(self) -> None:
        extra_rule = "5. 人機模式中，你是黑子，電腦是白子。"
        difficulty_text = (
            "\n\n難度說明\n"
            "EASY：比較隨機，適合新手。\n"
            "NORMAL：攻守平衡，推薦先玩這個。\n"
            "HARD：更會封鎖與布局。"
        )
        beginner_tip_text = (
            "\n\n新手提示\n"
            "- 先擋住對手快要連成五子的地方。\n"
            "- 優先下在已有棋子附近，比較容易連線。\n"
            "- 盡量做出兩個威脅點，會更容易贏。"
        )
        messagebox.showinfo(
            "遊戲說明",
            "1. 黑子先下，白子後下。\n"
            "2. 點棋盤交叉點放棋子。\n"
            "3. 先連成五顆棋子的人獲勝。\n"
            "4. 如果棋盤下滿還沒有人連成五子，就是平手。\n"
            f"{extra_rule}{difficulty_text}{beginner_tip_text}",
        )

    def draw_board(self) -> None:
        self.canvas.delete("all")
        board_edge = PADDING * 2 + CELL_SIZE * (BOARD_SIZE - 1)
        self.canvas.create_rectangle(0, 0, board_edge, board_edge, fill=BOARD_COLOR, outline=BOARD_COLOR)
        self.canvas.create_rectangle(8, 8, board_edge - 8, board_edge - 8, fill=BOARD_INNER_COLOR, outline=BORDER_COLOR, width=3)

        for index in range(BOARD_SIZE):
            pos = PADDING + index * CELL_SIZE
            self.canvas.create_line(PADDING, pos, PADDING + CELL_SIZE * (BOARD_SIZE - 1), pos, fill=LINE_COLOR, width=1)
            self.canvas.create_line(pos, PADDING, pos, PADDING + CELL_SIZE * (BOARD_SIZE - 1), fill=LINE_COLOR, width=1)

        self.draw_star_points()

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if self.board[row][col] != 0:
                    self.draw_stone(row, col, self.board[row][col])

        if self.last_move is not None:
            self.draw_last_move_marker(*self.last_move)

        if self.winning_line is not None:
            self.draw_winning_line()

    def draw_stone(self, row: int, col: int, player: int) -> None:
        x, y = self.grid_to_pixel(row, col)
        color = BLACK_STONE if player == 1 else WHITE_STONE
        self.canvas.create_rectangle(
            x - STONE_RADIUS + 2,
            y - STONE_RADIUS + 2,
            x + STONE_RADIUS + 2,
            y + STONE_RADIUS + 2,
            fill=BORDER_COLOR,
            outline="",
        )
        self.canvas.create_rectangle(
            x - STONE_RADIUS,
            y - STONE_RADIUS,
            x + STONE_RADIUS,
            y + STONE_RADIUS,
            fill=color,
            outline=BORDER_COLOR,
            width=2,
        )

        if player == 2:
            self.canvas.create_rectangle(
                x - 6,
                y - 6,
                x - 2,
                y - 2,
                fill="#f5f7ec",
                outline="",
            )

    def draw_star_points(self) -> None:
        star_indices = [3, 7, 11]
        for row in star_indices:
            for col in star_indices:
                x, y = self.grid_to_pixel(row, col)
                self.canvas.create_rectangle(
                    x - 3,
                    y - 3,
                    x + 3,
                    y + 3,
                    fill=STAR_COLOR,
                    outline="",
                )

    def draw_last_move_marker(self, row: int, col: int) -> None:
        x, y = self.grid_to_pixel(row, col)
        size = 5
        self.canvas.create_rectangle(
            x - size,
            y - size,
            x + size,
            y + size,
            outline=HIGHLIGHT_COLOR,
            width=2,
        )

    def draw_winning_line(self) -> None:
        if self.winning_line is None:
            return
        start, end = self.winning_line
        x1, y1 = self.grid_to_pixel(*start)
        x2, y2 = self.grid_to_pixel(*end)
        self.canvas.create_line(x1, y1, x2, y2, fill=BORDER_COLOR, width=7)
        self.canvas.create_line(x1, y1, x2, y2, fill=HIGHLIGHT_COLOR, width=4)

    def grid_to_pixel(self, row: int, col: int) -> tuple[int, int]:
        return PADDING + col * CELL_SIZE, PADDING + row * CELL_SIZE

    def pixel_to_grid(self, x: int, y: int) -> tuple[int, int] | None:
        col = round((x - PADDING) / CELL_SIZE)
        row = round((y - PADDING) / CELL_SIZE)

        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return None

        px, py = self.grid_to_pixel(row, col)
        if abs(px - x) > CELL_SIZE // 2 or abs(py - y) > CELL_SIZE // 2:
            return None
        return row, col

    def handle_click(self, event: tk.Event) -> None:
        if self.game_over or self.ai_thinking:
            return

        if self.game_mode == PVE_MODE and self.current_player != 1:
            return

        position = self.pixel_to_grid(event.x, event.y)
        if position is None:
            self.info_var.set("請點在棋盤交叉點附近喔！")
            return

        row, col = position
        if self.board[row][col] != 0:
            self.info_var.set("這裡已經有棋子了，換個位置吧！")
            return

        self.make_move(row, col, self.current_player)
        self.finish_turn(row, col)

    def make_move(self, row: int, col: int, player: int, clear_redo: bool = True) -> None:
        if clear_redo:
            self.redo_history.clear()
        self.board[row][col] = player
        self.move_history.append((row, col, player))
        self.last_move = (row, col)
        self.update_mode_label()
        self.update_action_buttons()
        self.draw_board()
        self.play_move_sound(player)

    def undo_move(self) -> None:
        if not self.move_history:
            self.info_var.set("目前沒有可以悔棋的步數。")
            return

        if self.ai_after_id is not None:
            self.root.after_cancel(self.ai_after_id)
            self.ai_after_id = None

        self.ai_thinking = False
        self.game_over = False
        self.winning_line = None

        undo_count = 1
        if self.game_mode == PVE_MODE and not self.waiting_for_ai_move():
            last_player = self.move_history[-1][2]
            if last_player == 2 and len(self.move_history) >= 2:
                undo_count = 2

        undone_moves = []
        for _ in range(min(undo_count, len(self.move_history))):
            move = self.remove_last_move()
            if move is not None:
                undone_moves.append(move)

        if undone_moves:
            undone_moves.reverse()
            self.redo_history.append(undone_moves)

        if self.game_mode == PVE_MODE:
            self.current_player = 1
            self.info_var.set("已悔棋，輪到你下棋。")
        else:
            if self.move_history:
                last_player = self.move_history[-1][2]
                self.current_player = 2 if last_player == 1 else 1
            else:
                self.current_player = 1
            self.info_var.set(self.get_turn_message() if self.move_history else self.get_start_message())

        self.update_mode_label()
        self.update_action_buttons()
        self.draw_board()

    def redo_move(self) -> None:
        if not self.redo_history:
            self.info_var.set("目前沒有可以重做的步數。")
            return

        if self.ai_after_id is not None:
            self.root.after_cancel(self.ai_after_id)
            self.ai_after_id = None

        self.ai_thinking = False
        self.game_over = False
        self.winning_line = None

        redo_moves = self.redo_history.pop()
        for row, col, player in redo_moves:
            self.make_move(row, col, player, clear_redo=False)

        trigger_ai = self.game_mode == PVE_MODE and len(redo_moves) == 1 and redo_moves[-1][2] == 1
        self.refresh_state_after_history(trigger_ai=trigger_ai)
        self.update_mode_label()
        self.update_action_buttons()
        if not self.game_over:
            self.info_var.set("已重新做一步。" if self.current_player == 1 else self.get_turn_message())
            if trigger_ai:
                self.info_var.set("電腦思考中...")

    def remove_last_move(self) -> tuple[int, int, int] | None:
        if not self.move_history:
            return None
        row, col, _player = self.move_history.pop()
        self.board[row][col] = 0
        if self.move_history:
            last_row, last_col, _ = self.move_history[-1]
            self.last_move = (last_row, last_col)
        else:
            self.last_move = None
        return row, col, _player

    def refresh_state_after_history(self, trigger_ai: bool = False) -> None:
        if not self.move_history:
            self.current_player = 1
            self.game_over = False
            self.winning_line = None
            self.info_var.set(self.get_start_message())
            self.update_mode_label()
            self.update_action_buttons()
            self.draw_board()
            return

        last_row, last_col, last_player = self.move_history[-1]
        winning_line = self.get_winning_line(last_row, last_col)
        if winning_line is not None:
            self.winning_line = winning_line
            self.game_over = True
            self.current_player = last_player
            self.info_var.set(self.get_win_message(last_player))
            self.update_mode_label()
            self.update_action_buttons()
            self.draw_board()
            return

        self.winning_line = None
        if self.is_board_full():
            self.game_over = True
            self.current_player = last_player
            self.info_var.set("平手！棋盤下滿了。")
            self.update_mode_label()
            self.update_action_buttons()
            self.draw_board()
            return

        self.game_over = False
        self.current_player = 2 if last_player == 1 else 1
        self.draw_board()

        if self.game_mode == PVE_MODE and self.current_player == 2 and trigger_ai:
            self.info_var.set("電腦思考中...")
            self.ai_thinking = True
            self.ai_after_id = self.root.after(300, self.trigger_ai_turn)
        else:
            self.ai_thinking = False
            self.info_var.set(self.get_turn_message())
        self.update_mode_label()
        self.update_action_buttons()

    def waiting_for_ai_move(self) -> bool:
        return self.game_mode == PVE_MODE and self.ai_thinking and self.current_player == 2

    def finish_turn(self, row: int, col: int) -> None:
        winning_line = self.get_winning_line(row, col)
        if winning_line is not None:
            self.winning_line = winning_line
            self.handle_win(self.board[row][col])
            return

        if self.is_board_full():
            self.game_over = True
            self.info_var.set("平手！棋盤下滿了。")
            self.play_result_sound("draw")
            messagebox.showinfo("比賽結果", "平手！這一局沒有分出勝負。")
            return

        self.switch_player()

        if self.game_mode == PVE_MODE and self.current_player == 2:
            self.info_var.set("電腦思考中...")
            self.ai_thinking = True
            self.ai_after_id = self.root.after(300, self.trigger_ai_turn)
        else:
            self.info_var.set(self.get_turn_message())

    def switch_player(self) -> None:
        self.current_player = 2 if self.current_player == 1 else 1

    def get_turn_message(self) -> str:
        if self.game_mode == PVE_MODE:
            return "輪到你下棋。" if self.current_player == 1 else "電腦思考中..."
        return "輪到黑子下棋。" if self.current_player == 1 else "輪到白子下棋。"

    def get_win_message(self, winner: int) -> str:
        if self.game_mode == PVE_MODE:
            return "你贏了！按重新開始可以再玩一局。" if winner == 1 else "電腦贏了！按重新開始可以再挑戰一次。"
        winner_name = "黑子" if winner == 1 else "白子"
        return f"{winner_name}獲勝！按重新開始可以再玩一局。"

    def handle_win(self, winner: int) -> None:
        self.game_over = True
        self.draw_board()

        if self.game_mode == PVE_MODE:
            title = "比賽結果"
            if winner == 1:
                self.info_var.set(self.get_win_message(winner))
                message = "恭喜！你連成五子，贏了！"
                self.play_result_sound("player_win")
            else:
                self.info_var.set(self.get_win_message(winner))
                message = "電腦連成五子，這局輸了，再挑戰一次吧！"
                self.play_result_sound("cpu_win")
        else:
            winner_name = "黑子" if winner == 1 else "白子"
            title = "比賽結果"
            self.info_var.set(self.get_win_message(winner))
            message = f"恭喜！{winner_name}連成五子，贏了！"
            self.play_result_sound("player_win" if winner == 1 else "cpu_win")

        messagebox.showinfo(title, message)

    def play_move_sound(self, player: int) -> None:
        if winsound is None or not self.sound_enabled:
            return

        frequency = 760 if player == 1 else 620
        duration = 45
        try:
            winsound.Beep(frequency, duration)
        except RuntimeError:
            pass

    def play_result_sound(self, result: str) -> None:
        if winsound is None or not self.sound_enabled:
            return

        patterns = {
            "player_win": [(880, 90), (1040, 120), (1310, 160)],
            "cpu_win": [(660, 110), (560, 130), (460, 170)],
            "draw": [(700, 80), (780, 80), (700, 100)],
        }

        try:
            for frequency, duration in patterns[result]:
                winsound.Beep(frequency, duration)
        except (RuntimeError, KeyError):
            pass

    def trigger_ai_turn(self) -> None:
        self.ai_after_id = None
        if self.game_over or self.current_player != 2:
            self.ai_thinking = False
            return

        move = self.get_ai_move()
        self.ai_thinking = False
        if move is None:
            return

        row, col = move
        self.make_move(row, col, 2)
        self.finish_turn(row, col)

    def get_ai_move(self) -> tuple[int, int] | None:
        if self.is_board_empty():
            center = BOARD_SIZE // 2
            return center, center

        candidates = self.get_candidate_moves()
        if not candidates:
            return None

        for row, col in candidates:
            if self.would_win(row, col, 2):
                return row, col

        if self.difficulty != EASY_LEVEL:
            for row, col in candidates:
                if self.would_win(row, col, 1):
                    return row, col

        if self.difficulty == EASY_LEVEL:
            ordered_moves = []
            for row, col in candidates:
                attack_score = self.score_position(row, col, 2)
                center_bonus = BOARD_SIZE - (abs(row - BOARD_SIZE // 2) + abs(col - BOARD_SIZE // 2))
                ordered_moves.append((attack_score + center_bonus, row, col))
            ordered_moves.sort(reverse=True)
            pick_index = 0 if len(ordered_moves) == 1 else min(2, len(ordered_moves) - 1)
            _, row, col = ordered_moves[pick_index]
            return row, col

        weights = self.get_difficulty_weights()
        best_move = None
        best_score = -1
        for row, col in candidates:
            attack_score = self.score_position(row, col, 2)
            defense_score = self.score_position(row, col, 1)
            center_bonus = BOARD_SIZE - (abs(row - BOARD_SIZE // 2) + abs(col - BOARD_SIZE // 2))
            score = (
                attack_score * weights["attack"]
                + defense_score * weights["defense"]
                + center_bonus * weights["center"]
            )
            if self.difficulty == HARD_LEVEL:
                score += self.score_future_pressure(row, col)
            if score > best_score:
                best_score = score
                best_move = (row, col)

        return best_move

    def get_difficulty_weights(self) -> dict[str, int]:
        if self.difficulty == HARD_LEVEL:
            return {"attack": 3, "defense": 2, "center": 2}
        return {"attack": 2, "defense": 1, "center": 1}

    def score_future_pressure(self, row: int, col: int) -> int:
        self.board[row][col] = 2
        follow_up = 0
        for next_row, next_col in self.get_candidate_moves():
            if self.board[next_row][next_col] != 0:
                continue
            follow_up = max(follow_up, self.score_position(next_row, next_col, 2))
        self.board[row][col] = 0
        return follow_up // 3

    def get_candidate_moves(self) -> list[tuple[int, int]]:
        candidates = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if self.board[row][col] == 0 and self.has_neighbor(row, col):
                    candidates.append((row, col))

        if candidates:
            return candidates

        return [
            (row, col)
            for row in range(BOARD_SIZE)
            for col in range(BOARD_SIZE)
            if self.board[row][col] == 0
        ]

    def has_neighbor(self, row: int, col: int, distance: int = 2) -> bool:
        for dr in range(-distance, distance + 1):
            for dc in range(-distance, distance + 1):
                if dr == 0 and dc == 0:
                    continue
                new_row = row + dr
                new_col = col + dc
                if 0 <= new_row < BOARD_SIZE and 0 <= new_col < BOARD_SIZE:
                    if self.board[new_row][new_col] != 0:
                        return True
        return False

    def score_position(self, row: int, col: int, player: int) -> int:
        self.board[row][col] = player
        total_score = 0
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

        for dr, dc in directions:
            forward_count, forward_open = self.scan_direction(row, col, dr, dc, player)
            backward_count, backward_open = self.scan_direction(row, col, -dr, -dc, player)
            stone_count = 1 + forward_count + backward_count
            open_ends = forward_open + backward_open
            total_score += self.line_score(stone_count, open_ends)

        self.board[row][col] = 0
        return total_score

    def scan_direction(self, row: int, col: int, dr: int, dc: int, player: int) -> tuple[int, int]:
        count = 0
        r = row + dr
        c = col + dc

        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
            count += 1
            r += dr
            c += dc

        is_open = 0
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == 0:
            is_open = 1

        return count, is_open

    def line_score(self, stone_count: int, open_ends: int) -> int:
        if stone_count >= 5:
            return 100000
        if stone_count == 4 and open_ends == 2:
            return 20000
        if stone_count == 4 and open_ends == 1:
            return 5000
        if stone_count == 3 and open_ends == 2:
            return 2000
        if stone_count == 3 and open_ends == 1:
            return 400
        if stone_count == 2 and open_ends == 2:
            return 200
        if stone_count == 2 and open_ends == 1:
            return 50
        if stone_count == 1 and open_ends == 2:
            return 10
        return 1

    def would_win(self, row: int, col: int, player: int) -> bool:
        self.board[row][col] = player
        won = self.check_win(row, col)
        self.board[row][col] = 0
        return won

    def get_winning_line(self, row: int, col: int) -> tuple[tuple[int, int], tuple[int, int]] | None:
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
        player = self.board[row][col]

        for dr, dc in directions:
            positions = [(row, col)]
            positions.extend(self.collect_positions(row, col, dr, dc, player))
            positions.extend(self.collect_positions(row, col, -dr, -dc, player))
            if len(positions) >= 5:
                positions.sort(key=lambda item: (item[0] * dr + item[1] * dc, item[0], item[1]))
                return positions[0], positions[-1]

        return None

    def collect_positions(self, row: int, col: int, dr: int, dc: int, player: int) -> list[tuple[int, int]]:
        positions = []
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
            positions.append((r, c))
            r += dr
            c += dc
        return positions

    def is_board_empty(self) -> bool:
        return all(cell == 0 for row in self.board for cell in row)

    def is_board_full(self) -> bool:
        return all(cell != 0 for row in self.board for cell in row)

    def check_win(self, row: int, col: int) -> bool:
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
        player = self.board[row][col]

        for dr, dc in directions:
            count = 1
            count += self.count_stones(row, col, dr, dc, player)
            count += self.count_stones(row, col, -dr, -dc, player)
            if count >= 5:
                return True
        return False

    def count_stones(self, row: int, col: int, dr: int, dc: int, player: int) -> int:
        total = 0
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
            total += 1
            r += dr
            c += dc
        return total


def main() -> None:
    root = tk.Tk()
    GomokuGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
