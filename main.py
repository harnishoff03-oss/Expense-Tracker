import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import date, datetime
import csv
from collections import defaultdict

import database

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ---------------------------- THEME ----------------------------

NAVY = "#17243A"
NAVY_LIGHT = "#223653"
BLUE = "#4169E1"
BLUE_LIGHT = "#EAF0FF"
BG = "#F4F6FA"
WHITE = "#FFFFFF"
TEXT = "#202B3C"
MUTED = "#788397"
GREEN = "#159A75"
RED = "#D9534F"
PURPLE = "#8064A2"
BORDER = "#E4E9F1"
FONT = "Segoe UI"


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker | Personal Finance Manager")
        self.root.geometry("1360x850")
        self.root.minsize(1120, 720)
        self.root.configure(bg=BG)

        database.initialize_database()
        self.expenses = []
        self.selected_id = None
        self.active_page = "Dashboard"

        self.configure_styles()
        self.build_shell()
        self.show_page("Dashboard")
        self.refresh_data()

    # ---------------------------- STYLES ----------------------------

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            rowheight=34,
            borderwidth=0,
            font=(FONT, 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#EDF1F7",
            foreground=TEXT,
            relief="flat",
            font=(FONT, 9, "bold"),
            padding=(8, 10),
        )
        style.map(
            "Treeview",
            background=[("selected", BLUE_LIGHT)],
            foreground=[("selected", TEXT)],
        )
        style.configure(
            "TCombobox",
            padding=7,
            fieldbackground=WHITE,
            background=WHITE,
        )
        style.configure(
            "TEntry",
            padding=8,
            fieldbackground=WHITE,
        )

    # ---------------------------- APP SHELL ----------------------------

    def build_shell(self):
        self.sidebar = tk.Frame(self.root, bg=NAVY, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=NAVY)
        brand.pack(fill="x", padx=20, pady=(28, 34))
        tk.Label(
            brand, text="◈", font=(FONT, 27, "bold"),
            bg=NAVY, fg="#8EAEFF"
        ).pack(side="left")
        tk.Label(
            brand, text="  Expense\n  Tracker",
            font=(FONT, 15, "bold"), bg=NAVY, fg=WHITE,
            justify="left"
        ).pack(side="left")

        tk.Label(
            self.sidebar, text="WORKSPACE",
            font=(FONT, 8, "bold"), bg=NAVY, fg="#8D9BB0"
        ).pack(anchor="w", padx=22, pady=(0, 10))

        self.nav_buttons = {}
        for page, icon in [
            ("Dashboard", "▦"),
            ("Transactions", "⇄"),
            ("Analytics", "◔"),
            ("Finance", "₹"),
            ("Reports", "▤"),
        ]:
            button = tk.Button(
                self.sidebar,
                text=f"   {icon}    {page}",
                command=lambda p=page: self.show_page(p),
                anchor="w",
                font=(FONT, 10, "bold"),
                bg=NAVY,
                fg="#D7DFEA",
                activebackground=NAVY_LIGHT,
                activeforeground=WHITE,
                relief="flat",
                bd=0,
                padx=12,
                pady=13,
                cursor="hand2",
            )
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[page] = button

        tk.Frame(self.sidebar, bg="#34445D", height=1).pack(
            fill="x", padx=20, pady=20
        )
        tk.Label(
            self.sidebar,
            text="PERSONAL FINANCE\nMANAGEMENT",
            font=(FONT, 8, "bold"),
            bg=NAVY,
            fg="#8D9BB0",
            justify="left",
        ).pack(side="bottom", anchor="w", padx=22, pady=22)

        self.main_area = tk.Frame(self.root, bg=BG)
        self.main_area.pack(side="left", fill="both", expand=True)

        self.topbar = tk.Frame(
            self.main_area, bg=WHITE, height=68,
            highlightbackground=BORDER, highlightthickness=1
        )
        self.topbar.pack(fill="x")
        self.topbar.pack_propagate(False)

        self.page_title = tk.Label(
            self.topbar, text="Dashboard",
            font=(FONT, 17, "bold"), bg=WHITE, fg=TEXT
        )
        self.page_title.pack(side="left", padx=28)

        self.today_label = tk.Label(
            self.topbar,
            text=date.today().strftime("%A, %d %B %Y"),
            font=(FONT, 9), bg=WHITE, fg=MUTED
        )
        self.today_label.pack(side="right", padx=28)

        self.page_host = tk.Frame(self.main_area, bg=BG)
        self.page_host.pack(fill="both", expand=True, padx=24, pady=22)

    def show_page(self, page):
        self.active_page = page
        self.page_title.config(text=page)
        for name, button in self.nav_buttons.items():
            button.config(
                bg=NAVY_LIGHT if name == page else NAVY,
                fg=WHITE if name == page else "#D7DFEA",
            )

        for child in self.page_host.winfo_children():
            child.destroy()

        if page == "Dashboard":
            self.build_dashboard_page()
        elif page == "Transactions":
            self.build_transactions_page()
        elif page == "Analytics":
            self.build_analytics_page()
        elif page == "Finance":
            self.build_finance_page()
        else:
            self.build_reports_page()

        self.refresh_data()

    # ---------------------------- REUSABLE UI ----------------------------

    def make_card(self, parent, title, value, accent, note=""):
        card = tk.Frame(
            parent, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        tk.Frame(card, bg=accent, height=4).pack(fill="x")
        inner = tk.Frame(card, bg=WHITE)
        inner.pack(fill="both", expand=True, padx=17, pady=14)
        tk.Label(
            inner, text=title.upper(), bg=WHITE, fg=MUTED,
            font=(FONT, 8, "bold")
        ).pack(anchor="w")
        value_label = tk.Label(
            inner, text=value, bg=WHITE, fg=accent,
            font=(FONT, 21, "bold")
        )
        value_label.pack(anchor="w", pady=(7, 3))
        note_label = tk.Label(
            inner, text=note, bg=WHITE, fg=MUTED,
            font=(FONT, 8)
        )
        note_label.pack(anchor="w")
        card.value_label = value_label
        card.note_label = note_label
        return card

    def section_title(self, parent, title, subtitle=None):
        box = tk.Frame(parent, bg=BG)
        box.pack(fill="x", pady=(0, 12))
        tk.Label(
            box, text=title, bg=BG, fg=TEXT,
            font=(FONT, 13, "bold")
        ).pack(anchor="w")
        if subtitle:
            tk.Label(
                box, text=subtitle, bg=BG, fg=MUTED,
                font=(FONT, 9)
            ).pack(anchor="w", pady=(3, 0))
        return box

    def make_button(self, parent, text, command, color=BLUE, compact=False):
        return tk.Button(
            parent, text=text, command=command,
            bg=color, fg=WHITE, activebackground=color,
            activeforeground=WHITE, relief="flat", bd=0,
            font=(FONT, 9, "bold"),
            padx=14 if not compact else 10,
            pady=9 if not compact else 6,
            cursor="hand2",
        )

    # ---------------------------- DASHBOARD PAGE ----------------------------

    def build_dashboard_page(self):
        self.section_title(
            self.page_host,
            "Your financial overview",
            "A quick snapshot of your spending and monthly budget.",
        )

        cards = tk.Frame(self.page_host, bg=BG)
        cards.pack(fill="x", pady=(0, 18))
        self.dashboard_cards = [
            self.make_card(cards, "Total expenses", "₹ 0.00", BLUE, "All recorded transactions"),
            self.make_card(cards, "This month", "₹ 0.00", GREEN, "Spending in current month"),
            self.make_card(cards, "Transactions", "0", PURPLE, "Recorded expense entries"),
            self.make_card(cards, "Monthly budget", "Not set", RED, "Current month's limit"),
        ]
        for card in self.dashboard_cards:
            card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        self.dashboard_cards[-1].pack_configure(padx=0)

        summary = tk.Frame(self.page_host, bg=BG)
        summary.pack(fill="x", pady=(0, 18))

        self.budget_panel = tk.Frame(
            summary, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        self.budget_panel.pack(side="left", fill="both", expand=True, padx=(0, 9))
        tk.Label(
            self.budget_panel, text="MONTHLY BUDGET PROGRESS",
            bg=WHITE, fg=MUTED, font=(FONT, 8, "bold")
        ).pack(anchor="w", padx=17, pady=(14, 7))
        self.budget_status = tk.Label(
            self.budget_panel, text="Set a budget to track your spending.",
            bg=WHITE, fg=TEXT, font=(FONT, 10)
        )
        self.budget_status.pack(anchor="w", padx=17)
        self.budget_bar = ttk.Progressbar(
            self.budget_panel, orient="horizontal",
            mode="determinate", maximum=100
        )
        self.budget_bar.pack(fill="x", padx=17, pady=13)

        action_panel = tk.Frame(
            summary, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        action_panel.pack(side="left", fill="y", padx=(9, 0))
        tk.Label(
            action_panel, text="QUICK ACTIONS",
            bg=WHITE, fg=MUTED, font=(FONT, 8, "bold")
        ).pack(anchor="w", padx=17, pady=(14, 8))
        self.make_button(
            action_panel, "+ Add expense",
            lambda: self.show_page("Transactions")
        ).pack(fill="x", padx=17, pady=(0, 8))
        self.make_button(
            action_panel, "Set monthly budget",
            self.set_budget, color=GREEN
        ).pack(fill="x", padx=17, pady=(0, 14))

        charts = tk.Frame(self.page_host, bg=BG)
        charts.pack(fill="both", expand=True)
        self.dashboard_chart_frame = charts
        self.create_chart_widget(charts, compact=True)

    # ---------------------------- TRANSACTIONS PAGE ----------------------------

    def build_transactions_page(self):
        self.section_title(
            self.page_host,
            "Manage your expenses",
            "Add, update, search, filter and export your transactions.",
        )

        form = tk.Frame(
            self.page_host, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        form.pack(fill="x", pady=(0, 16))

        tk.Label(
            form, text="EXPENSE DETAILS", bg=WHITE, fg=MUTED,
            font=(FONT, 8, "bold")
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=16, pady=(13, 8))

        self.amount_var = tk.StringVar()
        self.description_var = tk.StringVar()
        self.category_var = tk.StringVar(value="Food")
        self.date_var = tk.StringVar(value=date.today().isoformat())

        fields = [
            ("Amount (₹)", self.amount_var, 18),
            ("Description", self.description_var, 25),
            ("Date (YYYY-MM-DD)", self.date_var, 18),
        ]
        for col, (label, variable, width) in enumerate(fields):
            tk.Label(
                form, text=label, bg=WHITE, fg=TEXT,
                font=(FONT, 9, "bold")
            ).grid(row=1, column=col, sticky="w", padx=16)
            ttk.Entry(
                form, textvariable=variable, width=width
            ).grid(row=2, column=col, sticky="ew", padx=16, pady=(5, 12))

        tk.Label(
            form, text="Category", bg=WHITE, fg=TEXT,
            font=(FONT, 9, "bold")
        ).grid(row=1, column=3, sticky="w", padx=16)
        ttk.Combobox(
            form, textvariable=self.category_var,
            values=[
                "Food", "Travel", "Shopping", "Education",
                "Entertainment", "Bills", "Health", "Other"
            ],
            state="readonly", width=18
        ).grid(row=2, column=3, sticky="ew", padx=16, pady=(5, 12))

        actions = tk.Frame(form, bg=WHITE)
        actions.grid(row=3, column=0, columnspan=4, sticky="w", padx=16, pady=(0, 14))
        self.make_button(actions, "Add expense", self.add_expense).pack(side="left", padx=(0, 8))
        self.make_button(actions, "Update selected", self.update_expense, color=GREEN).pack(side="left", padx=8)
        self.make_button(actions, "Clear form", self.clear_form, color="#718096").pack(side="left", padx=8)

        toolbar = tk.Frame(self.page_host, bg=BG)
        toolbar.pack(fill="x", pady=(0, 8))
        tk.Label(
            toolbar, text="Transaction history",
            bg=BG, fg=TEXT, font=(FONT, 12, "bold")
        ).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_table())
        ttk.Entry(toolbar, textvariable=self.search_var, width=20).pack(side="right", padx=(7, 0))
        tk.Label(toolbar, text="Search", bg=BG, fg=MUTED, font=(FONT, 9)).pack(side="right")

        filters = tk.Frame(self.page_host, bg=BG)
        filters.pack(fill="x", pady=(0, 10))

        self.category_filter_var = tk.StringVar(value="All Categories")
        self.category_filter = ttk.Combobox(
            filters, textvariable=self.category_filter_var,
            values=["All Categories", "Food", "Travel", "Shopping", "Education",
                    "Entertainment", "Bills", "Health", "Other"],
            width=17, state="readonly"
        )
        self.category_filter.pack(side="left", padx=(0, 8))
        self.category_filter.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        self.month_var = tk.StringVar(value="All Months")
        self.month_filter = ttk.Combobox(
            filters, textvariable=self.month_var,
            width=13, state="readonly"
        )
        self.month_filter.pack(side="left", padx=8)
        self.month_filter.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        self.year_var = tk.StringVar(value="All Years")
        self.year_filter = ttk.Combobox(
            filters, textvariable=self.year_var,
            width=11, state="readonly"
        )
        self.year_filter.pack(side="left", padx=8)
        self.year_filter.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        self.start_date_var = tk.StringVar()
        self.end_date_var = tk.StringVar()
        tk.Label(filters, text="From", bg=BG, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(12, 4))
        start_entry = ttk.Entry(filters, textvariable=self.start_date_var, width=12)
        start_entry.pack(side="left", padx=4)
        start_entry.bind("<Return>", lambda _e: self.refresh_table())
        tk.Label(filters, text="To", bg=BG, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(6, 4))
        end_entry = ttk.Entry(filters, textvariable=self.end_date_var, width=12)
        end_entry.pack(side="left", padx=4)
        end_entry.bind("<Return>", lambda _e: self.refresh_table())

        self.sort_var = tk.StringVar(value="Newest first")
        self.sort_filter = ttk.Combobox(
            filters, textvariable=self.sort_var,
            values=["Newest first", "Oldest first", "Highest amount", "Lowest amount"],
            width=17, state="readonly"
        )
        self.sort_filter.pack(side="left", padx=8)
        self.sort_filter.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        self.make_button(filters, "Apply dates", self.apply_date_filters, color=BLUE, compact=True).pack(side="left", padx=(8, 4))
        self.make_button(filters, "Reset filters", self.reset_filters, color="#718096", compact=True).pack(side="left", padx=4)

        table_box = tk.Frame(
            self.page_host, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        table_box.pack(fill="both", expand=True)

        columns = ("ID", "Amount", "Category", "Description", "Date")
        self.tree = ttk.Treeview(
            table_box, columns=columns,
            show="headings", selectmode="browse"
        )
        widths = {"ID": 55, "Amount": 130, "Category": 140, "Description": 300, "Date": 140}
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths[col], anchor="center")
        self.tree.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        scrollbar = ttk.Scrollbar(table_box, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y", pady=8)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.select_expense)

        footer = tk.Frame(self.page_host, bg=BG)
        footer.pack(fill="x", pady=(10, 0))
        self.make_button(footer, "Delete selected", self.delete_expense, color=RED).pack(side="left")
        self.result_count_label = tk.Label(
            footer, text="Showing 0 transactions",
            bg=BG, fg=MUTED, font=(FONT, 9)
        )
        self.result_count_label.pack(side="left", padx=16)
        self.make_button(footer, "Export CSV", self.export_csv, color=GREEN).pack(side="right")

    # ---------------------------- ANALYTICS PAGE ----------------------------

    def build_analytics_page(self):
        self.section_title(
            self.page_host,
            "Spending analytics",
            "Explore daily, weekly, monthly and yearly spending patterns.",
        )

        controls = tk.Frame(self.page_host, bg=BG)
        controls.pack(fill="x", pady=(0, 12))
        tk.Label(
            controls, text="Analysis period", bg=BG, fg=TEXT,
            font=(FONT, 9, "bold")
        ).pack(side="left", padx=(0, 8))
        self.analytics_period_var = tk.StringVar(value="Monthly")
        self.analytics_period_filter = ttk.Combobox(
            controls, textvariable=self.analytics_period_var,
            values=["Daily", "Weekly", "Monthly", "Yearly"],
            state="readonly", width=14
        )
        self.analytics_period_filter.pack(side="left")
        self.analytics_period_filter.bind(
            "<<ComboboxSelected>>", lambda _event: self.update_analytics()
        )

        self.analytics_summary = tk.Frame(self.page_host, bg=BG)
        self.analytics_summary.pack(fill="x", pady=(0, 14))
        self.analytics_cards = [
            self.make_card(self.analytics_summary, "Period spending", "₹ 0.00", BLUE, "Selected period"),
            self.make_card(self.analytics_summary, "Transactions", "0", PURPLE, "In selected period"),
            self.make_card(self.analytics_summary, "Daily average", "₹ 0.00", GREEN, "Average per calendar day"),
            self.make_card(self.analytics_summary, "Top category", "—", RED, "Highest spending category"),
        ]
        for card in self.analytics_cards:
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.analytics_cards[-1].pack_configure(padx=0)

        self.analytics_chart_frame = tk.Frame(self.page_host, bg=BG)
        self.analytics_chart_frame.pack(fill="both", expand=True)
        self.create_chart_widget(self.analytics_chart_frame, compact=False)

    # ---------------------------- FINANCIAL MANAGEMENT PAGE ----------------------------

    def build_finance_page(self):
        self.section_title(
            self.page_host,
            "Financial management",
            "Track income, understand monthly savings and monitor financial goals.",
        )

        current_month = date.today().strftime("%Y-%m")
        month_frame = tk.Frame(self.page_host, bg=BG)
        month_frame.pack(fill="x", pady=(0, 12))
        tk.Label(month_frame, text="Reporting month", bg=BG, fg=TEXT,
                 font=(FONT, 9, "bold")).pack(side="left", padx=(0, 8))
        self.finance_month_var = tk.StringVar(value=current_month)
        month_entry = ttk.Entry(month_frame, textvariable=self.finance_month_var, width=12)
        month_entry.pack(side="left")
        self.make_button(month_frame, "Refresh", self.refresh_finance, compact=True).pack(side="left", padx=8)
        tk.Label(month_frame, text="Format: YYYY-MM", bg=BG, fg=MUTED,
                 font=(FONT, 8)).pack(side="left", padx=4)

        cards_frame = tk.Frame(self.page_host, bg=BG)
        cards_frame.pack(fill="x", pady=(0, 12))
        self.finance_cards = [
            self.make_card(cards_frame, "Monthly income", "₹ 0.00", GREEN, "Income recorded this month"),
            self.make_card(cards_frame, "Monthly expenses", "₹ 0.00", RED, "Expenses recorded this month"),
            self.make_card(cards_frame, "Net savings", "₹ 0.00", BLUE, "Income minus expenses"),
            self.make_card(cards_frame, "Savings rate", "0.0%", PURPLE, "Net savings / income"),
        ]
        for card in self.finance_cards:
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.finance_cards[-1].pack_configure(padx=0)

        self.finance_alert = tk.Label(
            self.page_host, text="", bg=BG, fg=TEXT,
            font=(FONT, 9, "bold"), anchor="w", justify="left"
        )
        self.finance_alert.pack(fill="x", pady=(0, 10))

        panels = tk.Frame(self.page_host, bg=BG)
        panels.pack(fill="both", expand=True)
        left = tk.Frame(panels, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.Frame(panels, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))

        tk.Label(left, text="INCOME TRACKER", bg=WHITE, fg=MUTED,
                 font=(FONT, 8, "bold")).pack(anchor="w", padx=14, pady=(12, 6))
        income_form = tk.Frame(left, bg=WHITE)
        income_form.pack(fill="x", padx=12)
        self.income_amount_var = tk.StringVar()
        self.income_source_var = tk.StringVar()
        self.income_date_var = tk.StringVar(value=date.today().isoformat())
        for col, (label, var, width) in enumerate([
            ("Amount (₹)", self.income_amount_var, 12),
            ("Source", self.income_source_var, 16),
            ("Date", self.income_date_var, 12),
        ]):
            tk.Label(income_form, text=label, bg=WHITE, fg=TEXT,
                     font=(FONT, 8, "bold")).grid(row=0, column=col, sticky="w", padx=3)
            ttk.Entry(income_form, textvariable=var, width=width).grid(
                row=1, column=col, sticky="ew", padx=3, pady=(3, 7))
        self.make_button(income_form, "Add income", self.add_income, color=GREEN,
                         compact=True).grid(row=1, column=3, padx=4)
        income_columns = ("ID", "Amount", "Source", "Date")
        self.income_tree = ttk.Treeview(left, columns=income_columns, show="headings", height=7)
        for col, width in zip(income_columns, (40, 95, 130, 95)):
            self.income_tree.heading(col, text=col)
            self.income_tree.column(col, width=width, anchor="center")
        self.income_tree.pack(fill="both", expand=True, padx=10, pady=(6, 5))
        self.make_button(left, "Delete selected income", self.delete_income,
                         color=RED, compact=True).pack(anchor="w", padx=12, pady=(0, 10))

        tk.Label(right, text="SAVINGS GOALS", bg=WHITE, fg=MUTED,
                 font=(FONT, 8, "bold")).pack(anchor="w", padx=14, pady=(12, 6))
        goal_form = tk.Frame(right, bg=WHITE)
        goal_form.pack(fill="x", padx=12)
        self.goal_name_var = tk.StringVar()
        self.goal_target_var = tk.StringVar()
        self.goal_deadline_var = tk.StringVar()
        for col, (label, var, width) in enumerate([
            ("Goal name", self.goal_name_var, 15),
            ("Target (₹)", self.goal_target_var, 12),
            ("Target date", self.goal_deadline_var, 12),
        ]):
            tk.Label(goal_form, text=label, bg=WHITE, fg=TEXT,
                     font=(FONT, 8, "bold")).grid(row=0, column=col, sticky="w", padx=3)
            ttk.Entry(goal_form, textvariable=var, width=width).grid(
                row=1, column=col, sticky="ew", padx=3, pady=(3, 7))
        self.make_button(goal_form, "Add goal", self.add_goal, color=BLUE,
                         compact=True).grid(row=1, column=3, padx=4)
        goal_columns = ("ID", "Goal", "Saved", "Target", "Progress")
        self.goal_tree = ttk.Treeview(right, columns=goal_columns, show="headings", height=7)
        for col, width in zip(goal_columns, (35, 105, 75, 75, 75)):
            self.goal_tree.heading(col, text=col)
            self.goal_tree.column(col, width=width, anchor="center")
        self.goal_tree.pack(fill="both", expand=True, padx=10, pady=(6, 5))
        goal_actions = tk.Frame(right, bg=WHITE)
        goal_actions.pack(fill="x", padx=12, pady=(0, 10))
        self.make_button(goal_actions, "Add savings", self.add_goal_savings,
                         color=GREEN, compact=True).pack(side="left", padx=(0, 6))
        self.make_button(goal_actions, "Delete goal", self.delete_goal,
                         color=RED, compact=True).pack(side="left")

        self.refresh_finance()

    def refresh_finance(self):
        if not hasattr(self, "finance_cards"):
            return
        month = self.finance_month_var.get().strip()
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            messagebox.showerror("Invalid month", "Enter the month as YYYY-MM.", parent=self.root)
            return
        incomes = database.get_all_incomes()
        monthly_income = sum(float(row[1]) for row in incomes if row[3].startswith(month))
        monthly_expenses = sum(float(row[1]) for row in self.expenses if row[4].startswith(month))
        net = monthly_income - monthly_expenses
        savings_rate = (net / monthly_income * 100) if monthly_income > 0 else 0
        values = [f"₹ {monthly_income:,.2f}", f"₹ {monthly_expenses:,.2f}",
                  f"₹ {net:,.2f}", f"{savings_rate:.1f}%"]
        notes = [f"Income in {month}", f"Expenses in {month}",
                 "Positive means you saved", "Net savings divided by income"]
        for card, value, note in zip(self.finance_cards, values, notes):
            card.value_label.config(text=value)
            card.note_label.config(text=note)
        budget = database.get_monthly_budget(month)
        if budget > 0:
            usage = monthly_expenses / budget * 100
            if usage >= 100:
                alert, color = f"Budget alert: spending is {usage:.1f}% of your ₹{budget:,.2f} limit.", RED
            elif usage >= 80:
                alert, color = f"Budget warning: {usage:.1f}% of your monthly budget has been used.", "#C18422"
            else:
                alert, color = f"Budget status: {usage:.1f}% used; ₹{budget-monthly_expenses:,.2f} remaining.", GREEN
        else:
            alert, color = "No budget set for this month. Set a monthly budget from the Dashboard.", MUTED
        self.finance_alert.config(text=alert, fg=color)

        for item in self.income_tree.get_children():
            self.income_tree.delete(item)
        for row in incomes:
            if row[3].startswith(month):
                self.income_tree.insert("", "end", values=(row[0], f"{float(row[1]):,.2f}", row[2], row[3]))

        for item in self.goal_tree.get_children():
            self.goal_tree.delete(item)
        for row in database.get_all_goals():
            progress = min(float(row[3]) / float(row[2]) * 100, 100) if float(row[2]) else 0
            self.goal_tree.insert("", "end", values=(row[0], row[1], f"{float(row[3]):,.0f}",
                                                       f"{float(row[2]):,.0f}", f"{progress:.0f}%"))

    def add_income(self):
        try:
            amount = float(self.income_amount_var.get().strip())
            if amount <= 0:
                raise ValueError
            income_date = datetime.strptime(self.income_date_var.get().strip(), "%Y-%m-%d").date().isoformat()
        except ValueError:
            messagebox.showerror("Invalid income", "Enter an amount above zero and a date in YYYY-MM-DD format.", parent=self.root)
            return
        source = self.income_source_var.get().strip()
        if not source:
            messagebox.showerror("Missing source", "Enter where this income came from.", parent=self.root)
            return
        database.add_income(amount, source, income_date)
        self.income_amount_var.set("")
        self.income_source_var.set("")
        self.refresh_finance()
        messagebox.showinfo("Income saved", "Income was recorded successfully.", parent=self.root)

    def delete_income(self):
        selected = self.income_tree.selection()
        if not selected:
            messagebox.showwarning("Select income", "Select an income entry first.", parent=self.root)
            return
        income_id = int(self.income_tree.item(selected[0], "values")[0])
        if messagebox.askyesno("Confirm deletion", "Delete this income entry?", parent=self.root):
            database.delete_income(income_id)
            self.refresh_finance()

    def add_goal(self):
        name = self.goal_name_var.get().strip()
        try:
            target = float(self.goal_target_var.get().strip())
            deadline_text = self.goal_deadline_var.get().strip()
            if target <= 0:
                raise ValueError
            if deadline_text:
                datetime.strptime(deadline_text, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid goal", "Enter a positive target and a valid optional date (YYYY-MM-DD).", parent=self.root)
            return
        if not name:
            messagebox.showerror("Missing goal", "Enter a name for your savings goal.", parent=self.root)
            return
        database.add_goal(name, target, deadline_text or None)
        self.goal_name_var.set("")
        self.goal_target_var.set("")
        self.goal_deadline_var.set("")
        self.refresh_finance()
        messagebox.showinfo("Goal created", "Your savings goal was created.", parent=self.root)

    def add_goal_savings(self):
        selected = self.goal_tree.selection()
        if not selected:
            messagebox.showwarning("Select goal", "Select a savings goal first.", parent=self.root)
            return
        goal_id = int(self.goal_tree.item(selected[0], "values")[0])
        amount = simpledialog.askfloat("Add savings", "Amount to add to this goal (₹):",
                                       minvalue=0.01, parent=self.root)
        if amount is not None:
            database.add_goal_savings(goal_id, amount)
            self.refresh_finance()

    def delete_goal(self):
        selected = self.goal_tree.selection()
        if not selected:
            messagebox.showwarning("Select goal", "Select a savings goal first.", parent=self.root)
            return
        goal_id = int(self.goal_tree.item(selected[0], "values")[0])
        if messagebox.askyesno("Confirm deletion", "Delete this savings goal?", parent=self.root):
            database.delete_goal(goal_id)
            self.refresh_finance()

    # ---------------------------- REPORTS & EXPORTS ----------------------------

    def build_reports_page(self):
        self.section_title(
            self.page_host,
            "Reports & exports",
            "Generate shareable PDF reports and structured Excel workbooks for your finances.",
        )

        filter_card = tk.Frame(self.page_host, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        filter_card.pack(fill="x", pady=(0, 14))
        tk.Label(filter_card, text="REPORT PERIOD", bg=WHITE, fg=MUTED,
                 font=(FONT, 8, "bold")).pack(anchor="w", padx=16, pady=(13, 5))
        controls = tk.Frame(filter_card, bg=WHITE)
        controls.pack(fill="x", padx=14, pady=(0, 14))
        tk.Label(controls, text="Month (YYYY-MM; leave blank for all records)",
                 bg=WHITE, fg=TEXT, font=(FONT, 9, "bold")).pack(side="left", padx=(0, 8))
        self.report_month_var = tk.StringVar(value=date.today().strftime("%Y-%m"))
        ttk.Entry(controls, textvariable=self.report_month_var, width=14).pack(side="left")
        self.make_button(controls, "Use all records", self.clear_report_period,
                         color="#718096", compact=True).pack(side="left", padx=8)

        cards = tk.Frame(self.page_host, bg=BG)
        cards.pack(fill="x", pady=(0, 14))
        for title, desc, color, command in [
            ("PDF FINANCIAL REPORT", "Printable summary with income, expenses, savings and transaction details.", RED, self.export_report_pdf),
            ("EXCEL WORKBOOK", "Separate worksheets for summary, expenses, income, budgets and goals.", GREEN, self.export_report_excel),
            ("CSV TRANSACTIONS", "Portable transaction data for spreadsheet and analysis tools.", BLUE, self.export_report_csv),
        ]:
            card = tk.Frame(cards, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(card, text=title, bg=WHITE, fg=TEXT, font=(FONT, 10, "bold")).pack(anchor="w", padx=14, pady=(14, 6))
            tk.Label(card, text=desc, bg=WHITE, fg=MUTED, font=(FONT, 8),
                     wraplength=250, justify="left").pack(anchor="w", padx=14, pady=(0, 12))
            self.make_button(card, "Export", command, color=color, compact=True).pack(anchor="w", padx=14, pady=(0, 14))

        note = tk.Frame(self.page_host, bg=BLUE_LIGHT, highlightbackground=BORDER, highlightthickness=1)
        note.pack(fill="x")
        tk.Label(note, text="REPORT CONTENTS", bg=BLUE_LIGHT, fg=BLUE,
                 font=(FONT, 8, "bold")).pack(anchor="w", padx=15, pady=(12, 4))
        tk.Label(note, text="The report includes recorded expenses, income entries, monthly budgets, savings goals, "
                 "and a summary of income, spending and net savings for the selected period.",
                 bg=BLUE_LIGHT, fg=TEXT, font=(FONT, 9), wraplength=850, justify="left").pack(
                     anchor="w", padx=15, pady=(0, 12))

    def clear_report_period(self):
        self.report_month_var.set("")

    def _report_data(self):
        month = self.report_month_var.get().strip() if hasattr(self, "report_month_var") else ""
        if month:
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                messagebox.showerror("Invalid period", "Enter the report month as YYYY-MM, or leave it blank for all records.", parent=self.root)
                return None

        expenses = [r for r in database.get_all_expenses() if not month or str(r[4]).startswith(month)]
        incomes = [r for r in database.get_all_incomes() if not month or str(r[3]).startswith(month)]
        budgets = [r for r in database.get_all_budgets() if not month or str(r[1]).startswith(month)]
        goals = database.get_all_goals()
        expense_total = sum(float(r[1]) for r in expenses)
        income_total = sum(float(r[1]) for r in incomes)
        return {
            "month": month or "All records", "expenses": expenses, "incomes": incomes,
            "budgets": budgets, "goals": goals, "expense_total": expense_total,
            "income_total": income_total, "net_savings": income_total - expense_total,
        }

    def export_report_pdf(self):
        data = self._report_data()
        if data is None:
            return
        filename = filedialog.asksaveasfilename(
            parent=self.root, defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")], initialfile="personal_finance_report.pdf")
        if not filename:
            return
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import mm
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

            doc = SimpleDocTemplate(filename, pagesize=A4, rightMargin=16*mm, leftMargin=16*mm,
                                    topMargin=16*mm, bottomMargin=16*mm)
            styles = getSampleStyleSheet()
            styles.add(ParagraphStyle(name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=10))
            story = [Paragraph("Personal Finance Report", styles["Title"]),
                     Paragraph(f"Reporting period: {data['month']}", styles["Heading2"]), Spacer(1, 8)]
            summary = [["Metric", "Amount (INR)"],
                       ["Total income", f"{data['income_total']:,.2f}"],
                       ["Total expenses", f"{data['expense_total']:,.2f}"],
                       ["Net savings", f"{data['net_savings']:,.2f}"]]
            t = Table(summary, colWidths=[85*mm, 70*mm])
            t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#223653")),
                                   ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                                   ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                                   ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#D8DEE8")),
                                   ("PADDING", (0,0), (-1,-1), 7)]))
            story += [t, Spacer(1, 14), Paragraph("Expense transactions", styles["Heading2"])]
            expense_rows = [["ID", "Date", "Category", "Description", "Amount"]]
            expense_rows += [[str(r[0]), str(r[4]), str(r[2]), str(r[3] or ""), f"{float(r[1]):,.2f}"] for r in data["expenses"]]
            if len(expense_rows) == 1:
                expense_rows.append(["-", "-", "No expense records", "", "0.00"])
            et = Table(expense_rows, repeatRows=1, colWidths=[12*mm, 25*mm, 30*mm, 75*mm, 28*mm])
            et.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#EAF0FF")),
                                    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                                    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#D8DEE8")),
                                    ("FONTSIZE", (0,0), (-1,-1), 8), ("PADDING", (0,0), (-1,-1), 5)]))
            story += [et, Spacer(1, 12), Paragraph("Income entries", styles["Heading2"])]
            income_rows = [["ID", "Date", "Source", "Amount"]]
            income_rows += [[str(r[0]), str(r[3]), str(r[2]), f"{float(r[1]):,.2f}"] for r in data["incomes"]]
            if len(income_rows) == 1:
                income_rows.append(["-", "-", "No income records", "0.00"])
            it = Table(income_rows, repeatRows=1, colWidths=[18*mm, 35*mm, 85*mm, 32*mm])
            it.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#EAF7F2")),
                                    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                                    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#D8DEE8")),
                                    ("FONTSIZE", (0,0), (-1,-1), 8), ("PADDING", (0,0), (-1,-1), 5)]))
            story += [it, Spacer(1, 12), Paragraph("Savings goals", styles["Heading2"])]
            goal_rows = [["Goal", "Saved", "Target", "Deadline"]]
            goal_rows += [[str(r[1]), f"{float(r[3]):,.2f}", f"{float(r[2]):,.2f}", str(r[4] or "-")] for r in data["goals"]]
            if len(goal_rows) == 1:
                goal_rows.append(["No savings goals", "0.00", "0.00", "-"])
            gt = Table(goal_rows, repeatRows=1, colWidths=[65*mm, 35*mm, 35*mm, 35*mm])
            gt.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#F1ECF8")),
                                    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                                    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#D8DEE8")),
                                    ("FONTSIZE", (0,0), (-1,-1), 8), ("PADDING", (0,0), (-1,-1), 5)]))
            story += [gt, Spacer(1, 12), Paragraph("Monthly budgets", styles["Heading2"])]
            budget_rows = [["Month", "Budget amount"]]
            budget_rows += [[str(r[1]), f"{float(r[2]):,.2f}"] for r in data["budgets"]]
            if len(budget_rows) == 1:
                budget_rows.append(["No budgets recorded", "0.00"])
            bt = Table(budget_rows, repeatRows=1, colWidths=[80*mm, 80*mm])
            bt.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#FFF4E5")),
                                    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                                    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#D8DEE8")),
                                    ("FONTSIZE", (0,0), (-1,-1), 8), ("PADDING", (0,0), (-1,-1), 5)]))
            story.append(bt)
            doc.build(story)
            messagebox.showinfo("PDF exported", "Your financial PDF report was created successfully.", parent=self.root)
        except ImportError:
            messagebox.showerror("Missing package", "Install ReportLab with: python -m pip install reportlab", parent=self.root)
        except Exception as exc:
            messagebox.showerror("PDF export failed", str(exc), parent=self.root)

    def export_report_excel(self):
        data = self._report_data()
        if data is None:
            return
        filename = filedialog.asksaveasfilename(
            parent=self.root, defaultextension=".xlsx",
            filetypes=[("Excel workbooks", "*.xlsx")], initialfile="personal_finance_report.xlsx")
        if not filename:
            return
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            from openpyxl.utils import get_column_letter

            wb = Workbook()
            ws = wb.active
            ws.title = "Summary"
            summary_rows = [["Personal Finance Report"], ["Reporting period", data["month"]],
                            ["Total income (INR)", data["income_total"]],
                            ["Total expenses (INR)", data["expense_total"]],
                            ["Net savings (INR)", data["net_savings"]]]
            for row in summary_rows:
                ws.append(row)
            sheets = [
                ("Expenses", ["ID", "Amount", "Category", "Description", "Date"], data["expenses"]),
                ("Income", ["ID", "Amount", "Source", "Date"], data["incomes"]),
                ("Budgets", ["ID", "Month", "Amount"], data["budgets"]),
                ("Savings Goals", ["ID", "Goal", "Target", "Saved", "Deadline"], data["goals"]),
            ]
            for title, headers, rows in sheets:
                sh = wb.create_sheet(title)
                sh.append(headers)
                for row in rows:
                    sh.append(list(row))
            for sh in wb.worksheets:
                sh.freeze_panes = "A2" if sh.max_row > 1 else "A1"
                if sh.max_row > 1:
                    for cell in sh[1]:
                        cell.font = Font(bold=True, color="FFFFFF")
                        cell.fill = PatternFill("solid", fgColor="223653")
                        cell.alignment = Alignment(horizontal="center")
                for col in sh.columns:
                    letter = get_column_letter(col[0].column)
                    width = min(max(max(len(str(c.value or "")) for c in col) + 2, 12), 42)
                    sh.column_dimensions[letter].width = width
            wb.save(filename)
            messagebox.showinfo("Excel exported", "Your financial Excel workbook was created successfully.", parent=self.root)
        except ImportError:
            messagebox.showerror("Missing package", "Install openpyxl with: python -m pip install openpyxl", parent=self.root)
        except Exception as exc:
            messagebox.showerror("Excel export failed", str(exc), parent=self.root)

    def export_report_csv(self):
        data = self._report_data()
        if data is None:
            return
        filename = filedialog.asksaveasfilename(
            parent=self.root, defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")], initialfile="expense_transactions.csv")
        if not filename:
            return
        try:
            with open(filename, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Amount", "Category", "Description", "Date"])
                writer.writerows(data["expenses"])
            messagebox.showinfo("CSV exported", "Your expense transaction CSV was created successfully.", parent=self.root)
        except OSError as exc:
            messagebox.showerror("CSV export failed", str(exc), parent=self.root)

    # ---------------------------- CHARTS ----------------------------

    def create_chart_widget(self, parent, compact=False):
        chart_card = tk.Frame(
            parent, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        chart_card.pack(fill="both", expand=True)
        tk.Label(
            chart_card,
            text="SPENDING BREAKDOWN",
            bg=WHITE, fg=MUTED, font=(FONT, 8, "bold")
        ).pack(anchor="w", padx=16, pady=(12, 0))

        fig = Figure(
            figsize=(10, 3.1 if compact else 4.8),
            dpi=95, facecolor=WHITE
        )
        pie_ax = fig.add_subplot(121)
        bar_ax = fig.add_subplot(122)
        fig.subplots_adjust(left=0.06, right=0.97, top=0.88, bottom=0.18, wspace=0.3)

        canvas = FigureCanvasTkAgg(fig, master=chart_card)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=5)

        if compact:
            self.dashboard_figure = fig
            self.dashboard_pie_ax = pie_ax
            self.dashboard_bar_ax = bar_ax
            self.dashboard_canvas = canvas
        else:
            self.analytics_figure = fig
            self.analytics_pie_ax = pie_ax
            self.analytics_bar_ax = bar_ax
            self.analytics_canvas = canvas

    def update_charts(self, expenses):
        targets = []
        if hasattr(self, "dashboard_canvas") and self.active_page == "Dashboard":
            targets.append((
                self.dashboard_pie_ax, self.dashboard_bar_ax,
                self.dashboard_figure, self.dashboard_canvas
            ))
        if hasattr(self, "analytics_canvas") and self.active_page == "Analytics":
            targets.append((
                self.analytics_pie_ax, self.analytics_bar_ax,
                self.analytics_figure, self.analytics_canvas
            ))

        for pie_ax, bar_ax, fig, canvas in targets:
            pie_ax.clear()
            bar_ax.clear()

            category_totals = {}
            month_totals = {}
            for row in expenses:
                category_totals[row[2]] = category_totals.get(row[2], 0) + float(row[1])
                month = row[4][:7]
                month_totals[month] = month_totals.get(month, 0) + float(row[1])

            if category_totals:
                pie_ax.pie(
                    list(category_totals.values()),
                    labels=list(category_totals.keys()),
                    autopct="%1.0f%%",
                    startangle=90,
                    textprops={"fontsize": 8},
                    wedgeprops={"linewidth": 1, "edgecolor": WHITE},
                )
                pie_ax.set_title("By category", fontsize=10, color=TEXT, pad=10)
            else:
                pie_ax.text(0.5, 0.5, "No expense data yet", ha="center", va="center", color=MUTED)
            pie_ax.set_facecolor(WHITE)

            if month_totals:
                months = sorted(month_totals)
                bar_ax.bar(
                    months, [month_totals[m] for m in months],
                    color=BLUE, width=0.58
                )
                bar_ax.set_title("Monthly spending", fontsize=10, color=TEXT, pad=10)
                bar_ax.tick_params(axis="x", labelrotation=25, labelsize=8, colors=MUTED)
                bar_ax.tick_params(axis="y", labelsize=8, colors=MUTED)
                bar_ax.spines[["top", "right"]].set_visible(False)
                bar_ax.grid(axis="y", alpha=0.18)
                bar_ax.set_axisbelow(True)
            else:
                bar_ax.text(0.5, 0.5, "No expense data yet", ha="center", va="center", color=MUTED)
            bar_ax.set_facecolor(WHITE)
            canvas.draw_idle()

        if self.active_page == "Analytics" and hasattr(self, "analytics_cards"):
            self.update_analytics()

    def update_analytics(self):
        """Refresh analytics cards and charts for the selected time range."""
        if not hasattr(self, "analytics_cards"):
            return

        period = self.analytics_period_var.get()
        today = date.today()
        parsed_rows = []
        for row in self.expenses:
            try:
                expense_day = date.fromisoformat(row[4])
                parsed_rows.append((row, expense_day, float(row[1])))
            except (TypeError, ValueError):
                continue

        # Build the date window and trend buckets for the selected view.
        if period == "Daily":
            start_day = today.fromordinal(today.toordinal() - 13)
            end_day = today
            bucket_label = lambda d: d.strftime("%d %b")
            bucket_key = lambda d: d.isoformat()
            bucket_order = [start_day.fromordinal(start_day.toordinal() + i) for i in range(14)]
        elif period == "Weekly":
            start_day = today.fromordinal(today.toordinal() - 83)
            end_day = today
            bucket_label = lambda d: f"W{d.isocalendar().week}"
            bucket_key = lambda d: f"{d.isocalendar().year}-W{d.isocalendar().week:02d}"
            bucket_order = []
            monday = start_day.fromordinal(start_day.toordinal() - start_day.weekday())
            for i in range(12):
                bucket_order.append(monday.fromordinal(monday.toordinal() + 7 * i))
        elif period == "Yearly":
            start_day = date(today.year - 4, 1, 1)
            end_day = today
            bucket_label = lambda d: str(d.year)
            bucket_key = lambda d: str(d.year)
            bucket_order = [date(y, 1, 1) for y in range(today.year - 4, today.year + 1)]
        else:  # Monthly
            start_day = date(today.year - (1 if today.month == 1 else 0), 1 if today.month == 1 else today.month, 1)
            # Twelve calendar months ending with the current month.
            month_index = today.year * 12 + today.month - 1
            first_index = month_index - 11
            first_year, first_month0 = divmod(first_index, 12)
            start_day = date(first_year, first_month0 + 1, 1)
            end_day = today
            bucket_label = lambda d: d.strftime("%b %y")
            bucket_key = lambda d: d.strftime("%Y-%m")
            bucket_order = []
            for i in range(12):
                y, m0 = divmod(first_index + i, 12)
                bucket_order.append(date(y, m0 + 1, 1))

        selected = [item for item in parsed_rows if start_day <= item[1] <= end_day]
        total = sum(item[2] for item in selected)
        count = len(selected)
        active_days = len({item[1] for item in selected})
        calendar_days = max((end_day - start_day).days + 1, 1)
        daily_average = total / calendar_days

        category_totals = {}
        for row, expense_day, amount in selected:
            category_totals[row[2]] = category_totals.get(row[2], 0) + amount
        top_category = max(category_totals, key=category_totals.get) if category_totals else "—"

        values = [
            f"₹ {total:,.2f}", str(count), f"₹ {daily_average:,.2f}", top_category
        ]
        notes = [
            f"{period} spending", "Expenses in selected range",
            f"Across {calendar_days} calendar days", "Highest total by category"
        ]
        for card, value, note in zip(self.analytics_cards, values, notes):
            card.value_label.config(text=value)
            card.note_label.config(text=note)

        # Update the category and trend charts in the Analytics page.
        if not hasattr(self, "analytics_pie_ax"):
            return
        pie_ax = self.analytics_pie_ax
        bar_ax = self.analytics_bar_ax
        pie_ax.clear()
        bar_ax.clear()

        if category_totals:
            pie_ax.pie(
                list(category_totals.values()), labels=list(category_totals.keys()),
                autopct="%1.0f%%", startangle=90,
                textprops={"fontsize": 8},
                wedgeprops={"linewidth": 1, "edgecolor": WHITE}
            )
            pie_ax.set_title(f"Category breakdown ({period.lower()})", fontsize=10, color=TEXT, pad=10)
        else:
            pie_ax.text(0.5, 0.5, "No expense data in this period", ha="center", va="center", color=MUTED)
        pie_ax.set_facecolor(WHITE)

        trend_totals = {}
        for row, expense_day, amount in selected:
            key = bucket_key(expense_day)
            trend_totals[key] = trend_totals.get(key, 0) + amount

        labels = []
        amounts = []
        for bucket_day in bucket_order:
            key = bucket_key(bucket_day)
            labels.append(bucket_label(bucket_day))
            amounts.append(trend_totals.get(key, 0))

        if any(amounts):
            bar_ax.bar(labels, amounts, color=BLUE, width=0.65)
            title = {
                "Daily": "Daily spending — last 14 days",
                "Weekly": "Weekly spending — last 12 weeks",
                "Monthly": "Monthly comparison — last 12 months",
                "Yearly": "Yearly comparison — last 5 years",
            }.get(period, "Spending trend")
            bar_ax.set_title(title, fontsize=10, color=TEXT, pad=10)
            bar_ax.tick_params(axis="x", labelrotation=35, labelsize=8, colors=MUTED)
            bar_ax.tick_params(axis="y", labelsize=8, colors=MUTED)
            bar_ax.spines[["top", "right"]].set_visible(False)
            bar_ax.grid(axis="y", alpha=0.18)
            bar_ax.set_axisbelow(True)
        else:
            bar_ax.text(0.5, 0.5, "No expense data in this period", ha="center", va="center", color=MUTED)
        bar_ax.set_facecolor(WHITE)
        self.analytics_canvas.draw_idle()

    # ---------------------------- DATA / DASHBOARD REFRESH ----------------------------

    def refresh_data(self):
        self.expenses = database.get_all_expenses()
        current_month = date.today().strftime("%Y-%m")
        this_month = [r for r in self.expenses if r[4].startswith(current_month)]
        total = sum(float(r[1]) for r in self.expenses)
        month_total = sum(float(r[1]) for r in this_month)
        budget = database.get_monthly_budget(current_month)

        if self.active_page == "Dashboard" and hasattr(self, "dashboard_cards"):
            values = [
                f"₹ {total:,.2f}",
                f"₹ {month_total:,.2f}",
                str(len(self.expenses)),
                f"₹ {budget:,.2f}" if budget else "Not set",
            ]
            notes = [
                "All recorded transactions",
                "Spending in current month",
                "Recorded expense entries",
                "Current month's limit",
            ]
            for card, value, note in zip(self.dashboard_cards, values, notes):
                card.value_label.config(text=value)
                card.note_label.config(text=note)

            if budget > 0:
                percent = (month_total / budget) * 100
                remaining = budget - month_total
                self.budget_bar["value"] = min(percent, 100)
                if remaining >= 0:
                    status = f"₹ {remaining:,.2f} remaining  •  {percent:.1f}% used"
                    status_color = GREEN if percent < 80 else RED if percent >= 100 else "#C18422"
                else:
                    status = f"Budget exceeded by ₹ {abs(remaining):,.2f}  •  {percent:.1f}% used"
                    status_color = RED
                self.budget_status.config(text=status, fg=status_color)
            else:
                self.budget_bar["value"] = 0
                self.budget_status.config(text="Set a budget to track your spending.", fg=TEXT)

        if self.active_page == "Transactions" and hasattr(self, "month_filter"):
            months = sorted({r[4][:7] for r in self.expenses}, reverse=True)
            years = sorted({r[4][:4] for r in self.expenses}, reverse=True)

            month_options = ["All Months"] + months
            year_options = ["All Years"] + years
            self.month_filter["values"] = month_options
            self.year_filter["values"] = year_options

            if self.month_var.get() not in month_options:
                self.month_var.set("All Months")
            if self.year_var.get() not in year_options:
                self.year_var.set("All Years")
            self.refresh_table()

        self.update_charts(self.expenses)
        if self.active_page == "Finance" and hasattr(self, "finance_cards"):
            self.refresh_finance()

    # ---------------------------- EXPENSE ACTIONS ----------------------------

    def validate_form(self):
        try:
            amount = float(self.amount_var.get().strip())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid amount", "Enter an amount greater than zero.", parent=self.root)
            return None

        try:
            parsed_date = datetime.strptime(self.date_var.get().strip(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Invalid date", "Enter the date in YYYY-MM-DD format.", parent=self.root)
            return None

        category = self.category_var.get().strip()
        description = self.description_var.get().strip()
        if not category:
            messagebox.showerror("Missing category", "Please select a category.", parent=self.root)
            return None
        return amount, category, description, parsed_date.isoformat()

    def add_expense(self):
        data = self.validate_form()
        if not data:
            return
        database.add_expense(*data)
        self.clear_form()
        self.refresh_data()
        messagebox.showinfo("Expense saved", "Your expense was added successfully.", parent=self.root)

    def select_expense(self, _event=None):
        if not hasattr(self, "tree"):
            return
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_id = int(values[0])
        self.amount_var.set(str(values[1]))
        self.category_var.set(values[2])
        self.description_var.set(values[3])
        self.date_var.set(values[4])

    def update_expense(self):
        if self.selected_id is None:
            messagebox.showwarning("Select a transaction", "Choose a transaction from the table first.", parent=self.root)
            return
        data = self.validate_form()
        if not data:
            return
        database.update_expense(self.selected_id, *data)
        self.clear_form()
        self.refresh_data()
        messagebox.showinfo("Expense updated", "Your expense was updated successfully.", parent=self.root)

    def delete_expense(self):
        if not hasattr(self, "tree"):
            return
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select a transaction", "Choose a transaction to delete.", parent=self.root)
            return
        values = self.tree.item(selected[0], "values")
        if messagebox.askyesno("Confirm deletion", "Delete this expense permanently?", parent=self.root):
            database.delete_expense(int(values[0]))
            self.clear_form()
            self.refresh_data()

    def clear_form(self):
        if hasattr(self, "amount_var"):
            self.amount_var.set("")
            self.description_var.set("")
            self.category_var.set("Food")
            self.date_var.set(date.today().isoformat())
        self.selected_id = None
        if hasattr(self, "tree"):
            for item in self.tree.selection():
                self.tree.selection_remove(item)

    def apply_date_filters(self):
        start_text = self.start_date_var.get().strip()
        end_text = self.end_date_var.get().strip()
        try:
            if start_text:
                datetime.strptime(start_text, "%Y-%m-%d")
            if end_text:
                datetime.strptime(end_text, "%Y-%m-%d")
            if start_text and end_text and start_text > end_text:
                raise ValueError("The start date must not be later than the end date.")
        except ValueError as exc:
            messagebox.showerror(
                "Invalid date filter",
                str(exc) if "later than" in str(exc) else "Use YYYY-MM-DD for both date fields.",
                parent=self.root,
            )
            return
        self.refresh_table()

    def reset_filters(self):
        self.search_var.set("")
        self.category_filter_var.set("All Categories")
        self.month_var.set("All Months")
        self.year_var.set("All Years")
        self.start_date_var.set("")
        self.end_date_var.set("")
        self.sort_var.set("Newest first")
        self.refresh_table()

    def refresh_table(self):
        if not hasattr(self, "tree"):
            return
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_category = self.category_filter_var.get()
        selected_month = self.month_var.get()
        selected_year = self.year_var.get()
        start_text = self.start_date_var.get().strip()
        end_text = self.end_date_var.get().strip()
        search = self.search_var.get().strip().lower()

        filtered = []
        for row in self.expenses:
            expense_date = row[4]

            if selected_category != "All Categories" and row[2] != selected_category:
                continue
            if selected_month != "All Months" and not expense_date.startswith(selected_month):
                continue
            if selected_year != "All Years" and not expense_date.startswith(selected_year):
                continue
            if start_text and expense_date < start_text:
                continue
            if end_text and expense_date > end_text:
                continue

            searchable = f"{row[2]} {row[3]} {expense_date} {row[1]}".lower()
            if search and search not in searchable:
                continue
            filtered.append(row)

        sort_choice = self.sort_var.get()
        if sort_choice == "Oldest first":
            filtered.sort(key=lambda r: (r[4], r[0]))
        elif sort_choice == "Highest amount":
            filtered.sort(key=lambda r: float(r[1]), reverse=True)
        elif sort_choice == "Lowest amount":
            filtered.sort(key=lambda r: float(r[1]))
        else:
            filtered.sort(key=lambda r: (r[4], r[0]), reverse=True)

        for row in filtered:
            self.tree.insert(
                "", "end",
                values=(row[0], f"{float(row[1]):,.2f}", row[2], row[3], row[4])
            )

        if hasattr(self, "result_count_label"):
            self.result_count_label.config(
                text=f"Showing {len(filtered)} of {len(self.expenses)} transactions"
            )

    def set_budget(self):
        month = date.today().strftime("%Y-%m")
        current = database.get_monthly_budget(month)
        amount = simpledialog.askfloat(
            "Monthly budget",
            "Enter your budget for this month (₹):",
            initialvalue=current if current else None,
            minvalue=0.01,
            parent=self.root,
        )
        if amount is not None:
            database.set_monthly_budget(month, amount)
            self.refresh_data()
            messagebox.showinfo("Budget saved", "Your monthly budget has been updated.", parent=self.root)

    def export_csv(self):
        if not self.expenses:
            messagebox.showwarning("No data", "There are no expenses to export.", parent=self.root)
            return
        filename = filedialog.asksaveasfilename(
            parent=self.root,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="expense_report.csv",
        )
        if not filename:
            return
        try:
            with open(filename, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Amount", "Category", "Description", "Date"])
                for row in self.expenses:
                    writer.writerow(row)
            messagebox.showinfo("Export complete", "Your CSV report was exported successfully.", parent=self.root)
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc), parent=self.root)


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
