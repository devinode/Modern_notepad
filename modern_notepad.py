import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import font as tkfont
import os
import sys

class ModernNotepad:
    def __init__(self, root):
        self.root = root
        self.root.title("Modern Notepad")
        self.root.geometry("900x600")
        self.root.minsize(700, 500)

        self.filename = None
        self.dark_mode = False

        self.set_icon()
        self.setup_fonts()
        self.create_widgets()
        self.apply_theme()

        self.text_area.bind("<<Modified>>", self.on_text_change)

    # ---------------- ICON ----------------
    def set_icon(self):
        # Resolve base path that works both when running normally and
        # when bundled by PyInstaller (it extracts files to _MEIPASS).
        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        png_path = os.path.join(base_dir, "icons", "app_icon.png")
        ico_path = os.path.join(base_dir, "icons", "app_icon.ico")

        try:
            # Prefer PNG for Tk `iconphoto` (works cross-platform)
            if os.path.exists(png_path):
                icon = tk.PhotoImage(file=png_path)
                self.root.iconphoto(False, icon)
                self._icon = icon
                # On Windows, also try to set the .ico so taskbar shows it.
                if os.name == "nt" and os.path.exists(ico_path):
                    try:
                        self.root.iconbitmap(ico_path)
                    except Exception:
                        pass
                return

            # If only an .ico is present (Windows), use it.
            if os.path.exists(ico_path) and os.name == "nt":
                try:
                    self.root.iconbitmap(ico_path)
                    return
                except Exception:
                    # Some Tk builds may not accept direct .ico via iconbitmap;
                    # fall back to PhotoImage attempt.
                    try:
                        icon = tk.PhotoImage(file=ico_path)
                        self.root.iconphoto(False, icon)
                        self._icon = icon
                        return
                    except Exception:
                        pass
        except Exception:
            pass

        # Fallback: generated icon (keeps behavior if no external icon provided)
        icon = tk.PhotoImage(width=64, height=64)
        for x in range(64):
            for y in range(64):
                color = "#4f46e5" if 8 < x < 56 and 8 < y < 56 else "#ffffff"
                icon.put(color, (x, y))
        self.root.iconphoto(False, icon)
        self._icon = icon

    # ---------------- FONTS ----------------
    def setup_fonts(self):
        try:
            self.text_font = tkfont.Font(family="Segoe UI", size=12)
            self.ui_font = tkfont.Font(family="Segoe UI", size=10)
        except:
            self.text_font = tkfont.Font(size=12)
            self.ui_font = tkfont.Font(size=10)

    # ---------------- WIDGETS ----------------
    def create_widgets(self):
        # Toolbar
        self.toolbar = tk.Frame(self.root, height=40)
        self.toolbar.pack(fill="x")

        btn_style = {"font": self.ui_font, "bd": 0, "padx": 12, "pady": 6}

        tk.Button(self.toolbar, text="New", command=self.new_file, **btn_style).pack(side="left", padx=5, pady=5)
        tk.Button(self.toolbar, text="Open", command=self.open_file, **btn_style).pack(side="left", padx=5)
        tk.Button(self.toolbar, text="Save", command=self.save_file, **btn_style).pack(side="left", padx=5)
        tk.Button(self.toolbar, text="Save As", command=self.save_as, **btn_style).pack(side="left", padx=5)
        tk.Button(self.toolbar, text="Toggle Theme", command=self.toggle_theme, **btn_style).pack(side="right", padx=5)

        # Text Area Frame
        self.text_frame = tk.Frame(self.root)
        self.text_frame.pack(fill="both", expand=True)

        self.scrollbar = tk.Scrollbar(self.text_frame)
        self.scrollbar.pack(side="right", fill="y")

        self.text_area = tk.Text(
            self.text_frame,
            wrap="word",
            undo=True,
            font=self.text_font,
            yscrollcommand=self.scrollbar.set,
            bd=0,
            padx=15,
            pady=15
        )
        self.text_area.pack(fill="both", expand=True)
        self.scrollbar.config(command=self.text_area.yview)

        # Status Bar
        self.status_bar = tk.Label(self.root, text="Words: 0 | Characters: 0", anchor="e", font=self.ui_font)
        self.status_bar.pack(fill="x")

        # Keyboard shortcuts
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())

    # ---------------- THEME ----------------
    def apply_theme(self):
        if self.dark_mode:
            bg = "#0f172a"
            fg = "#f1f5f9"
            toolbar_bg = "#1e293b"
        else:
            bg = "#f4f6f9"
            fg = "#1e1e1e"
            toolbar_bg = "#e2e8f0"

        self.root.configure(bg=bg)
        self.toolbar.configure(bg=toolbar_bg)
        self.text_frame.configure(bg=bg)
        self.text_area.configure(bg=bg, fg=fg, insertbackground=fg)
        self.status_bar.configure(bg=toolbar_bg, fg=fg)

        for widget in self.toolbar.winfo_children():
            widget.configure(bg=toolbar_bg, fg=fg, activebackground="#4f46e5", activeforeground="white")

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    # ---------------- FILE FUNCTIONS ----------------
    def new_file(self):
        if messagebox.askyesno("New File", "Clear current file?"):
            self.text_area.delete(1.0, tk.END)
            self.filename = None
            self.root.title("Modern Notepad")

    def open_file(self):
        file = filedialog.askopenfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file:
            with open(file, "r", encoding="utf-8") as f:
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, f.read())
            self.filename = file
            self.root.title(f"Modern Notepad - {os.path.basename(file)}")

    def save_file(self):
        if self.filename:
            with open(self.filename, "w", encoding="utf-8") as f:
                f.write(self.text_area.get(1.0, tk.END))
        else:
            self.save_as()

    def save_as(self):
        file = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file:
            self.filename = file
            self.save_file()
            self.root.title(f"Modern Notepad - {os.path.basename(file)}")

    # ---------------- STATUS UPDATE ----------------
    def on_text_change(self, event=None):
        text = self.text_area.get(1.0, tk.END).strip()
        words = len(text.split()) if text else 0
        characters = len(self.text_area.get(1.0, tk.END)) - 1
        self.status_bar.config(text=f"Words: {words} | Characters: {characters}")
        self.text_area.edit_modified(False)


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ModernNotepad(root)
    root.mainloop()
