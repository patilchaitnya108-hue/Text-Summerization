import os
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from database import initialize_database, save_summary
from text_summarizer import TextSummarizer


def extract_text_from_file(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext in {".txt", ".md", ".csv", ".log", ".rtf"}:
            return Path(file_path).read_text(encoding="utf-8", errors="ignore")

        if ext == ".docx":
            from docx import Document

            document = Document(file_path)
            paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
            return "\n".join(paragraphs)

        if ext == ".pdf":
            from pypdf import PdfReader

            reader = PdfReader(file_path)
            text_parts = []
            for page in reader.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text_parts.append(page_text)
            return "\n".join(text_parts)

        if ext in {".doc", ".odt", ".html", ".htm"}:
            return Path(file_path).read_text(encoding="utf-8", errors="ignore")

        for encoding in ("utf-8", "utf-16", "latin-1"):
            try:
                return Path(file_path).read_text(encoding=encoding, errors="strict")
            except UnicodeDecodeError:
                continue

        return Path(file_path).read_text(encoding="utf-8", errors="ignore")
    except Exception as exc:
        raise ValueError(f"Unable to read document '{file_path}': {exc}")


class TextSummarizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Text Summarization App")
        self.geometry("1180x760")
        self.minsize(980, 660)
        self.configure(bg="#eef7ff")

        self.summarizer = TextSummarizer()
        self.db_ready = initialize_database()

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#eef7ff")
        self.style.configure("TButton", padding=(16, 10), font=("Segoe UI", 10, "bold"), background="#5b8def")
        self.style.map(
            "TButton",
            background=[("active", "#3d74e8"), ("pressed", "#2f5ec8")],
            foreground=[("!disabled", "white")],
        )
        self.style.configure("TLabel", background="#eef7ff", foreground="#1f2937", font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", font=("Segoe UI", 22, "bold"), foreground="#14213d")
        self.style.configure("Panel.TFrame", background="#ffffff")

        self.main_frame = ttk.Frame(self, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        header_frame = tk.Frame(self.main_frame, bg="#dff2ff", bd=0, highlightthickness=0)
        header_frame.pack(fill=tk.X, pady=(0, 18))

        title_label = tk.Label(
            header_frame,
            text="Text Summarization System",
            font=("Segoe UI", 24, "bold"),
            bg="#dff2ff",
            fg="#14213d",
            padx=18,
            pady=16,
        )
        title_label.pack(anchor="w")

        toolbar = tk.Frame(self.main_frame, bg="#eef7ff")
        toolbar.pack(fill=tk.X, pady=(0, 14))

        self.open_button = tk.Button(
            toolbar,
            text="Open File",
            command=self.load_file,
            bg="#4ecdc4",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=10,
            bd=0,
            activebackground="#3bb7af",
        )
        self.open_button.pack(side=tk.LEFT, padx=(0, 10))

        self.summarize_button = tk.Button(
            toolbar,
            text="Generate Summary",
            command=self.generate_summary,
            bg="#f7b267",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=10,
            bd=0,
            activebackground="#f29b4c",
        )
        self.summarize_button.pack(side=tk.LEFT, padx=(0, 10))

        self.save_button = tk.Button(
            toolbar,
            text="Save to MySQL",
            command=self.save_to_database,
            bg="#7b61ff",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=10,
            bd=0,
            activebackground="#6952e6",
        )
        self.save_button.pack(side=tk.LEFT)

        self.status_var = tk.StringVar(value="MySQL ready" if self.db_ready else "MySQL unavailable; demo mode")
        status_label = tk.Label(
            toolbar,
            textvariable=self.status_var,
            fg="#0b5f3a",
            bg="#eef7ff",
            font=("Segoe UI", 10, "bold"),
        )
        status_label.pack(side=tk.RIGHT)

        content_row = tk.Frame(self.main_frame, bg="#eef7ff")
        content_row.pack(fill=tk.BOTH, expand=True)

        panel1 = tk.Frame(content_row, bg="#ffffff", bd=0, highlightbackground="#dce9f7", highlightthickness=1)
        panel1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        label1 = tk.Label(panel1, text="Input Text", bg="#ffffff", fg="#1b3557", font=("Segoe UI", 11, "bold"), pady=8)
        label1.pack(anchor="w", padx=12)

        self.input_text = tk.Text(panel1, height=18, wrap=tk.WORD, font=("Segoe UI", 11), bg="#f8fbff", fg="#1f2937", insertbackground="#1f2937", padx=12, pady=10)
        self.input_text.insert(tk.END, "Artificial intelligence is changing business and healthcare across the world. Companies are investing in AI tools to improve productivity, automate repetitive tasks, and deliver better customer experiences. In healthcare, AI systems support early diagnosis, treatment planning, and patient monitoring. At the same time, governments and researchers are discussing important ethical questions such as bias, fairness, and privacy. These issues must be addressed carefully so that AI remains useful and trustworthy for society.")
        self.input_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        panel2 = tk.Frame(content_row, bg="#ffffff", bd=0, highlightbackground="#dce9f7", highlightthickness=1)
        panel2.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        label2 = tk.Label(panel2, text="Generated Summary", bg="#ffffff", fg="#1b3557", font=("Segoe UI", 11, "bold"), pady=8)
        label2.pack(anchor="w", padx=12)

        self.summary_text = tk.Text(panel2, height=18, wrap=tk.WORD, font=("Segoe UI", 11), bg="#fffaf0", fg="#1f2937", insertbackground="#1f2937", padx=12, pady=10)
        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.summary_text.insert(
            tk.END,
            "Your generated summary will appear here.",
        )

    def load_file(self):
        file_path = filedialog.askopenfilename(
            title="Select a document",
            filetypes=[
                ("All supported files", "*.txt;*.pdf;*.docx;*.doc;*.rtf;*.md;*.csv;*.log"),
                ("Text files", "*.txt;*.md;*.csv;*.log;*.rtf"),
                ("Word documents", "*.docx;*.doc"),
                ("PDF files", "*.pdf"),
                ("All files", "*.*"),
            ],
        )

        if not file_path:
            return

        try:
            content = extract_text_from_file(file_path)
            self.input_text.delete("1.0", tk.END)
            self.input_text.insert(tk.END, content)
            self.summary_text.delete("1.0", tk.END)
            self.summary_text.insert(tk.END, "Summary is ready to be generated.")
            self.status_var.set(f"Loaded file: {os.path.basename(file_path)}")
        except Exception as exc:
            messagebox.showerror("File Error", f"Unable to read the selected file: {exc}")

    def generate_summary(self):
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Input Missing", "Please enter some text before generating a summary.")
            return

        summary = self.summarizer.summarize(text, ratio=0.35)
        self.summary_text.delete("1.0", tk.END)
        self.summary_text.insert(tk.END, summary)
        self.status_var.set("Summary generated successfully")

    def save_to_database(self):
        title = "AI Summary"
        source_text = self.input_text.get("1.0", tk.END).strip()
        summary_text = self.summary_text.get("1.0", tk.END).strip()

        if not source_text or not summary_text:
            messagebox.showwarning("Missing Data", "Please generate a summary before saving to the database.")
            return

        if not self.db_ready:
            messagebox.showwarning("MySQL Not Available", "The database connection is not available. Start MySQL and retry.")
            return

        saved = save_summary(title, source_text, summary_text)
        if saved:
            self.status_var.set("Summary saved to MySQL")
            messagebox.showinfo("Database Saved", "Summary saved to the MySQL database successfully.")
        else:
            self.status_var.set("Save failed")
            messagebox.showerror("Database Error", "The summary could not be saved to MySQL.")


if __name__ == "__main__":
    app = TextSummarizerApp()
    app.mainloop()
