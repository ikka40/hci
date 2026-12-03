import tkinter as tk
from tkinter import ttk
from word_processor_common import WordProcessorBase

class DirectWordProcessor(WordProcessorBase):
    """Toolbar and direct document interaction version."""
    def __init__(self, root):
        super().__init__(root, "Direct Manipulation Word Processor")
        self._build_toolbar()
        self.root.title("Untitled — Direct Manipulation Word Processor")

    def _build_toolbar(self):
        bar = ttk.Frame(self.root, padding=(8, 6))
        bar.pack(fill="x", side="top", before=self.editor_frame)

        ttk.Button(bar, text="New", command=self.new_document).pack(side="left", padx=2)
        ttk.Button(bar, text="Open", command=self.open_document).pack(side="left", padx=2)
        ttk.Button(bar, text="Save", command=self.save_document).pack(side="left", padx=2)
        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=6)

        ttk.Button(bar, text="B", width=3, command=lambda: self.toggle_tag("bold")).pack(side="left", padx=2)
        ttk.Button(bar, text="I", width=3, command=lambda: self.toggle_tag("italic")).pack(side="left", padx=2)
        ttk.Button(bar, text="U", width=3, command=lambda: self.toggle_tag("underline")).pack(side="left", padx=2)
        ttk.Button(bar, text="Left", command=lambda: self.align("left")).pack(side="left", padx=2)
        ttk.Button(bar, text="Center", command=lambda: self.align("center")).pack(side="left", padx=2)
        ttk.Button(bar, text="Right", command=lambda: self.align("right")).pack(side="left", padx=2)

        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=6)
        ttk.Button(bar, text="Find", command=self.find_text).pack(side="left", padx=2)
        ttk.Button(bar, text="Replace", command=self.replace_text).pack(side="left", padx=2)
        ttk.Button(bar, text="−", width=3, command=lambda: self.change_zoom(-1)).pack(side="left", padx=2)
        ttk.Button(bar, text="+", width=3, command=lambda: self.change_zoom(1)).pack(side="left", padx=2)
        ttk.Button(bar, text="Word count", command=self.show_word_count).pack(side="left", padx=2)
        ttk.Button(bar, text="Undo", command=self.undo).pack(side="right", padx=2)
        ttk.Button(bar, text="Redo", command=self.redo).pack(side="right", padx=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = DirectWordProcessor(root)
    root.mainloop()
