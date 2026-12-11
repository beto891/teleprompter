import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from tkinter import font as tkfont

from engine import PrompterEngine
from storage import load_script


def resource_path(relative_path: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative_path


class TeleprompterUI:
    DEFAULT_TEXT = (
        "BEM-VINDO AO TELEPROMPTER MODULAR\n\n"
        "Use ESPACO para iniciar ou pausar.\n"
        "Use + e - para ajustar a velocidade e F11 para tela cheia."
    )

    def __init__(self, root: tk.Tk, engine: PrompterEngine):
        self.root = root
        self.engine = engine
        self.raw_text = self.DEFAULT_TEXT

        self._toolbar_logo = None
        self._stage_logo = None
        self.logo_item = None

        self.root.title("Teleprompter Python")
        self.root.geometry("1000x700")
        self.root.configure(bg="#111111")

        self._set_window_icon()
        self._build_toolbar()
        self._build_stage()
        self._bind_shortcuts()
        self._render_text()
        self._tick()

    def _set_window_icon(self):
        icon_path = resource_path("./assets/logo.png")
        if icon_path.exists():
            self._icon_img = tk.PhotoImage(file=str(icon_path))
            self.root.iconphoto(False, self._icon_img)

    def _make_button(self, parent, text: str, command):
        lbl = tk.Label(
            parent,
            text=text,
            bg="#2d2d2d",
            fg="#ffffff",
            padx=10,
            pady=5,
            font=("Helvetica Neue", 12),
            cursor="hand2",
        )
        lbl.bind("<Button-1>", lambda _e: command())
        lbl.bind("<Enter>", lambda _e: lbl.configure(bg="#3e3e3e"))
        lbl.bind("<Leave>", lambda _e: lbl.configure(bg="#2d2d2d"))
        return lbl

    def _build_toolbar(self):
        self.toolbar = tk.Frame(self.root, bg="#1e1e1e", padx=8, pady=6)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)

        logo_file = resource_path("assets/logo.png")
        if logo_file.exists():
            raw_logo = tk.PhotoImage(file=str(logo_file))
            self._toolbar_logo = raw_logo.subsample(20, 20)
            tk.Label(
                self.toolbar,
                image=self._toolbar_logo,
                bg="#1e1e1e",
                padx=4,
            ).pack(side=tk.LEFT, padx=(0, 10))

        label_font = ("Helvetica Neue", 11)

        self.play_btn = self._make_button(self.toolbar, "▶ Play", self.toggle_play)
        self.play_btn.pack(side=tk.LEFT, padx=(0, 6))

        self._make_button(self.toolbar, "⏮ Topo", self.reset_scroll).pack(
            side=tk.LEFT, padx=(0, 12)
        )

        tk.Label(
            self.toolbar, text="Velocidade:", bg="#1e1e1e", fg="#cccccc", font=label_font
        ).pack(side=tk.LEFT)

        self.speed_var = tk.DoubleVar(value=self.engine.speed)
        tk.Scale(
            self.toolbar,
            from_=5,
            to=180,
            resolution=5,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            command=self._on_speed_slider,
            bg="#1e1e1e",
            fg="#ffffff",
            highlightthickness=0,
            troughcolor="#333333",
            length=110,
        ).pack(side=tk.LEFT, padx=(4, 12))

        self._make_button(self.toolbar, "A-", lambda: self.change_font(-4)).pack(
            side=tk.LEFT, padx=2
        )

        self.font_label = tk.Label(
            self.toolbar,
            text=f"{self.engine.font_size}px",
            bg="#1e1e1e",
            fg="#ffffff",
            font=("Helvetica Neue", 11, "bold"),
            width=5,
        )
        self.font_label.pack(side=tk.LEFT)

        self._make_button(self.toolbar, "A+", lambda: self.change_font(4)).pack(
            side=tk.LEFT, padx=(2, 12)
        )

        self._make_button(self.toolbar, "⇄ Espelho H", self.toggle_mirror_x).pack(
            side=tk.LEFT, padx=2
        )
        self._make_button(self.toolbar, "⇅ Espelho V", self.toggle_mirror_y).pack(
            side=tk.LEFT, padx=(2, 12)
        )
        self._make_button(self.toolbar, "Abrir .TXT", self.open_file).pack(
            side=tk.LEFT, padx=2
        )
        self.edit_btn = self._make_button(self.toolbar, "Editar Texto", self.toggle_edit)
        self.edit_btn.pack(side=tk.LEFT, padx=2)

        self._make_button(self.toolbar, "No Topo", self.toggle_topmost).pack(
            side=tk.LEFT, padx=2
        )
        self._make_button(self.toolbar, "Tela Cheia", self.toggle_fullscreen).pack(
            side=tk.LEFT, padx=2
        )

    def _build_stage(self):
        container = tk.Frame(self.root, bg="#000000")
        container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(container, bg="#000000", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.editor = tk.Text(
            container,
            bg="#181818",
            fg="#ffffff",
            insertbackground="#ffffff",
            font=("Menlo", 14),
            wrap=tk.WORD,
            padx=20,
            pady=20,
            undo=True,
        )

        self.prompter_font = tkfont.Font(family="Arial", size=self.engine.font_size, weight="bold")
        self.text_item = self.canvas.create_text(
            500, 300, text="", fill="#ffffff", font=self.prompter_font, justify=tk.CENTER, anchor="n"
        )
        self.guide_line = self.canvas.create_line(0, 140, 1000, 140, fill="#646161", dash=(6, 4), width=2)


        self.canvas.bind("<Configure>", lambda _e: self._on_resize())
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.canvas.bind("<Button-1>", lambda _e: self.toggle_play() if not self.engine.edit_mode else None)

    def _bind_shortcuts(self):
        self.root.bind("<space>", lambda _e: self.toggle_play() if not self.engine.edit_mode else None)
        self.root.bind("<Up>", lambda _e: self.canvas.yview_scroll(-2, "units"))
        self.root.bind("<Down>", lambda _e: self.canvas.yview_scroll(2, "units"))
        self.root.bind("<plus>", lambda _e: self._sync_speed(self.engine.adjust_speed(10)))
        self.root.bind("<KP_Add>", lambda _e: self._sync_speed(self.engine.adjust_speed(10)))
        self.root.bind("<minus>", lambda _e: self._sync_speed(self.engine.adjust_speed(-10)))
        self.root.bind("<KP_Subtract>", lambda _e: self._sync_speed(self.engine.adjust_speed(-10)))
        self.root.bind("<F11>", lambda _e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda _e: self._exit_fullscreen())

    def _sync_speed(self, speed: float):
        self.speed_var.set(speed)

    def _on_speed_slider(self, value: str):
        self.engine.set_speed(float(value))

    def _on_wheel(self, event):
        if event.delta == 0:
            return
        units = -2 if event.delta > 0 else 2
        self.canvas.yview_scroll(units, "units")

    def _on_resize(self):
        w = max(self.canvas.winfo_width(), 200)
        h = max(self.canvas.winfo_height(), 200)
        guide_y = max(100, int(h * 0.22))
        self.canvas.coords(self.guide_line, 20, guide_y, w - 20, guide_y)
        self._render_text()

    def _render_text(self):
        w = max(self.canvas.winfo_width(), 200)
        h = max(self.canvas.winfo_height(), 200)
        wrap_w = max(w - (self.engine.margin_x * 2), 120)
        rendered = self.engine.transform_text(self.raw_text)

        self.canvas.itemconfigure(self.text_item, text=rendered, width=wrap_w, font=self.prompter_font)
        self.canvas.coords(self.text_item, w / 2, 160)

        bbox = self.canvas.bbox(self.text_item)
        if bbox:
            self.canvas.configure(scrollregion=(0, min(bbox[1], 0), w, max(bbox[3] + h * 0.7, h)))

    def toggle_play(self):
        playing = self.engine.toggle_play()
        self.play_btn.configure(text="⏸ Pause" if playing else "▶ Play")

    def reset_scroll(self):
        self.engine.is_playing = False
        self.engine.scroll_accumulator = 0.0
        self.play_btn.configure(text="▶ Play")
        self.canvas.yview_moveto(0.0)

    def change_font(self, delta: int):
        size = self.engine.change_font_size(delta)
        self.prompter_font.configure(size=size)
        self.font_label.configure(text=f"{size}px")
        self._render_text()

    def toggle_mirror_x(self):
        self.engine.mirror_x = not self.engine.mirror_x
        self._render_text()

    def toggle_mirror_y(self):
        self.engine.mirror_y = not self.engine.mirror_y
        self._render_text()

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Selecionar roteiro (.txt)",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if not path:
            return
        try:
            self.raw_text = load_script(path)
        except OSError as err:
            messagebox.showerror("Erro ao abrir arquivo", str(err))
            return

        if self.engine.edit_mode:
            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", self.raw_text)
        self._render_text()
        self.reset_scroll()

    def toggle_edit(self):
        if not self.engine.edit_mode:
            self.engine.is_playing = False
            self.play_btn.configure(text="▶ Play")
            self.engine.edit_mode = True
            self.edit_btn.configure(text="✔ Aplicar Texto")
            self.canvas.pack_forget()
            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", self.raw_text)
            self.editor.pack(fill=tk.BOTH, expand=True)
            self.editor.focus_set()
        else:
            self.raw_text = self.editor.get("1.0", tk.END).rstrip("\n")
            self.engine.edit_mode = False
            self.edit_btn.configure(text="Editar Texto")
            self.editor.pack_forget()
            self.canvas.pack(fill=tk.BOTH, expand=True)
            self._render_text()
            self.reset_scroll()

    def toggle_topmost(self):
        self.engine.always_on_top = not self.engine.always_on_top
        self.root.attributes("-topmost", self.engine.always_on_top)

    def toggle_fullscreen(self):
        self.engine.is_fullscreen = not self.engine.is_fullscreen
        self.root.attributes("-fullscreen", self.engine.is_fullscreen)

    def _exit_fullscreen(self):
        if self.engine.is_fullscreen:
            self.engine.is_fullscreen = False
            self.root.attributes("-fullscreen", False)

    def _tick(self):
        bbox = self.canvas.configure("scrollregion")[-1].split()
        total_h = float(bbox[3]) - float(bbox[1])
        top_frac, bot_frac = self.canvas.yview()

        if bot_frac >= 1.0 and self.engine.is_playing:
            self.engine.is_playing = False
            self.play_btn.configure(text="▶ Play")
        else:
            next_frac = self.engine.compute_scroll_step(0.033, total_h, top_frac)
            if next_frac is not None:
                self.canvas.yview_moveto(next_frac)

        self.root.after(33, self._tick)
