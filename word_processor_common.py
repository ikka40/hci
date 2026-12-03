import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, font
from pathlib import Path
import re

class WordProcessorBase:
    def __init__(self, root, title):
        self.root = root
        self.root.title(title)
        self.root.geometry("1100x760")
        self.root.minsize(800, 550)
        self.current_file = None
        self.zoom = 12
        self.current_font = "Arial"
        self._build_editor()
        self._build_menu()
        self._bind_shortcuts()
        self.update_status()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_editor(self):
        self.editor_frame = ttk.Frame(self.root)
        self.editor_frame.pack(fill="both", expand=True, padx=10, pady=8)
        self.text = tk.Text(
            self.editor_frame, wrap="word", undo=True, maxundo=-1,
            font=(self.current_font, self.zoom), padx=55, pady=45,
            relief="solid", borderwidth=1, insertwidth=2,
            selectbackground="#b7d7ff"
        )
        self.v_scroll = ttk.Scrollbar(self.editor_frame, orient="vertical", command=self.text.yview)
        self.h_scroll = ttk.Scrollbar(self.editor_frame, orient="horizontal", command=self.text.xview)
        self.text.configure(yscrollcommand=self.v_scroll.set, xscrollcommand=self.h_scroll.set)
        self.text.grid(row=0, column=0, sticky="nsew")
        self.v_scroll.grid(row=0, column=1, sticky="ns")
        self.h_scroll.grid(row=1, column=0, sticky="ew")
        self.editor_frame.rowconfigure(0, weight=1)
        self.editor_frame.columnconfigure(0, weight=1)

        self.text.tag_configure("left", justify="left")
        self.text.tag_configure("center", justify="center")
        self.text.tag_configure("right", justify="right")
        self.text.bind("<<Modified>>", self._modified)
        self.text.bind("<KeyRelease>", lambda e: self.update_status())
        self.text.bind("<ButtonRelease-1>", lambda e: self.update_status())

        self.status = ttk.Label(self.root, text="", relief="sunken", anchor="w")
        self.status.pack(fill="x", side="bottom")

    def _build_menu(self):
        menu = tk.Menu(self.root)
        file_menu = tk.Menu(menu, tearoff=False)
        file_menu.add_command(label="New", command=self.new_document, accelerator="Ctrl+N")
        file_menu.add_command(label="Open…", command=self.open_document, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_document, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As…", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_close)
        menu.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menu, tearoff=False)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Find", command=self.find_text, accelerator="Ctrl+F")
        edit_menu.add_command(label="Replace", command=self.replace_text, accelerator="Ctrl+H")
        menu.add_cascade(label="Edit", menu=edit_menu)

        format_menu = tk.Menu(menu, tearoff=False)
        format_menu.add_command(label="Bold", command=lambda: self.toggle_tag("bold"))
        format_menu.add_command(label="Italic", command=lambda: self.toggle_tag("italic"))
        format_menu.add_command(label="Underline", command=lambda: self.toggle_tag("underline"))
        format_menu.add_separator()
        format_menu.add_command(label="Align Left", command=lambda: self.align("left"))
        format_menu.add_command(label="Align Center", command=lambda: self.align("center"))
        format_menu.add_command(label="Align Right", command=lambda: self.align("right"))
        format_menu.add_command(label="Change Font Size", command=self.change_size)
        menu.add_cascade(label="Format", menu=format_menu)

        view_menu = tk.Menu(menu, tearoff=False)
        view_menu.add_command(label="Zoom In", command=lambda: self.change_zoom(1))
        view_menu.add_command(label="Zoom Out", command=lambda: self.change_zoom(-1))
        view_menu.add_command(label="Word Count", command=self.show_word_count)
        menu.add_cascade(label="View", menu=view_menu)
        self.root.config(menu=menu)

    def _bind_shortcuts(self):
        for key, func in [
            ("<Control-n>", self.new_document), ("<Control-o>", self.open_document),
            ("<Control-s>", self.save_document), ("<Control-z>", self.undo),
            ("<Control-y>", self.redo), ("<Control-f>", self.find_text),
            ("<Control-h>", self.replace_text)
        ]:
            self.root.bind(key, lambda e, f=func: (f(), "break")[1])

    def _modified(self, event=None):
        if self.text.edit_modified():
            self.update_status()
            self.text.edit_modified(False)

    def update_status(self):
        content = self.text.get("1.0", "end-1c")
        words = len(re.findall(r"\b[\w'-]+\b", content))
        chars = len(content)
        line, col = self.text.index("insert").split(".")
        name = Path(self.current_file).name if self.current_file else "Untitled"
        self.status.config(text=f"  {name}   |   Words: {words}   Characters: {chars}   |   Line: {line}, Column: {int(col)+1}   |   Zoom: {self.zoom} pt")

    def new_document(self):
        if not self.confirm_discard():
            return
        self.text.delete("1.0", "end")
        self.current_file = None
        self.root.title("Untitled — Word Processor")
        self.update_status()

    def confirm_discard(self):
        if not self.text.get("1.0", "end-1c"):
            return True
        return messagebox.askyesno("New document", "Continue? Save your current document first if needed.")

    def open_document(self):
        path = filedialog.askopenfilename(filetypes=[("Text documents", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            content = Path(path).read_text(encoding="utf-8")
            self.text.delete("1.0", "end")
            self.text.insert("1.0", content)
            self.current_file = path
            self.root.title(f"{Path(path).name} — Word Processor")
            self.update_status()
        except OSError as exc:
            messagebox.showerror("Open error", str(exc))

    def save_document(self):
        if not self.current_file:
            return self.save_as()
        try:
            Path(self.current_file).write_text(self.text.get("1.0", "end-1c"), encoding="utf-8")
            self.update_status()
            return True
        except OSError as exc:
            messagebox.showerror("Save error", str(exc))
            return False

    def save_as(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text documents", "*.txt"), ("All files", "*.*")])
        if not path:
            return False
        self.current_file = path
        self.root.title(f"{Path(path).name} — Word Processor")
        return self.save_document()

    def _selection(self):
        try:
            return self.text.index("sel.first"), self.text.index("sel.last")
        except tk.TclError:
            return None

    def toggle_tag(self, tag):
        selection = self._selection()
        if not selection:
            messagebox.showinfo("Select text", "Select some text in the document first.")
            return
        start, end = selection
        if tag not in self.text.tag_names(start):
            self.text.tag_add(tag, start, end)
        else:
            self.text.tag_remove(tag, start, end)
        base = {"bold": ("weight", "bold"), "italic": ("slant", "italic"), "underline": ("underline", 1)}
        if tag == "bold":
            self.text.tag_configure(tag, font=(self.current_font, self.zoom, "bold"))
        elif tag == "italic":
            self.text.tag_configure(tag, font=(self.current_font, self.zoom, "italic"))
        else:
            self.text.tag_configure(tag, underline=True)

    def align(self, alignment):
        selection = self._selection()
        start, end = selection if selection else (self.text.index("insert linestart"), self.text.index("insert lineend"))
        first_line = int(start.split(".")[0])
        last_line = int(end.split(".")[0])
        for line in range(first_line, last_line + 1):
            a, b = f"{line}.0", f"{line}.end"
            for tag in ("left", "center", "right"):
                self.text.tag_remove(tag, a, b)
            self.text.tag_add(alignment, a, b)

    def change_size(self):
        size = simpledialog.askinteger("Font size", "Enter font size (8–48):", minvalue=8, maxvalue=48)
        if size:
            self.zoom = size
            self.text.configure(font=(self.current_font, self.zoom))
            self.update_status()

    def change_zoom(self, amount):
        self.zoom = max(8, min(48, self.zoom + amount))
        self.text.configure(font=(self.current_font, self.zoom))
        self.update_status()

    def undo(self):
        try: self.text.edit_undo()
        except tk.TclError: pass
        self.update_status()

    def redo(self):
        try: self.text.edit_redo()
        except tk.TclError: pass
        self.update_status()

    def find_text(self):
        term = simpledialog.askstring("Find", "Find:")
        if not term: return
        self.text.tag_remove("search", "1.0", "end")
        pos = "1.0"
        count = 0
        while True:
            pos = self.text.search(term, pos, stopindex="end", nocase=True)
            if not pos: break
            end = f"{pos}+{len(term)}c"
            self.text.tag_add("search", pos, end)
            pos = end
            count += 1
        self.text.tag_configure("search", background="#ffeb80")
        if count:
            self.text.see("search.first")
            messagebox.showinfo("Find", f"Found {count} match(es).")
        else:
            messagebox.showinfo("Find", "No matches found.")

    def replace_text(self):
        old = simpledialog.askstring("Replace", "Find what:")
        if old is None or old == "": return
        new = simpledialog.askstring("Replace", "Replace with:", initialvalue="")
        if new is None: return
        content = self.text.get("1.0", "end-1c")
        count = content.count(old)
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content.replace(old, new))
        messagebox.showinfo("Replace", f"Replaced {count} occurrence(s).")
        self.update_status()

    def show_word_count(self):
        content = self.text.get("1.0", "end-1c")
        words = re.findall(r"\b[\w'-]+\b", content)
        messagebox.showinfo("Word count", f"Words: {len(words)}\nCharacters: {len(content)}")

    def on_close(self):
        if messagebox.askyesno("Exit", "Exit the word processor?"):
            self.root.destroy()
