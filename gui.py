"""
واجهة رسومية بسيطة للمشروع
"""
import tkinter as tk
from tkinter import messagebox
import threading
import subprocess
import sys


class ScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Egypt E-commerce Scraper")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        # العنوان
        tk.Label(root, text="🛒 Egypt Scraper",
                 font=("Arial", 18, "bold")).pack(pady=10)

        # إدخال المنتج
        tk.Label(root, text="اسم المنتج:").pack()
        self.query_entry = tk.Entry(root, width=40, font=("Arial", 12))
        self.query_entry.pack(pady=5)
        self.query_entry.insert(0, "laptop")

        # زر التشغيل
        self.run_btn = tk.Button(root, text="🚀 ابدأ البحث",
                                 command=self.start_scraping,
                                 bg="#4CAF50", fg="white",
                                 font=("Arial", 12, "bold"),
                                 padx=20, pady=5)
        self.run_btn.pack(pady=10)

        # منطقة النتائج
        tk.Label(root, text="📋 النتائج:").pack()
        self.output_text = tk.Text(root, height=12, width=60)
        self.output_text.pack(pady=5)

    def start_scraping(self):
        query = self.query_entry.get().strip()
        if not query:
            messagebox.showwarning("تحذير", "اكتب اسم المنتج الأول")
            return

        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, f"⏳ جاري البحث عن: {query}...\n")
        self.run_btn.config(state="disabled")

        # تشغيل في thread عشان الواجهة ما تتجمدش
        thread = threading.Thread(target=self._run_scraper, args=(query,))
        thread.daemon = True
        thread.start()

    def _run_scraper(self, query):
        try:
            # استدعاء سكريبت الزحف كعملية منفصلة
            result = subprocess.run(
                [sys.executable, "scraper.py", query],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd="."
            )
            self.root.after(0, self._show_result, result.stdout, result.stderr)
        except Exception as e:
            self.root.after(0, self._show_result, "", str(e))

    def _show_result(self, stdout, stderr):
        self.output_text.delete("1.0", tk.END)
        if stderr:
            self.output_text.insert(tk.END, f"❌ خطأ:\n{stderr}\n")
        else:
            self.output_text.insert(tk.END, stdout)
        self.run_btn.config(state="normal")


if __name__ == "__main__":
    root = tk.Tk()
    app = ScraperApp(root)
    root.mainloop()