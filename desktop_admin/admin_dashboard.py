import os
import tkinter as tk
from tkinter import ttk, messagebox
import requests

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

API_BASE_URL = "http://127.0.0.1:8000/api"

# 60-30-10 Civic Maroon & Gold Palette (Matches Django Web Portal)
BG_OFFWHITE = "#FAF9F6"
PRIMARY_MAROON = "#6B1D2F"
PRIMARY_MAROON_DARK = "#521422"
ACCENT_GOLD = "#C58B2A"
ACCENT_GOLD_DARK = "#A8731E"
TEXT_CHARCOAL = "#2C3333"
BORDER_SUBTLE = "#D8CFCB"


class BarangayAdminApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BARANGAY PAYATAS — Blotter • Bantay • Bayan | Administrative Desk")
        self.root.geometry("1160x700")
        self.root.minsize(1020, 620)
        self.root.configure(bg=BG_OFFWHITE)

        self.staff_name = ""
        self.all_reports = []
        self.selected_report_id = None

        # Load Barangay Seal Logo (Watermark for Login, Crisp Icon for Top Navbar)
        self.logo_bg = self.load_watermark_logo(size=460, opacity=0.09)
        self.logo_header = self.load_logo(size=38)

        self.setup_styles()
        self.show_login_screen()

    def get_logo_path(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_dir, "backend", "backend", "static", "image", "brgylogo.png")

    def load_logo(self, size=38):
        logo_path = self.get_logo_path()
        if not os.path.exists(logo_path):
            return None
        try:
            if PIL_AVAILABLE:
                img = Image.open(logo_path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            else:
                img = tk.PhotoImage(file=logo_path)
                factor = max(1, img.width() // size)
                return img.subsample(factor, factor)
        except Exception:
            return None

    def load_watermark_logo(self, size=460, opacity=0.09):
        logo_path = self.get_logo_path()
        if not os.path.exists(logo_path):
            return None
        try:
            if PIL_AVAILABLE:
                bg_rgb = (250, 249, 246, 255)
                base_bg = Image.new("RGBA", (size, size), bg_rgb)
                logo = Image.open(logo_path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
                r, g, b, a = logo.split()
                a = a.point(lambda p: int(p * opacity))
                logo_faded = Image.merge("RGBA", (r, g, b, a))
                blended = Image.alpha_composite(base_bg, logo_faded)
                return ImageTk.PhotoImage(blended)
            else:
                img = tk.PhotoImage(file=logo_path)
                return img
        except Exception:
            return None

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # Treeview Styles
        style.configure("Treeview",
                        background="#FFFFFF",
                        foreground=TEXT_CHARCOAL,
                        rowheight=32,
                        fieldbackground="#FFFFFF",
                        font=("Helvetica", 10))
        style.configure("Treeview.Heading",
                        background=PRIMARY_MAROON,
                        foreground="#FAF9F6",
                        font=("Helvetica", 10, "bold"),
                        relief="flat",
                        padding=7)
        style.map("Treeview.Heading",
                  background=[("active", PRIMARY_MAROON_DARK), ("pressed", "#3E0E19")],
                  foreground=[("active", "#FAF9F6"), ("pressed", "#FAF9F6")])
        style.map("Treeview",
                  background=[("selected", "#F3E5E8")],
                  foreground=[("selected", PRIMARY_MAROON)])

        # Primary Maroon Button
        style.configure("Primary.TButton",
                        background=PRIMARY_MAROON,
                        foreground="#FAF9F6",
                        font=("Helvetica", 10, "bold"),
                        padding=(14, 8),
                        borderwidth=0)
        style.map("Primary.TButton", background=[("active", PRIMARY_MAROON_DARK)])

        # Accent Gold Button
        style.configure("Gold.TButton",
                        background=ACCENT_GOLD,
                        foreground="#FFFFFF",
                        font=("Helvetica", 9, "bold"),
                        padding=(12, 6),
                        borderwidth=0)
        style.map("Gold.TButton", background=[("active", ACCENT_GOLD_DARK)])

        # Logout / Danger Button
        style.configure("Danger.TButton",
                        background="#991B1B",
                        foreground="#FFFFFF",
                        font=("Helvetica", 9, "bold"),
                        padding=(12, 5),
                        borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#7F1D1D")])

        # Save & Sync Button
        style.configure("Success.TButton",
                        background="#1E6B4B",
                        foreground="#FFFFFF",
                        font=("Helvetica", 10, "bold"),
                        padding=(14, 9),
                        borderwidth=0)
        style.map("Success.TButton", background=[("active", "#165239")])

    # ================= LOGIN SCREEN =================
    def show_login_screen(self):
        self.clear_window()

        # Subtle brgylogo.png Watermark in Background
        if self.logo_bg:
            bg_lbl = tk.Label(self.root, image=self.logo_bg, bg=BG_OFFWHITE, borderwidth=0)
            bg_lbl.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(
            self.root,
            bg="#FFFFFF",
            padx=42,
            pady=34,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        # Gold Top Accent Strip inside Card
        tk.Frame(card, bg=ACCENT_GOLD, height=4).pack(fill="x", pady=(0, 20))

        tk.Label(
            card,
            text="BARANGAY PAYATAS",
            font=("Helvetica", 16, "bold"),
            bg="#FFFFFF",
            fg=PRIMARY_MAROON
        ).pack(pady=(0, 2))

        tk.Label(
            card,
            text="BLOTTER • BANTAY • BAYAN",
            font=("Helvetica", 9, "bold"),
            bg="#FFFFFF",
            fg=ACCENT_GOLD_DARK
        ).pack(pady=(0, 4))

        tk.Label(
            card,
            text="Administrative Desk & Lupon Portal",
            font=("Helvetica", 10),
            bg="#FFFFFF",
            fg="#64748B"
        ).pack(pady=(0, 22))

        tk.Label(card, text="Staff Username", font=("Helvetica", 10, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.username_entry = ttk.Entry(card, width=34, font=("Helvetica", 11))
        self.username_entry.pack(pady=(4, 15), ipady=4)
        self.username_entry.focus()

        tk.Label(card, text="Password", font=("Helvetica", 10, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.password_entry = ttk.Entry(card, width=34, show="*", font=("Helvetica", 11))
        self.password_entry.pack(pady=(4, 22), ipady=4)
        self.password_entry.bind("<Return>", lambda e: self.handle_login())

        login_btn = ttk.Button(
            card,
            text="Sign In to Desk Dashboard",
            command=self.handle_login,
            style="Primary.TButton",
            cursor="hand2"
        )
        login_btn.pack(fill="x")

    def handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Missing Fields", "Please enter both username and password.")
            return

        try:
            res = requests.post(
                f"{API_BASE_URL}/login/",
                json={"username": username, "password": password},
                timeout=5
            )
            data = res.json()
            if res.status_code == 200 and data.get("status") == "success":
                self.staff_name = data.get("full_name", username)
                self.show_dashboard()
            else:
                messagebox.showerror("Access Denied", data.get("message", "Invalid staff credentials."))
        except requests.exceptions.ConnectionError:
            messagebox.showerror(
                "Server Offline",
                "Cannot connect to Django backend at http://127.0.0.1:8000.\nMake sure 'python manage.py runserver' is running."
            )
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error: {e}")

    # ================= MAIN DASHBOARD =================
    def show_dashboard(self):
        self.clear_window()

        # Top Header Bar (30% Maroon) with Logo on the Left Side
        header = tk.Frame(self.root, bg=PRIMARY_MAROON, height=64, padx=22)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Gold Accent Bottom Border (10% Gold)
        tk.Frame(self.root, bg=ACCENT_GOLD, height=3).pack(fill="x")

        left_header = tk.Frame(header, bg=PRIMARY_MAROON)
        left_header.pack(side="left", fill="y", pady=10)

        if self.logo_header:
            logo_badge = tk.Label(left_header, image=self.logo_header, bg="#FFFFFF", padx=2, pady=2)
            logo_badge.pack(side="left", padx=(0, 12))

        title_stack = tk.Frame(left_header, bg=PRIMARY_MAROON)
        title_stack.pack(side="left")

        tk.Label(
            title_stack,
            text="BARANGAY PAYATAS — COMMAND DESK",
            font=("Helvetica", 13, "bold"),
            bg=PRIMARY_MAROON,
            fg="#FAF9F6"
        ).pack(anchor="w")

        tk.Label(
            title_stack,
            text="BLOTTER • BANTAY • BAYAN  |  ADMINISTRATIVE CASE MANAGEMENT",
            font=("Helvetica", 8, "bold"),
            bg=PRIMARY_MAROON,
            fg="#F3D69B"
        ).pack(anchor="w")

        right_header = tk.Frame(header, bg=PRIMARY_MAROON)
        right_header.pack(side="right")
        tk.Label(
            right_header,
            text=f"Desk Officer: {self.staff_name}",
            font=("Helvetica", 10, "bold"),
            bg=PRIMARY_MAROON,
            fg="#FAF9F6"
        ).pack(side="left", padx=(0, 15))
        ttk.Button(
            right_header,
            text="Logout",
            command=self.show_login_screen,
            style="Danger.TButton",
            cursor="hand2"
        ).pack(side="left")

        # Stats & Filter Bar
        top_bar = tk.Frame(self.root, bg=BG_OFFWHITE, padx=22, pady=12)
        top_bar.pack(fill="x")

        self.stats_label = tk.Label(
            top_bar,
            text="Total: 0 | Pending: 0 | Investigating: 0 | Resolved: 0 | Dismissed: 0",
            font=("Helvetica", 10, "bold"),
            bg=BG_OFFWHITE,
            fg=PRIMARY_MAROON
        )
        self.stats_label.pack(side="left")

        filter_frame = tk.Frame(top_bar, bg=BG_OFFWHITE)
        filter_frame.pack(side="right")

        tk.Label(filter_frame, text="View Filter:", font=("Helvetica", 10, "bold"), bg=BG_OFFWHITE, fg=TEXT_CHARCOAL).pack(side="left", padx=(0, 6))
        self.filter_var = tk.StringVar(value="Active")
        filter_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_var,
            values=["Active", "All", "Pending", "Under Investigation", "Resolved", "Dismissed"],
            state="readonly",
            width=20
        )
        filter_combo.pack(side="left", padx=(0, 10))
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())

        ttk.Button(
            filter_frame,
            text="↻ Refresh API",
            command=self.fetch_reports,
            style="Gold.TButton",
            cursor="hand2"
        ).pack(side="left")

        # Main Split Area (Left: Table, Right: Action Panel)
        main_body = tk.Frame(self.root, bg=BG_OFFWHITE, padx=22, pady=4)
        main_body.pack(fill="both", expand=True)

        # Left Table Frame
        table_frame = tk.Frame(main_body, bg="#FFFFFF", highlightbackground=BORDER_SUBTLE, highlightthickness=1)
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 15), pady=(0, 16))

        columns = ("id", "title", "category", "complainant", "status", "created_at")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Incident Title")
        self.tree.heading("category", text="Category")
        self.tree.heading("complainant", text="Complainant")
        self.tree.heading("status", text="Status")
        self.tree.heading("created_at", text="Date Filed")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("title", width=215)
        self.tree.column("category", width=130)
        self.tree.column("complainant", width=120)
        self.tree.column("status", width=130, anchor="center")
        self.tree.column("created_at", width=130, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        # Right Case Management Panel
        detail_panel = tk.Frame(
            main_body,
            bg="#FFFFFF",
            width=350,
            padx=18,
            pady=18,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1
        )
        detail_panel.pack(side="right", fill="y", pady=(0, 16))
        detail_panel.pack_propagate(False)

        tk.Label(
            detail_panel,
            text="Case Review & Action",
            font=("Helvetica", 12, "bold"),
            bg="#FFFFFF",
            fg=PRIMARY_MAROON
        ).pack(anchor="w", pady=(0, 10))

        self.case_header_lbl = tk.Label(
            detail_panel,
            text="Select a report from the table",
            font=("Helvetica", 10, "bold"),
            bg="#FFFFFF",
            fg=TEXT_CHARCOAL,
            wraplength=310,
            justify="left"
        )
        self.case_header_lbl.pack(anchor="w", pady=(0, 4))

        self.case_meta_lbl = tk.Label(
            detail_panel,
            text="",
            font=("Helvetica", 9),
            bg="#FFFFFF",
            fg="#64748B",
            wraplength=310,
            justify="left"
        )
        self.case_meta_lbl.pack(anchor="w", pady=(0, 10))

        tk.Label(detail_panel, text="Incident Description:", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.desc_text = tk.Text(
            detail_panel,
            height=5,
            font=("Helvetica", 9),
            bg=BG_OFFWHITE,
            fg=TEXT_CHARCOAL,
            relief="solid",
            bd=1,
            wrap="word",
            state="disabled"
        )
        self.desc_text.pack(fill="x", pady=(4, 12))

        tk.Label(detail_panel, text="Update Case Status:", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.status_var = tk.StringVar(value="Pending")
        self.status_combo = ttk.Combobox(
            detail_panel,
            textvariable=self.status_var,
            values=["Pending", "Under Investigation", "Resolved", "Dismissed"],
            state="readonly"
        )
        self.status_combo.pack(fill="x", pady=(4, 12))

        tk.Label(detail_panel, text="Official Barangay Remarks:", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.remarks_text = tk.Text(
            detail_panel,
            height=5,
            font=("Helvetica", 9),
            bg="#FFFFFF",
            fg=TEXT_CHARCOAL,
            relief="solid",
            bd=1,
            wrap="word"
        )
        self.remarks_text.pack(fill="x", pady=(4, 15))

        self.save_btn = ttk.Button(
            detail_panel,
            text="Save & Sync to Web Portal",
            command=self.update_selected_report,
            style="Success.TButton",
            cursor="hand2"
        )
        self.save_btn.pack(fill="x")

        self.fetch_reports()

    # ================= API DATA LOGIC =================
    def fetch_reports(self):
        try:
            res = requests.get(f"{API_BASE_URL}/reports/", timeout=5)
            data = res.json()
            if res.status_code == 200 and data.get("status") == "success":
                self.all_reports = data.get("reports", [])
                self.update_stats()
                self.apply_filter()
        except Exception as e:
            messagebox.showerror("API Error", f"Failed to fetch reports from Django:\n{e}")

    def update_stats(self):
        total = len(self.all_reports)
        pending = sum(1 for r in self.all_reports if r["status"] == "Pending")
        investigating = sum(1 for r in self.all_reports if r["status"] == "Under Investigation")
        resolved = sum(1 for r in self.all_reports if r["status"] == "Resolved")
        dismissed = sum(1 for r in self.all_reports if r["status"] == "Dismissed")
        self.stats_label.config(
            text=f"Total: {total}  |  Pending: {pending}  |  Investigating: {investigating}  |  Resolved: {resolved}  |  Dismissed: {dismissed}"
        )

    def apply_filter(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_filter = self.filter_var.get()
        for r in self.all_reports:
            if selected_filter == "Active":
                if r["status"] in ("Pending", "Under Investigation"):
                    self.tree.insert("", "end", values=(
                        r["id"], r["title"], r["category"], r["complainant"], r["status"], r["created_at"]
                    ))
            elif selected_filter == "All" or r["status"] == selected_filter:
                self.tree.insert("", "end", values=(
                    r["id"], r["title"], r["category"], r["complainant"], r["status"], r["created_at"]
                ))

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        report_id = int(values[0])

        report = next((r for r in self.all_reports if r["id"] == report_id), None)
        if not report:
            return

        self.selected_report_id = report_id
        self.case_header_lbl.config(text=f"Case #{report['id']}: {report['title']}")
        self.case_meta_lbl.config(text=f"By: {report['complainant']} | Location: {report['location']}")

        self.desc_text.config(state="normal")
        self.desc_text.delete("1.0", tk.END)
        self.desc_text.insert("1.0", report["description"])
        self.desc_text.config(state="disabled")

        self.status_var.set(report["status"])
        self.remarks_text.delete("1.0", tk.END)
        self.remarks_text.insert("1.0", report["admin_remarks"])

    def reset_right_panel(self):
        self.selected_report_id = None
        self.case_header_lbl.config(text="Select a report from the table")
        self.case_meta_lbl.config(text="")
        self.desc_text.config(state="normal")
        self.desc_text.delete("1.0", tk.END)
        self.desc_text.config(state="disabled")
        self.status_var.set("Pending")
        self.remarks_text.delete("1.0", tk.END)

    def update_selected_report(self):
        if not self.selected_report_id:
            messagebox.showwarning("No Selection", "Please select an incident report from the table first.")
            return

        new_status = self.status_var.get()
        new_remarks = self.remarks_text.get("1.0", tk.END).strip()

        try:
            res = requests.post(
                f"{API_BASE_URL}/reports/{self.selected_report_id}/update/",
                json={"status": new_status, "admin_remarks": new_remarks},
                timeout=5
            )
            data = res.json()
            if res.status_code == 200 and data.get("status") == "success":
                messagebox.showinfo(
                    "Synced",
                    f"Case #{self.selected_report_id} updated to '{new_status}'!\n"
                    "If Resolved or Dismissed, it is moved out of the Active queue and archived in its respective filter."
                )
                self.reset_right_panel()
                self.fetch_reports()
            else:
                messagebox.showerror("Update Failed", data.get("message", "Could not update report."))
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to sync update:\n{e}")

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = BarangayAdminApp(root)
    root.mainloop()