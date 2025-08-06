import tkinter as tk
from tkinter import ttk, messagebox
from new_auth_system import AuthSystem, UserRole

class AuthUI:
    def __init__(self, root, auth_system):
        self.root = root
        self.auth_system = auth_system
        self.current_user = None
        self.setup_ui()
    
    def setup_ui(self):
        self.root.title("سیستم احراز هویت")
        self.root.geometry("800x600")
        self.configure_styles()
        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self.show_login_form()
    
    def configure_styles(self):
        style = ttk.Style()
        style.configure('TButton', font=('Arial', 10))
        style.configure('Accent.TButton', font=('Arial', 10, 'bold'), background='#007bff', foreground='white')
        style.map('Accent.TButton', background=[('active', '#0056b3')])
        style.configure('Header.TFrame', background='#f8f9fa')
        style.configure('Header.TLabel', background='#f8f9fa', font=('Arial', 12, 'bold'))
        style.configure('Menu.TButton', font=('Arial', 11), padding=10)
        style.configure('Danger.TButton', background='#dc3545', foreground='white')
        style.map('Danger.TButton', background=[('active', '#c82333')])
        style.configure('Success.TButton', background='#28a745', foreground='white')
        style.map('Success.TButton', background=[('active', '#218838')])
        style.configure('Secondary.TButton', background='#6c757d', foreground='white')
        style.map('Secondary.TButton', background=[('active', '#5a6268')])
    
    def show_login_form(self):
        self.clear_frame()
        ttk.Label(self.main_frame, text="ورود به سیستم", font=('Arial', 14, 'bold')).pack(pady=10)
        
        form_frame = ttk.Frame(self.main_frame)
        form_frame.pack(pady=20, padx=20, fill=tk.X)
        
        ttk.Label(form_frame, text="نام کاربری:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.username_entry = ttk.Entry(form_frame)
        self.username_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        
        ttk.Label(form_frame, text="رمز عبور:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.password_entry = ttk.Entry(form_frame, show="*")
        self.password_entry.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        
        ttk.Button(self.main_frame, text="ورود", command=self.login, style='Accent.TButton').pack(pady=10)
        form_frame.columnconfigure(1, weight=1)
        
        for child in form_frame.winfo_children():
            child.grid_configure(padx=5, pady=5)
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("خطا", "لطفاً نام کاربری و رمز عبور را وارد کنید")
            return
            
        user = self.auth_system.authenticate(username, password)
        
        if user:
            self.current_user = user
            self.show_dashboard()
        else:
            messagebox.showerror("خطا", "نام کاربری یا رمز عبور نامعتبر است")
    
    def show_dashboard(self):
        self.clear_frame()
        
        header_frame = ttk.Frame(self.main_frame, style='Header.TFrame')
        header_frame.pack(fill=tk.X, pady=10, padx=5)
        
        ttk.Label(header_frame, text=f"خوش آمدید، {self.current_user['username']} ({self.current_user['role'].value})",
                 style='Header.TLabel').pack(side=tk.RIGHT, padx=10, pady=5)
        
        ttk.Button(header_frame, text="خروج", command=self.logout, style='Danger.TButton')\
            .pack(side=tk.LEFT, padx=10, pady=5)
        
        menu_frame = ttk.LabelFrame(self.main_frame, text="منوها", padding=10)
        menu_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        ttk.Button(menu_frame, text="🔍 جستجو", command=self.show_search, style='Menu.TButton')\
            .pack(fill=tk.X, pady=5, padx=5, ipady=10)
        
        if self.current_user['role'] in [UserRole.ADMIN, UserRole.ROOT]:
            ttk.Separator(menu_frame, orient='horizontal').pack(fill=tk.X, pady=10)
            ttk.Label(menu_frame, text="مدیریت اطلاعات", font=('Arial', 10, 'bold'))\
                .pack(pady=5, anchor='e')
            
            ttk.Button(menu_frame, text="📝 ورود اطلاعات", command=self.show_data_entry, style='Menu.TButton')\
                .pack(fill=tk.X, pady=5, padx=5, ipady=10)
            
            ttk.Button(menu_frame, text="💾 تهیه پشتیبان", command=self.backup_data, style='Menu.TButton')\
                .pack(fill=tk.X, pady=5, padx=5, ipady=10)
        
        if self.current_user['role'] == UserRole.ROOT:
            ttk.Separator(menu_frame, orient='horizontal').pack(fill=tk.X, pady=10)
            ttk.Label(menu_frame, text="مدیریت سیستم", font=('Arial', 10, 'bold'))\
                .pack(pady=5, anchor='e')
            
            ttk.Button(menu_frame, text="👥 مدیریت کاربران", command=self.manage_users, style='Menu.TButton')\
                .pack(fill=tk.X, pady=5, padx=5, ipady=10)
    
    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def logout(self):
        self.current_user = None
        self.show_login_form()
    
    def show_search(self):
        self.clear_frame()
        
        header_frame = ttk.Frame(self.main_frame, style='Header.TFrame')
        header_frame.pack(fill=tk.X, pady=10, padx=5)
        
        ttk.Button(header_frame, text="بازگشت", command=self.show_dashboard, style='Secondary.TButton')\
            .pack(side=tk.RIGHT, padx=10, pady=5)
        
        ttk.Label(header_frame, text="جستجو", style='Header.TLabel').pack(side=tk.RIGHT, padx=10, pady=5)
        
        content_frame = ttk.Frame(self.main_frame, padding=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(content_frame, text="فرم جستجو", font=('Arial', 12, 'bold')).pack(pady=10, anchor='e')
        
        search_frame = ttk.Frame(content_frame)
        search_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(search_frame, text="عبارت جستجو:").pack(side=tk.RIGHT, padx=5)
        search_entry = ttk.Entry(search_frame, width=40)
        search_entry.pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(search_frame, text="جستجو", style='Accent.TButton').pack(side=tk.RIGHT, padx=5)
    
    def show_data_entry(self):
        self.clear_frame()
        
        header_frame = ttk.Frame(self.main_frame, style='Header.TFrame')
        header_frame.pack(fill=tk.X, pady=10, padx=5)
        
        ttk.Button(header_frame, text="بازگشت", command=self.show_dashboard, style='Secondary.TButton')\
            .pack(side=tk.RIGHT, padx=10, pady=5)
        
        ttk.Label(header_frame, text="ورود اطلاعات", style='Header.TLabel').pack(side=tk.RIGHT, padx=10, pady=5)
        
        content_frame = ttk.Frame(self.main_frame, padding=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(content_frame, text="فرم ورود اطلاعات", font=('Arial', 12, 'bold')).pack(pady=10, anchor='e')
        
        form_frame = ttk.Frame(content_frame)
        form_frame.pack(fill=tk.X, pady=10)
        
        fields = ["عنوان", "توضیحات", "تاریخ", "وضعیت"]
        for i, field in enumerate(fields):
            ttk.Label(form_frame, text=f"{field}:").grid(row=i, column=1, padx=5, pady=5, sticky='e')
            ttk.Entry(form_frame, width=40).grid(row=i, column=0, padx=5, pady=5, sticky='ew')
        
        ttk.Button(form_frame, text="ذخیره", style='Accent.TButton')\
            .grid(row=len(fields), column=0, columnspan=2, pady=15, sticky='e')
        
        form_frame.columnconfigure(0, weight=1)
    
    def backup_data(self):
        try:
            import shutil
            import os
            from datetime import datetime
            
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_dir, f"backup_{timestamp}.db")
            
            shutil.copy2("db/auth_system.db", backup_file)
            messagebox.showinfo("موفقیت", f"پشتیبان با موفقیت در مسیر زیر ذخیره شد:\n{backup_file}")
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تهیه پشتیبان: {str(e)}")
    
    def manage_users(self):
        self.clear_frame()
        
        header_frame = ttk.Frame(self.main_frame, style='Header.TFrame')
        header_frame.pack(fill=tk.X, pady=10, padx=5)
        
        ttk.Button(header_frame, text="بازگشت", command=self.show_dashboard, style='Secondary.TButton')\
            .pack(side=tk.RIGHT, padx=10, pady=5)
        
        ttk.Label(header_frame, text="مدیریت کاربران", style='Header.TLabel').pack(side=tk.RIGHT, padx=10, pady=5)
        
        ttk.Button(header_frame, text="➕ کاربر جدید", command=self.show_create_user_form, style='Success.TButton')\
            .pack(side=tk.LEFT, padx=10, pady=5)
        
        content_frame = ttk.Frame(self.main_frame, padding=10)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("#1", "#2", "#3", "#4", "#5")
        tree = ttk.Treeview(content_frame, columns=columns, show='headings')
        
        tree.heading("#1", text="نام کاربری")
        tree.heading("#2", text="نقش")
        tree.heading("#3", text="وضعیت")
        tree.heading("#4", text="آخرین ورود")
        tree.heading("#5", text="عملیات")
        
        tree.column("#1", width=150, anchor='e')
        tree.column("#2", width=100, anchor='center')
        tree.column("#3", width=100, anchor='center')
        tree.column("#4", width=150, anchor='center')
        tree.column("#5", width=200, anchor='center')
        
        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.populate_users_tree(tree)
    
    def populate_users_tree(self, tree):
        for item in tree.get_children():
            tree.delete(item)
        
        users = self.auth_system.get_all_users(self.current_user)
        
        for user in users:
            status = "فعال" if user['is_active'] else "غیرفعال"
            last_login = user['last_login'] if user['last_login'] else "-"
            
            tree.insert("", tk.END, values=(
                user['username'],
                user['role'].value,
                status,
                last_login,
                ""
            ))
    
    def show_create_user_form(self):
        form_window = tk.Toplevel(self.root)
        form_window.title("ایجاد کاربر جدید")
        form_window.geometry("400x300")
        
        ttk.Label(form_window, text="نام کاربری:").pack(pady=5)
        username_entry = ttk.Entry(form_window)
        username_entry.pack(pady=5, padx=20, fill=tk.X)
        
        ttk.Label(form_window, text="رمز عبور:").pack(pady=5)
        password_entry = ttk.Entry(form_window, show="*")
        password_entry.pack(pady=5, padx=20, fill=tk.X)
        
        ttk.Label(form_window, text="تکرار رمز عبور:").pack(pady=5)
        confirm_password_entry = ttk.Entry(form_window, show="*")
        confirm_password_entry.pack(pady=5, padx=20, fill=tk.X)
        
        ttk.Label(form_window, text="نقش:").pack(pady=5)
        role_var = tk.StringVar()
        role_combobox = ttk.Combobox(
            form_window,
            textvariable=role_var,
            values=[role.value for role in UserRole if role != UserRole.ROOT],
            state="readonly"
        )
        role_combobox.pack(pady=5, padx=20, fill=tk.X)
        role_combobox.current(0)
        
        def create_user():
            username = username_entry.get()
            password = password_entry.get()
            confirm_password = confirm_password_entry.get()
            role = UserRole(role_var.get())
            
            if not username or not password:
                messagebox.showerror("خطا", "لطفاً تمام فیلدها را پر کنید")
                return
                
            if password != confirm_password:
                messagebox.showerror("خطا", "رمزهای عبور مطابقت ندارند")
                return
                
            if self.auth_system.create_user(self.current_user, username, password, role):
                messagebox.showinfo("موفقیت", "کاربر با موفقیت ایجاد شد")
                form_window.destroy()
                self.manage_users()
            else:
                messagebox.showerror("خطا", "امکان ایجاد کاربر وجود ندارد")
        
        ttk.Button(form_window, text="ایجاد کاربر", command=create_user, style='Accent.TButton')\
            .pack(pady=20)
