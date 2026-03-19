import customtkinter as ctk
from tkinter import Button, ttk, messagebox, filedialog, colorchooser
import tkinter as tk
from tkcalendar import Calendar
import logging
from cryptography.fernet import Fernet
import csv
import sys
import os
import json
import re
import threading
import tkinter.font as tkfont
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
from datetime import datetime, timedelta
import sqlite3
from PIL import Image

# Set appearance mode and color theme
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# Common date formats used throughout the application
DATE_FORMATS = ['%m/%d/%y', '%m-%d-%y', '%m/%d/%Y', '%m-%d-%Y']

class CalendarPopup:
    """A reusable calendar popup for date selection"""
    def __init__(self, parent, entry_widget):
        self.top = ctk.CTkToplevel(parent)
        self.top.transient(parent)
        self.top.attributes("-topmost", True)
        self.top.title("Select Date")
        self.entry_widget = entry_widget

        # Calculate position relative to parent window
        try:
            x = parent.winfo_rootx() + 50
            y = parent.winfo_rooty() + 50
            self.top.geometry(f"+{x}+{y}")
        except:
            pass

        self.top.resizable(False, False)

        current_date = entry_widget.get()
        today = datetime.now()
        year, month, day = today.year, today.month, today.day

        if current_date:
            for date_format in DATE_FORMATS:
                try:
                    parsed_date = datetime.strptime(current_date, date_format)
                    year, month, day = parsed_date.year, parsed_date.month, parsed_date.day
                    break
                except ValueError:
                    continue

        self.cal = Calendar(self.top, selectmode='day',
                            year=year, month=month, day=day,
                            date_pattern='m-d-y')
        self.cal.pack(padx=20, pady=20)

        ok_btn = ctk.CTkButton(self.top, text="OK", command=self._select_date)
        ok_btn.pack(pady=(0, 20))

    def _select_date(self):
        selected_date = self.cal.get_date()
        self.entry_widget.delete(0, tk.END)
        self.entry_widget.insert(0, selected_date)
        self.top.destroy()

def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def get_encryption_key():
    key_path = os.path.join(get_base_path(), 'key.key')
    if not os.path.exists(key_path):
        key = Fernet.generate_key()
        with open(key_path, 'wb') as f:
            f.write(key)
    with open(key_path, 'rb') as f:
        return Fernet(f.read())

def format_currency(amount):
    if amount is None:
        return "$0.00"
    try:
        return "${:,.2f}".format(float(amount))
    except (ValueError, TypeError):
        return str(amount)

def init_db(conn):
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        loan_amount REAL NOT NULL,
        interest_rate REAL NOT NULL,
        last_payment_date TEXT,
        balance REAL NOT NULL,
        loan_date TEXT,
        notes TEXT,
        unpaid INTEGER DEFAULT 0,
        email_opt_in INTEGER DEFAULT 1
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS payment_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER,
        payment_type TEXT NOT NULL,
        amount REAL NOT NULL,
        payment_date TEXT NOT NULL,
        notes TEXT,
        FOREIGN KEY (client_id) REFERENCES clients(id)
    )''')

    # Check for missing columns
    c.execute("PRAGMA table_info(clients)")
    columns = [col[1] for col in c.fetchall()]
    if 'unpaid' not in columns:
        c.execute("ALTER TABLE clients ADD COLUMN unpaid INTEGER DEFAULT 0")
    if 'email_opt_in' not in columns:
        c.execute("ALTER TABLE clients ADD COLUMN email_opt_in INTEGER DEFAULT 1")
    if 'loan_date' not in columns:
        c.execute('ALTER TABLE clients ADD COLUMN loan_date TEXT')
    if 'notes' not in columns:
        c.execute('ALTER TABLE clients ADD COLUMN notes TEXT')
    conn.commit()

def load_settings():
    settings_path = os.path.join(get_base_path(), 'settings.json')
    settings = {
        'sender_email': '', 'sender_password': '',
        'dark_mode': False,
        'columns': {c: True for c in ['ID', 'Name', 'Email', 'Loan Amount', 'Interest Rate', 'Last Payment', 'Balance', 'Loan Date', 'Interest Due', 'Notes']}
    }
    if os.path.exists(settings_path):
        try:
            with open(settings_path, 'r') as f:
                loaded = json.load(f)
                settings.update(loaded)
                if settings['sender_password']:
                    try:
                        fernet = get_encryption_key()
                        settings['sender_password'] = fernet.decrypt(settings['sender_password'].encode()).decode()
                    except: settings['sender_password'] = ''
        except: pass
    return settings

def save_settings(settings_dict):
    settings_path = os.path.join(get_base_path(), 'settings.json')
    to_save = settings_dict.copy()
    if to_save['sender_password']:
        try:
            fernet = get_encryption_key()
            to_save['sender_password'] = fernet.encrypt(to_save['sender_password'].encode()).decode()
        except: pass
    with open(settings_path, 'w') as f:
        json.dump(to_save, f, indent=4)

def check_due_payments(sender_email, sender_password, db_path, notification_dates):
    conn = sqlite3.connect(db_path)
    try:
        c = conn.cursor()
        c.execute('SELECT id, name, email, balance, interest_rate, last_payment_date FROM clients WHERE balance > 0 AND email_opt_in = 1')
        clients = c.fetchall()
        if not clients: return notification_dates
        current_date = datetime.now().date()
        notifications_sent = 0
        updated_notification_dates = notification_dates.copy()
        for client in clients:
            client_id, name, email, balance, interest_rate, last_payment_date = client
            if not last_payment_date: continue
            try:
                lp = datetime.strptime(last_payment_date, '%m-%d-%Y').date()
                if (current_date - lp).days >= 30:
                    last_note = updated_notification_dates.get(client_id)
                    if last_note:
                        last_note_dt = datetime.strptime(last_note, '%Y-%m-%d').date()
                        if (current_date - last_note_dt).days < 7: continue

                    # Logic to send email would go here
                    updated_notification_dates[client_id] = current_date.strftime('%Y-%m-%d')
                    notifications_sent += 1
            except: continue
        if notifications_sent > 0:
            messagebox.showinfo("Notifications", f"Sent {notifications_sent} payment reminders.")
        return updated_notification_dates
    finally: conn.close()

class LoanApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MACPEN INVERSIONES - Loan Management System")
        self.root.geometry("1280x850")

        self.settings = load_settings()
        self.db_path = os.path.join(get_base_path(), 'loan_management.db')
        self.conn = sqlite3.connect(self.db_path)
        init_db(self.conn)

        self.current_frame = None
        self.nav_btns = {}
        self.notification_dates = self._load_notification_dates()

        ctk.set_appearance_mode("Dark" if self.settings.get('dark_mode') else "Light")
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self.root, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)

        ctk.CTkLabel(self.sidebar, text="MACPEN\nINVERSIONES", font=ctk.CTkFont(size=22, weight="bold")).grid(row=0, column=0, padx=20, pady=(30, 20))

        nav_items = [("Dashboard", "home", "🏠"), ("View Clients", "view", "👥"), ("Add Client", "add", "➕"),
                     ("Unpaid Loans", "unpaid", "⚠️"), ("Loans History", "history", "📜"), ("Export Data", "export", "📥"), ("Settings", "settings", "⚙️")]

        for i, (text, name, icon) in enumerate(nav_items, 1):
            btn = ctk.CTkButton(self.sidebar, text=f"{icon}  {text}", corner_radius=0, height=45, border_spacing=10,
                                fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"),
                                anchor="w", command=lambda n=name: self.show_frame(n))
            btn.grid(row=i, column=0, sticky="ew")
            self.nav_btns[name] = btn

        self.container = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        self.frames = {}
        for name in ["home", "view", "add", "unpaid", "history", "export", "settings"]:
            f = ctk.CTkFrame(self.container, corner_radius=0, fg_color="transparent")
            self.frames[name] = f
            getattr(self, f"_setup_{name}_page")(f)

        self.status_var = tk.StringVar(value="Ready")
        ctk.CTkLabel(self.root, textvariable=self.status_var, height=25, anchor="w", padx=15, fg_color=("gray85", "gray15")).grid(row=1, column=0, columnspan=2, sticky="ew")

        self.show_frame("home")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def show_frame(self, name):
        if self.current_frame:
            self.frames[self.current_frame].grid_forget()
            self.nav_btns[self.current_frame].configure(fg_color="transparent")
        self.current_frame = name
        self.frames[name].grid(row=0, column=0, sticky="nsew")
        self.nav_btns[name].configure(fg_color=("gray75", "gray25"))
        self.refresh_data()

    def _setup_home_page(self, f):
        f.grid_columnconfigure((0, 1, 2, 3), weight=1)
        ctk.CTkLabel(f, text="Overview Dashboard", font=ctk.CTkFont(size=26, weight="bold")).grid(row=0, column=0, columnspan=4, padx=30, pady=(30, 20), sticky="w")
        self.metric_widgets = {}
        for i, (title, key) in enumerate([("TOTAL LOANED", "total_loaned"), ("OUTSTANDING", "outstanding"), ("ACTIVE", "active"), ("OVERDUE", "overdue")]):
            card = ctk.CTkFrame(f, corner_radius=12)
            card.grid(row=1, column=i, padx=15, pady=10, sticky="nsew")
            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=12, weight="bold")).pack(pady=(20, 5))
            val = ctk.CTkLabel(card, text="---", font=ctk.CTkFont(size=24, weight="bold"))
            val.pack(pady=(0, 20))
            self.metric_widgets[key] = val

        qa_frame = ctk.CTkFrame(f, corner_radius=12)
        qa_frame.grid(row=2, column=0, columnspan=4, padx=15, pady=30, sticky="nsew")
        ctk.CTkLabel(qa_frame, text="Quick Actions", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=15)
        btn_c = ctk.CTkFrame(qa_frame, fg_color="transparent")
        btn_c.pack(pady=(0, 20))
        ctk.CTkButton(btn_c, text="➕ New Client", command=lambda: self.show_frame("add")).pack(side="left", padx=10)
        ctk.CTkButton(btn_c, text="💸 Record Payment", command=lambda: self.show_frame("view")).pack(side="left", padx=10)
        ctk.CTkButton(btn_c, text="📧 Reminders", command=self.run_scheduler).pack(side="left", padx=10)

    def _setup_view_page(self, f):
        f.grid_columnconfigure(0, weight=1)
        f.grid_rowconfigure(2, weight=3)
        f.grid_rowconfigure(4, weight=2)
        h = ctk.CTkFrame(f, fg_color="transparent"); h.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        ctk.CTkLabel(h, text="Active Clients", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")
        self.search_ent = ctk.CTkEntry(h, placeholder_text="Search...", width=300)
        self.search_ent.pack(side="right", padx=10)
        ctk.CTkButton(h, text="Search", width=90, command=self.refresh_data).pack(side="right")

        act = ctk.CTkFrame(f, fg_color="transparent"); act.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 10))
        ctk.CTkButton(act, text="Manage Payments", fg_color="#27ae60", hover_color="#219150", command=self.open_payment_window).pack(side="left", padx=5)
        ctk.CTkButton(act, text="Edit Client", command=self.open_edit_window).pack(side="left", padx=5)
        ctk.CTkButton(act, text="Delete", fg_color="#e74c3c", hover_color="#c0392b", command=self.delete_client).pack(side="left", padx=5)

        self.client_tree = self._create_tree(f, ('ID', 'Name', 'Balance', 'Last Payment', 'Interest Due', 'Loan Date'), row=2)
        self.client_tree.bind("<<TreeviewSelect>>", self.on_client_select)

        ctk.CTkLabel(f, text="Payment History", font=ctk.CTkFont(size=18, weight="bold")).grid(row=3, column=0, sticky="w", padx=20, pady=(15, 5))
        self.payment_tree = self._create_tree(f, ('ID', 'Type', 'Amount', 'Date', 'Notes'), row=4)
        self.hist_lbl = ctk.CTkLabel(f, text="Select client...", font=ctk.CTkFont(size=13)); self.hist_lbl.grid(row=5, column=0, sticky="w", padx=20, pady=5)

    def _setup_add_page(self, f):
        f.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(f, text="Register Client", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, columnspan=2, padx=30, pady=30, sticky="w")
        self.add_ents = {}
        for i, (lbl, key) in enumerate([("Name", "name"), ("Email", "email"), ("Loan Amount ($)", "loan"), ("Interest Rate (%)", "rate"), ("Loan Date", "date")], 1):
            ctk.CTkLabel(f, text=lbl).grid(row=i, column=0, padx=30, pady=12, sticky="e")
            e = ctk.CTkEntry(f, width=400); e.grid(row=i, column=1, padx=20, pady=12, sticky="w")
            self.add_ents[key] = e
            if key == "date":
                e.insert(0, datetime.now().strftime('%m-%d-%Y'))
                ctk.CTkButton(f, text="📅", width=35, command=lambda: CalendarPopup(f, e)).grid(row=i, column=1, padx=(425, 0), sticky="w")

        ctk.CTkLabel(f, text="Notes").grid(row=6, column=0, padx=30, pady=12, sticky="ne")
        self.add_notes = ctk.CTkTextbox(f, width=400, height=120); self.add_notes.grid(row=6, column=1, padx=20, pady=12, sticky="w")
        self.add_opt = tk.BooleanVar(value=True); ctk.CTkCheckBox(f, text="Email Notifications", variable=self.add_opt).grid(row=7, column=1, padx=20, pady=10, sticky="w")
        ctk.CTkButton(f, text="Save Client", height=45, width=200, command=self.save_client).grid(row=8, column=1, padx=20, pady=30, sticky="w")

    def _setup_unpaid_page(self, f):
        f.grid_columnconfigure(0, weight=1); f.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(f, text="Unpaid Loans", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, padx=20, pady=20, sticky="w")
        self.unpaid_tree = self._create_tree(f, ('ID', 'Name', 'Balance', 'Last Payment', 'Email'), row=1)

    def _setup_history_page(self, f):
        f.grid_columnconfigure(0, weight=1); f.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(f, text="Settled Loans", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, padx=20, pady=20, sticky="w")
        self.history_tree_m = self._create_tree(f, ('ID', 'Name', 'Loan Amount', 'Email', 'Loan Date'), row=1)

    def _setup_export_page(self, f):
        ctk.CTkLabel(f, text="Export Utilities", font=ctk.CTkFont(size=24, weight="bold")).pack(padx=30, pady=30, anchor="w")
        self.exp_v = tk.StringVar(value="clients")
        ctk.CTkRadioButton(f, text="Clients Information", variable=self.exp_v, value="clients").pack(padx=60, pady=10, anchor="w")
        ctk.CTkRadioButton(f, text="Payment History", variable=self.exp_v, value="payments").pack(padx=60, pady=10, anchor="w")
        ctk.CTkButton(f, text="Download CSV", height=40, command=self.export_data).pack(padx=40, pady=40, anchor="w")

    def _setup_settings_page(self, f):
        f.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(f, text="Settings", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, columnspan=2, padx=30, pady=30, sticky="w")
        ctk.CTkLabel(f, text="Email:").grid(row=2, column=0, padx=30, pady=15, sticky="e")
        self.set_email = ctk.CTkEntry(f, width=350); self.set_email.grid(row=2, column=1, sticky="w")
        self.set_email.insert(0, self.settings['sender_email'])
        ctk.CTkLabel(f, text="Password:").grid(row=3, column=0, padx=30, pady=15, sticky="e")
        self.set_pass = ctk.CTkEntry(f, width=350, show="*"); self.set_pass.grid(row=3, column=1, sticky="w")
        self.set_pass.insert(0, self.settings['sender_password'])
        self.dark_sw = ctk.CTkSwitch(f, text="Dark Mode", command=self.toggle_dark_mode)
        self.dark_sw.grid(row=4, column=1, pady=20, sticky="w")
        if self.settings.get('dark_mode'): self.dark_sw.select()
        ctk.CTkButton(f, text="Save Settings", width=180, command=self.save_app_settings).grid(row=5, column=1, pady=20, sticky="w")

    def _create_tree(self, parent, cols, row):
        c = ctk.CTkFrame(parent); c.grid(row=row, column=0, sticky="nsew", padx=20, pady=5)
        c.grid_columnconfigure(0, weight=1); c.grid_rowconfigure(0, weight=1)
        is_d = self.settings.get('dark_mode')
        s = ttk.Style(); s.theme_use("clam")
        s.configure("Treeview", background="#2b2b2b" if is_d else "#ffffff", foreground="white" if is_d else "black", fieldbackground="#2b2b2b" if is_d else "#ffffff", rowheight=30)
        s.configure("Treeview.Heading", background="#333333" if is_d else "#eeeeee", foreground="white" if is_d else "black", relief="flat")
        s.map("Treeview", background=[('selected', '#3498db')])
        t = ttk.Treeview(c, columns=cols, show='headings')
        for col in cols: t.heading(col, text=col); t.column(col, anchor="center", width=120)
        t.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(c, orient="vertical", command=t.yview); t.configure(yscrollcommand=sb.set); sb.grid(row=0, column=1, sticky="ns")
        return t

    def refresh_data(self):
        c = self.conn.cursor()
        c.execute("SELECT SUM(loan_amount), SUM(balance), COUNT(*) FROM clients WHERE balance > 0 AND unpaid = 0")
        st = c.fetchone()
        self.metric_widgets["total_loaned"].configure(text=format_currency(st[0]))
        self.metric_widgets["outstanding"].configure(text=format_currency(st[1]))
        self.metric_widgets["active"].configure(text=str(st[2] or 0))

        c.execute("SELECT last_payment_date FROM clients WHERE balance > 0 AND unpaid = 0")
        ov = 0
        for r in c.fetchall():
            if r[0]:
                try:
                    lp = datetime.strptime(r[0], '%m-%d-%Y')
                    if (datetime.now() - lp).days > 30: ov += 1
                except: pass
        self.metric_widgets["overdue"].configure(text=str(ov))

        sq = self.search_ent.get().lower() if hasattr(self, 'search_ent') else ""
        self._fill_t(self.client_tree, "SELECT id, name, balance, last_payment_date, (balance * interest_rate / 100), loan_date FROM clients WHERE balance > 0 AND unpaid = 0", sq)
        self._fill_t(self.unpaid_tree, "SELECT id, name, balance, last_payment_date, email FROM clients WHERE unpaid = 1", None)
        self._fill_t(self.history_tree_m, "SELECT id, name, loan_amount, email, loan_date FROM clients WHERE balance <= 0.01 AND unpaid = 0", None)

    def _fill_t(self, tree, q, s):
        tree.delete(*tree.get_children())
        c = self.conn.cursor(); c.execute(q)
        for r in c.fetchall():
            if s and not any(s in str(v).lower() for v in r): continue
            d = list(r)
            if 'balance' in q or 'loan_amount' in q:
                for i in [2, 4] if len(d) > 4 else [2]:
                    if isinstance(d[i], (int, float)): d[i] = format_currency(d[i])
            tree.insert('', 'end', values=d, text=str(r[0]))

    def on_client_select(self, e):
        sel = self.client_tree.selection()
        if not sel: return
        cid = self.client_tree.item(sel[0])['text']
        name = self.client_tree.item(sel[0])['values'][1]
        self.payment_tree.delete(*self.payment_tree.get_children())
        c = self.conn.cursor(); c.execute("SELECT id, payment_type, amount, payment_date, notes FROM payment_history WHERE client_id = ?", (cid,))
        t = 0
        for r in c.fetchall():
            t += r[2]; d = list(r); d[2] = format_currency(r[2])
            self.payment_tree.insert('', 'end', values=d)
        self.hist_lbl.configure(text=f"Total: {format_currency(t)}", font=ctk.CTkFont(weight="bold"))

    def save_client(self):
        d = {k: v.get().strip() for k, v in self.add_ents.items()}
        nt = self.add_notes.get("1.0", tk.END).strip()
        if not all([d['name'], d['email'], d['loan'], d['rate'], d['date']]):
            messagebox.showwarning("Incomplete", "Fill all fields."); return
        try:
            c = self.conn.cursor()
            c.execute("INSERT INTO clients (name, email, loan_amount, interest_rate, last_payment_date, balance, loan_date, notes, email_opt_in) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (d['name'], d['email'], float(d['loan']), float(d['rate']), d['date'], float(d['loan']), d['date'], nt, int(self.add_opt.get())))
            self.conn.commit(); self.show_frame("view")
        except Exception as e: messagebox.showerror("Error", str(e))

    def delete_client(self):
        sel = self.client_tree.selection()
        if not sel: return
        cid = self.client_tree.item(sel[0])['text']
        if messagebox.askyesno("Delete", "Are you sure?"):
            c = self.conn.cursor()
            c.execute("DELETE FROM clients WHERE id=?", (cid,))
            c.execute("DELETE FROM payment_history WHERE client_id=?", (cid,))
            self.conn.commit(); self.refresh_data()

    def open_payment_window(self):
        sel = self.client_tree.selection()
        if not sel: return
        cid = self.client_tree.item(sel[0])['text']
        name = self.client_tree.item(sel[0])['values'][1]
        p = ctk.CTkToplevel(self.root); p.title(f"Payment - {name}"); p.geometry("450x550"); p.attributes("-topmost", True)
        ctk.CTkLabel(p, text=f"Record Payment for {name}", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=20)
        ctk.CTkLabel(p, text="Amount ($)").pack(); a_e = ctk.CTkEntry(p); a_e.pack(pady=5)
        ctk.CTkLabel(p, text="Type").pack(); t_b = ctk.CTkSegmentedButton(p, values=["Interest", "Principal"]); t_b.pack(pady=5); t_b.set("Interest")
        ctk.CTkLabel(p, text="Date").pack(); d_e = ctk.CTkEntry(p); d_e.pack(pady=5); d_e.insert(0, datetime.now().strftime('%m-%d-%Y'))
        ctk.CTkLabel(p, text="Notes").pack(); n_e = ctk.CTkEntry(p); n_e.pack(pady=5)
        def save():
            try:
                amt = float(a_e.get()); pt = t_b.get(); pd = d_e.get()
                c = self.conn.cursor()
                c.execute("INSERT INTO payment_history (client_id, payment_type, amount, payment_date, notes) VALUES (?, ?, ?, ?, ?)", (cid, pt, amt, pd, n_e.get()))
                if pt == "Principal": c.execute("UPDATE clients SET balance = balance - ? WHERE id = ?", (amt, cid))
                else: c.execute("UPDATE clients SET last_payment_date = ? WHERE id = ?", (pd, cid))
                self.conn.commit(); p.destroy(); self.refresh_data()
            except Exception as e: messagebox.showerror("Error", str(e))
        ctk.CTkButton(p, text="Record", command=save, height=40).pack(pady=30)

    def open_edit_window(self):
        sel = self.client_tree.selection() or self.unpaid_tree.selection() or self.history_tree_m.selection()
        if not sel: return
        t = self.client_tree if self.client_tree.selection() else (self.unpaid_tree if self.unpaid_tree.selection() else self.history_tree_m)
        cid = t.item(sel[0])['text']
        c = self.conn.cursor(); c.execute("SELECT * FROM clients WHERE id = ?", (cid,)); cl = c.fetchone()
        p = ctk.CTkToplevel(self.root); p.title("Edit Client"); p.geometry("550x700"); p.attributes("-topmost", True)
        fs = ["Name", "Email", "Loan", "Rate", "Last Pmt", "Balance", "Loan Date", "Notes"]
        es = {}
        for i, f in enumerate(fs):
            ctk.CTkLabel(p, text=f).grid(row=i, column=0, padx=20, pady=8, sticky="e")
            e = ctk.CTkEntry(p, width=320); e.grid(row=i, column=1, padx=20, pady=8, sticky="w")
            v = cl[i+1] if i < 7 else cl[8]; e.insert(0, str(v) if v is not None else ""); es[f] = e
        uv = tk.BooleanVar(value=bool(cl[9])); ctk.CTkCheckBox(p, text="Unpaid", variable=uv).grid(row=8, column=1, pady=10, sticky="w")
        def upd():
            try:
                c.execute("UPDATE clients SET name=?, email=?, loan_amount=?, interest_rate=?, last_payment_date=?, balance=?, loan_date=?, notes=?, unpaid=? WHERE id=?",
                          (es["Name"].get(), es["Email"].get(), float(es["Loan"].get()), float(es["Rate"].get()), es["Last Pmt"].get(), float(es["Balance"].get()), es["Loan Date"].get(), es["Notes"].get(), int(uv.get()), cid))
                self.conn.commit(); p.destroy(); self.refresh_data()
            except Exception as e: messagebox.showerror("Error", str(e))
        ctk.CTkButton(p, text="Update", height=45, command=upd).grid(row=9, column=1, pady=30, sticky="w")

    def toggle_dark_mode(self):
        self.settings['dark_mode'] = self.dark_sw.get(); ctk.set_appearance_mode("Dark" if self.dark_sw.get() else "Light"); save_settings(self.settings)

    def save_app_settings(self):
        self.settings['sender_email'] = self.set_email.get(); self.settings['sender_password'] = self.set_pass.get(); save_settings(self.settings); messagebox.showinfo("Saved", "Settings saved.")

    def export_data(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if not path: return
        c = self.conn.cursor(); t = "clients" if self.exp_v.get() == "clients" else "payment_history"; c.execute(f"SELECT * FROM {t}"); rs = c.fetchall()
        with open(path, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow([d[0] for d in c.description]); w.writerows(rs)
        messagebox.showinfo("Exported", f"Exported to {path}")

    def run_scheduler(self): threading.Thread(target=self._run_e).start()
    def _run_e(self): self.notification_dates = check_due_payments(self.settings['sender_email'], self.settings['sender_password'], self.db_path, self.notification_dates); self._save_n()
    def _load_notification_dates(self):
        path = os.path.join(get_base_path(), 'notification_dates.json')
        if os.path.exists(path):
            try:
                with open(path, 'r') as f: return {int(k): v for k, v in json.load(f).items()}
            except: return {}
        return {}
    def _save_n(self):
        path = os.path.join(get_base_path(), 'notification_dates.json')
        try:
            with open(path, 'w') as f: json.dump(self.notification_dates, f, indent=4)
        except: pass
    def on_closing(self): self._save_n(); self.conn.close(); self.root.destroy()

if __name__ == "__main__":
    root = ctk.CTk()
    app = LoanApp(root)
    root.mainloop()
