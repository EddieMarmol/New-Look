from tkinter import Button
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
from tkinter import ttk, messagebox, filedialog
import tkinter as tk
from tkinter import colorchooser
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
from datetime import datetime, timedelta
import sqlite3


class CalendarPopup:
    """A reusable calendar popup for date selection"""

    def __init__(self, parent, entry_widget, font=None):
        self.top = tk.Toplevel(parent)
        self.top.transient(parent)
        self.top.grab_set()
        self.top.title("Select Date")
        self.entry_widget = entry_widget
        self.font = font

        # Calculate position relative to parent window
        x = parent.winfo_rootx() + entry_widget.winfo_width() + 10
        y = parent.winfo_rooty() + entry_widget.winfo_y()

        # Set window position BEFORE creating widgets (this prevents the jump)
        self.top.geometry(f"+{x}+{y}")
        self.top.resizable(False, False)

        # Get current date from entry widget or use today
        current_date = entry_widget.get()
        today = datetime.now()
        year, month, day = today.year, today.month, today.day

        # Try to parse the existing date with multiple formats
        if current_date:
            for date_format in DATE_FORMATS:
                try:
                    parsed_date = datetime.strptime(current_date, date_format)
                    year, month, day = parsed_date.year, parsed_date.month, parsed_date.day
                    break
                except ValueError:
                    continue

        # Ensure month is valid (1-12)
        month = max(1, min(12, month))
        # Ensure day is valid for the month/year
        try:
            datetime(year=year, month=month, day=day)
        except ValueError:
            day = 1  # Reset to first day if invalid

        self.cal = Calendar(self.top, font=font, selectmode='day',
                            year=year, month=month, day=day,
                            date_pattern='m-d-y')
        self.cal.pack(padx=10, pady=10)

        ok_btn = ttk.Button(self.top, text="OK", command=self._select_date)
        ok_btn.pack(pady=5)

        if font:
            for widget in [self.top, self.cal, ok_btn]:
                try:
                    widget.configure(font=font)
                except:
                    pass

        # Force window to stay on top
        self.top.attributes('-topmost', True)
        self.top.after(100, lambda: self.top.attributes('-topmost', False))

    def _select_date(self):
        selected_date = self.cal.get_date()
        self.entry_widget.delete(0, tk.END)
        self.entry_widget.insert(0, selected_date)
        self.top.destroy()


# Common date formats used throughout the application
DATE_FORMATS = [
    '%m/%d/%y', '%m-%d-%y', '%m/%d/%Y', '%m-%d-%Y'
]


# Modern Theme Configuration
class ModernTheme:
    """Modern color scheme and styling constants"""

    @staticmethod
    def get_light_theme():
        return {
            # Primary Colors
            # Indigo blue (Search / Edit buttons)
            'PRIMARY_BLUE': "#2B4FBD",
            'PRIMARY_BLUE_HOVER': "#3730A3",  # Darker indigo for hover
            'PRIMARY_BLUE_LIGHT': "#E0E7FF",  # Light indigo for backgrounds

            # Secondary Colors
            'SECONDARY_GREEN': "#059669",    # Success green
            'SECONDARY_RED': "#dc2626",      # Error red
            'SECONDARY_ORANGE': "#ea580c",   # Warning orange
            'SECONDARY_PURPLE': "#836bac",   # Info purple

            # Neutral Colors
            'TABS': "#c0d1eb",
            'GRAY_50': "#f9fafb",
            'GRAY_100': "#f3f4f6",  # tabs hover
            'GRAY_200': "#e5e7eb",
            'GRAY_300': "#d1d5db",
            'GRAY_400': "#9ca3af",
            'GRAY_500': "#6b7280",
            'GRAY_600': "#4b5563",
            'GRAY_700': "#374151",
            'GRAY_800': "#1f2937",
            'GRAY_900': "#111827",

            # Background Colors
            'BG_PRIMARY': "#F0F8FF",  # Alice Blue background
            'BG_SECONDARY': "#f9fafb",  # Light gray background
            'BG_TERTIARY': "#f3f4f6",  # Slightly darker gray

            # Text Colors
            'TEXT_PRIMARY': "#111827",  # Dark text
            'TEXT_SECONDARY': "#4b5563",  # Medium gray text
            'TEXT_MUTED': "#9ca3af",  # Light gray text

            # Status Colors
            'SUCCESS': "#059669",
            'ERROR': "#dc2626",
            'WARNING': "#ea580c",
            'INFO': "#7c3aed",

            # Special Colors
            'OVERDUE_BG': "#fef2f2",  # Light red background
            'OVERDUE_FG': "#dc2626",  # Red text
            'POSITIVE_AMOUNT': "#059669",
            'NEGATIVE_AMOUNT': "#dc2626",

            # Border and Shadow
            'BORDER_COLOR': "#e5e7eb",
            'SHADOW_COLOR': "#88090910",

            # Font Settings
            'FONT_FAMILY': "SF Pro Display" if sys.platform == "darwin" else "Segoe UI",
            'FONT_SIZE_SMALL': 9,
            'FONT_SIZE_NORMAL': 12,
            'FONT_SIZE_MEDIUM': 12,
            'FONT_SIZE_LARGE': 14,
            'FONT_SIZE_TITLE': 16
        }

    @staticmethod
    def get_dark_theme():
        return {
            # Primary Colors
            'PRIMARY_BLUE': "#3B82F6",      # Brighter blue
            'PRIMARY_BLUE_HOVER': "#2563EB",  # Darker blue for hover
            'PRIMARY_BLUE_LIGHT': "#1E3A8A",  # Dark blue for backgrounds

            # Secondary Colors
            'SECONDARY_GREEN': "#10B981",    # Brighter green
            'SECONDARY_RED': "#EF4444",      # Brighter red
            'SECONDARY_ORANGE': "#F59E0B",   # Brighter orange
            'SECONDARY_PURPLE': "#8B5CF6",   # Brighter purple

            # Neutral Colors
            'TABS': "#1E293B",
            'GRAY_50': "#0F172A",
            'GRAY_100': "#1E293B",  # tabs hover
            'GRAY_200': "#334155",
            'GRAY_300': "#475569",
            'GRAY_400': "#64748B",
            'GRAY_500': "#94A3B8",
            'GRAY_600': "#CBD5E1",
            'GRAY_700': "#E2E8F0",
            'GRAY_800': "#F1F5F9",
            'GRAY_900': "#F8FAFC",

            # Background Colors
            'BG_PRIMARY': "#0F172A",  # Dark background
            'BG_SECONDARY': "#1E293B",  # Darker gray background
            'BG_TERTIARY': "#334155",  # Slightly lighter gray

            # Text Colors
            'TEXT_PRIMARY': "#F8FAFC",  # Light text
            'TEXT_SECONDARY': "#CBD5E1",  # Medium gray text
            'TEXT_MUTED': "#94A3B8",  # Light gray text

            # Status Colors
            'SUCCESS': "#10B981",
            'ERROR': "#EF4444",
            'WARNING': "#F59E0B",
            'INFO': "#8B5CF6",

            # Special Colors
            'OVERDUE_BG': "#7F1D1D",  # Dark red background
            'OVERDUE_FG': "#FECACA",  # Light red text
            'POSITIVE_AMOUNT': "#10B981",
            'NEGATIVE_AMOUNT': "#EF4444",

            # Border and Shadow
            'BORDER_COLOR': "#334155",
            'SHADOW_COLOR': "#88090910",

            # Font Settings (same as light theme)
            'FONT_FAMILY': "SF Pro Display" if sys.platform == "darwin" else "Segoe UI",
            'FONT_SIZE_SMALL': 9,
            'FONT_SIZE_NORMAL': 12,
            'FONT_SIZE_MEDIUM': 12,
            'FONT_SIZE_LARGE': 14,
            'FONT_SIZE_TITLE': 16
        }


def configure_modern_style(dark_mode=False):
    """Configure ttk styles for modern appearance"""
    style = ttk.Style()

    theme_colors = ModernTheme.get_dark_theme(
    ) if dark_mode else ModernTheme.get_light_theme()

    # Configure the theme
    style.theme_use('clam')  # Use clam as base theme

    # Configure Notebook (tabs)
    style.configure('TNotebook',
                    # frame to the right of tabs
                    background=theme_colors['BG_PRIMARY'],
                    borderwidth=0)
    style.configure('TNotebook.Tab',
                    background=theme_colors['TABS'],  # tabs
                    foreground=theme_colors['TEXT_PRIMARY'],
                    padding=[20, 10],
                    font=(theme_colors['FONT_FAMILY'], theme_colors['FONT_SIZE_NORMAL'], 'bold'))
    style.map('TNotebook.Tab',
              background=[('selected', theme_colors['BG_PRIMARY']),
                          ('hover', theme_colors['GRAY_100'])])

    # Configure Frames
    style.configure('TFrame',
                    background=theme_colors['BG_PRIMARY'],
                    relief='flat')

    # Configure Labels
    style.configure('TLabel',
                    background=theme_colors['BG_PRIMARY'],
                    foreground=theme_colors['TEXT_PRIMARY'],
                    font=(theme_colors['FONT_FAMILY'], theme_colors['FONT_SIZE_NORMAL']))

    # Handle InfoCard background creation safely
    try:
        style.element_create('InfoCard.background', 'image',
                             '::ttk::solid',
                             border=8,
                             sticky='nsew',
                             color=theme_colors['PRIMARY_BLUE'])
    except:
        # Element already exists, we can proceed
        pass

    style.layout('InfoCard.TLabel', [
        ('InfoCard.background', {'sticky': 'nsew'}),
        ('Label.padding', {'sticky': 'nsew', 'children': [
            ('Label.label', {'sticky': 'nsew'})
        ]})
    ])

    style.configure('InfoCard.TLabel',
                    background=theme_colors['BG_PRIMARY'],
                    foreground=theme_colors['TEXT_PRIMARY'],
                    font=(theme_colors['FONT_FAMILY'],
                          theme_colors['FONT_SIZE_MEDIUM'], 'bold'),
                    padding=(5, 5, 5, 5),
                    anchor='center',
                    compound='center')

    style.configure('InfoCard.TFrame',
                    background=theme_colors['BG_PRIMARY'],
                    relief='raised',
                    borderwidth=2)

    # Configure modern button style
    style.configure('Modern.TButton',
                    background=theme_colors['PRIMARY_BLUE'],
                    foreground='white',
                    font=(theme_colors['FONT_FAMILY'],
                          theme_colors['FONT_SIZE_NORMAL'], 'bold'),
                    padding=[16, 8],
                    relief='flat',
                    borderwidth=0)
    style.map('Modern.TButton',
              background=[('hover', theme_colors['PRIMARY_BLUE_HOVER']),
                          ('pressed', theme_colors['PRIMARY_BLUE_HOVER'])])

    # Configure success button style
    style.configure('Success.TButton',
                    background=theme_colors['SECONDARY_GREEN'],
                    foreground='white',
                    font=(theme_colors['FONT_FAMILY'],
                          theme_colors['FONT_SIZE_NORMAL'], 'bold'),
                    padding=[16, 8],
                    relief='flat',
                    borderwidth=0)
    style.map('Success.TButton',
              background=[('hover', '#047857'),
                          ('pressed', '#047857')])

    # Configure danger button style
    style.configure('Danger.TButton',
                    background=theme_colors['SECONDARY_RED'],
                    foreground='white',
                    font=(theme_colors['FONT_FAMILY'],
                          theme_colors['FONT_SIZE_NORMAL'], 'bold'),
                    padding=[16, 8],
                    relief='flat',
                    borderwidth=0)
    style.map('Danger.TButton',
              background=[('hover', '#b91c1c'),
                          ('pressed', '#b91c1c')])

    # Configure secondary button style
    style.configure('Secondary.TButton',
                    background=theme_colors['GRAY_500'],  # Refresh button
                    foreground='white',
                    font=(theme_colors['FONT_FAMILY'],
                          theme_colors['FONT_SIZE_NORMAL'], 'bold'),
                    padding=[16, 8],
                    relief='flat',
                    borderwidth=0)
    style.map('Secondary.TButton',
              background=[('hover', theme_colors['GRAY_300']),
                          ('pressed', theme_colors['GRAY_300'])])

    # Configure Entry widgets
    style.configure('Modern.TEntry',
                    relief='solid',
                    borderwidth=1,
                    bordercolor=theme_colors['BORDER_COLOR'],
                    padding=[12, 8],
                    font=(theme_colors['FONT_FAMILY'], theme_colors['FONT_SIZE_NORMAL']))
    style.map('Modern.TEntry',
              bordercolor=[('focus', theme_colors['PRIMARY_BLUE'])])

    # Configure Combobox
    style.configure('Modern.TCombobox',
                    relief='solid',
                    borderwidth=1,
                    bordercolor=theme_colors['BORDER_COLOR'],
                    padding=[12, 8],
                    font=(theme_colors['FONT_FAMILY'], theme_colors['FONT_SIZE_NORMAL']))
    style.map('Modern.TCombobox',
              bordercolor=[('focus', theme_colors['PRIMARY_BLUE'])])

    # Configure Treeview
    style.configure('Modern.Treeview',
                    background=theme_colors['BG_PRIMARY'],
                    foreground=theme_colors['TEXT_PRIMARY'],
                    fieldbackground=theme_colors['BG_PRIMARY'],
                    borderwidth=1,
                    bordercolor=theme_colors['BORDER_COLOR'],
                    relief='solid',
                    rowheight=24,
                    font=(theme_colors['FONT_FAMILY'], theme_colors['FONT_SIZE_NORMAL']))

    # Configure all Treeview variants to use theme colors
    for treeview_style in ['Modern.Treeview', 'PaymentHistory.Treeview',
                           'Clients.Treeview', 'UnpaidLoans.Treeview',
                           'HistoryLoans.Treeview']:
        style.configure(treeview_style,
                        background=theme_colors['BG_SECONDARY'],
                        foreground=theme_colors['TEXT_PRIMARY'],
                        fieldbackground=theme_colors['BG_SECONDARY'],
                        borderwidth=1,
                        bordercolor=theme_colors['BORDER_COLOR'],
                        relief='solid',
                        rowheight=24,
                        font=(theme_colors['FONT_FAMILY'],
                              theme_colors['FONT_SIZE_NORMAL']))

        style.map(treeview_style,
                  background=[
                      ('selected', theme_colors['PRIMARY_BLUE_LIGHT'])],
                  foreground=[('selected', theme_colors['TEXT_PRIMARY'])])

    # Configure payment history Treeview styles
    for history_style in ['PaymentHistory.Treeview',
                          'UnpaidHistory.Treeview',
                          'HistorySubtable.Treeview']:
        style.configure(history_style,
                        background=theme_colors['BG_SECONDARY'],
                        foreground=theme_colors['TEXT_PRIMARY'],
                        fieldbackground=theme_colors['BG_SECONDARY'],
                        borderwidth=1,
                        bordercolor=theme_colors['BORDER_COLOR'],
                        relief='solid',
                        rowheight=24,
                        font=(theme_colors['FONT_FAMILY'],
                              theme_colors['FONT_SIZE_NORMAL']))

        style.map(history_style,
                  background=[
                      ('selected', theme_colors['PRIMARY_BLUE_LIGHT'])],
                  foreground=[('selected', theme_colors['TEXT_PRIMARY'])])

    # Configure LabelFrame
    style.configure('Modern.TLabelframe',
                    background=theme_colors['BG_PRIMARY'],
                    borderwidth=1,
                    bordercolor=theme_colors['BORDER_COLOR'],
                    relief='solid')
    style.configure('Modern.TLabelframe.Label',
                    background=theme_colors['BG_PRIMARY'],
                    foreground=theme_colors['TEXT_PRIMARY'],
                    font=(theme_colors['FONT_FAMILY'], theme_colors['FONT_SIZE_NORMAL'], 'bold'))

    # Configure Checkbutton
    style.configure('Modern.TCheckbutton',
                    background=theme_colors['BG_PRIMARY'],
                    foreground=theme_colors['TEXT_PRIMARY'],
                    font=(theme_colors['FONT_FAMILY'], theme_colors['FONT_SIZE_NORMAL']))

    return style


def get_base_path():
    script_db_path = os.path.join(os.path.dirname(
        os.path.abspath(__file__)), 'loan_management.db')
    if getattr(sys, 'frozen', False):
        bundled_path = os.path.dirname(sys.executable)
        bundled_db_path = os.path.join(bundled_path, 'loan_management.db')
        if os.path.exists(script_db_path):
            return os.path.dirname(script_db_path)
        return bundled_path
    return os.getcwd()


def get_encryption_key():
    key_path = os.path.join(get_base_path(), 'key.key')
    if not os.path.exists(key_path):
        key = Fernet.generate_key()
        with open(key_path, 'wb') as f:
            f.write(key)
    with open(key_path, 'rb') as f:
        return Fernet(f.read())


def format_currency(amount):
    """Format numbers with comma as thousand separator and 2 decimal places"""
    if amount is None:
        return "0.00"
    try:
        return "${:,.0f}".format(float(amount))
    except (ValueError, TypeError):
        return str(amount)


def normalize_dates(conn, table, column, date_formats=['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%m-%d-%Y']):
    c = conn.cursor()
    c.execute(f'SELECT id, {column} FROM {table}')
    rows = c.fetchall()
    for row in rows:
        row_id, date_value = row
        if date_value:
            parsed = False
            for date_format in date_formats:
                try:
                    parsed_date = datetime.strptime(date_value, date_format)
                    formatted_date = parsed_date.strftime('%m-%d-%Y')
                    c.execute(
                        f'UPDATE {table} SET {column} = ? WHERE id = ?', (formatted_date, row_id))
                    parsed = True
                    break
                except ValueError:
                    continue
            if not parsed:
                c.execute(
                    f'UPDATE {table} SET {column} = NULL WHERE id = ?', (row_id,))
    conn.commit()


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
        notes TEXT
    )''')
    c.execute("PRAGMA table_info(clients)")
    columns = [col[1] for col in c.fetchall()]
    if 'loan_date' not in columns:
        c.execute('ALTER TABLE clients ADD COLUMN loan_date TEXT')
        c.execute(
            'UPDATE clients SET loan_date = last_payment_date WHERE loan_date IS NULL')
    if 'notes' not in columns:
        c.execute('ALTER TABLE clients ADD COLUMN notes TEXT')
    normalize_dates(conn, 'clients', 'last_payment_date')
    normalize_dates(conn, 'clients', 'loan_date')
    c.execute('''CREATE TABLE IF NOT EXISTS payment_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER,
        payment_type TEXT NOT NULL,
        amount REAL NOT NULL,
        payment_date TEXT NOT NULL,
        notes TEXT,
        FOREIGN KEY (client_id) REFERENCES clients(id)
    )''')
    normalize_dates(conn, 'payment_history', 'payment_date')
    ensure_unpaid_column(conn)


def ensure_email_opt_in_column(conn):
    c = conn.cursor()
    c.execute("PRAGMA table_info(clients)")
    columns = [col[1] for col in c.fetchall()]
    if 'email_opt_in' not in columns:
        c.execute("ALTER TABLE clients ADD COLUMN email_opt_in INTEGER DEFAULT 1")
        conn.commit()


def ensure_unpaid_column(conn):
    c = conn.cursor()
    c.execute("PRAGMA table_info(clients)")
    columns = [col[1] for col in c.fetchall()]
    if 'unpaid' not in columns:
        c.execute("ALTER TABLE clients ADD COLUMN unpaid INTEGER DEFAULT 0")
        conn.commit()


def get_client_names(conn, filter_type=None):
    c = conn.cursor()
    query = 'SELECT name FROM clients'
    if filter_type == 'active':
        query += ' WHERE balance > 0 AND unpaid = 0'
    elif filter_type == 'unpaid':
        query += ' WHERE unpaid = 1'
    elif filter_type == 'history':
        query += ' WHERE balance <= 0.01'
    query += ' ORDER BY name'
    c.execute(query)
    return [row[0] for row in c.fetchall()]


def load_settings():
    default_columns = {
        'ID': True, 'Name': True, 'Email': True, 'Loan Amount': True,
        'Interest Rate': True, 'Last Payment': True, 'Balance': True,
        'Loan Date': True, 'Interest Due': True, 'Notes': True
    }
    default_font = {'family': 'Arial', 'size': 10, 'weight': 'normal'}
    default_colors = {
        'font_color': "#000000",
        'overdue_fg': "#FF0000",  # red
        'overdue_bg': "#FFFACD",  # light yellow
        'amount_positive': "#008000",  # green
        'amount_negative': "#FF0000",  # red
    }
    settings_path = os.path.join(get_base_path(), 'settings.json')
    settings = {
        'sender_email': '', 'sender_password': '', 'columns': default_columns,
        'font': default_font,
        'colors': default_colors,
        'dark_mode': False  # Default to light mode
    }
    try:
        if os.path.exists(settings_path):
            with open(settings_path, 'r') as f:
                loaded_settings = json.load(f)
                settings['sender_email'] = loaded_settings.get(
                    'sender_email', '')
                settings['sender_password'] = loaded_settings.get(
                    'sender_password', '')
                loaded_columns = loaded_settings.get('columns', {})
                settings['columns'] = {col: loaded_columns.get(
                    col, default_columns[col]) for col in default_columns}
                settings['font'] = {**default_font, **
                                    loaded_settings.get('font', {})}
                settings['colors'].update(loaded_settings.get('colors', {}))
                settings['dark_mode'] = loaded_settings.get('dark_mode', False)
                fernet = get_encryption_key()
                if settings['sender_password']:
                    settings['sender_password'] = fernet.decrypt(
                        settings['sender_password'].encode()).decode()
        return settings
    except Exception as e:
        messagebox.showerror(
            "Error", f"Failed to decrypt password: {e}. Please re-enter password in Settings.")
        settings['sender_password'] = ''
        return settings


def save_settings(sender_email, sender_password, columns, font_family, font_size, font_weight,
                  font_color, overdue_fg, overdue_bg, amount_positive, amount_negative, dark_mode):
    settings_path = os.path.join(get_base_path(), 'settings.json')
    fernet = get_encryption_key()
    encrypted_password = fernet.encrypt(
        sender_password.encode()).decode() if sender_password else ''
    settings = {
        'sender_email': sender_email,
        'sender_password': encrypted_password,
        'columns': columns,
        'font': {'family': font_family, 'size': font_size, 'weight': font_weight},
        'colors': {
            'font_color': font_color,
            'overdue_fg': overdue_fg,
            'overdue_bg': overdue_bg,
            'amount_positive': amount_positive,
            'amount_negative': amount_negative,
        },
        'dark_mode': dark_mode
    }
    try:
        with open(settings_path, 'w') as f:
            json.dump(settings, f, indent=4)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save settings: {e}")


def send_email_notification(to_email, client_name, balance, interest_rate, last_payment_date, sender_email, sender_password):
    if not sender_email or not sender_password:
        return "Email credentials not set. Cannot send notification.\n"
    try:
        interest_due = balance * interest_rate / \
            100 if balance and interest_rate else 0
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = f"Notificacion de pago para {client_name}"

        # Get the payment notes from the database
        payment_notes = "N/A"
        if last_payment_date:
            conn = sqlite3.connect(os.path.join(
                get_base_path(), 'loan_management.db'))
            c = conn.cursor()
            c.execute('''SELECT notes FROM payment_history
                         WHERE client_id = (SELECT id FROM clients WHERE email = ? AND name = ?)
                         AND payment_date = ?
                         ORDER BY id DESC LIMIT 1''',
                      (to_email, client_name, last_payment_date))
            result = c.fetchone()
            payment_notes = result[0] if result and result[0] else " "
            conn.close()

        body = f"""{client_name},

Balance de préstamo: {format_currency(balance)}
Interes mensual: {format_currency(interest_due)} 
Ultimo mes pago: {last_payment_date if last_payment_date else "N/A"}. [{payment_notes}]


Macpen Inversiones"""

        msg.attach(MIMEText(body, 'plain'))
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        return f"Notification sent to {to_email}\n"
    except smtplib.SMTPAuthenticationError:
        return "Invalid email or password. Please check Settings tab credentials.\n"
    except Exception as e:
        return f"Failed to send notification: {str(e)}\n"


def check_due_payments(sender_email, sender_password, db_path, notification_dates, update_last_payment=False):
    conn = sqlite3.connect(db_path)
    ensure_email_opt_in_column(conn)  # Ensure column exists
    try:
        c = conn.cursor()
        # Only notify opted-in clients
        c.execute(
            'SELECT id, name, email, balance, interest_rate, last_payment_date FROM clients WHERE balance > 0 AND email_opt_in = 1')
        clients = c.fetchall()
        if not clients:
            messagebox.showinfo("Info", "No clients found for payment checks.")
            return notification_dates
        current_date = datetime.now().date()
        notifications_sent = 0
        updated_notification_dates = notification_dates.copy()
        for client in clients:
            client_id, name, email, balance, interest_rate, last_payment_date = client
            try:
                if not last_payment_date:
                    continue
                last_payment = datetime.strptime(
                    last_payment_date, '%m-%d-%Y').date()
                days_since_payment = (current_date - last_payment).days
                if days_since_payment < 30:
                    continue
                last_notification = updated_notification_dates.get(client_id)
                if last_notification:
                    last_notification = datetime.strptime(
                        last_notification, '%Y-%m-%d').date()
                    if (current_date - last_notification).days < 7:
                        continue
                result = send_email_notification(
                    email, name, balance, interest_rate, last_payment_date, sender_email, sender_password)
                if "Failed" not in result:
                    updated_notification_dates[client_id] = current_date.strftime(
                        '%Y-%m-%d')
                    notifications_sent += 1
                else:
                    messagebox.showerror("Email Error", result)
                if update_last_payment:
                    c.execute('UPDATE clients SET last_payment_date = ? WHERE id = ?',
                              (current_date.strftime('%m-%d-%Y'), client_id))
            except ValueError as e:
                messagebox.showerror(
                    "Error", f"Error processing client {name}: Invalid date format in last_payment_date ({last_payment_date}). {str(e)}")
        if update_last_payment:
            conn.commit()
        if notifications_sent > 0:
            messagebox.showinfo(
                "Scheduler", f"Sent reminders to {notifications_sent} clients.")
        return updated_notification_dates
    finally:
        conn.close()


def refresh_client_table(tree, self, search_term=None, visible_columns=None, conn=None, custom_font=None, balance_filter=None, sort_column=None, sort_reverse=False, unpaid_filter=False):
    try:
        for item in tree.get_children():
            tree.delete(item)
        if not visible_columns or not conn:
            self.status_var.set(
                "Error: No visible columns or database connection.")
            return
        c = conn.cursor()
        query = 'SELECT id, name, email, loan_amount, interest_rate, last_payment_date, balance, loan_date, notes, unpaid FROM clients'
        params = []
        conditions = []

        if balance_filter:
            conditions.append('balance <= 0.01' if balance_filter ==
                              '= 0' else 'balance ' + balance_filter)

        if unpaid_filter:
            conditions.append('unpaid = 1')
        else:
            conditions.append('unpaid = 0')

        if search_term:
            search_term = search_term.lower()
            conditions.append('(lower(name) LIKE ? OR lower(email) LIKE ?)')
            params.extend(['%' + search_term + '%', '%' + search_term + '%'])

        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)

        c.execute(query, params)
        clients = c.fetchall()
        # Configure tags for coloring
        tree.tag_configure('default', foreground=self.font_color.get())
        tree.tag_configure(
            'overdue', foreground=self.overdue_fg.get(), background=self.overdue_bg.get())
        tree.tag_configure('amount_positive',
                           foreground=self.amount_positive.get())
        tree.tag_configure('amount_negative',
                           foreground=self.amount_negative.get())
        tree.tag_configure('client', font=custom_font)
        column_indices = {
            'ID': 0, 'Name': 1, 'Email': 2, 'Loan Amount': 3, 'Interest Rate': 4,
            'Last Payment': 5, 'Balance': 6, 'Loan Date': 7, 'Notes': 8, 'Interest Due': 9
        }
        client_data = []
        for client in clients:
            id_, name, email, loan_amount, interest_rate, last_payment, balance, loan_date, notes, unpaid = client
            # Process notes to prevent multiline display and second line snippets
            if notes:
                # Replace newlines with spaces to prevent multiline display
                notes = notes.replace('\n', ' ').replace('\r', ' ')
                # Truncate based on collapsed state or default length
                if id_ in self.collapsed_notes:
                    notes = notes[:10] + '...' if len(notes) > 10 else notes
                else:
                    # Limit to reasonable single-line length (40 characters)
                    notes = notes[:40] + '...' if len(notes) > 40 else notes
            interest_due = balance * interest_rate / \
                100 if balance and interest_rate else 0
            raw_values = [id_, name, email, loan_amount, interest_rate, last_payment or '',
                          balance, loan_date or '', notes or '', interest_due]
            display_values = [
                id_, name, email,
                format_currency(
                    loan_amount) if loan_amount is not None else '',
                f"{interest_rate:.0f}%" if interest_rate is not None else '',
                last_payment or '',
                format_currency(balance) if balance is not None else '',
                loan_date or '',
                notes or '',
                format_currency(interest_due)
            ]
            filtered_display = [display_values[column_indices[col]]
                                for col in visible_columns]
            client_data.append((raw_values, filtered_display))
        if sort_column and sort_column in column_indices:
            col_idx = column_indices[sort_column]

            def sort_key(item):
                val = item[0][col_idx]
                if sort_column in ['Loan Amount', 'Interest Rate', 'Balance', 'Interest Due']:
                    return float(val) if val is not None else float('-inf')
                elif sort_column in ['Last Payment', 'Loan Date']:
                    try:
                        return datetime.strptime(val, '%m-%d-%Y') if val else datetime.min
                    except ValueError:
                        return datetime.min
                return str(val).lower() if val else ''
            client_data.sort(key=sort_key, reverse=sort_reverse)
            self.status_var.set(
                f"Sorted {sort_column} {'descending' if sort_reverse else 'ascending'}.")
        else:
            self.status_var.set("Table refreshed.")
        for raw, display in client_data:
            id_, name, email, loan_amount, interest_rate, last_payment, balance, loan_date, notes, interest_due = raw
            tags = ['default', 'client']
            # Overdue logic: overdue if >30 days since last payment and balance > 0
            overdue = False
            if last_payment and balance and float(balance) > 0:
                try:
                    last_payment_dt = datetime.strptime(
                        last_payment, '%m-%d-%Y')
                    if (datetime.now().date() - last_payment_dt.date()).days > 30:
                        overdue = True
                except Exception:
                    pass
            if overdue:
                tags.append('overdue')
            # Amount coloring: cell-specific, but Treeview tags apply to row, so we'll tag negative balance
            if balance is not None:
                try:
                    balance_val = float(balance)
                    if balance_val < 0:
                        tags.append('amount_negative')
                    elif balance_val > 0:
                        tags.append('amount_positive')
                except Exception:
                    pass
            tree.insert('', 'end', values=display,
                        tags=tuple(tags), text=str(raw))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to refresh table: {str(e)}")
        self.status_var.set(f"Failed to refresh table: {str(e)}")


def sort_treeview(tree, column, data_fetcher, fetch_args, column_index_map, **kwargs):
    current_sort = getattr(tree, 'sort_column', None)
    sort_reverse = not getattr(
        tree, 'sort_reverse', False) if current_sort == column else False
    tree.sort_column = column
    tree.sort_reverse = sort_reverse

    # Save the sort state if we can identify the tree
    try:
        tree_name = getattr(tree, 'tree_name', None)
        if tree_name and hasattr(fetch_args[1], '_save_sort_state'):
            fetch_args[1]._save_sort_state(tree_name, column, sort_reverse)
    except Exception:
        pass  # Continue even if saving fails

    try:
        data_fetcher(*fetch_args, sort_column=column,
                     sort_reverse=sort_reverse, **kwargs)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to sort {column}: {str(e)}")
        fetch_args[0].master.status_var.set(
            f"Failed to sort {column}: {str(e)}")


class LoanApp:
    def _update_suggestion_lists(self):
        self.all_client_names = get_client_names(self.conn)
        self.active_client_names = get_client_names(
            self.conn, filter_type='active')
        self.unpaid_client_names = get_client_names(
            self.conn, filter_type='unpaid')
        self.history_client_names = get_client_names(
            self.conn, filter_type='history')

    def _load_sort_state(self):
        sort_state_path = os.path.join(get_base_path(), 'sort_state.json')
        if os.path.exists(sort_state_path):
            try:
                with open(sort_state_path, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_sort_state(self, tree_name, sort_column, sort_reverse):
        sort_state_path = os.path.join(get_base_path(), 'sort_state.json')
        try:
            # Load existing sort state
            sort_state = self._load_sort_state()
            # Update sort state for this specific tree
            sort_state[tree_name] = {
                'sort_column': sort_column, 'sort_reverse': sort_reverse}
            with open(sort_state_path, 'w') as f:
                json.dump(sort_state, f)
        except Exception as e:
            logging.error(f"Failed to save sort state: {e}")

    def _load_window_geometry(self):
        geometry_path = os.path.join(get_base_path(), 'window_geometry.json')
        if os.path.exists(geometry_path):
            try:
                with open(geometry_path, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return None

    def _save_window_geometry(self):
        geometry_path = os.path.join(get_base_path(), 'window_geometry.json')
        try:
            geometry = self.root.geometry()
            with open(geometry_path, 'w') as f:
                json.dump({'geometry': geometry}, f)
        except Exception as e:
            logging.error(f"Failed to save window geometry: {e}")

    def _apply_popup_styling(self, popup_window):
        """Apply global font and color styling to popup windows for consistent UI."""
        try:
            # Apply background color to the popup window
            theme_colors = ModernTheme.get_dark_theme(
            ) if self.dark_mode.get() else ModernTheme.get_light_theme()
            popup_window.configure(bg=theme_colors['BG_PRIMARY'])

            # Apply custom font and font color to all widgets in the popup
            self._update_widget_fonts(
                popup_window, self.custom_font, self.font_color.get())

        except Exception as e:
            # Log error but don't interrupt the popup creation
            logging.error(f"Failed to apply popup styling: {e}")

    def add_calendar_button(self, parent, entry_widget, row, column):
        """Add a calendar button next to a date entry field"""
        def show_calendar():
            CalendarPopup(parent, entry_widget, font=self.custom_font)

        calendar_btn = ttk.Button(parent, text="📅", width=3,
                                  command=show_calendar)
        calendar_btn.grid(row=row, column=column, padx=(0, 5), sticky='e')
        return calendar_btn

    def __init__(self, root):
        self.root = root
        self.root.title("MACPEN INVERSIONES - Loan Management System")

        # Initialize dark mode variable
        self.dark_mode = tk.BooleanVar(value=False)

        # Load settings first to get dark mode preference
        settings = load_settings()
        self.dark_mode.set(settings.get('dark_mode', False))

        # Configure modern styling with dark mode preference
        self.style = configure_modern_style(self.dark_mode.get())

        # Set window background color based on theme
        theme_colors = ModernTheme.get_dark_theme(
        ) if self.dark_mode.get() else ModernTheme.get_light_theme()
        self.root.configure(bg=theme_colors['BG_PRIMARY'])

        # Apply modern font settings
        self.root.option_add(
            '*Font', (ModernTheme.get_light_theme()['FONT_FAMILY'], ModernTheme.get_light_theme()['FONT_SIZE_NORMAL']))

        # Load and apply saved window geometry
        saved_geometry = self._load_window_geometry()
        if saved_geometry and 'geometry' in saved_geometry:
            self.root.geometry(saved_geometry['geometry'])
        else:
            # Increased default size for better modern look
            self.root.geometry("1200x800")
        self.db_path = os.path.join(get_base_path(), 'loan_management.db')
        self.notification_dates = self._load_notification_dates()
        self.conn = sqlite3.connect(self.db_path)
        init_db(self.conn)
        ensure_email_opt_in_column(self.conn)
        self.sender_email = tk.StringVar()
        self.sender_password = tk.StringVar()
        self.font_family = tk.StringVar(value="Arial")
        self.font_size = tk.StringVar(value="10")
        self.font_bold = tk.BooleanVar(value=False)
        self.column_vars = {col: tk.BooleanVar(value=True) for col in [
            'ID', 'Name', 'Email', 'Loan Amount', 'Interest Rate', 'Last Payment', 'Balance', 'Loan Date', 'Interest Due', 'Notes']}
        settings = load_settings()
        self.sender_email.set(settings['sender_email'])
        self.sender_password.set(settings['sender_password'])
        self.font_family.set(settings['font']['family'])
        self.font_size.set(str(settings['font']['size']))
        self.font_bold.set(settings['font']['weight'] == 'bold')
        for col, value in settings['columns'].items():
            if col in self.column_vars:
                self.column_vars[col].set(value)
        # === COLOR SETTINGS ===
        self.font_color = tk.StringVar(
            value=settings['colors'].get('font_color', "#269DA8"))
        self.overdue_fg = tk.StringVar(
            value=settings['colors'].get('overdue_fg', "#E98315"))
        self.overdue_bg = tk.StringVar(
            value=settings['colors'].get('overdue_bg', "#77D4CC"))
        self.amount_positive = tk.StringVar(
            value=settings['colors'].get('amount_positive', "#008000"))
        self.amount_negative = tk.StringVar(
            value=settings['colors'].get('amount_negative', "#FF0000"))
        # === END COLOR SETTINGS ===
        self.custom_font = tkfont.Font(family=self.font_family.get(), size=int(
            self.font_size.get()), weight='bold' if self.font_bold.get() else 'normal')
        self.status_var = tk.StringVar(value="Ready")
        self.all_client_names = get_client_names(self.conn)
        self.active_client_names = []
        self.unpaid_client_names = []
        self.history_client_names = []
        self._update_suggestion_lists()
        self._updating_combobox = False
        self.collapsed_notes = {}
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        main_frame = ttk.Frame(root)
        main_frame.pack(padx=10, pady=10, fill="both", expand=True)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True)

        # View All Clients tab
        view_frame = ttk.Frame(self.notebook)
        self.notebook.add(view_frame, text="View All Clients")

        # Create a container frame for the top section
        top_frame = ttk.Frame(view_frame)
        top_frame.grid(row=0, column=0, columnspan=2, pady=5, sticky="ew")
        view_frame.grid_columnconfigure(0, weight=1)

        # Info cards frame
        info_cards_frame = ttk.Frame(top_frame)
        info_cards_frame.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        # Total Loaned Card
        total_loaned_card = ttk.Frame(
            info_cards_frame, style='InfoCard.TFrame')
        total_loaned_card.grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        info_cards_frame.grid_columnconfigure(0, weight=1)
        total_loaned_card.grid_columnconfigure(0, weight=1)
        total_loaned_card.grid_rowconfigure(0, weight=1)
        total_loaned_card.grid_rowconfigure(1, weight=1)

        total_loaned_label = ttk.Label(
            total_loaned_card, text="TOTAL LOANED:", style='InfoCard.TLabel')
        total_loaned_label.grid(row=0, column=0, sticky="ew", padx=5)
        self.total_loaned_value = ttk.Label(
            total_loaned_card, text="$0.00", style='InfoCard.TLabel')
        self.total_loaned_value.grid(row=1, column=0, sticky="ew", padx=5)

        # Total Outstanding Card
        total_outstanding_card = ttk.Frame(
            info_cards_frame, style='InfoCard.TFrame')
        total_outstanding_card.grid(
            row=0, column=1, padx=10, pady=5, sticky="ew")
        info_cards_frame.grid_columnconfigure(1, weight=1)
        total_outstanding_card.grid_columnconfigure(0, weight=1)
        total_outstanding_card.grid_rowconfigure(0, weight=1)
        total_outstanding_card.grid_rowconfigure(1, weight=1)

        total_outstanding_label = ttk.Label(
            total_outstanding_card, text="TOTAL OUTSTANDING:", style='InfoCard.TLabel')
        total_outstanding_label.grid(row=0, column=0, sticky="ew", padx=5)
        self.total_outstanding_value = ttk.Label(
            total_outstanding_card, text="$0.00", style='InfoCard.TLabel')
        self.total_outstanding_value.grid(row=1, column=0, sticky="ew", padx=5)

        # Search frame
        search_frame = ttk.Frame(top_frame)
        search_frame.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        top_frame.grid_columnconfigure(0, weight=1)
        top_frame.grid_columnconfigure(1, weight=0)
        top_frame.grid_columnconfigure(2, weight=1)

        # Right Info cards frame
        right_info_cards_frame = ttk.Frame(top_frame)
        right_info_cards_frame.grid(
            row=0, column=2, padx=10, pady=5, sticky="e")

        # Active Accounts Card
        active_accounts_card = ttk.Frame(
            right_info_cards_frame, style='InfoCard.TFrame')
        active_accounts_card.grid(
            row=0, column=0, padx=10, pady=5, sticky="ew")
        right_info_cards_frame.grid_columnconfigure(0, weight=1)
        active_accounts_card.grid_columnconfigure(0, weight=1)
        active_accounts_card.grid_rowconfigure(0, weight=1)
        active_accounts_card.grid_rowconfigure(1, weight=1)

        active_accounts_label = ttk.Label(
            active_accounts_card, text="ACTIVE ACCOUNTS:", style='InfoCard.TLabel')
        active_accounts_label.grid(row=0, column=0, sticky="ew", padx=5)
        self.active_accounts_value = ttk.Label(
            active_accounts_card, text="0", style='InfoCard.TLabel')
        self.active_accounts_value.grid(row=1, column=0, sticky="ew", padx=5)

        # Overdue Accounts Card
        overdue_accounts_card = ttk.Frame(
            right_info_cards_frame, style='InfoCard.TFrame')
        overdue_accounts_card.grid(
            row=0, column=1, padx=10, pady=5, sticky="ew")
        right_info_cards_frame.grid_columnconfigure(1, weight=1)
        overdue_accounts_card.grid_columnconfigure(0, weight=1)
        overdue_accounts_card.grid_rowconfigure(0, weight=1)
        overdue_accounts_card.grid_rowconfigure(1, weight=1)

        overdue_accounts_label = ttk.Label(
            overdue_accounts_card, text="OVERDUE ACCOUNTS:", style='InfoCard.TLabel')
        overdue_accounts_label.grid(row=0, column=0, sticky="ew", padx=5)
        self.overdue_accounts_value = ttk.Label(
            overdue_accounts_card, text="0", style='InfoCard.TLabel')
        self.overdue_accounts_value.grid(row=1, column=0, sticky="ew", padx=5)

        ttk.Label(search_frame, text="Search (Name or Email):",
                  anchor="center").pack(pady=5)
        self.search_entry = self.create_combobox(
            search_frame, 'active_client_names', 'search_entry', geometry='pack', width=30)
        ttk.Button(search_frame, text="Search", style="Modern.TButton",
                   command=self.search_clients_in_table).pack(pady=5)

        columns = ('ID', 'Name', 'Email', 'Loan Amount', 'Interest Rate',
                   'Last Payment', 'Balance', 'Loan Date', 'Interest Due', 'Notes')
        self.tree = ttk.Treeview(
            view_frame, columns=columns, show='headings', style='Clients.Treeview')
        self.tree.tree_name = 'main_clients_tree'  # Add unique identifier
        visible_columns = self.get_visible_columns()
        self.tree['columns'] = visible_columns
        column_indices = {
            'ID': 0, 'Name': 1, 'Email': 2, 'Loan Amount': 3, 'Interest Rate': 4,
            'Last Payment': 5, 'Balance': 6, 'Loan Date': 7, 'Notes': 8, 'Interest Due': 9
        }
        for col in visible_columns:
            self.tree.heading(col, text=col, command=lambda c=col: sort_treeview(
                self.tree, c, refresh_client_table,
                [self.tree, self, self.search_entry.get(), visible_columns,
                 self.conn],
                column_indices, custom_font=self.custom_font, balance_filter='> 0'
            ))
            self.tree.column(col, width=100, anchor="center")
        self.tree.grid(row=1, column=0, columnspan=2,
                       padx=5, pady=5, sticky="nsew")
        self.tree.bind('<Double-1>', self.toggle_note)
        self.tree.bind('<<TreeviewSelect>>', self.on_client_select)
        # Create a frame to hold buttons horizontally
        button_frame = ttk.Frame(view_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=5)

        # Add buttons to the frame with modern styles
        ttk.Button(button_frame, text="Refresh Table", command=self.refresh_all_tables, style="Secondary.TButton").grid(
            row=0, column=0, padx=2)
        ttk.Button(button_frame, text="Delete Selected", command=self.delete_selected_client, style="Danger.TButton").grid(
            row=0, column=1, padx=2)
        ttk.Button(button_frame, text="Edit Selected", command=lambda: self.load_client_for_edit(self.tree), style="Modern.TButton").grid(
            row=0, column=2, padx=2)
        ttk.Button(button_frame, text="Manage Payments", command=lambda: self.load_manage_payment_popup(self.tree), style="Success.TButton").grid(
            row=0, column=3, padx=2)
        ttk.Label(view_frame, text="Payment History for Selected Client:").grid(
            row=6, column=0, columnspan=2, pady=5)
        history_columns = ('ID', 'Client Name', 'Principal',
                           'Interest', 'Date', 'Notes')
        self.client_payment_tree = ttk.Treeview(
            view_frame,
            style='PaymentHistory.Treeview',  # Ensure this matches the style name
            columns=history_columns,
            show='headings'
        )
        self.client_payment_tree.tree_name = 'client_payment_tree'  # Add unique identifier
        self.client_payment_tree['columns'] = history_columns
        for col in history_columns:
            self.client_payment_tree.heading(col, text=col, command=lambda c=col: sort_treeview(
                self.client_payment_tree, c, self.fetch_payment_history,
                [self.selected_client_id.get(), self.selected_client_name.get(),
                 self.client_payment_tree, self.client_payment_totals_label],
                {'ID': 0, 'Client Name': 1, 'Principal': 2,
                    'Interest': 3, 'Date': 4, 'Notes': 5},
                custom_font=self.custom_font))
            self.client_payment_tree.column(col, width=100, anchor="center")
        self.client_payment_tree.grid(
            row=7, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
        ttk.Button(view_frame, text="Edit Selected Payment", command=self.load_payment_for_edit).grid(
            row=8, column=1, columnspan=1, pady=5, sticky="w")
        ttk.Button(view_frame, text="Delete Selected Payment", command=self.delete_selected_payment).grid(
            row=8, column=0, columnspan=1, pady=5, sticky="e")
        self.client_payment_totals_label = ttk.Label(
            view_frame, text="Total Payments: $0.00, Total Principal: $0.00, Total Interest: $0.00")
        self.client_payment_totals_label.grid(
            row=9, column=0, columnspan=2, pady=5)
        view_frame.grid_rowconfigure(1, weight=1)
        view_frame.grid_rowconfigure(7, weight=1)
        view_frame.grid_columnconfigure(0, weight=1)
        view_frame.grid_columnconfigure(1, weight=1)
        self.selected_client_id = tk.StringVar()
        self.selected_client_name = tk.StringVar()
        refresh_client_table(self.tree, self, self.search_entry.get(), visible_columns,
                             conn=self.conn, custom_font=self.custom_font, balance_filter='> 0')

        # Add Client tab
        add_frame = ttk.Frame(self.notebook)
        self.notebook.add(add_frame, text="Add Client")
        ttk.Label(add_frame, text="Name:").grid(
            row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_entry = ttk.Entry(add_frame, width=40)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(add_frame, text="Email:").grid(
            row=1, column=0, padx=5, pady=5, sticky="e")
        self.email_entry = ttk.Entry(add_frame, width=40)
        self.email_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(add_frame, text="Loan Amount ($):").grid(
            row=2, column=0, padx=5, pady=5, sticky="e")
        self.loan_entry = ttk.Entry(add_frame, width=40)
        self.loan_entry.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(add_frame, text="Interest Rate (%):").grid(
            row=3, column=0, padx=5, pady=5, sticky="e")
        self.rate_entry = ttk.Entry(add_frame, width=40)
        self.rate_entry.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(add_frame, text="Loan Date (MM-DD-YYYY):").grid(row=4,
                                                                  column=0, padx=5, pady=5, sticky="e")
        self.loan_date_entry = ttk.Entry(add_frame, width=40)
        self.loan_date_entry.insert(0, datetime.now().strftime('%m-%d-%Y'))
        self.loan_date_entry.grid(row=4, column=1, padx=5, pady=5, sticky="ew")
        self.add_calendar_button(
            add_frame, self.loan_date_entry, row=4, column=2)
        ttk.Label(add_frame, text="Notes:").grid(
            row=5, column=0, padx=5, pady=5, sticky="e")
        self.notes_entry = tk.Text(add_frame, width=40, height=4)
        self.notes_entry.grid(row=5, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(add_frame, text="Add Client", command=self.add_client).grid(
            row=6, column=1, columnspan=2, pady=5)
        ttk.Button(add_frame, text="Import Clients from File", command=self.import_clients).grid(
            row=7, column=1, columnspan=2, pady=5)
        self.email_opt_in_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(add_frame, text="Send email payment reminders to this client", variable=self.email_opt_in_var).grid(
            row=6, column=0, columnspan=2, sticky="w", padx=10)

        # Unpaid Loans tab
        unpaid_loans_frame = ttk.Frame(self.notebook)
        self.notebook.add(unpaid_loans_frame, text="Unpaid Loans")
        add_client_index = self.notebook.index(add_frame)
        self.notebook.insert(add_client_index + 1, unpaid_loans_frame)
        ttk.Label(unpaid_loans_frame,
                  text="Search Client (Name):").pack(pady=5)
        self.unpaid_search_entry = self.create_combobox(
            unpaid_loans_frame, 'unpaid_client_names', 'unpaid_search_entry', geometry='pack')
        ttk.Button(unpaid_loans_frame, text="Search",
                   command=self.search_unpaid_loans).pack(pady=5)
        ttk.Button(unpaid_loans_frame, text="Refresh Table",
                   command=self.refresh_all_tables).pack(pady=5)
        self.unpaid_loans_tree = ttk.Treeview(
            unpaid_loans_frame,
            style='UnpaidLoans.Treeview',
            columns=columns,
            show='headings'
        )
        self.unpaid_loans_tree.tree_name = 'unpaid_loans_tree'
        self.unpaid_loans_tree['columns'] = visible_columns
        for col in visible_columns:
            self.unpaid_loans_tree.heading(col, text=col, command=lambda c=col: sort_treeview(
                self.unpaid_loans_tree, c, refresh_client_table,
                [self.unpaid_loans_tree, self,
                 self.unpaid_search_entry.get(), visible_columns, self.conn],
                column_indices, custom_font=self.custom_font, balance_filter='> 0', unpaid_filter=True
            ))
            self.unpaid_loans_tree.column(col, width=100, anchor="center")
        self.unpaid_loans_tree.pack(padx=5, pady=5, fill="both", expand=True)
        self.unpaid_loans_tree.bind('<Double-1>', self.toggle_note_unpaid)
        self.unpaid_loans_tree.bind(
            '<<TreeviewSelect>>', self.on_unpaid_client_select)

        unpaid_button_frame = ttk.Frame(unpaid_loans_frame)
        unpaid_button_frame.pack(pady=5)

        ttk.Button(unpaid_button_frame, text="Delete Selected",
                   command=self.delete_selected_unpaid_client, style="Danger.TButton").grid(row=0, column=0, padx=2)
        ttk.Button(unpaid_button_frame, text="Edit Selected", command=lambda: self.load_client_for_edit(self.unpaid_loans_tree), style="Modern.TButton").grid(
            row=0, column=1, padx=2)
        ttk.Button(unpaid_button_frame, text="Manage Payments", command=lambda: self.load_manage_payment_popup(self.unpaid_loans_tree), style="Success.TButton").grid(
            row=0, column=2, padx=2)
        ttk.Label(unpaid_loans_frame,
                  text="Payment History for Selected Client:").pack(pady=5)
        self.unpaid_history_subtable = ttk.Treeview(
            unpaid_loans_frame,
            style='UnpaidHistory.Treeview',  # New consistent style
            columns=history_columns,
            show='headings'
        )
        self.unpaid_history_subtable.tree_name = 'unpaid_history_subtable'
        self.unpaid_history_subtable['columns'] = history_columns
        for col in history_columns:
            self.unpaid_history_subtable.heading(col, text=col, command=lambda c=col: sort_treeview(
                self.unpaid_history_subtable, c, self.fetch_payment_history,
                [self.selected_unpaid_client_id.get(), self.selected_unpaid_client_name.get(),
                 self.unpaid_history_subtable, self.unpaid_totals_label],
                {'ID': 0, 'Client Name': 1, 'Principal': 2,
                    'Interest': 3, 'Date': 4, 'Notes': 5},
                custom_font=self.custom_font))
            self.unpaid_history_subtable.column(
                col, width=100, anchor="center")
        self.unpaid_history_subtable.pack(
            padx=5, pady=5, fill="both", expand=True)

        # Add buttons for editing/deleting payments in the unpaid history subtable
        unpaid_subtable_button_frame = ttk.Frame(unpaid_loans_frame)
        unpaid_subtable_button_frame.pack(pady=5)

        ttk.Button(unpaid_subtable_button_frame, text="Edit Selected Payment",
                   command=self.load_payment_for_edit).grid(row=0, column=1, padx=2)
        ttk.Button(unpaid_subtable_button_frame, text="Delete Selected Payment",
                   command=self.delete_selected_payment).grid(row=0, column=0, padx=2)

        self.unpaid_totals_label = ttk.Label(
            unpaid_loans_frame, text="Total Payments: $0.00, Total Principal: $0.00, Total Interest: $0.00")
        self.unpaid_totals_label.pack(pady=5)
        self.selected_unpaid_client_id = tk.StringVar()
        self.selected_unpaid_client_name = tk.StringVar()

        # Loans History tab
        loans_history_frame = ttk.Frame(self.notebook)
        self.notebook.add(loans_history_frame, text="Loans History")
        ttk.Label(loans_history_frame,
                  text="Search Client (Name):").pack(pady=5)
        self.history_search_entry = self.create_combobox(
            loans_history_frame, 'history_client_names', 'history_search_entry', geometry='pack')
        ttk.Button(loans_history_frame, text="Search",
                   command=self.search_loans_history).pack(pady=5)
        ttk.Button(loans_history_frame, text="Refresh Table",
                   command=self.refresh_all_tables).pack(pady=5)
        self.loans_history_tree = ttk.Treeview(
            loans_history_frame,
            style='HistoryLoans.Treeview',  # Added style
            columns=columns,
            show='headings'
        )
        self.loans_history_tree.tree_name = 'loans_history_tree'  # Add unique identifier
        self.loans_history_tree['columns'] = visible_columns
        for col in visible_columns:
            self.loans_history_tree.heading(col, text=col, command=lambda c=col: sort_treeview(
                self.loans_history_tree, c, refresh_client_table,
                [self.loans_history_tree, self,
                 self.history_search_entry.get(), visible_columns, self.conn],
                column_indices, custom_font=self.custom_font, balance_filter='= 0'
            ))
            self.loans_history_tree.column(col, width=100, anchor="center")
        self.loans_history_tree.pack(padx=5, pady=5, fill="both", expand=True)
        self.loans_history_tree.bind('<Double-1>', self.toggle_note_history)
        self.loans_history_tree.bind(
            '<<TreeviewSelect>>', self.on_history_client_select)

        # Create a frame to hold buttons horizontally
        history_button_frame = ttk.Frame(loans_history_frame)
        history_button_frame.pack(pady=5)

        ttk.Button(history_button_frame, text="Delete Selected",
                   command=self.delete_selected_history_client, style="Danger.TButton").grid(row=0, column=0, padx=2)
        ttk.Button(history_button_frame, text="Edit Selected", command=lambda: self.load_client_for_edit(self.loans_history_tree), style="Modern.TButton").grid(
            row=0, column=1, padx=2)
        ttk.Button(history_button_frame, text="Manage Payments", command=lambda: self.load_manage_payment_popup(self.loans_history_tree), style="Success.TButton").grid(
            row=0, column=2, padx=2)

        ttk.Label(loans_history_frame,
                  text="Payment History for Selected Client:").pack(pady=5)
        self.history_subtable = ttk.Treeview(
            loans_history_frame,
            style='HistorySubtable.Treeview',  # New consistent style
            columns=history_columns,
            show='headings'
        )
        self.history_subtable.tree_name = 'history_subtable'  # Add unique identifier
        self.history_subtable['columns'] = history_columns
        for col in history_columns:
            self.history_subtable.heading(col, text=col, command=lambda c=col: sort_treeview(
                self.history_subtable, c, self.fetch_payment_history,
                [self.selected_history_client_id.get(), self.selected_history_client_name.get(),
                 self.history_subtable, self.history_totals_label],
                {'ID': 0, 'Client Name': 1, 'Principal': 2,
                    'Interest': 3, 'Date': 4, 'Notes': 5},
                custom_font=self.custom_font))
            self.history_subtable.column(col, width=100, anchor="center")
        self.history_subtable.pack(padx=5, pady=5, fill="both", expand=True)

        # Add buttons for editing/deleting payments in the history subtable
        history_subtable_button_frame = ttk.Frame(loans_history_frame)
        history_subtable_button_frame.pack(pady=5)

        ttk.Button(history_subtable_button_frame, text="Edit Selected Payment",
                   command=self.load_payment_for_edit).grid(row=0, column=1, padx=2)
        ttk.Button(history_subtable_button_frame, text="Delete Selected Payment",
                   command=self.delete_selected_payment).grid(row=0, column=0, padx=2)

        self.history_totals_label = ttk.Label(
            loans_history_frame, text="Total Payments: $0.00, Total Principal: $0.00, Total Interest: $0.00")
        self.history_totals_label.pack(pady=5)
        self.selected_history_client_id = tk.StringVar()
        self.selected_history_client_name = tk.StringVar()

        # Export Data tab
        export_frame = ttk.Frame(self.notebook)
        self.notebook.add(export_frame, text="Export Data")
        ttk.Label(export_frame, text="Export Type:").grid(
            row=0, column=0, padx=5, pady=5, sticky="e")
        self.export_type = tk.StringVar(value="Clients")
        ttk.Radiobutton(export_frame, text="Clients", value="Clients", variable=self.export_type).grid(
            row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Radiobutton(export_frame, text="Payment History", value="Payment History",
                        variable=self.export_type).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Label(export_frame, text="Client Name:").grid(
            row=1, column=0, padx=5, pady=5, sticky="e")
        self.export_client_entry = self.create_combobox(
            export_frame, 'all_client_names', 'export_client_entry', geometry='grid', row=1, column=1, columnspan=2)
        ttk.Label(export_frame, text="Balance Min ($):").grid(
            row=2, column=0, padx=5, pady=5, sticky="e")
        self.export_balance_min = ttk.Entry(export_frame, width=20)
        self.export_balance_min.grid(
            row=2, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(export_frame, text="Balance Max ($):").grid(
            row=2, column=2, padx=5, pady=5, sticky="e")
        self.export_balance_max = ttk.Entry(export_frame, width=20)
        self.export_balance_max.grid(
            row=2, column=3, padx=5, pady=5, sticky="w")
        ttk.Label(export_frame, text="Loan Date Start (MM-DD-YYYY):").grid(row=3,
                                                                           column=0, padx=5, pady=5, sticky="e")
        self.export_loan_date_start = ttk.Entry(export_frame, width=20)
        self.export_loan_date_start.grid(
            row=3, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(export_frame, text="Loan Date End (MM-DD-YYYY):").grid(row=3,
                                                                         column=2, padx=5, pady=5, sticky="e")
        self.export_loan_date_end = ttk.Entry(export_frame, width=20)
        self.export_loan_date_end.grid(
            row=3, column=3, padx=5, pady=5, sticky="w")
        ttk.Label(export_frame, text="Payment Date Start (MM-DD-YYYY):").grid(row=4,
                                                                              column=0, padx=5, pady=5, sticky="e")
        self.export_payment_date_start = ttk.Entry(export_frame, width=20)
        self.export_payment_date_start.grid(
            row=4, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(export_frame, text="Payment Date End (MM-DD-YYYY):").grid(row=4,
                                                                            column=2, padx=5, pady=5, sticky="e")
        self.export_payment_date_end = ttk.Entry(export_frame, width=20)
        self.export_payment_date_end.grid(
            row=4, column=3, padx=5, pady=5, sticky="w")
        ttk.Label(export_frame, text="Select Columns to Export:").grid(
            row=5, column=0, columnspan=4, pady=5)
        self.export_column_vars = {col: tk.BooleanVar(value=True) for col in [
            'ID', 'Name', 'Email', 'Loan Amount', 'Interest Rate', 'Last Payment', 'Balance', 'Loan Date', 'Interest Due', 'Notes', 'Client Name', 'Type', 'Amount', 'Date']}
        for i, (col, var) in enumerate(self.export_column_vars.items(), start=6):
            ttk.Checkbutton(export_frame, text=col, variable=var).grid(
                row=i, column=0, columnspan=4, sticky="w", padx=10)
        ttk.Button(export_frame, text="Export to CSV", command=self.export_data).grid(
            row=len(self.export_column_vars) + 6, column=0, columnspan=4, pady=10)

        # Settings tab
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="Settings")
        ttk.Label(settings_frame, text="Sender Email:").grid(
            row=0, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(settings_frame, textvariable=self.sender_email, width=40).grid(
            row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(settings_frame, text="Sender Password:").grid(
            row=1, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(settings_frame, textvariable=self.sender_password, show="*",
                  width=40).grid(row=1, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(settings_frame, text="Save Settings", command=self.save_settings).grid(
            row=2, column=0, columnspan=2, pady=5)
        ttk.Button(settings_frame, text="Run Scheduler Now", command=self.run_scheduler).grid(
            row=3, column=0, columnspan=2, pady=5)
        ttk.Label(settings_frame, text="Table Columns:").grid(
            row=4, column=0, columnspan=2, pady=5)
        for i, (col, var) in enumerate(self.column_vars.items(), start=5):
            ttk.Checkbutton(settings_frame, text=col, variable=var).grid(
                row=i, column=0, columnspan=2, sticky="w", padx=10)

        # Add Dark Mode toggle
        ttk.Label(settings_frame, text="Dark Mode:").grid(
            row=len(self.column_vars) + 6, column=0, padx=5, pady=5, sticky="e")
        ttk.Checkbutton(settings_frame, variable=self.dark_mode, command=self.toggle_dark_mode).grid(
            row=len(self.column_vars) + 6, column=1, padx=5, pady=5, sticky="w")

        font_frame = ttk.LabelFrame(
            settings_frame, text="Font & Color Settings")
        font_frame.grid(row=100, column=0, columnspan=2,
                        padx=5, pady=5, sticky="ew")
        ttk.Label(font_frame, text="Font Family:").grid(
            row=0, column=0, padx=5, pady=5, sticky="e")
        available_fonts = ['Arial', 'Helvetica',
                           'Times New Roman', 'Courier New', 'Verdana']
        self.font_family_combo = ttk.Combobox(
            font_frame, textvariable=self.font_family, values=available_fonts, width=37)
        self.font_family_combo.grid(
            row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(font_frame, text="Font Size:").grid(
            row=1, column=0, padx=5, pady=5, sticky="e")
        self.font_size_combo = ttk.Combobox(font_frame, textvariable=self.font_size, values=[
                                            '8', '10', '12', '14', '16'], width=37)
        self.font_size_combo.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(font_frame, text="Bold Text:").grid(
            row=2, column=0, padx=5, pady=5, sticky="e")
        ttk.Checkbutton(font_frame, variable=self.font_bold).grid(
            row=2, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(font_frame, text="Apply Font", command=self.apply_font).grid(
            row=3, column=0, columnspan=2, pady=5)
        # --- Add Color Pickers ---
        ttk.Label(font_frame, text="Font Color:").grid(
            row=4, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(font_frame, textvariable=self.font_color, width=20).grid(
            row=4, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(font_frame, text="Choose...", command=lambda: self.choose_color(
            self.font_color)).grid(row=4, column=2, padx=5, pady=5, sticky="w")

        ttk.Label(font_frame, text="Overdue Foreground:").grid(
            row=5, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(font_frame, textvariable=self.overdue_fg, width=20).grid(
            row=5, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(font_frame, text="Choose...", command=lambda: self.choose_color(
            self.overdue_fg)).grid(row=5, column=2, padx=5, pady=5, sticky="w")

        ttk.Label(font_frame, text="Overdue Background:").grid(
            row=6, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(font_frame, textvariable=self.overdue_bg, width=20).grid(
            row=6, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(font_frame, text="Choose...", command=lambda: self.choose_color(
            self.overdue_bg)).grid(row=6, column=2, padx=5, pady=5, sticky="w")

        ttk.Label(font_frame, text="Amount Positive Color:").grid(
            row=7, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(font_frame, textvariable=self.amount_positive, width=20).grid(
            row=7, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(font_frame, text="Choose...", command=lambda: self.choose_color(
            self.amount_positive)).grid(row=7, column=2, padx=5, pady=5, sticky="w")

        ttk.Label(font_frame, text="Amount Negative Color:").grid(
            row=8, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(font_frame, textvariable=self.amount_negative, width=20).grid(
            row=8, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(font_frame, text="Choose...", command=lambda: self.choose_color(
            self.amount_negative)).grid(row=8, column=2, padx=5, pady=5, sticky="w")
        # --- End Color Pickers ---

        # Apply validations for export entries
        self.restrict_to_float(self.export_balance_min)
        self.restrict_to_float(self.export_balance_max)
        self.restrict_to_date(self.export_loan_date_start)
        self.restrict_to_date(self.export_loan_date_end)
        self.restrict_to_date(self.export_payment_date_start)
        self.restrict_to_date(self.export_payment_date_end)

        # Status bar
        status_bar = ttk.Label(
            main_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(fill="x", padx=5, pady=2)
        self.setup_validations()
        self.apply_font()
        self.font_family.trace_add("write", self.update_font_settings)
        self.font_size.trace_add("write", self.update_font_settings)
        self.font_bold.trace_add("write", self.update_font_settings)
        self.font_color.trace_add("write", self.update_font_settings)
        self.overdue_fg.trace_add("write", self.update_font_settings)
        self.overdue_bg.trace_add("write", self.update_font_settings)
        self.amount_positive.trace_add("write", self.update_font_settings)
        self.amount_negative.trace_add("write", self.update_font_settings)
        self.sender_email.trace_add("write", self.update_email_credentials)
        self.sender_password.trace_add("write", self.update_email_credentials)
        self.update_treeview_columns()
        self.update_ui()
        self.update_info_cards()

        # Load and apply saved sort states
        sort_state = self._load_sort_state()
        for tree_name, state in sort_state.items():
            tree_obj = None
            if tree_name == 'main_clients_tree':
                tree_obj = self.tree
            elif tree_name == 'client_payment_tree':
                tree_obj = self.client_payment_tree
            elif tree_name == 'loans_history_tree':
                tree_obj = self.loans_history_tree
            elif tree_name == 'history_subtable':
                tree_obj = self.history_subtable

            if tree_obj:
                tree_obj.sort_column = state.get('sort_column', None)
                tree_obj.sort_reverse = state.get('sort_reverse', False)

        # Apply the loaded sort states by refreshing the treeviews
        if sort_state:
            visible_columns = self.get_visible_columns()
            # Refresh main clients tree
            if hasattr(self.tree, 'sort_column') and self.tree.sort_column:
                refresh_client_table(self.tree, self, self.search_entry.get(), visible_columns,
                                     conn=self.conn, custom_font=self.custom_font, balance_filter='> 0',
                                     sort_column=self.tree.sort_column,
                                     sort_reverse=self.tree.sort_reverse)
            # Refresh loans history tree
            if hasattr(self.loans_history_tree, 'sort_column') and self.loans_history_tree.sort_column:
                refresh_client_table(self.loans_history_tree, self, self.history_search_entry.get(),
                                     visible_columns, conn=self.conn, custom_font=self.custom_font,
                                     balance_filter='= 0',
                                     sort_column=self.loans_history_tree.sort_column,
                                     sort_reverse=self.loans_history_tree.sort_reverse)

    def toggle_dark_mode(self):
        """Toggle between dark and light mode and update the UI"""
        self.style = configure_modern_style(self.dark_mode.get())

        # Update the root window background
        theme_colors = ModernTheme.get_dark_theme(
        ) if self.dark_mode.get() else ModernTheme.get_light_theme()
        self.root.configure(bg=theme_colors['BG_PRIMARY'])

        # Save the setting
        self.save_settings()

        # Refresh the UI to apply the new theme
        self.update_ui()

    def create_combobox(self, parent, client_list_name, name, width=37, geometry='pack', row=None, column=None, columnspan=None):
        client_list = getattr(self, client_list_name, [])
        combobox = ttk.Combobox(parent, width=width, values=client_list,
                                postcommand=lambda: self.update_combobox_suggestions(combobox, client_list_name))
        combobox.name = name  # Add a name attribute for identification
        if geometry == 'pack':
            combobox.pack(pady=5)
        elif geometry == 'grid':
            if row is None or column is None:
                raise ValueError(
                    "Row and column must be specified for grid geometry")
            grid_options = {'row': row, 'column': column,
                            'padx': 5, 'pady': 5, 'sticky': "w"}
            if columnspan is not None:
                grid_options['columnspan'] = columnspan
            combobox.grid(**grid_options)
        combobox.bind('<KeyRelease>', self.on_combobox_keyrelease)
        combobox.bind(
            '<Return>', lambda event: self.select_combobox_suggestion(combobox))
        return combobox

    def setup_validations(self):
        float_entries = [self.loan_entry, self.rate_entry]
        date_entries = [self.loan_date_entry]
        for entry in float_entries:
            self.restrict_to_float(entry)
        for entry in date_entries:
            self.restrict_to_date(entry)

    def restrict_to_float(self, entry):
        def validate_float(new_value):
            if new_value == '':
                return True
            try:
                float(new_value)
                return True
            except ValueError:
                return False
        validate_cmd = (entry.register(validate_float), '%P')
        entry.configure(validate='key', validatecommand=validate_cmd)

    def restrict_to_date(self, entry):
        def validate_date(new_value):
            if new_value == '':
                return True
            # Allow partial date inputs for user typing
            if not re.match(r'^\d{0,2}[/-]?\d{0,2}[/-]?\d{0,4}$', new_value):
                return False
            # Validate complete date formats
            # Length for m/d/yy, m-d-yy, mm/dd/yyyy, etc.
            if len(new_value) in [8, 10]:
                date_formats = DATE_FORMATS
                for date_format in date_formats:
                    try:
                        datetime.strptime(new_value, date_format)
                        return True
                    except ValueError:
                        continue
                return False
            return True
        validate_cmd = (entry.register(validate_date), '%P')
        entry.configure(validate='key', validatecommand=validate_cmd)

    def _load_notification_dates(self):
        path = os.path.join(get_base_path(), 'notification_dates.json')
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    return {int(k): v for k, v in json.load(f).items()}
            except Exception as e:
                self.status_var.set(f"Failed to load notification dates: {e}")
                return {}
        return {}

    def _save_notification_dates(self):
        path = os.path.join(get_base_path(), 'notification_dates.json')
        try:
            with open(path, 'w') as f:
                json.dump(self.notification_dates, f, indent=4)
        except Exception as e:
            self.status_var.set(f"Failed to save notification dates: {e}")

    def on_closing(self):
        self._save_notification_dates()
        self._save_window_geometry()
        self.conn.close()
        self.root.destroy()

    def get_visible_columns(self):
        all_columns = ['ID', 'Loan Date', 'Name', 'Email', 'Loan Amount', 'Interest Rate', 'Balance',
                       'Last Payment', 'Interest Due', 'Notes']
        return [col for col in all_columns if self.column_vars.get(col, False).get()]

    def get_client_id_from_name(self, client_name):
        c = self.conn.cursor()
        c.execute('SELECT id FROM clients WHERE lower(name) = ?',
                  (client_name.lower(),))
        client = c.fetchone()
        if not client:
            messagebox.showwarning(
                "Warning", f"Client '{client_name}' not found in database.")
            return None
        return client[0]

    def get_name_index(self, tree, visible_columns):
        tree_columns = tree['columns']
        for i, col in enumerate(tree_columns):
            if col == 'Name':
                return i
        return 0

    def update_client(self, id_entry, name_entry, email_entry, loan_entry, rate_entry, date_entry, balance_entry, loan_date_entry, notes_entry, email_opt_in_var, unpaid_var, edit_window):
        client_id = id_entry.get().strip()
        name = name_entry.get().strip()
        email = email_entry.get().strip()
        loan_amount = loan_entry.get().strip()
        interest_rate = rate_entry.get().strip()
        last_payment_date = date_entry.get().strip()
        balance = balance_entry.get().strip()
        loan_date = loan_date_entry.get().strip()
        notes = notes_entry.get('1.0', tk.END).strip()
        email_opt_in = 1 if email_opt_in_var.get() else 0
        unpaid = 1 if unpaid_var.get() else 0

        if not client_id or not name or not email or not loan_amount or not interest_rate or not balance or not loan_date:
            messagebox.showwarning(
                "Warning", "Please fill in all required fields.")
            return
        try:
            client_id = int(client_id)
            loan_amount = float(loan_amount)
            interest_rate = float(interest_rate)
            balance = float(balance)
            if last_payment_date:
                datetime.strptime(last_payment_date, '%m-%d-%Y')
            datetime.strptime(loan_date, '%m-%d-%Y')
        except ValueError:
            messagebox.showwarning(
                "Warning", "Invalid input format for ID, loan amount, interest rate, balance, or dates.")
            return
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            messagebox.showwarning("Warning", "Invalid email format.")
            return
        try:
            c = self.conn.cursor()
            c.execute('UPDATE clients SET name = ?, email = ?, loan_amount = ?, interest_rate = ?, last_payment_date = ?, balance = ?, loan_date = ?, notes = ?, email_opt_in = ?, unpaid = ? WHERE id = ?',
                      (name, email, loan_amount, interest_rate, last_payment_date or None, balance, loan_date, notes, email_opt_in, unpaid, client_id))
            self.conn.commit()
            messagebox.showinfo(
                "Success", f"Client ID {client_id} updated successfully.")
            self.status_var.set(f"Client ID {client_id} updated.")
            edit_window.destroy()
            self.update_ui()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update client: {e}")

    def load_manage_payment_popup(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(tree, visible_columns)
        try:
            selected_item = tree.item(selected[0])
            client_name = selected_item['values'][name_index]

            # The raw data is stored in the 'text' attribute as a string representation of a list.
            # The first element is the client ID.
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))

            # Get client balance information for validation
            c = self.conn.cursor()
            c.execute(
                'SELECT balance FROM clients WHERE id = ?', (client_id,))
            client = c.fetchone()
            if not client:
                messagebox.showwarning(
                    "Warning", f"Client '{client_name}' not found.")
                return
            balance = client[0]

            # Create popup window
            payment_window = tk.Toplevel(self.root)
            payment_window.title(f"Manage Payments: {client_name}")
            payment_window.geometry("630x450")
            payment_window.configure(bg=ModernTheme.get_dark_theme()[
                                     'BG_PRIMARY'] if self.dark_mode.get() else ModernTheme.get_light_theme()['BG_PRIMARY'])
            payment_window.transient(self.root)
            payment_window.grab_set()

            # Client info display
            ttk.Label(payment_window, text="Client Name:").grid(
                row=0, column=0, padx=10, pady=10, sticky="e")
            client_name_entry = ttk.Entry(payment_window, width=40)
            client_name_entry.grid(
                row=0, column=1, padx=10, pady=10, sticky="w")
            client_name_entry.insert(0, client_name)
            client_name_entry.config(state='disabled')

            ttk.Label(payment_window, text="Current Balance:").grid(
                row=1, column=0, padx=10, pady=10, sticky="e")
            balance_display = ttk.Entry(payment_window, width=40)
            balance_display.grid(row=1, column=1, padx=10, pady=10, sticky="w")
            balance_display.insert(0, f"${balance:.2f}")
            balance_display.config(state='disabled')

            # Payment entry fields
            ttk.Label(payment_window, text="Principal Payment ($):").grid(
                row=2, column=0, padx=10, pady=10, sticky="e")
            principal_entry = ttk.Entry(payment_window, width=40)
            principal_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")

            ttk.Label(payment_window, text="Interest Payment ($):").grid(
                row=3, column=0, padx=10, pady=10, sticky="e")
            interest_entry = ttk.Entry(payment_window, width=40)
            interest_entry.grid(row=3, column=1, padx=10, pady=10, sticky="w")

            ttk.Label(payment_window, text="Payment Date (MM-DD-YYYY):").grid(
                row=4, column=0, padx=10, pady=10, sticky="e")
            date_entry = ttk.Entry(payment_window, width=40)
            date_entry.grid(row=4, column=1, padx=10, pady=10, sticky="ew")
            self.add_calendar_button(
                payment_window, date_entry, row=4, column=2)
            date_entry.insert(0, datetime.now().strftime('%m-%d-%Y'))

            ttk.Label(payment_window, text="Notes:").grid(
                row=5, column=0, padx=10, pady=10, sticky="e")
            notes_entry = tk.Text(payment_window, width=40, height=4)
            notes_entry.grid(row=5, column=1, padx=10, pady=10, sticky="w")

            # Record payment button
            ttk.Button(payment_window, text="Record Payment",
                       command=lambda: self.record_payment_from_popup(
                           client_name, client_id, balance, principal_entry, interest_entry,
                           date_entry, notes_entry, payment_window)).grid(
                row=6, column=0, columnspan=2, pady=10)

            # Apply validations
            self.restrict_to_float(principal_entry)
            self.restrict_to_float(interest_entry)
            self.restrict_to_date(date_entry)

            # Apply global font and color styling to popup window
            self._apply_popup_styling(payment_window)

            self.status_var.set(f"Managing payments for {client_name}.")

        except (IndexError, TypeError) as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")

    def record_payment_from_popup(self, client_name, client_id, current_balance, principal_entry, interest_entry, date_entry, notes_entry, payment_window):
        principal_payment = principal_entry.get().strip()
        interest_payment = interest_entry.get().strip()
        payment_date = date_entry.get().strip()
        notes = notes_entry.get('1.0', tk.END).strip()

        if (not principal_payment and not interest_payment) or not payment_date:
            messagebox.showwarning(
                "Warning", "Please fill in at least one payment amount and payment date.")
            return

        try:
            principal_payment = float(
                principal_payment) if principal_payment else 0.0
            interest_payment = float(
                interest_payment) if interest_payment else 0.0

            # Normalize date input
            parsed_date = None
            for date_format in DATE_FORMATS:
                try:
                    parsed_date = datetime.strptime(payment_date, date_format)
                    payment_date = parsed_date.strftime('%m-%d-%Y')
                    break
                except ValueError:
                    continue
            if not parsed_date:
                messagebox.showwarning(
                    "Warning", "Invalid date format. Use formats like MM/DD/YY or MM-DD-YYYY.")
                return
        except ValueError:
            messagebox.showwarning(
                "Warning", "Invalid input format for payment amounts.")
            return

        # Validate principal payment doesn't exceed balance
        if principal_payment > current_balance:
            messagebox.showwarning(
                "Warning", f"Principal payment (${principal_payment:.2f}) exceeds current balance (${current_balance:.2f}).")
            return

        try:
            c = self.conn.cursor()
            new_balance = max(0.0, current_balance - principal_payment)
            if new_balance == 0.0:
                c.execute('UPDATE clients SET balance = ?, unpaid = 0 WHERE id = ?',
                          (new_balance, client_id))
            else:
                c.execute('UPDATE clients SET balance = ? WHERE id = ?',
                          (new_balance, client_id))

            if principal_payment > 0:
                c.execute('INSERT INTO payment_history (client_id, payment_type, amount, payment_date, notes) VALUES (?, ?, ?, ?, ?)',
                          (client_id, 'Principal', principal_payment, payment_date, notes))
            if interest_payment > 0:
                c.execute('INSERT INTO payment_history (client_id, payment_type, amount, payment_date, notes) VALUES (?, ?, ?, ?, ?)',
                          (client_id, 'Interest', interest_payment, payment_date, notes))
                # Update last_payment_date only for interest payments
                c.execute('UPDATE clients SET last_payment_date = ? WHERE id = ?',
                          (payment_date, client_id))

            self.conn.commit()
            messagebox.showinfo(
                "Success", f"Payment recorded for {client_name}.")
            self.status_var.set(f"Payment recorded for {client_name}.")

            # Close popup window
            payment_window.destroy()

            # Refresh the UI
            self.update_ui()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to record payment: {e}")

    def update_combobox_suggestions(self, combobox, client_list_name):
        if self._updating_combobox:
            return
        self._updating_combobox = True
        client_list = getattr(self, client_list_name, [])
        current = combobox.get().strip().lower()
        if current:
            suggestions = [
                name for name in client_list if current in name.lower()]
        else:
            suggestions = client_list
        combobox['values'] = suggestions
        self._updating_combobox = False

    def on_combobox_keyrelease(self, event):
        combobox = event.widget
        client_list_name = None
        if combobox.name == 'search_entry':
            client_list_name = 'active_client_names'
        elif combobox.name == 'unpaid_search_entry':
            client_list_name = 'unpaid_client_names'
        elif combobox.name == 'history_search_entry':
            client_list_name = 'history_client_names'
        elif combobox.name == 'export_client_entry':
            client_list_name = 'all_client_names'

        if client_list_name:
            client_list = getattr(self, client_list_name, [])
            if event.keysym in ('BackSpace', 'Delete', 'Return'):
                return
            current = combobox.get().lower()
            suggestions = [
                name for name in client_list if current in name.lower()]
            combobox['values'] = suggestions
            if suggestions and not combobox.get():
                combobox.event_generate('<Down>')

    def select_combobox_suggestion(self, combobox):
        if combobox['values']:
            combobox.set(combobox['values'][0])
            if combobox == self.search_entry:
                self.search_clients_in_table()
            elif combobox == self.history_search_entry:
                self.search_loans_history()

    def update_all_comboboxes(self):
        self._update_suggestion_lists()

    def update_treeview_columns(self):
        try:
            visible_columns = self.get_visible_columns()
            self.tree['columns'] = visible_columns
            self.loans_history_tree['columns'] = visible_columns
            self.unpaid_loans_tree['columns'] = visible_columns
            column_indices = {
                'ID': 0, 'Name': 1, 'Email': 2, 'Loan Amount': 3, 'Interest Rate': 4,
                'Last Payment': 5, 'Balance': 6, 'Loan Date': 7, 'Notes': 8, 'Interest Due': 9
            }
            for col in visible_columns:
                self.tree.heading(col, text=col, command=lambda c=col: sort_treeview(
                    self.tree, c, refresh_client_table,
                    [self.tree, self, self.search_entry.get(), visible_columns,
                     self.conn],
                    column_indices, custom_font=self.custom_font, balance_filter='> 0'
                ))
                self.tree.column(col, width=100, anchor="center")
                self.loans_history_tree.heading(col, text=col, command=lambda c=col: sort_treeview(
                    self.loans_history_tree, c, refresh_client_table,
                    [self.loans_history_tree, self,
                     self.history_search_entry.get(), visible_columns, self.conn],
                    column_indices, custom_font=self.custom_font, balance_filter='= 0'
                ))
                self.loans_history_tree.column(col, width=100, anchor="center")
                self.unpaid_loans_tree.heading(col, text=col, command=lambda c=col: sort_treeview(
                    self.unpaid_loans_tree, c, refresh_client_table,
                    [self.unpaid_loans_tree, self,
                     self.unpaid_search_entry.get(), visible_columns, self.conn],
                    column_indices, custom_font=self.custom_font, balance_filter='> 0', unpaid_filter=True
                ))
                self.unpaid_loans_tree.column(col, width=100, anchor="center")
            refresh_client_table(self.tree, self, self.search_entry.get(), visible_columns,
                                 conn=self.conn, custom_font=self.custom_font, balance_filter='> 0',
                                 sort_column=getattr(
                self.tree, 'sort_column', None),
                sort_reverse=getattr(self.tree, 'sort_reverse', False))
            refresh_client_table(self.loans_history_tree, self, self.history_search_entry.get(),
                                 visible_columns, conn=self.conn, custom_font=self.custom_font,
                                 balance_filter='= 0',
                                 sort_column=getattr(
                self.loans_history_tree, 'sort_column', None),
                sort_reverse=getattr(self.loans_history_tree, 'sort_reverse', False))
            refresh_client_table(self.unpaid_loans_tree, self, self.unpaid_search_entry.get(),
                                 visible_columns, conn=self.conn, custom_font=self.custom_font,
                                 balance_filter='> 0', unpaid_filter=True,
                                 sort_column=getattr(
                self.unpaid_loans_tree, 'sort_column', None),
                sort_reverse=getattr(self.unpaid_loans_tree, 'sort_reverse', False))
            self.status_var.set("Table columns updated.")
        except Exception as e:
            messagebox.showerror(
                "Error", f"Failed to update table columns: {str(e)}")
            self.status_var.set(f"Failed to update table columns: {str(e)}")

    def apply_font(self):
        font_weight = 'bold' if self.font_bold.get() else 'normal'
        try:
            self.custom_font.configure(family=self.font_family.get(),
                                       size=int(self.font_size.get()),
                                       weight=font_weight)
            self._update_widget_fonts(
                self.root, self.custom_font, self.font_color.get())
            # Configure Treeview tags for global and special colors
            for tree in [self.tree, getattr(self, 'loans_history_tree', None)]:
                if tree:
                    tree.tag_configure(
                        'default', foreground=self.font_color.get())
                    tree.tag_configure(
                        'overdue', foreground=self.overdue_fg.get(), background=self.overdue_bg.get())
                    tree.tag_configure('amount_positive',
                                       foreground=self.amount_positive.get())
                    tree.tag_configure('amount_negative',
                                       foreground=self.amount_negative.get())
            self.fetch_payment_history(client_id=self.selected_history_client_id.get(),
                                       client_name=self.selected_history_client_name.get(),
                                       tree=self.history_subtable, totals_label=self.history_totals_label,
                                       custom_font=self.custom_font)
            self.fetch_payment_history(client_id=self.selected_client_id.get(),
                                       client_name=self.selected_client_name.get(),
                                       tree=self.client_payment_tree, totals_label=self.client_payment_totals_label,
                                       custom_font=self.custom_font)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply font: {e}")

    def _update_widget_fonts(self, widget, font, font_color):
        try:
            widget.configure(font=font, foreground=font_color)
        except:
            pass
        for child in widget.winfo_children():
            self._update_widget_fonts(child, font, font_color)

    def update_font_settings(self, *args):
        self.apply_font()
        self.save_settings()

    def update_email_credentials(self, *args):
        self.save_settings()

    def refresh_all_tables(self):
        self.update_info_cards()
        try:
            # Preserve current selection
            selected_item = self.tree.selection()
            selected_client_id = self.selected_client_id.get()
            selected_client_name = self.selected_client_name.get()
            selected_item_id = None
            if selected_item:
                visible_columns = self.get_visible_columns()
                if 'ID' in visible_columns:
                    id_index = visible_columns.index('ID')
                    selected_item_id = self.tree.item(selected_item[0])[
                        'values'][id_index]

            self.update_all_comboboxes()
            refresh_client_table(self.tree, self, self.search_entry.get(), self.get_visible_columns(),
                                 conn=self.conn, custom_font=self.custom_font, balance_filter='> 0',
                                 sort_column=getattr(
                                     self.tree, 'sort_column', None),
                                 sort_reverse=getattr(self.tree, 'sort_reverse', False))
            refresh_client_table(self.loans_history_tree, self, self.history_search_entry.get(),
                                 self.get_visible_columns(), conn=self.conn, custom_font=self.custom_font,
                                 balance_filter='= 0',
                                 sort_column=getattr(
                                     self.loans_history_tree, 'sort_column', None),
                                 sort_reverse=getattr(self.loans_history_tree, 'sort_reverse', False))
            refresh_client_table(self.unpaid_loans_tree, self, self.unpaid_search_entry.get(),
                                 self.get_visible_columns(), conn=self.conn, custom_font=self.custom_font,
                                 balance_filter='> 0', unpaid_filter=True,
                                 sort_column=getattr(
                                     self.unpaid_loans_tree, 'sort_column', None),
                                 sort_reverse=getattr(self.unpaid_loans_tree, 'sort_reverse', False))

            # Restore selection in tree
            if selected_item_id:
                for item in self.tree.get_children():
                    if self.tree.item(item)['values'][visible_columns.index('ID')] == selected_item_id:
                        self.tree.selection_set(item)
                        break

            # Refresh client_payment_tree if client is selected
            client_id = self.selected_client_id.get()
            client_name = self.selected_client_name.get()
            if client_name and not client_id:
                c = self.conn.cursor()
                c.execute('SELECT id FROM clients WHERE lower(name) = ?',
                          (client_name.lower(),))
                client = c.fetchone()
                client_id = client[0] if client else None
                self.selected_client_id.set(
                    str(client_id) if client_id else "")
            if client_id and client_name:
                self.fetch_payment_history(
                    client_id=client_id,
                    client_name=client_name,
                    tree=self.client_payment_tree,
                    totals_label=self.client_payment_totals_label,
                    custom_font=self.custom_font,
                    sort_column=getattr(
                        self.client_payment_tree, 'sort_column', None),
                    sort_reverse=getattr(
                        self.client_payment_tree, 'sort_reverse', False)
                )
            # Refresh history_subtable if client is selected
            if self.selected_history_client_id.get():
                self.fetch_payment_history(
                    client_id=self.selected_history_client_id.get(),
                    client_name=self.selected_history_client_name.get(),
                    tree=self.history_subtable,
                    totals_label=self.history_totals_label,
                    custom_font=self.custom_font,
                    sort_column=getattr(
                        self.history_subtable, 'sort_column', None),
                    sort_reverse=getattr(
                        self.history_subtable, 'sort_reverse', False)
                )
            self.status_var.set("All tables refreshed.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh tables: {e}")
            self.status_var.set(f"Failed to refresh tables: {e}")

    def add_client(self):
        """Add a new client to the database"""
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        loan_amount = self.loan_entry.get().strip()
        interest_rate = self.rate_entry.get().strip()
        loan_date = self.loan_date_entry.get().strip()
        notes = self.notes_entry.get('1.0', tk.END).strip()
        email_opt_in = self.email_opt_in_var.get()

        if not name or not email or not loan_amount or not interest_rate or not loan_date:
            messagebox.showwarning(
                "Warning", "Please fill in all required fields.")
            return

        # Validate email format
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            messagebox.showwarning(
                "Warning", "Please enter a valid email address.")
            return

        try:
            loan_amount = float(loan_amount)
            interest_rate = float(interest_rate)

            # Validate date format
            parsed_date = None
            for date_format in DATE_FORMATS:
                try:
                    parsed_date = datetime.strptime(loan_date, date_format)
                    loan_date = parsed_date.strftime('%m-%d-%Y')
                    break
                except ValueError:
                    continue
            if not parsed_date:
                messagebox.showwarning(
                    "Warning", "Invalid date format. Use formats like MM/DD/YY or MM-DD-YYYY.")
                return

            c = self.conn.cursor()
            c.execute('''INSERT INTO clients 
                        (name, email, loan_amount, interest_rate, last_payment_date, balance, loan_date, notes, email_opt_in)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (name, email, loan_amount, interest_rate, loan_date, loan_amount, loan_date, notes, int(email_opt_in)))
            self.conn.commit()

            messagebox.showinfo(
                "Success", f"Client '{name}' added successfully.")
            self.status_var.set(f"Client '{name}' added.")

            # Clear the form
            self.name_entry.delete(0, tk.END)
            self.email_entry.delete(0, tk.END)
            self.loan_entry.delete(0, tk.END)
            self.rate_entry.delete(0, tk.END)
            self.loan_date_entry.delete(0, tk.END)
            self.loan_date_entry.insert(0, datetime.now().strftime('%m-%d-%Y'))
            self.notes_entry.delete('1.0', tk.END)

            # Update the UI
            self.update_ui()

        except ValueError:
            messagebox.showwarning(
                "Warning", "Invalid input format for loan amount or interest rate.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add client: {e}")

    def delete_selected_client(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(self.tree, visible_columns)
        try:
            selected_item = self.tree.item(selected[0])
            client_name = selected_item['values'][name_index]
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))
        except (IndexError, ValueError):
            messagebox.showerror(
                "Error", "Invalid selection or column configuration.")
            return
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete {client_name} and all their payment history?"):
            return
        try:
            c = self.conn.cursor()
            c.execute(
                'DELETE FROM payment_history WHERE client_id = ?', (client_id,))
            c.execute('DELETE FROM clients WHERE id = ?', (client_id,))
            self.conn.commit()
            messagebox.showinfo(
                "Success", f"Client '{client_name}' deleted successfully.")
            self.status_var.set(f"Client '{client_name}' deleted.")
            self.update_ui()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete client: {e}")

    def delete_selected_history_client(self):
        selected = self.loans_history_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(
            self.loans_history_tree, visible_columns)
        try:
            selected_item = self.loans_history_tree.item(selected[0])
            client_name = selected_item['values'][name_index]
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))
        except (IndexError, ValueError):
            messagebox.showerror(
                "Error", "Invalid selection or column configuration.")
            return
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete {client_name} and all their payment history?"):
            return
        try:
            c = self.conn.cursor()
            c.execute(
                'DELETE FROM payment_history WHERE client_id = ?', (client_id,))
            c.execute('DELETE FROM clients WHERE id = ?', (client_id,))
            self.conn.commit()
            messagebox.showinfo(
                "Success", f"Client '{client_name}' deleted successfully.")
            self.status_var.set(f"Client '{client_name}' deleted.")
            self.update_ui()
            self.history_subtable.delete(*self.history_subtable.get_children())
            self.history_totals_label.config(
                text="Total Payments: $0.00, Total Principal: $0.00, Total Interest: $0.00")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete client: {e}")

    def search_clients_in_table(self):
        refresh_client_table(self.tree, self, self.search_entry.get(), self.get_visible_columns(),
                             conn=self.conn, custom_font=self.custom_font, balance_filter='> 0', unpaid_filter=False)

    def search_loans_history(self):
        refresh_client_table(self.loans_history_tree, self, self.history_search_entry.get(),
                             self.get_visible_columns(), conn=self.conn, custom_font=self.custom_font,
                             balance_filter='= 0', unpaid_filter=False)

    def toggle_note(self, event):
        item = self.tree.selection()
        if not item:
            return
        client_id = self.tree.item(item[0])['values'][0]
        if client_id in self.collapsed_notes:
            del self.collapsed_notes[client_id]
        else:
            self.collapsed_notes[client_id] = True
        refresh_client_table(self.tree, self, self.search_entry.get(), self.get_visible_columns(),
                             conn=self.conn, custom_font=self.custom_font, balance_filter='> 0')

    def toggle_note_history(self, event):
        item = self.loans_history_tree.selection()
        if not item:
            return
        client_id = self.loans_history_tree.item(item[0])['values'][0]
        if client_id in self.collapsed_notes:
            del self.collapsed_notes[client_id]
        else:
            self.collapsed_notes[client_id] = True
        refresh_client_table(self.loans_history_tree, self, self.history_search_entry.get(),
                             self.get_visible_columns(), conn=self.conn, custom_font=self.custom_font,
                             balance_filter='= 0')

    def fetch_payment_history(self, client_id=None, client_name=None, tree=None, totals_label=None,
                              sort_column=None, sort_reverse=False, custom_font=None):
        if not tree or not totals_label:
            self.status_var.set("Error: Missing tree or totals label.")
            return

        tree.delete(*tree.get_children())
        totals_label.config(
            text="Total Payments: $0.00, Total Principal: $0.00, Total Interest: $0.00")

        if not client_id:
            return

        c = self.conn.cursor()
        try:
            c.execute(
                'SELECT id, payment_type, amount, payment_date, notes FROM payment_history WHERE client_id = ?', (client_id,))
            payments = c.fetchall()
            payment_data = []
            for p in payments:
                principal = p[2] if p[1] == 'Principal' else 0.0
                interest = p[2] if p[1] == 'Interest' else 0.0
                notes = p[4] or ''
                if notes:
                    notes = notes.replace('\n', ' ').replace('\r', ' ')
                payment_data.append(
                    (p[0], client_name, principal, interest, p[3] or '', notes))
            if sort_column:
                col_idx = {'ID': 0, 'Client Name': 1, 'Principal': 2,
                           'Interest': 3, 'Date': 4, 'Notes': 5}

                def sort_key(item):
                    val = item[col_idx.get(sort_column, 0)]
                    if sort_column in ['Principal', 'Interest']:
                        return float(val) if val else float('-inf')
                    elif sort_column == 'Date':
                        try:
                            return datetime.strptime(val, '%m-%d-%Y') if val else datetime.min
                        except ValueError:
                            return datetime.min
                    return str(val).lower() if val else ''
                payment_data.sort(key=sort_key, reverse=sort_reverse)
            total_payments = sum(float(p[2]) + float(p[3])
                                 for p in payment_data)
            total_principal = sum(float(p[2]) for p in payment_data)
            total_interest = sum(float(p[3]) for p in payment_data)
            if custom_font:
                tree.tag_configure('payment', font=custom_font)
            for payment in payment_data:
                principal_display = format_currency(
                    payment[2]) if payment[2] > 0 else ''
                interest_display = format_currency(
                    payment[3]) if payment[3] > 0 else ''
                display_values = (payment[0], payment[1], principal_display,
                                  interest_display, payment[4], payment[5])
                tree.insert('', 'end', values=display_values,
                            tags=('payment',))
            totals_label.config(
                text=f"Total Payments: ${total_payments:.2f}, Total Principal: ${total_principal:.2f}, Total Interest: ${total_interest:.2f}")
            self.status_var.set(
                f"Showing {len(payment_data)} payments for {client_name}.")
        except Exception as e:
            self.status_var.set(f"Failed to fetch payment history: {e}")
            messagebox.showerror(
                "Error", f"Failed to fetch payment history: {e}")

    def on_client_select(self, event):
        selected = self.tree.selection()
        if not selected:
            # Only clear if no valid previous selection exists
            if not self.selected_client_id.get() or not self.selected_client_name.get():
                self.selected_client_id.set("")
                self.selected_client_name.set("")
                self.fetch_payment_history(client_id=None, client_name="", tree=self.client_payment_tree,
                                           totals_label=self.client_payment_totals_label, custom_font=self.custom_font)
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(self.tree, visible_columns)
        try:
            selected_item = self.tree.item(selected[0])
            client_name = selected_item['values'][name_index]
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))
            self.selected_client_id.set(str(client_id))
            self.selected_client_name.set(client_name)
            self.fetch_payment_history(client_id=client_id, client_name=client_name, tree=self.client_payment_tree,
                                       totals_label=self.client_payment_totals_label, custom_font=self.custom_font)
        except (IndexError, TypeError, ValueError) as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")
            self.selected_client_id.set("")
            self.selected_client_name.set("")
            self.fetch_payment_history(client_id=None, client_name="", tree=self.client_payment_tree,
                                       totals_label=self.client_payment_totals_label, custom_font=self.custom_font)
            print(f"Selection error: {e}")

    def load_client_for_payments(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(self.tree, visible_columns)
        try:
            selected_item = self.tree.item(selected[0])['values']
            client_name = selected_item[name_index]
            self.notebook.select(2)
            self.payment_name_entry.delete(0, tk.END)
            self.payment_name_entry.insert(0, client_name)
            self.status_var.set(
                f"Selected client {client_name} for payment recording.")
        except (IndexError, TypeError) as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")

    def load_payment_for_edit(self):
        selected = self.client_payment_tree.selection(
        ) or self.history_subtable.selection() or self.unpaid_history_subtable.selection()
        if not selected:
            messagebox.showwarning("Warning", "No payment selected.")
            return

        if self.client_payment_tree.selection():
            tree = self.client_payment_tree
        elif self.history_subtable.selection():
            tree = self.history_subtable
        else:
            tree = self.unpaid_history_subtable

        payment_id = tree.item(selected[0])['values'][0]
        try:
            c = self.conn.cursor()
            c.execute(
                'SELECT client_id, payment_type, amount, payment_date, notes FROM payment_history WHERE id = ?', (payment_id,))
            payment = c.fetchone()
            if not payment:
                messagebox.showwarning(
                    "Warning", f"Payment ID {payment_id} not found.")
                return
            client_id, payment_type, amount, payment_date, notes = payment
            c.execute('SELECT name FROM clients WHERE id = ?', (client_id,))
            client_name = c.fetchone()[0]
            edit_window = tk.Toplevel(self.root)
            edit_window.title(f"Edit Payment ID: {payment_id}")
            edit_window.geometry("700x500")
            edit_window.configure(bg=ModernTheme.get_dark_theme()[
                                  'BG_PRIMARY'] if self.dark_mode.get() else ModernTheme.get_light_theme()['BG_PRIMARY'])
            edit_window.transient(self.root)
            edit_window.grab_set()
            ttk.Label(edit_window, text="Payment ID:").grid(
                row=0, column=0, padx=10, pady=10, sticky="e")
            edit_payment_id_entry = ttk.Entry(edit_window, width=40)
            edit_payment_id_entry.grid(
                row=0, column=1, padx=10, pady=10, sticky="w")
            edit_payment_id_entry.insert(0, str(payment_id))
            edit_payment_id_entry.config(state='disabled')
            ttk.Label(edit_window, text="Client Name:").grid(
                row=1, column=0, padx=10, pady=10, sticky="e")
            edit_client_name_entry = ttk.Entry(edit_window, width=40)
            edit_client_name_entry.grid(
                row=1, column=1, padx=10, pady=10, sticky="w")
            edit_client_name_entry.insert(0, client_name)
            edit_client_name_entry.config(state='disabled')
            ttk.Label(edit_window, text="Payment Type:").grid(
                row=2, column=0, padx=10, pady=10, sticky="e")
            edit_payment_type = ttk.Combobox(
                edit_window, values=['Principal', 'Interest'], width=37)
            edit_payment_type.grid(
                row=2, column=1, padx=10, pady=10, sticky="w")
            edit_payment_type.set(payment_type)
            ttk.Label(edit_window, text="Amount ($):").grid(
                row=3, column=0, padx=10, pady=10, sticky="e")
            edit_amount_entry = ttk.Entry(edit_window, width=40)
            edit_amount_entry.grid(
                row=3, column=1, padx=10, pady=10, sticky="w")
            edit_amount_entry.insert(0, f"{amount:.2f}")
            ttk.Label(edit_window, text="Payment Date (MM-DD-YYYY):").grid(row=4,
                                                                           column=0, padx=10, pady=10, sticky="e")
            edit_date_entry = ttk.Entry(edit_window, width=40)
            edit_date_entry.grid(row=4, column=1, padx=10,
                                 pady=10, sticky="ew")
            self.add_calendar_button(
                edit_window, edit_date_entry, row=4, column=2)
            edit_date_entry.insert(0, payment_date or '')
            ttk.Label(edit_window, text="Notes:").grid(
                row=5, column=0, padx=10, pady=10, sticky="e")
            edit_notes_entry = tk.Text(edit_window, width=40, height=4)
            edit_notes_entry.grid(
                row=5, column=1, padx=10, pady=10, sticky="w")
            edit_notes_entry.insert('1.0', notes or '')
            ttk.Button(edit_window, text="Update Payment", command=lambda: self.update_payment(
                payment_id, client_id, edit_payment_type, edit_amount_entry, edit_date_entry,
                edit_notes_entry, edit_window)).grid(row=6, column=0, columnspan=2, pady=10)
            self.restrict_to_float(edit_amount_entry)
            self.restrict_to_date(edit_date_entry)
            self._apply_popup_styling(edit_window)
            self.status_var.set(f"Loaded payment ID {payment_id} for editing.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load payment: {e}")

    def update_payment(self, payment_id, client_id, payment_type_combo, amount_entry, date_entry, notes_entry, edit_window):
        payment_type = payment_type_combo.get()
        amount = amount_entry.get().strip()
        payment_date = date_entry.get().strip()
        notes = notes_entry.get('1.0', tk.END).strip()
        if not payment_type or not amount or not payment_date:
            messagebox.showwarning(
                "Warning", "Please fill in all required fields.")
            return
        try:
            amount = float(amount)
            # Normalize date input
            date_formats = DATE_FORMATS
            parsed_date = None
            for date_format in date_formats:
                try:
                    parsed_date = datetime.strptime(payment_date, date_format)
                    payment_date = parsed_date.strftime('%m-%d-%Y')
                    break
                except ValueError:
                    continue
            if not parsed_date:
                messagebox.showwarning(
                    "Warning", "Invalid date format. Use formats like MM/DD/YY or MM-DD-YYYY.")
                return
        except ValueError:
            messagebox.showwarning(
                "Warning", "Invalid input format for amount or payment date.")
            return
        try:
            c = self.conn.cursor()
            # Fetch original payment details
            c.execute(
                'SELECT payment_type, payment_date, amount FROM payment_history WHERE id = ?', (payment_id,))
            original_payment = c.fetchone()
            if not original_payment:
                messagebox.showerror(
                    "Error", f"Payment ID {payment_id} not found.")
                return
            original_payment_type, original_payment_date, original_amount = original_payment

            # Update payment_history
            c.execute('UPDATE payment_history SET payment_type = ?, amount = ?, payment_date = ?, notes = ? WHERE id = ?',
                      (payment_type, amount, payment_date, notes, payment_id))

            # Recalculate balance if amount or payment_type changed
            if amount != original_amount or payment_type != original_payment_type:
                c.execute(
                    'SELECT SUM(amount) FROM payment_history WHERE client_id = ? AND payment_type = "Principal"', (client_id,))
                total_principal = c.fetchone()[0] or 0
                c.execute(
                    'SELECT loan_amount FROM clients WHERE id = ?', (client_id,))
                loan_amount = c.fetchone()[0]
                new_balance = loan_amount - total_principal
                c.execute('UPDATE clients SET balance = ? WHERE id = ?',
                          (new_balance, client_id))

            # Update last_payment_date only if payment_type or payment_date changed and affects interest payments
            if (payment_type == 'Interest' or original_payment_type == 'Interest') and \
                    (payment_type != original_payment_type or payment_date != original_payment_date):
                c.execute(
                    'SELECT MAX(payment_date) FROM payment_history WHERE client_id = ? AND payment_type = "Interest"', (client_id,))
                latest_interest_payment_date = c.fetchone()[0]
                if latest_interest_payment_date:  # Only proceed if there's an interest payment
                    # **Add the validation code here**
                    c.execute(
                        'SELECT last_payment_date FROM clients WHERE id = ?', (client_id,))
                    current_last_payment = c.fetchone()[0]
                    if current_last_payment and latest_interest_payment_date:
                        current_dt = datetime.strptime(
                            current_last_payment, '%m-%d-%Y')
                        new_dt = datetime.strptime(
                            latest_interest_payment_date, '%m-%d-%Y')
                        if new_dt < current_dt:
                            logging.warning(
                                f"Prevented last_payment_date rollback for client_id {client_id}: {current_last_payment} to {latest_interest_payment_date}")
                        else:
                            c.execute('UPDATE clients SET last_payment_date = ? WHERE id = ?',
                                      (latest_interest_payment_date, client_id))
                    else:
                        c.execute('UPDATE clients SET last_payment_date = ? WHERE id = ?',
                                  (latest_interest_payment_date, client_id))
                else:
                    c.execute('UPDATE clients SET last_payment_date = ? WHERE id = ?',
                              (None, client_id))

            self.conn.commit()
            messagebox.showinfo(
                "Success", f"Payment ID {payment_id} updated successfully.")
            self.status_var.set(f"Payment ID {payment_id} updated.")

            # Fetch client name for UI updates
            c.execute('SELECT name FROM clients WHERE id = ?', (client_id,))
            client_name = c.fetchone()
            client_name = client_name[0] if client_name else self.selected_client_name.get(
            )

            edit_window.destroy()
            # Update selected_client_id and selected_client_name
            self.selected_client_id.set(str(client_id))
            self.selected_client_name.set(client_name)
            # Refresh client_payment_tree
            if client_id and client_name:
                self.fetch_payment_history(
                    client_id=client_id,
                    client_name=client_name,
                    tree=self.client_payment_tree,
                    totals_label=self.client_payment_totals_label,
                    custom_font=self.custom_font,
                    sort_column=getattr(
                        self.client_payment_tree, 'sort_column', None),
                    sort_reverse=getattr(
                        self.client_payment_tree, 'sort_reverse', False)
                )
            # Refresh history_subtable if the client is selected in Loans History
            if self.selected_history_client_id.get() == str(client_id):
                self.fetch_payment_history(
                    client_id=client_id,
                    client_name=self.selected_history_client_name.get(),
                    tree=self.history_subtable,
                    totals_label=self.history_totals_label,
                    custom_font=self.custom_font,
                    sort_column=getattr(
                        self.history_subtable, 'sort_column', None),
                    sort_reverse=getattr(
                        self.history_subtable, 'sort_reverse', False)
                )
            self.update_ui()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update payment: {e}")

    def delete_selected_payment(self):
        selected = self.client_payment_tree.selection(
        ) or self.history_subtable.selection() or self.unpaid_history_subtable.selection()
        if not selected:
            messagebox.showwarning("Warning", "No payment selected.")
            return

        if self.client_payment_tree.selection():
            tree = self.client_payment_tree
        elif self.history_subtable.selection():
            tree = self.history_subtable
        else:
            tree = self.unpaid_history_subtable

        payment_id = tree.item(selected[0])['values'][0]
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete payment ID {payment_id}?"):
            return
        try:
            c = self.conn.cursor()
            c.execute(
                'SELECT client_id, payment_type, amount FROM payment_history WHERE id = ?', (payment_id,))
            payment = c.fetchone()
            if not payment:
                messagebox.showwarning(
                    "Warning", f"Payment ID {payment_id} not found.")
                return
            client_id, payment_type, amount = payment
            c.execute('DELETE FROM payment_history WHERE id = ?', (payment_id,))
            if payment_type == 'Principal':
                c.execute('SELECT SUM(amount) FROM payment_history WHERE client_id = ? AND payment_type = "Principal"',
                          (client_id,))
                total_principal = c.fetchone()[0] or 0
                c.execute('SELECT loan_amount FROM clients WHERE id = ?',
                          (client_id,))
                loan_amount = c.fetchone()[0]
                new_balance = loan_amount - total_principal
                c.execute('UPDATE clients SET balance = ? WHERE id = ?',
                          (new_balance, client_id))
            # Always recalculate last_payment_date as latest interest payment for this client
            c.execute(
                'SELECT MAX(payment_date) FROM payment_history WHERE client_id=? AND payment_type="Interest"', (client_id,))
            latest_interest_payment_date = c.fetchone()[0]
            c.execute('UPDATE clients SET last_payment_date=? WHERE id=?', (
                latest_interest_payment_date if latest_interest_payment_date else None, client_id))
            self.conn.commit()
            messagebox.showinfo(
                "Success", f"Payment ID {payment_id} deleted successfully.")
            self.status_var.set(f"Payment ID {payment_id} deleted.")
            self.update_ui()
            self.fetch_payment_history(client_id=client_id, client_name=self.selected_client_name.get(),
                                       tree=self.client_payment_tree, totals_label=self.client_payment_totals_label,
                                       custom_font=self.custom_font)
            self.fetch_payment_history(client_id=self.selected_history_client_id.get(),
                                       client_name=self.selected_history_client_name.get(),
                                       tree=self.history_subtable, totals_label=self.history_totals_label,
                                       custom_font=self.custom_font)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete payment: {e}")

    def load_client_for_edit(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(tree, visible_columns)
        try:
            selected_item = tree.item(selected[0])
            client_name = selected_item['values'][name_index]
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))
        except (IndexError, TypeError, ValueError) as e:
            messagebox.showerror(
                "Error", f"Invalid selection or column configuration: {e}")
            return
        try:
            c = self.conn.cursor()
            c.execute('SELECT id, name, email, loan_amount, interest_rate, last_payment_date, balance, loan_date, notes, unpaid, email_opt_in FROM clients WHERE id = ?',
                      (client_id,))
            client = c.fetchone()
            if not client:
                messagebox.showwarning(
                    "Warning", f"Client '{client_name}' not found in database.")
                return
            client_id, name, email, loan_amount, interest_rate, last_payment_date, balance, loan_date, notes, unpaid, email_opt_in = client
            if client_id is None:
                messagebox.showerror(
                    "Error", f"No valid Client ID found for '{client_name}'.")
                return
            edit_window = tk.Toplevel(self.root)
            edit_window.title(f"Edit Client: {client_name}")
            edit_window.geometry("700x600")
            edit_window.configure(bg=ModernTheme.get_dark_theme()[
                                  'BG_PRIMARY'] if self.dark_mode.get() else ModernTheme.get_light_theme()['BG_PRIMARY'])
            edit_window.transient(self.root)
            edit_window.grab_set()
            ttk.Label(edit_window, text="Client ID:").grid(
                row=0, column=0, padx=10, pady=10, sticky="e")
            id_entry = ttk.Entry(edit_window, width=40)
            id_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")
            id_entry.insert(0, str(client_id))
            id_entry.config(state='disabled')
            ttk.Label(edit_window, text="Name:").grid(
                row=1, column=0, padx=10, pady=10, sticky="e")
            name_entry = ttk.Entry(edit_window, width=40)
            name_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
            name_entry.insert(0, name)
            ttk.Label(edit_window, text="Email:").grid(
                row=2, column=0, padx=10, pady=10, sticky="e")
            email_entry = ttk.Entry(edit_window, width=40)
            email_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")
            email_entry.insert(0, email)
            ttk.Label(edit_window, text="Loan Amount ($):").grid(
                row=3, column=0, padx=10, pady=10, sticky="e")
            loan_entry = ttk.Entry(edit_window, width=40)
            loan_entry.grid(row=3, column=1, padx=10, pady=10, sticky="w")
            loan_entry.insert(0, f"{loan_amount:.2f}")
            ttk.Label(edit_window, text="Interest Rate (%):").grid(
                row=4, column=0, padx=10, pady=10, sticky="e")
            rate_entry = ttk.Entry(edit_window, width=40)
            rate_entry.grid(row=4, column=1, padx=10, pady=10, sticky="w")
            rate_entry.insert(0, f"{interest_rate:.2f}")
            ttk.Label(edit_window, text="Last Payment Date (MM-DD-YYYY):").grid(
                row=5, column=0, padx=10, pady=10, sticky="e")
            date_entry = ttk.Entry(edit_window, width=40)
            date_entry.grid(row=5, column=1, padx=10, pady=10, sticky="ew")
            self.add_calendar_button(edit_window, date_entry, row=5, column=2)
            date_entry.insert(0, last_payment_date or '')
            ttk.Label(edit_window, text="Balance ($):").grid(
                row=6, column=0, padx=10, pady=10, sticky="e")
            balance_entry = ttk.Entry(edit_window, width=40)
            balance_entry.grid(row=6, column=1, padx=10, pady=10, sticky="w")
            balance_entry.insert(0, f"{balance:.2f}")
            ttk.Label(edit_window, text="Loan Date (MM-DD-YYYY):").grid(
                row=7, column=0, padx=10, pady=10, sticky="e")
            loan_date_entry = ttk.Entry(edit_window, width=40)
            loan_date_entry.grid(row=7, column=1, padx=10,
                                 pady=10, sticky="ew")
            self.add_calendar_button(
                edit_window, loan_date_entry, row=7, column=2)
            loan_date_entry.insert(0, loan_date or '')
            ttk.Label(edit_window, text="Notes:").grid(
                row=8, column=0, padx=10, pady=10, sticky="e")
            notes_entry = tk.Text(edit_window, width=40, height=4)
            notes_entry.grid(row=8, column=1, padx=10, pady=10, sticky="w")
            notes_entry.insert('1.0', notes or '')

            email_opt_in_var = tk.BooleanVar(value=email_opt_in)
            ttk.Checkbutton(edit_window, text="Send email payment reminders to this client", variable=email_opt_in_var).grid(
                row=9, column=0, columnspan=2, sticky="w", padx=10)

            unpaid_var = tk.BooleanVar(value=unpaid)
            ttk.Checkbutton(edit_window, text="Mark as Unpaid", variable=unpaid_var).grid(
                row=10, column=0, columnspan=2, sticky="w", padx=10)

            ttk.Button(edit_window, text="Update Client", command=lambda: self.update_client(
                id_entry, name_entry, email_entry, loan_entry, rate_entry, date_entry, balance_entry, loan_date_entry, notes_entry, email_opt_in_var, unpaid_var, edit_window)).grid(
                row=11, column=0, columnspan=2, pady=10)

            self.restrict_to_float(loan_entry)
            self.restrict_to_float(rate_entry)
            self.restrict_to_float(balance_entry)
            self.restrict_to_date(date_entry)
            self.restrict_to_date(loan_date_entry)

            # Apply global font and color styling to popup window
            self._apply_popup_styling(edit_window)

            self.status_var.set(f"Editing client '{client_name}'.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load client: {e}")

    def run_scheduler(self):
        try:
            self.notification_dates = check_due_payments(
                self.sender_email.get(), self.sender_password.get(),
                self.db_path, self.notification_dates, update_last_payment=False)
            self._save_notification_dates()
            self.update_ui()
        except Exception as e:
            messagebox.showerror("Error", f"Scheduler failed: {e}")
            self.status_var.set(f"Scheduler failed: {e}")

    def choose_color(self, var):
        # Use a default color if var.get() is empty
        current = var.get() if var.get() else "#000000"
        color = colorchooser.askcolor(
            title="Choose color", initialcolor=current)
        if color and color[1]:
            var.set(color[1])
            self.apply_font()

    def save_settings(self):
        columns = {col: var.get() for col, var in self.column_vars.items()}
        save_settings(
            sender_email=self.sender_email.get(),
            sender_password=self.sender_password.get(),
            columns=columns,
            font_family=self.font_family.get(),
            font_size=int(self.font_size.get()),
            font_weight='bold' if self.font_bold.get() else 'normal',
            font_color=self.font_color.get(),
            overdue_fg=self.overdue_fg.get(),
            overdue_bg=self.overdue_bg.get(),
            amount_positive=self.amount_positive.get(),
            amount_negative=self.amount_negative.get(),
            dark_mode=self.dark_mode.get()
        )
        self.status_var.set("Settings saved.")
        self.update_treeview_columns()

    def update_ui(self):
        self._update_suggestion_lists()
        self.update_all_comboboxes()
        self.refresh_all_tables()
        self.update_info_cards()

    def update_info_cards(self):
        """Updates the 'Total Loaned' and 'Total Outstanding' info cards."""
        total_loaned = self.get_total_loaned()
        total_outstanding = self.get_total_outstanding()
        active_accounts = self.get_active_accounts()
        overdue_accounts = self.get_overdue_accounts()

        self.total_loaned_value.config(
            text=format_currency(total_loaned).upper())
        self.total_outstanding_value.config(
            text=format_currency(total_outstanding).upper())
        self.active_accounts_value.config(text=str(active_accounts))
        self.overdue_accounts_value.config(text=str(overdue_accounts))

    def import_clients(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not file_path:
            return
        try:
            c = self.conn.cursor()
            with open(file_path, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                required_fields = {'name', 'email',
                                   'loan_amount', 'interest_rate', 'loan_date'}
                if not all(field in reader.fieldnames for field in required_fields):
                    messagebox.showerror(
                        "Error", f"CSV must contain columns: {', '.join(required_fields)}")
                    return
                for row in reader:
                    name = row['name'].strip()
                    email = row['email'].strip()
                    loan_amount = row['loan_amount'].strip()
                    interest_rate = row['interest_rate'].strip()
                    loan_date = row['loan_date'].strip()
                    last_payment_date = row.get('last_payment_date', loan_date)
                    balance = row.get('balance', loan_amount)
                    notes = row.get('notes', '')
                    if not name or not email or not loan_amount or not interest_rate or not loan_date:
                        self.status_var.set(
                            f"Skipped row with missing data for {name or 'unknown'}")
                        continue
                    try:
                        loan_amount = float(loan_amount)
                        interest_rate = float(interest_rate)
                        balance = float(balance) if balance else loan_amount
                        datetime.strptime(loan_date, '%m-%d-%Y')
                        if last_payment_date:
                            datetime.strptime(last_payment_date, '%m-%d-%Y')
                    except ValueError:
                        self.status_var.set(
                            f"Skipped row with invalid data for {name}")
                        continue
                    if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
                        self.status_var.set(
                            f"Skipped row with invalid email for {name}")
                        continue
                    c.execute('''INSERT INTO clients (name, email, loan_amount, interest_rate, last_payment_date, balance, loan_date, notes)
                                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                              (name, email, loan_amount, interest_rate, last_payment_date,
                               balance, loan_date, notes))
                self.conn.commit()
                messagebox.showinfo(
                    "Success", "Clients imported successfully.")
                self.status_var.set("Clients imported successfully.")
                self.update_ui()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to import clients: {e}")

    def export_data(self):
        export_type = self.export_type.get()
        client_name = self.export_client_entry.get().strip()
        balance_min_str = self.export_balance_min.get().strip()
        balance_max_str = self.export_balance_max.get().strip()
        loan_date_start_str = self.export_loan_date_start.get().strip()
        loan_date_end_str = self.export_loan_date_end.get().strip()
        payment_date_start_str = self.export_payment_date_start.get().strip()
        payment_date_end_str = self.export_payment_date_end.get().strip()

        def parse_date(date_str):
            if not date_str:
                return None
            for fmt in DATE_FORMATS:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    pass
            raise ValueError(f"Invalid date format: {date_str}")

        try:
            balance_min = float(balance_min_str) if balance_min_str else None
            balance_max = float(balance_max_str) if balance_max_str else None
            loan_date_start = parse_date(loan_date_start_str)
            loan_date_end = parse_date(loan_date_end_str)
            payment_date_start = parse_date(payment_date_start_str)
            payment_date_end = parse_date(payment_date_end_str)
        except ValueError as e:
            messagebox.showwarning(
                "Warning", f"Invalid input format for balance or dates: {e}")
            return

        selected_columns = [col for col,
                            var in self.export_column_vars.items() if var.get()]
        if not selected_columns:
            messagebox.showwarning(
                "Warning", "No columns selected for export.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not file_path:
            return
        try:
            c = self.conn.cursor()
            if export_type == "Clients":
                query = 'SELECT id, name, email, loan_amount, interest_rate, last_payment_date, balance, loan_date, notes FROM clients'
                conditions = []
                params = []
                if client_name:
                    client_id = self.get_client_id_from_name(client_name)
                    if client_id:
                        conditions.append('id = ?')
                        params.append(client_id)
                    else:
                        messagebox.showwarning(
                            "Warning", f"Client '{client_name}' not found.")
                        return
                if balance_min is not None:
                    conditions.append('balance >= ?')
                    params.append(balance_min)
                if balance_max is not None:
                    conditions.append('balance <= ?')
                    params.append(balance_max)
                if loan_date_start:
                    conditions.append(
                        "substr(loan_date, 7, 4) || '-' || substr(loan_date, 1, 2) || '-' || substr(loan_date, 4, 2) >= ?")
                    params.append(loan_date_start.strftime('%Y-%m-%d'))
                if loan_date_end:
                    conditions.append(
                        "substr(loan_date, 7, 4) || '-' || substr(loan_date, 1, 2) || '-' || substr(loan_date, 4, 2) <= ?")
                    params.append(loan_date_end.strftime('%Y-%m-%d'))

                if conditions:
                    query += ' WHERE ' + ' AND '.join(conditions)
                c.execute(query, params)
                rows = c.fetchall()
                headers = ['ID', 'Name', 'Email', 'Loan Amount',
                           'Interest Rate', 'Last Payment', 'Balance', 'Loan Date', 'Notes']
                export_headers = [
                    col for col in self.export_column_vars if self.export_column_vars[col].get() and col in headers or col == 'Interest Due']
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(export_headers)
                    for row in rows:
                        interest_due = row[6] * row[4] / \
                            100 if row[6] and row[4] else 0
                        data = list(row)
                        data_map = dict(zip(headers, data))
                        data_map['Interest Due'] = interest_due

                        export_row = []
                        for col in export_headers:
                            val = data_map.get(col)
                            if isinstance(val, float):
                                export_row.append(f"{val:.2f}")
                            else:
                                export_row.append(val or '')
                        writer.writerow(export_row)
            else:
                query = '''SELECT p.id, c.name, p.payment_type, p.amount, p.payment_date, p.notes
                           FROM payment_history p JOIN clients c ON p.client_id = c.id'''
                conditions = []
                params = []
                if client_name:
                    client_id = self.get_client_id_from_name(client_name)
                    if client_id:
                        conditions.append('p.client_id = ?')
                        params.append(client_id)
                    else:
                        messagebox.showwarning(
                            "Warning", f"Client '{client_name}' not found.")
                        return
                if payment_date_start:
                    conditions.append(
                        "substr(p.payment_date, 7, 4) || '-' || substr(p.payment_date, 1, 2) || '-' || substr(p.payment_date, 4, 2) >= ?")
                    params.append(payment_date_start.strftime('%Y-%m-%d'))
                if payment_date_end:
                    conditions.append(
                        "substr(p.payment_date, 7, 4) || '-' || substr(p.payment_date, 1, 2) || '-' || substr(p.payment_date, 4, 2) <= ?")
                    params.append(payment_date_end.strftime('%Y-%m-%d'))

                if conditions:
                    query += ' WHERE ' + ' AND '.join(conditions)
                c.execute(query, params)
                rows = c.fetchall()
                headers = ['ID', 'Client Name',
                           'Type', 'Amount', 'Date', 'Notes']
                export_headers = [
                    col for col in headers if self.export_column_vars.get(col, tk.BooleanVar(value=False)).get()]
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(export_headers)
                    for row in rows:
                        export_row = []
                        data_map = dict(zip(headers, row))
                        for col in export_headers:
                            val = data_map.get(col)
                            if col == 'Amount':
                                export_row.append(
                                    f"{val:.2f}" if val is not None else '')
                            else:
                                export_row.append(val or '')
                        writer.writerow(export_row)
            messagebox.showinfo("Success", "Data exported successfully.")
            self.status_var.set("Data exported successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data: {e}")

    def search_unpaid_loans(self):
        refresh_client_table(self.unpaid_loans_tree, self, self.unpaid_search_entry.get(),
                             self.get_visible_columns(), conn=self.conn, custom_font=self.custom_font,
                             balance_filter='> 0', unpaid_filter=True)

    def toggle_note_unpaid(self, event):
        item = self.unpaid_loans_tree.selection()
        if not item:
            return
        client_id = self.unpaid_loans_tree.item(item[0])['values'][0]
        if client_id in self.collapsed_notes:
            del self.collapsed_notes[client_id]
        else:
            self.collapsed_notes[client_id] = True
        refresh_client_table(self.unpaid_loans_tree, self, self.unpaid_search_entry.get(),
                             self.get_visible_columns(), conn=self.conn, custom_font=self.custom_font,
                             balance_filter='> 0', unpaid_filter=True)

    def on_unpaid_client_select(self, event):
        selected = self.unpaid_loans_tree.selection()
        if not selected:
            self.selected_unpaid_client_id.set("")
            self.selected_unpaid_client_name.set("")
            self.fetch_payment_history(client_id=None, client_name="", tree=self.unpaid_history_subtable,
                                       totals_label=self.unpaid_totals_label, custom_font=self.custom_font)
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(
            self.unpaid_loans_tree, visible_columns)
        try:
            selected_item = self.unpaid_loans_tree.item(selected[0])
            client_name = selected_item['values'][name_index]
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))
            self.selected_unpaid_client_id.set(str(client_id))
            self.selected_unpaid_client_name.set(client_name)
            self.fetch_payment_history(client_id=client_id, client_name=client_name,
                                       tree=self.unpaid_history_subtable, totals_label=self.unpaid_totals_label,
                                       custom_font=self.custom_font)
        except (IndexError, TypeError, ValueError) as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")
            self.selected_unpaid_client_id.set("")
            self.selected_unpaid_client_name.set("")
            self.fetch_payment_history(client_id=None, client_name="", tree=self.unpaid_history_subtable,
                                       totals_label=self.unpaid_totals_label, custom_font=self.custom_font)

    def delete_selected_unpaid_client(self):
        selected = self.unpaid_loans_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(
            self.unpaid_loans_tree, visible_columns)
        try:
            selected_item = self.unpaid_loans_tree.item(selected[0])
            client_name = selected_item['values'][name_index]
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))
        except (IndexError, ValueError):
            messagebox.showerror(
                "Error", "Invalid selection or column configuration.")
            return
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete {client_name} and all their payment history?"):
            return
        try:
            c = self.conn.cursor()
            c.execute(
                'DELETE FROM payment_history WHERE client_id = ?', (client_id,))
            c.execute('DELETE FROM clients WHERE id = ?', (client_id,))
            self.conn.commit()
            messagebox.showinfo(
                "Success", f"Client '{client_name}' deleted successfully.")
            self.status_var.set(f"Client '{client_name}' deleted.")
            self.update_ui()
            self.unpaid_history_subtable.delete(
                *self.unpaid_history_subtable.get_children())
            self.unpaid_totals_label.config(
                text="Total Payments: $0.00, Total Principal: $0.00, Total Interest: $0.00")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete client: {e}")

    def load_client_for_unpaid_history(self):
        selected = self.unpaid_loans_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(
            self.unpaid_loans_tree, visible_columns)
        try:
            selected_item = self.unpaid_loans_tree.item(selected[0])['values']
            client_name = selected_item[name_index]
            client_id = None
            if 'ID' in visible_columns:
                id_index = visible_columns.index('ID')
                client_id = selected_item[id_index]
            self.fetch_payment_history(client_id=client_id, client_name=client_name,
                                       tree=self.unpaid_history_subtable, totals_label=self.unpaid_totals_label,
                                       custom_font=self.custom_font)
            self.status_var.set(
                f"Loaded payment history for {client_name}.")
        except (IndexError, TypeError) as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")

    def get_total_loaned(self):
        """Calculates the total amount of all loans, including those in history."""
        try:
            c = self.conn.cursor()
            c.execute("SELECT SUM(loan_amount) FROM clients")
            total_loaned = c.fetchone()[0]
            return total_loaned if total_loaned is not None else 0
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get total loaned: {e}")
            return 0

    def get_total_outstanding(self):
        """Calculates the total outstanding balance of all active loans."""
        try:
            c = self.conn.cursor()
            c.execute(
                "SELECT SUM(balance) FROM clients WHERE balance > 0 AND unpaid = 0")
            total_outstanding = c.fetchone()[0]
            return total_outstanding if total_outstanding is not None else 0
        except Exception as e:
            messagebox.showerror(
                "Error", f"Failed to get total outstanding: {e}")
            return 0

    def get_active_accounts(self):
        """Calculates the total number of clients with a balance > 0 and are not marked as unpaid."""
        try:
            c = self.conn.cursor()
            c.execute(
                "SELECT COUNT(id) FROM clients WHERE balance > 0 AND unpaid = 0")
            active_accounts = c.fetchone()[0]
            return active_accounts if active_accounts is not None else 0
        except Exception as e:
            messagebox.showerror(
                "Error", f"Failed to get active accounts: {e}")
            return 0

    def get_overdue_accounts(self):
        """Calculates the total number of overdue accounts."""
        try:
            c = self.conn.cursor()
            c.execute(
                "SELECT id, last_payment_date, balance FROM clients WHERE balance > 0 AND unpaid = 0")
            clients = c.fetchall()
            overdue_count = 0
            for client in clients:
                client_id, last_payment_date, balance = client
                if last_payment_date:
                    try:
                        last_payment_dt = datetime.strptime(
                            last_payment_date, '%m-%d-%Y')
                        if (datetime.now().date() - last_payment_dt.date()).days > 30:
                            overdue_count += 1
                    except ValueError:
                        continue
            return overdue_count
        except Exception as e:
            messagebox.showerror(
                "Error", f"Failed to get overdue accounts: {e}")
            return 0

    def on_history_client_select(self, event):
        selected = self.loans_history_tree.selection()
        if not selected:
            self.selected_history_client_id.set("")
            self.selected_history_client_name.set("")
            self.fetch_payment_history(client_id=None, client_name="", tree=self.history_subtable,
                                       totals_label=self.history_totals_label, custom_font=self.custom_font)
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(
            self.loans_history_tree, visible_columns)
        try:
            selected_item = self.loans_history_tree.item(selected[0])
            client_name = selected_item['values'][name_index]
            raw_data_str = selected_item['text']
            client_id = int(raw_data_str.split(',')[0].strip('['))
            self.selected_history_client_id.set(str(client_id))
            self.selected_history_client_name.set(client_name)
            self.fetch_payment_history(client_id=client_id, client_name=client_name,
                                       tree=self.history_subtable, totals_label=self.history_totals_label,
                                       custom_font=self.custom_font)
        except (IndexError, TypeError, ValueError) as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")
            self.selected_history_client_id.set("")
            self.selected_history_client_name.set("")
            self.fetch_payment_history(client_id=None, client_name="", tree=self.history_subtable,
                                       totals_label=self.history_totals_label, custom_font=self.custom_font)

    def load_client_for_history(self):
        selected = self.loans_history_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No client selected.")
            return
        visible_columns = self.get_visible_columns()
        name_index = self.get_name_index(
            self.loans_history_tree, visible_columns)
        try:
            selected_item = self.loans_history_tree.item(selected[0])['values']
            client_name = selected_item[name_index]
            client_id = None
            if 'ID' in visible_columns:
                id_index = visible_columns.index('ID')
                client_id = selected_item[id_index]
            self.fetch_payment_history(client_id=client_id, client_name=client_name,
                                       tree=self.history_subtable, totals_label=self.history_totals_label,
                                       custom_font=self.custom_font)
            self.status_var.set(
                f"Loaded payment history for {client_name}.")
        except (IndexError, TypeError) as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = LoanApp(root)
    root.mainloop()

# Seaching within individual tabs - FIXED
