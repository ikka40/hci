import tkinter as tk
from tkinter import ttk, messagebox
from word_processor_common import WordProcessorBase

class CommandWordProcessor(WordProcessorBase):
    """Command/dialog-driven version; document remains visible but actions are requested by command."""
    HELP = ("Commands:\n"
            "new | open | save | saveas | bold | italic | underline\n"
            "left | center | right | find | replace | undo | redo\n"
            "zoom in | zoom out | fontsize | wordcount | help")

    def __init__(self, root):
        super().__init__(root, "Command-Driven Word Processor")
        self._build_command_panel()
        self.root.title("Untitled — Command-Driven Word Processor")

    def _build_command_panel(self):
        panel = ttk.LabelFrame(self.root, text="Command Console", padding=8)
        panel.pack(fill="x", side="top", before=self.editor_frame)
        ttk.Label(panel, text="Enter a command:").pack(side="left", padx=(0, 8))
        self.command_entry = ttk.Entry(panel)
        self.command_entry.pack(side="left", fill="x", expand=True, padx=4)
        self.command_entry.bind("<Return>", lambda e: self.execute_command())
        ttk.Button(panel, text="Run", command=self.execute_command).pack(side="left", padx=4)
        ttk.Button(panel, text="Help", command=lambda: messagebox.showinfo("Command help", self.HELP)).pack(side="left", padx=4)
        self.command_entry.focus_set()

    def execute_command(self):
        raw = self.command_entry.get().strip()
        self.command_entry.delete(0, "end")
        if not raw: return
        parts = raw.lower().split()
        command = " ".join(parts)
        actions = {
            "new": self.new_document, "open": self.open_document,
            "save": self.save_document, "saveas": self.save_as,
            "bold": lambda: self.toggle_tag("bold"),
            "italic": lambda: self.toggle_tag("italic"),
            "underline": lambda: self.toggle_tag("underline"),
            "left": lambda: self.align("left"),
            "center": lambda: self.align("center"),
            "right": lambda: self.align("right"),
            "find": self.find_text, "replace": self.replace_text,
            "undo": self.undo, "redo": self.redo,
            "zoom in": lambda: self.change_zoom(1),
            "zoom out": lambda: self.change_zoom(-1),
            "fontsize": self.change_size, "wordcount": self.show_word_count,
            "help": lambda: messagebox.showinfo("Command help", self.HELP)
        }
        action = actions.get(command)
        if action:
            action()
        else:
            messagebox.showwarning("Unknown command", f"'{raw}' is not a recognised command.\n\nType 'help' to see commands.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CommandWordProcessor(root)
    root.mainloop()
