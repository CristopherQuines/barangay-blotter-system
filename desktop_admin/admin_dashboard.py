import io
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
        self.root.geometry("1180x730")
        self.root.minsize(1040, 650)
        self.root.configure(bg=BG_OFFWHITE)

        self.staff_name = ""
        self.active_tab = "reports"  # "reports" or "residents"
        self.all_reports = []
        self.all_residents = []
        self.selected_report = None
        self.selected_resident = None
        self.popup_photo_ref = None
        self.resident_preview_ref = None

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

        style.configure("Primary.TButton",
                        background=PRIMARY_MAROON,
                        foreground="#FAF9F6",
                        font=("Helvetica", 10, "bold"),
                        padding=(14, 8),
                        borderwidth=0)
        style.map("Primary.TButton", background=[("active", PRIMARY_MAROON_DARK)])

        style.configure("TabActive.TButton",
                        background=PRIMARY_MAROON,
                        foreground="#FAF9F6",
                        font=("Helvetica", 9, "bold"),
                        padding=(12, 6),
                        borderwidth=0)
        style.map("TabActive.TButton", background=[("active", PRIMARY_MAROON_DARK)])

        style.configure("TabInactive.TButton",
                        background="#EAE3E0",
                        foreground=TEXT_CHARCOAL,
                        font=("Helvetica", 9, "bold"),
                        padding=(12, 6),
                        borderwidth=0)
        style.map("TabInactive.TButton", background=[("active", "#DCD3CF")])

        style.configure("Gold.TButton",
                        background=ACCENT_GOLD,
                        foreground="#FFFFFF",
                        font=("Helvetica", 9, "bold"),
                        padding=(10, 6),
                        borderwidth=0)
        style.map("Gold.TButton", background=[("active", ACCENT_GOLD_DARK)])

        style.configure("Outline.TButton",
                        background="#F1ECEA",
                        foreground=PRIMARY_MAROON,
                        font=("Helvetica", 8, "bold"),
                        padding=(8, 5),
                        borderwidth=1)
        style.map("Outline.TButton",
                  background=[("active", "#E5DCD8"), ("disabled", "#F8F6F5")],
                  foreground=[("disabled", "#A09A98")])

        style.configure("Danger.TButton",
                        background="#991B1B",
                        foreground="#FFFFFF",
                        font=("Helvetica", 9, "bold"),
                        padding=(12, 7),
                        borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#7F1D1D")])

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
                self.active_tab = "reports"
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

    # ================= MAIN SHELL & NAVIGATION =================
    def switch_tab(self, tab_name):
        self.active_tab = tab_name
        self.selected_report = None
        self.selected_resident = None
        self.show_dashboard()

    def show_dashboard(self):
        self.clear_window()

        # Top Header Bar (30% Maroon)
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

        # Navigation Switcher Bar (Separate Blotter Reports vs Resident Verification)
        nav_bar = tk.Frame(self.root, bg="#F2ECE9", padx=22, pady=8)
        nav_bar.pack(fill="x")

        ttk.Button(
            nav_bar,
            text="📋 Blotter Reports",
            command=lambda: self.switch_tab("reports"),
            style="TabActive.TButton" if self.active_tab == "reports" else "TabInactive.TButton",
            cursor="hand2"
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            nav_bar,
            text="🪪 Resident Accounts (Verified / Unverified)",
            command=lambda: self.switch_tab("residents"),
            style="TabActive.TButton" if self.active_tab == "residents" else "TabInactive.TButton",
            cursor="hand2"
        ).pack(side="left")

        ttk.Button(
            nav_bar,
            text="↻ Refresh API",
            command=self.fetch_all_data,
            style="Gold.TButton",
            cursor="hand2"
        ).pack(side="right")

        if self.active_tab == "reports":
            self.build_reports_view()
        else:
            self.build_residents_view()

        self.fetch_all_data()

    # ================= VIEW 1: BLOTTER REPORTS =================
    def build_reports_view(self):
        top_bar = tk.Frame(self.root, bg=BG_OFFWHITE, padx=22, pady=10)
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
            values=["Active", "All Reports", "Pending", "Under Investigation", "Resolved", "Dismissed"],
            state="readonly",
            width=20
        )
        filter_combo.pack(side="left")
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_reports_filter())

        main_body = tk.Frame(self.root, bg=BG_OFFWHITE, padx=22, pady=4)
        main_body.pack(fill="both", expand=True)

        table_frame = tk.Frame(main_body, bg="#FFFFFF", highlightbackground=BORDER_SUBTLE, highlightthickness=1)
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 15), pady=(0, 16))

        columns = ("id", "title", "category", "complainant", "verified", "status", "created_at")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Incident Title")
        self.tree.heading("category", text="Category")
        self.tree.heading("complainant", text="Complainant")
        self.tree.heading("verified", text="Resident ID")
        self.tree.heading("status", text="Status")
        self.tree.heading("created_at", text="Date Filed")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("title", width=210)
        self.tree.column("category", width=130)
        self.tree.column("complainant", width=115)
        self.tree.column("verified", width=95, anchor="center")
        self.tree.column("status", width=125, anchor="center")
        self.tree.column("created_at", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_report_select)

        detail_panel = tk.Frame(
            main_body,
            bg="#FFFFFF",
            width=365,
            padx=18,
            pady=16,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1
        )
        detail_panel.pack(side="right", fill="y", pady=(0, 16))
        detail_panel.pack_propagate(False)

        tk.Label(detail_panel, text="Case Review & Action", font=("Helvetica", 12, "bold"), bg="#FFFFFF", fg=PRIMARY_MAROON).pack(anchor="w", pady=(0, 8))

        self.case_header_lbl = tk.Label(detail_panel, text="Select a report from the table", font=("Helvetica", 10, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL, wraplength=325, justify="left")
        self.case_header_lbl.pack(anchor="w", pady=(0, 2))

        self.case_meta_lbl = tk.Label(detail_panel, text="", font=("Helvetica", 9), bg="#FFFFFF", fg="#64748B", wraplength=325, justify="left")
        self.case_meta_lbl.pack(anchor="w", pady=(0, 6))

        self.verify_badge_lbl = tk.Label(detail_panel, text="", font=("Helvetica", 8, "bold"), bg="#FFFFFF", fg="#64748B", padx=8, pady=3)
        self.verify_badge_lbl.pack(anchor="w", pady=(0, 8))

        media_btn_frame = tk.Frame(detail_panel, bg="#FFFFFF")
        media_btn_frame.pack(fill="x", pady=(0, 10))

        self.view_evidence_btn = ttk.Button(media_btn_frame, text="📎 View Evidence", command=self.open_evidence_popup, style="Outline.TButton", state="disabled", cursor="hand2")
        self.view_evidence_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.view_id_btn = ttk.Button(media_btn_frame, text="🪪 View Resident ID", command=self.open_resident_id_popup, style="Outline.TButton", state="disabled", cursor="hand2")
        self.view_id_btn.pack(side="left", fill="x", expand=True, padx=(4, 0))

        tk.Label(detail_panel, text="Incident Description:", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.desc_text = tk.Text(detail_panel, height=4, font=("Helvetica", 9), bg=BG_OFFWHITE, fg=TEXT_CHARCOAL, relief="solid", bd=1, wrap="word", state="disabled")
        self.desc_text.pack(fill="x", pady=(4, 10))

        tk.Label(detail_panel, text="Update Case Status:", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.status_var = tk.StringVar(value="Pending")
        self.status_combo = ttk.Combobox(detail_panel, textvariable=self.status_var, values=["Pending", "Under Investigation", "Resolved", "Dismissed"], state="readonly")
        self.status_combo.pack(fill="x", pady=(4, 10))

        tk.Label(detail_panel, text="Official Barangay Remarks:", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.remarks_text = tk.Text(detail_panel, height=4, font=("Helvetica", 9), bg="#FFFFFF", fg=TEXT_CHARCOAL, relief="solid", bd=1, wrap="word")
        self.remarks_text.pack(fill="x", pady=(4, 12))

        self.save_btn = ttk.Button(detail_panel, text="Save & Sync to Web Portal", command=self.update_selected_report, style="Success.TButton", cursor="hand2")
        self.save_btn.pack(fill="x")

    # ================= VIEW 2: RESIDENT ACCOUNTS (VERIFIED & UNVERIFIED) =================
    def build_residents_view(self):
        top_bar = tk.Frame(self.root, bg=BG_OFFWHITE, padx=22, pady=10)
        top_bar.pack(fill="x")

        self.res_stats_label = tk.Label(
            top_bar,
            text="Total Residents: 0 | Verified: 0 | Unverified: 0",
            font=("Helvetica", 10, "bold"),
            bg=BG_OFFWHITE,
            fg=PRIMARY_MAROON
        )
        self.res_stats_label.pack(side="left")

        filter_frame = tk.Frame(top_bar, bg=BG_OFFWHITE)
        filter_frame.pack(side="right")

        tk.Label(filter_frame, text="Account Status:", font=("Helvetica", 10, "bold"), bg=BG_OFFWHITE, fg=TEXT_CHARCOAL).pack(side="left", padx=(0, 6))
        self.res_filter_var = tk.StringVar(value="All Residents")
        res_filter_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.res_filter_var,
            values=["All Residents", "Unverified", "Verified"],
            state="readonly",
            width=18
        )
        res_filter_combo.pack(side="left")
        res_filter_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_residents_filter())

        main_body = tk.Frame(self.root, bg=BG_OFFWHITE, padx=22, pady=4)
        main_body.pack(fill="both", expand=True)

        # Left Residents Table
        table_frame = tk.Frame(main_body, bg="#FFFFFF", highlightbackground=BORDER_SUBTLE, highlightthickness=1)
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 15), pady=(0, 16))

        cols = ("id", "username", "full_name", "id_attached", "status", "joined")
        self.res_tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        self.res_tree.heading("id", text="ID")
        self.res_tree.heading("username", text="Username")
        self.res_tree.heading("full_name", text="Full Name")
        self.res_tree.heading("id_attached", text="ID Picture")
        self.res_tree.heading("status", text="Verification Status")
        self.res_tree.heading("joined", text="Date Registered")

        self.res_tree.column("id", width=45, anchor="center")
        self.res_tree.column("username", width=115)
        self.res_tree.column("full_name", width=155)
        self.res_tree.column("id_attached", width=110, anchor="center")
        self.res_tree.column("status", width=130, anchor="center")
        self.res_tree.column("joined", width=125, anchor="center")

        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.res_tree.yview)
        self.res_tree.configure(yscrollcommand=sb.set)
        self.res_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.res_tree.bind("<<TreeviewSelect>>", self.on_resident_select)

        # Right Resident ID Inspection & Verify / Cancel Panel
        res_panel = tk.Frame(
            main_body,
            bg="#FFFFFF",
            width=380,
            padx=18,
            pady=16,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1
        )
        res_panel.pack(side="right", fill="y", pady=(0, 16))
        res_panel.pack_propagate(False)

        tk.Label(res_panel, text="Resident ID Inspection", font=("Helvetica", 12, "bold"), bg="#FFFFFF", fg=PRIMARY_MAROON).pack(anchor="w", pady=(0, 6))

        self.res_header_lbl = tk.Label(res_panel, text="Select a resident from the table", font=("Helvetica", 10, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL, wraplength=340, justify="left")
        self.res_header_lbl.pack(anchor="w", pady=(0, 2))

        self.res_meta_lbl = tk.Label(res_panel, text="", font=("Helvetica", 9), bg="#FFFFFF", fg="#64748B", wraplength=340, justify="left")
        self.res_meta_lbl.pack(anchor="w", pady=(0, 8))

        # Image Preview Box
        preview_box = tk.Frame(res_panel, bg=BG_OFFWHITE, height=210, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
        preview_box.pack(fill="x", pady=(0, 10))
        preview_box.pack_propagate(False)

        self.res_img_lbl = tk.Label(preview_box, text="No Resident Selected", bg=BG_OFFWHITE, fg="#64748B", font=("Helvetica", 9))
        self.res_img_lbl.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(res_panel, text="Verification Note / Reason (sent to Resident):", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg=TEXT_CHARCOAL).pack(anchor="w")
        self.res_note_entry = ttk.Entry(res_panel, font=("Helvetica", 9))
        self.res_note_entry.pack(fill="x", pady=(4, 12), ipady=3)

        self.approve_res_btn = ttk.Button(
            res_panel,
            text="✓ Verify & Approve Resident",
            command=self.approve_selected_resident,
            style="Success.TButton",
            state="disabled",
            cursor="hand2"
        )
        self.approve_res_btn.pack(fill="x", pady=(0, 8))

        self.cancel_res_btn = ttk.Button(
            res_panel,
            text="✕ Cancel / Notify Resident (Missing or Invalid ID)",
            command=self.cancel_selected_resident,
            style="Danger.TButton",
            state="disabled",
            cursor="hand2"
        )
        self.cancel_res_btn.pack(fill="x")

    # ================= API FETCH & POPULATE =================
    def fetch_all_data(self):
        try:
            rep_res = requests.get(f"{API_BASE_URL}/reports/", timeout=5)
            rep_data = rep_res.json()
            if rep_res.status_code == 200 and rep_data.get("status") == "success":
                self.all_reports = rep_data.get("reports", [])

            usr_res = requests.get(f"{API_BASE_URL}/residents/", timeout=5)
            usr_data = usr_res.json()
            if usr_res.status_code == 200 and usr_data.get("status") == "success":
                self.all_residents = usr_data.get("residents", [])

            if self.active_tab == "reports":
                self.update_report_stats()
                self.apply_reports_filter()
            else:
                self.update_resident_stats()
                self.apply_residents_filter()
        except Exception as e:
            messagebox.showerror("API Error", f"Failed to fetch data from Django:\n{e}")

    # --- Reports Logic ---
    def update_report_stats(self):
        total = len(self.all_reports)
        pending = sum(1 for r in self.all_reports if r["status"] == "Pending")
        investigating = sum(1 for r in self.all_reports if r["status"] == "Under Investigation")
        resolved = sum(1 for r in self.all_reports if r["status"] == "Resolved")
        dismissed = sum(1 for r in self.all_reports if r["status"] == "Dismissed")
        self.stats_label.config(
            text=f"Total: {total}  |  Pending: {pending}  |  Investigating: {investigating}  |  Resolved: {resolved}  |  Dismissed: {dismissed}"
        )

    def apply_reports_filter(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_filter = self.filter_var.get()
        for r in self.all_reports:
            show_row = False
            if selected_filter == "Active":
                show_row = r["status"] in ("Pending", "Under Investigation")
            elif selected_filter == "All Reports" or r["status"] == selected_filter:
                show_row = True

            if show_row:
                ver_label = "✓ Verified" if r.get("resident_verified") else "⚠ Unverified"
                self.tree.insert("", "end", values=(
                    r["id"], r["title"], r["category"], r["complainant"], ver_label, r["status"], r["created_at"]
                ))

    def on_report_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        report_id = int(self.tree.item(selected[0], "values")[0])
        report = next((r for r in self.all_reports if r["id"] == report_id), None)
        if not report:
            return

        self.selected_report = report
        self.case_header_lbl.config(text=f"Case #{report['id']}: {report['title']}")
        self.case_meta_lbl.config(text=f"By: {report['complainant']} | Location: {report['location']}")

        if report.get("resident_verified"):
            self.verify_badge_lbl.config(text="✓ VERIFIED RESIDENT", bg="#DCFCE7", fg="#166534")
        else:
            self.verify_badge_lbl.config(text="⚠ UNVERIFIED RESIDENT — CHECK VALID ID", bg="#FEF3C7", fg="#92400E")

        self.view_evidence_btn.config(
            text="📎 View Evidence" if report.get("evidence_url") else "No Evidence Photo",
            state="normal" if report.get("evidence_url") else "disabled"
        )
        self.view_id_btn.config(
            text="🪪 View Resident ID" if report.get("valid_id_url") else "No ID Uploaded",
            state="normal" if report.get("valid_id_url") else "disabled"
        )

        self.desc_text.config(state="normal")
        self.desc_text.delete("1.0", tk.END)
        self.desc_text.insert("1.0", report["description"])
        self.desc_text.config(state="disabled")

        self.status_var.set(report["status"])
        self.remarks_text.delete("1.0", tk.END)
        self.remarks_text.insert("1.0", report["admin_remarks"])

    def update_selected_report(self):
        if not self.selected_report:
            messagebox.showwarning("No Selection", "Please select an incident report from the table first.")
            return

        report_id = self.selected_report["id"]
        new_status = self.status_var.get()
        new_remarks = self.remarks_text.get("1.0", tk.END).strip()

        try:
            res = requests.post(
                f"{API_BASE_URL}/reports/{report_id}/update/",
                json={"status": new_status, "admin_remarks": new_remarks},
                timeout=5
            )
            data = res.json()
            if res.status_code == 200 and data.get("status") == "success":
                messagebox.showinfo("Synced", f"Case #{report_id} updated to '{new_status}'!")
                self.selected_report = None
                self.fetch_all_data()
            else:
                messagebox.showerror("Update Failed", data.get("message", "Could not update report."))
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to sync update:\n{e}")

    # --- Residents Verification Logic ---
    def update_resident_stats(self):
        total = len(self.all_residents)
        verified = sum(1 for u in self.all_residents if u["is_verified"])
        unverified = total - verified
        self.res_stats_label.config(
            text=f"Total Residents: {total}  |  ✓ Verified: {verified}  |  ⚠ Unverified: {unverified}"
        )

    def apply_residents_filter(self):
        for item in self.res_tree.get_children():
            self.res_tree.delete(item)

        flt = self.res_filter_var.get()
        for u in self.all_residents:
            if flt == "Verified" and not u["is_verified"]:
                continue
            if flt == "Unverified" and u["is_verified"]:
                continue

            has_id = "📷 Uploaded" if u.get("valid_id_url") else "❌ No Picture"
            remarks = u.get("verification_remarks", "")
            if u["is_verified"]:
                status_lbl = "✓ Verified"
            elif "Cancelled" in remarks:
                status_lbl = "✕ Cancelled"
            else:
                status_lbl = "⚠ Pending Review"

            self.res_tree.insert("", "end", values=(
                u["id"], u["username"], u["full_name"], has_id, status_lbl, u["date_joined"]
            ))

    def on_resident_select(self, event):
        sel = self.res_tree.selection()
        if not sel:
            return
        uid = int(self.res_tree.item(sel[0], "values")[0])
        res_obj = next((u for u in self.all_residents if u["id"] == uid), None)
        if not res_obj:
            return

        self.selected_resident = res_obj
        remarks = res_obj.get("verification_remarks", "")
        if res_obj["is_verified"]:
            status_txt = "✓ VERIFIED RESIDENT"
        elif "Cancelled" in remarks:
            status_txt = "✕ CANCELLED (RESIDENT NOTIFIED)"
        else:
            status_txt = "⚠ UNVERIFIED"

        self.res_header_lbl.config(text=f"{res_obj['full_name']} (@{res_obj['username']})")
        self.res_meta_lbl.config(text=f"Status: {status_txt} | Email: {res_obj['email']}")

        self.res_note_entry.delete(0, tk.END)
        if not res_obj.get("valid_id_url"):
            self.res_note_entry.insert(0, "No Barangay ID picture uploaded. Please upload a valid ID.")
        elif "Cancelled" in remarks:
            self.res_note_entry.insert(0, remarks)
        else:
            self.res_note_entry.insert(0, "Invalid or unclear Barangay ID. Please upload a clear valid ID.")

        self.approve_res_btn.config(state="normal" if not res_obj["is_verified"] else "disabled")
        self.cancel_res_btn.config(state="normal")

        id_url = res_obj.get("valid_id_url")
        if id_url and PIL_AVAILABLE:
            try:
                img_res = requests.get(id_url, timeout=5)
                img_res.raise_for_status()
                pil_img = Image.open(io.BytesIO(img_res.content))
                pil_img.thumbnail((330, 195), Image.Resampling.LANCZOS)
                self.resident_preview_ref = ImageTk.PhotoImage(pil_img)
                self.res_img_lbl.config(image=self.resident_preview_ref, text="")
            except Exception:
                self.res_img_lbl.config(image="", text="Failed to load Barangay ID picture.")
        else:
            self.res_img_lbl.config(image="", text="❌ No Barangay ID Picture Uploaded")

    def approve_selected_resident(self):
        if not self.selected_resident:
            return
        uid = self.selected_resident["id"]
        try:
            res = requests.post(f"{API_BASE_URL}/residents/{uid}/verify/", timeout=5)
            data = res.json()
            if res.status_code == 200 and data.get("status") == "success":
                messagebox.showinfo("Verified", data.get("message", "Resident account verified!"))
                self.selected_resident = None
                self.fetch_all_data()
            else:
                messagebox.showerror("Error", data.get("message", "Failed to verify resident."))
        except Exception as e:
            messagebox.showerror("Connection Error", f"Error:\n{e}")

    def cancel_selected_resident(self):
        if not self.selected_resident:
            return
        uid = self.selected_resident["id"]
        reason = self.res_note_entry.get().strip() or "Verification Cancelled: Please upload a clear Barangay ID picture."
        try:
            res = requests.post(
                f"{API_BASE_URL}/residents/{uid}/reject/",
                json={"remarks": reason},
                timeout=5
            )
            data = res.json()
            if res.status_code == 200 and data.get("status") == "success":
                messagebox.showinfo("Cancelled & Notified", data.get("message", "Resident notified to upload ID."))
                self.selected_resident = None
                self.fetch_all_data()
            else:
                messagebox.showerror("Error", data.get("message", "Failed to cancel verification."))
        except Exception as e:
            messagebox.showerror("Connection Error", f"Error:\n{e}")

    # ================= REPORT MEDIA POPUPS =================
    def open_image_modal(self, title, image_url):
        if not PIL_AVAILABLE or not image_url:
            return
        try:
            res = requests.get(image_url, timeout=6)
            res.raise_for_status()
            pil_img = Image.open(io.BytesIO(res.content))
            pil_img.thumbnail((640, 480), Image.Resampling.LANCZOS)
            self.popup_photo_ref = ImageTk.PhotoImage(pil_img)
        except Exception as e:
            messagebox.showerror("Image Load Error", f"Could not load image:\n{e}")
            return

        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=BG_OFFWHITE)
        win.resizable(False, False)
        win.grab_set()

        header = tk.Frame(win, bg=PRIMARY_MAROON, padx=16, pady=10)
        header.pack(fill="x")
        tk.Label(header, text=title, font=("Helvetica", 11, "bold"), bg=PRIMARY_MAROON, fg="#FAF9F6").pack(anchor="w")

        img_frame = tk.Frame(win, bg="#FFFFFF", padx=14, pady=14)
        img_frame.pack(padx=16, pady=14)
        tk.Label(img_frame, image=self.popup_photo_ref, bg="#FFFFFF").pack()

        btn_bar = tk.Frame(win, bg=BG_OFFWHITE, padx=16, pady=12)
        btn_bar.pack(fill="x")
        ttk.Button(btn_bar, text="Close", command=win.destroy, style="Primary.TButton", cursor="hand2").pack(side="right")

    def open_evidence_popup(self):
        if self.selected_report and self.selected_report.get("evidence_url"):
            self.open_image_modal(f"Case #{self.selected_report['id']} — Evidence", self.selected_report["evidence_url"])

    def open_resident_id_popup(self):
        if self.selected_report and self.selected_report.get("valid_id_url"):
            self.open_image_modal(f"Resident Valid ID — {self.selected_report['complainant']}", self.selected_report["valid_id_url"])

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = BarangayAdminApp(root)
    root.mainloop()