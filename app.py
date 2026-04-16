import customtkinter as ctk
from tkcalendar import DateEntry
import csv
from datetime import date
from tkinter import filedialog
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from db import init_db, get_connection, create_expense, fetch_all_expenses

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class ExpenseTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("12:10 Expense Tracker")
        self.geometry("640x520")
        init_db()
        self._build_form()
        self._build_dashboard()

    def _build_form(self):
        self.grid_columnconfigure((0, 1), weight=1, uniform="col")

        ctk.CTkLabel(self, text="Amount").grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")
        self.amount_entry = ctk.CTkEntry(self, placeholder_text="e.g. 29.99")
        self.amount_entry.grid(row=0, column=1, padx=16, pady=(16, 8), sticky="ew")

        ctk.CTkLabel(self, text="Category").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        self.category_entry = ctk.CTkEntry(self, placeholder_text="e.g. Groceries")
        self.category_entry.grid(row=1, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(self, text="Note").grid(row=2, column=0, padx=16, pady=8, sticky="w")
        self.note_entry = ctk.CTkEntry(self, placeholder_text="Optional note")
        self.note_entry.grid(row=2, column=1, padx=16, pady=8, sticky="ew")

        # In _build_form(), replace the date entry part:
        ctk.CTkLabel(self, text="Date").grid(row=3, column=0, padx=16, pady=8, sticky="w")
        self.date_entry = DateEntry(self, width=12, background='blue', foreground='white',
        borderwidth=2, year=date.today().year, 
        month=date.today().month, day=date.today().day)
        self.date_entry.grid(row=3, column=1, padx=16, pady=8, sticky="ew")
        self.message_label = ctk.CTkLabel(self, text="", text_color="green")
        self.message_label.grid(row=4, column=0, columnspan=2, padx=16, pady=(8, 0), sticky="w")

        add_button = ctk.CTkButton(self, text="Add Expense", command=self._on_add_expense)
        add_button.grid(row=5, column=0, columnspan=2, padx=16, pady=16, sticky="ew")

    def _on_add_expense(self):
        try:
            amount = float(self.amount_entry.get().strip())
            category = self.category_entry.get().strip()
            note = self.note_entry.get().strip()
            expense_date = date.fromisoformat(self.date_entry.get().strip())

            if not category:
                raise ValueError("Category is required.")

            with get_connection() as conn:
                expense_id = create_expense(conn, amount, category, note, expense_date)

            self.message_label.configure(
                text=f"Expense saved (ID: {expense_id})",
                text_color="green",
            )
            self._clear_form()
            self.update_dashboard()
        except Exception as exc:
            self.message_label.configure(text=str(exc), text_color="red")

    def _clear_form(self):
        self.amount_entry.delete(0, "end")
        self.category_entry.delete(0, "end")
        self.note_entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, date.today().isoformat())

    def _build_dashboard(self):
        self.dashboard_frame = ctk.CTkFrame(self)
        self.dashboard_frame.grid(row=6, column=0, columnspan=2, padx=16, pady=(0, 16), sticky="nsew")

        ctk.CTkLabel(self.dashboard_frame, text="Expense Dashboard", font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=0, column=0, padx=16, pady=(16, 8), sticky="w"
        )

        self.export_button = ctk.CTkButton(
            self.dashboard_frame, text="Export CSV", command=self._export_csv
        )
        self.export_button.grid(row=0, column=1, padx=16, pady=(16, 8), sticky="e")

        self.chart_container = ctk.CTkFrame(self.dashboard_frame)
        self.chart_container.grid(row=1, column=0, columnspan=2, padx=16, pady=8, sticky="nsew")

        self.update_dashboard()

    def update_dashboard(self):
        with get_connection() as conn:
            expenses = fetch_all_expenses(conn)

        totals = {}
        for expense in expenses:
            totals[expense.category] = totals.get(expense.category, 0.0) + expense.amount

        categories = list(totals.keys())
        values = [totals[cat] for cat in categories]

        fig = Figure(figsize=(6, 3), dpi=100)
        ax = fig.add_subplot(111)
        ax.bar(categories, values, color="#4f8cff")
        ax.set_title("Expenses by Category")
        ax.set_ylabel("Total")
        ax.tick_params(axis="x", rotation=35)

        for widget in self.chart_container.winfo_children():
            widget.destroy()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _export_csv(self):
        with get_connection() as conn:
            expenses = fetch_all_expenses(conn)

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export expenses to CSV",
        )
        if not path:
            return

        with open(path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["id", "amount", "category", "note", "date"])
            for expense in expenses:
                writer.writerow([expense.id, expense.amount, expense.category, expense.note, expense.date.isoformat()])

        self.message_label.configure(text=f"Exported {len(expenses)} rows to {path}", text_color="green")


if __name__ == "__main__":
    app = ExpenseTrackerApp()
    app.mainloop()