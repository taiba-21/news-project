import sys
import customtkinter as ctk
from tkinter import messagebox as tkmb, simpledialog
from users import get_all_users, add_user, update_user, delete_user, find_user_by_credentials, get_user_by_id
from news import get_all_news, get_news_by_user, add_news, update_news, delete_news, get_news
from datetime import datetime


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

APP_TITLE = "News Management "

THEME = {
    "BG": "#133B99",
    "CARD": "#78036F",
    "FG": "#E6F0FF",
    "ACCENT": "#29901B",
    "BTN": "#12343B",
    "DANGER": "#EF4444"
}

def center(win, w, h):
    sw = win.winfo_screenwidth(); sh = win.winfo_screenheight()
    x = (sw//2) - (w//2); y = (sh//2) - (h//2)
    win.geometry(f"{w}x{h}+{x}+{y}")


class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE + " — Login")
        center(self, 420, 420)
        self.configure(fg_color=THEME["BG"])
        self.build()

    def build(self):
        frm = ctk.CTkFrame(self, fg_color="transparent")
        frm.pack(expand=True, padx=24, pady=24)

        ctk.CTkLabel(frm, text="Login", font=("Segoe UI", 20, "bold"), text_color=THEME["FG"]).pack(pady=12)
        self.user_field = ctk.CTkEntry(frm, placeholder_text="Username or Email", width=320)
        self.user_field.pack(pady=6)
        self.pass_field = ctk.CTkEntry(frm, placeholder_text="Password", width=320, show="*")
        self.pass_field.pack(pady=6)

        ctk.CTkButton(frm, text="Login", width=320, fg_color=THEME["ACCENT"], command=self.attempt_login).pack(pady=10)
        ctk.CTkButton(frm, text="Register (Author)", width=320, fg_color=THEME["BTN"], command=self.register).pack(pady=6)
        self.status = ctk.CTkLabel(frm, text="", text_color="#FF9F1C")
        self.status.pack(pady=6)

    def attempt_login(self):
        who = self.user_field.get().strip()
        pw = self.pass_field.get().strip()
        if not who or not pw:
            self.status.configure(text="Enter username/email and password")
            return
        row = find_user_by_credentials(who, pw)
        if not row:
            self.status.configure(text="Invalid credentials")
            return
        
        self.withdraw()
        MainApp(self, row)

    def register(self):
        self.withdraw()
        RegisterWindow(self)


class RegisterWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Register Author")
        center(self, 420, 420)
        self.configure(fg_color=THEME["BG"])
        self.build()

    def build(self):
        frm = ctk.CTkFrame(self, fg_color="transparent")
        frm.pack(expand=True, padx=20, pady=20)
        ctk.CTkLabel(frm, text="Register (Author)", font=("Segoe UI", 18, "bold"), text_color=THEME["FG"]).pack(pady=8)
        self.name = ctk.CTkEntry(frm, placeholder_text="Username"); self.name.pack(pady=6)
        self.email = ctk.CTkEntry(frm, placeholder_text="Email"); self.email.pack(pady=6)
        self.password = ctk.CTkEntry(frm, placeholder_text="Password", show="*"); self.password.pack(pady=6)
        ctk.CTkButton(frm, text="Create Author", command=self.create_author, fg_color=THEME["ACCENT"]).pack(pady=10)
        ctk.CTkButton(frm, text="Cancel", command=self.cancel, fg_color=THEME["BTN"]).pack()

    def create_author(self):
        u = self.name.get().strip(); e = self.email.get().strip(); p = self.password.get().strip()
        if not u or not e or not p:
            tkmb.showerror("Error", "All fields required")
            return
        add_user(u, e, None, None, p, "author")
        tkmb.showinfo("Created", "Author account created. Login now.")
        self.cancel()

    def cancel(self):
        self.destroy()
        if isinstance(self.master, LoginWindow):
            self.master.deiconify()
        else:
            self.master.deiconify()


class UserModal(ctk.CTkToplevel):
    def __init__(self, master, user_row, current_user, refresh_callback):
        super().__init__(master)
        self.user_row = user_row
        self.current_user = current_user
        self.refresh_callback = refresh_callback
        self.title(f"User — {user_row['username']}")
        center(self, 760, 520)
        self.configure(fg_color=THEME["BG"])
        self.build()
        self.load_news()

    def build(self):
        top = ctk.CTkFrame(self, fg_color="transparent"); top.pack(fill="x", pady=8, padx=8)
        ctk.CTkLabel(top, text="User Info", font=("Segoe UI", 16, "bold"), text_color=THEME["FG"]).pack(anchor="w")
        form = ctk.CTkFrame(self, fg_color=THEME["CARD"]); form.pack(fill="x", padx=8, pady=6)

        self.ent_username = ctk.CTkEntry(form, width=300); self.ent_username.grid(row=0, column=0, padx=6, pady=6)
        self.ent_username.insert(0, self.user_row["username"])
        self.ent_email = ctk.CTkEntry(form, width=300); self.ent_email.grid(row=0, column=1, padx=6, pady=6)
        self.ent_email.insert(0, self.user_row["email"])
        self.ent_age = ctk.CTkEntry(form, width=120); self.ent_age.grid(row=1, column=0, padx=6, pady=6)
        self.ent_age.insert(0, str(self.user_row.get("age") or ""))
        self.ent_contact = ctk.CTkEntry(form, width=200); self.ent_contact.grid(row=1, column=1, padx=6, pady=6)
        self.ent_contact.insert(0, str(self.user_row.get("contact_number") or ""))

        btns = ctk.CTkFrame(self, fg_color="transparent"); btns.pack(fill="x", padx=8)
        ctk.CTkButton(btns, text="Save User", command=self.save_user, fg_color=THEME["ACCENT"]).pack(side="left", padx=6)
        
        if self.current_user["role"] == "admin":
            ctk.CTkButton(btns, text="Delete User", command=self.delete_user, fg_color=THEME["DANGER"]).pack(side="left", padx=6)
        ctk.CTkButton(btns, text="Create News", command=self.create_news_popup, fg_color=THEME["BTN"]).pack(side="right", padx=6)

        ctk.CTkLabel(self, text="News by user", font=("Segoe UI", 14, "bold"), text_color=THEME["FG"]).pack(anchor="w", padx=8)
        self.news_box = ctk.CTkFrame(self, fg_color="transparent"); self.news_box.pack(fill="both", expand=True, padx=8, pady=8)

    def load_news(self):
        
        for w in self.news_box.winfo_children():
            w.destroy()
        rows = get_news_by_user(self.user_row["user_id"])
        for r in rows:
            card = ctk.CTkFrame(self.news_box, fg_color=THEME["CARD"], corner_radius=12)
            card.pack(fill="x", pady=6)
            title = ctk.CTkLabel(card, text=r["title"], font=("Segoe UI", 14, "bold"), text_color=THEME["ACCENT"])
            title.pack(anchor="w", padx=8, pady=(6,0))
            created = r["created_at"].strftime("%Y-%m-%d %H:%M")
            meta = ctk.CTkLabel(card, text=f"by {r['username']} • {created}", font=("Segoe UI", 10), text_color="#94a3b8")
            meta.pack(anchor="w", padx=8)
            body_preview = r["body"] if len(r["body"])<300 else r["body"][:300]+"..."
            body_lbl = ctk.CTkLabel(card, text=body_preview, wraplength=680, justify="left", text_color=THEME["FG"])
            body_lbl.pack(anchor="w", padx=8, pady=(4,8))
            btn_frame = ctk.CTkFrame(card, fg_color="transparent"); btn_frame.pack(fill="x", padx=8, pady=(0,8))
            ctk.CTkButton(btn_frame, text="Edit", width=80, command=lambda nid=r["news_id"]: self.edit_news(nid)).pack(side="left", padx=6)
            ctk.CTkButton(btn_frame, text="Delete", width=80, command=lambda nid=r["news_id"]: self.delete_news(nid), fg_color=THEME["DANGER"]).pack(side="left")

    def save_user(self):
        uname = self.ent_username.get().strip(); email = self.ent_email.get().strip()
        age = self.ent_age.get().strip() or None; contact = self.ent_contact.get().strip() or None
        if not uname or not email:
            tkmb.showerror("Error", "Username and email required.")
            return
        try:
            age_val = int(age) if age else None
        except:
            tkmb.showerror("Error", "Age must be number.")
            return
        update_user(self.user_row["user_id"], uname, email, age_val, contact)
        tkmb.showinfo("Saved", "User updated.")
        self.refresh_callback()

    def delete_user(self):
        if tkmb.askyesno("Confirm", "Delete user and all their news?"):
            delete_user(self.user_row["user_id"])
            tkmb.showinfo("Deleted", "User deleted.")
            self.refresh_callback()
            self.destroy()

    def create_news_popup(self):
        title = simpledialog.askstring("News title", "Enter title (short):", parent=self)
        if not title:
            return
        body = simpledialog.askstring("News body (min 20 words)", "Enter body:", parent=self)
        if not body:
            return
        try:
            add_news(title, body, self.user_row["user_id"])
        except ValueError as ve:
            tkmb.showerror("Validation", str(ve))
            return
        tkmb.showinfo("Created", "News created.")
        self.load_news()

    def edit_news(self, news_id):
        n = get_news(news_id)
        if not n:
            tkmb.showerror("Not found", "News not found.")
            return
        title = simpledialog.askstring("Edit title", "Title:", initialvalue=n["title"], parent=self)
        if title is None: return
        body = simpledialog.askstring("Edit body (min 20 words)", "Body:", initialvalue=n["body"], parent=self)
        if body is None: return
        try:
            update_news(news_id, title, body)
        except ValueError as ve:
            tkmb.showerror("Validation", str(ve))
            return
        tkmb.showinfo("Saved", "News updated.")
        self.load_news()

    def delete_news(self, news_id):
        if tkmb.askyesno("Confirm", "Delete this news?"):
            delete_news(news_id)
            tkmb.showinfo("Deleted", "News deleted.")
            self.load_news()


class MainApp(ctk.CTkToplevel):
    def __init__(self, login_window, current_user):
        super().__init__()
        self.login_window = login_window
        self.current_user = current_user
        self.title(APP_TITLE)
        center(self, 1100, 700)
        self.configure(fg_color=THEME["BG"])
        self.build()
        self.load_users()
        self.load_news()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def build(self):
        top = ctk.CTkFrame(self, fg_color="transparent"); top.pack(fill="x", padx=12, pady=8)
        ctk.CTkLabel(top, text=f"Welcome, {self.current_user['username']} ({self.current_user['role']})", font=("Segoe UI", 16, "bold"), text_color=THEME["FG"]).pack(side="left")
        ctk.CTkButton(top, text="Logout", fg_color=THEME["BTN"], command=self.logout).pack(side="right")
        
        self.search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(top, width=420, textvariable=self.search_var, placeholder_text="Search username, news title or body...")
        search_entry.pack(side="right", padx=8)
        ctk.CTkButton(top, text="Search", fg_color=THEME["ACCENT"], command=self.on_search).pack(side="right", padx=6)

        container = ctk.CTkFrame(self, fg_color="transparent"); container.pack(fill="both", expand=True, padx=12, pady=8)
        
        left = ctk.CTkFrame(container, fg_color=THEME["CARD"], width=280)
        left.pack(side="left", fill="y", padx=8, pady=8)
        ctk.CTkLabel(left, text="Users", font=("Segoe UI", 14, "bold"), text_color=THEME["FG"]).pack(pady=6)
        self.users_box = ctk.CTkScrollableFrame(left, width=260, height=520, fg_color=THEME["CARD"])
        self.users_box.pack(padx=8, pady=8)
        
        u_actions = ctk.CTkFrame(left, fg_color="transparent"); u_actions.pack(fill="x", padx=6, pady=6)
        if self.current_user["role"] == "admin":
            ctk.CTkButton(u_actions, text="Add User", command=self.add_user_popup, fg_color=THEME["ACCENT"]).pack(side="left", padx=6)
        ctk.CTkButton(u_actions, text="Refresh", command=self.load_users, fg_color=THEME["BTN"]).pack(side="right", padx=6)

        
        right = ctk.CTkFrame(container, fg_color=THEME["CARD"])
        right.pack(side="right", fill="both", expand=True, padx=8, pady=8)
        ctk.CTkLabel(right, text="News Feed", font=("Segoe UI", 14, "bold"), text_color=THEME["FG"]).pack(anchor="w", padx=8, pady=6)
        self.news_frame = ctk.CTkScrollableFrame(right, width=720, height=560, fg_color=THEME["CARD"])
        self.news_frame.pack(padx=8, pady=6)
        
        news_actions = ctk.CTkFrame(right, fg_color="transparent"); news_actions.pack(fill="x", padx=8)
        ctk.CTkButton(news_actions, text="Refresh", command=self.load_news, fg_color=THEME["ACCENT"]).pack(side="left", padx=6)
        ctk.CTkButton(news_actions, text="Create News (self)", command=self.create_news_for_self, fg_color=THEME["BTN"]).pack(side="right", padx=6)

    def load_users(self, search=""):
        for w in self.users_box.winfo_children():
            w.destroy()
        rows = get_all_users(search)
        for r in rows:
            card = ctk.CTkFrame(self.users_box, fg_color=THEME["BG"], corner_radius=10)
            card.pack(fill="x", pady=6, padx=6)
            lbl = ctk.CTkLabel(card, text=f"{r['username']}\n{r['email']}", anchor="w", justify="left", text_color=THEME["FG"])
            lbl.pack(side="left", padx=8, pady=8)
            btn_frame = ctk.CTkFrame(card, fg_color="transparent"); btn_frame.pack(side="right", padx=6)
            ctk.CTkButton(btn_frame, text="Open", width=80, command=lambda rr=r: self.open_user(rr)).pack(padx=6, pady=6)
            if self.current_user["role"] == "admin":
                ctk.CTkButton(btn_frame, text="Edit", width=60, command=lambda rr=r: self.edit_user(rr)).pack(padx=6, pady=6)

    def load_news(self, search=""):
        for w in self.news_frame.winfo_children():
            w.destroy()
        rows = get_all_news(search)
        for r in rows:
            
            card = ctk.CTkFrame(self.news_frame, fg_color=THEME["CARD"], corner_radius=14)
            card.pack(fill="x", pady=8, padx=8)
            title = ctk.CTkLabel(card, text=r["title"], font=("Segoe UI", 14, "bold"), text_color=THEME["ACCENT"])
            title.pack(anchor="w", padx=10, pady=(8,0))
            created = r["created_at"].strftime("%Y-%m-%d %H:%M")
            subtitle = ctk.CTkLabel(card, text=f"by {r['username']} • {created}", font=("Segoe UI", 9), text_color="#94a3b8")
            subtitle.pack(anchor="w", padx=10)
            
            snippet = r["body"] if len(r["body"])<500 else r["body"][:500] + "..."
            body_lbl = ctk.CTkLabel(card, text=snippet, wraplength=860, justify="left", text_color=THEME["FG"])
            body_lbl.pack(anchor="w", padx=10, pady=(6,10))
            actions = ctk.CTkFrame(card, fg_color="transparent"); actions.pack(fill="x", padx=10, pady=(0,10))
            ctk.CTkButton(actions, text="Open", width=80, command=lambda nid=r["news_id"]: self.open_news(nid)).pack(side="left", padx=6)
            
            if self.current_user["role"] == "admin" or self.current_user["user_id"] == r["user_id"]:
                ctk.CTkButton(actions, text="Edit", width=80, command=lambda nid=r["news_id"]: self.edit_news(nid)).pack(side="left", padx=6)
                ctk.CTkButton(actions, text="Delete", width=80, fg_color=THEME["DANGER"], command=lambda nid=r["news_id"]: self.delete_news(nid)).pack(side="left", padx=6)

    def on_search(self):
        q = self.search_var.get().strip()
        self.load_users(q)
        self.load_news(q)

    def open_user(self, user_row):
        UserModal(self, user_row, self.current_user, refresh_callback=lambda: (self.load_users(), self.load_news()))

    def edit_user(self, user_row):
        
        uname = simpledialog.askstring("Username", "Edit username:", initialvalue=user_row["username"], parent=self)
        if uname is None: return
        email = simpledialog.askstring("Email", "Edit email:", initialvalue=user_row["email"], parent=self)
        if email is None: return
        age = simpledialog.askstring("Age", "Edit age (optional):", initialvalue=str(user_row.get("age") or ""), parent=self)
        contact = simpledialog.askstring("Contact", "Edit contact:", initialvalue=str(user_row.get("contact_number") or ""), parent=self)
        role = simpledialog.askstring("Role", "Role (admin/author):", initialvalue=user_row.get("role") or "author", parent=self)
        try:
            age_val = int(age) if age else None
        except:
            tkmb.showerror("Error", "Age must be a number.")
            return
        update_user(user_row["user_id"], uname, email, age_val, contact, None, role)
        tkmb.showinfo("Saved", "User updated.")
        self.load_users()

    def add_user_popup(self):
        uname = simpledialog.askstring("Username", "Enter username:", parent=self)
        if not uname: return
        email = simpledialog.askstring("Email", "Enter email:", parent=self)
        if not email: return
        pwd = simpledialog.askstring("Password", "Set password:", parent=self)
        age = simpledialog.askstring("Age", "Age (optional):", parent=self)
        contact = simpledialog.askstring("Contact", "Contact (optional):", parent=self)
        try:
            age_val = int(age) if age else None
        except:
            tkmb.showerror("Error", "Age must be number.")
            return
        add_user(uname, email, age_val, contact, pwd, "author")
        tkmb.showinfo("Added", "User added.")
        self.load_users()

    def create_news_for_self(self):
        title = simpledialog.askstring("Title", "Title:", parent=self)
        if not title: return
        body = simpledialog.askstring("Body (min 20 words)", "Enter full body:", parent=self)
        if not body: return
        try:
            add_news(title, body, self.current_user["user_id"])
        except ValueError as ve:
            tkmb.showerror("Validation", str(ve))
            return
        tkmb.showinfo("Created", "News created.")
        self.load_news()

    def open_news(self, news_id):
        n = get_news(news_id)
        if not n:
            tkmb.showerror("Not found", "News not found.")
            return
        
        win = ctk.CTkToplevel(self); win.title(n["title"]); center(win, 700, 420); win.configure(fg_color=THEME["BG"])
        ctk.CTkLabel(win, text=n["title"], font=("Segoe UI", 16, "bold"), text_color=THEME["ACCENT"]).pack(padx=12, pady=(12,0))
        ctk.CTkLabel(win, text=f"by {n['username']} • {n['created_at'].strftime('%Y-%m-%d %H:%M')}", text_color="#94a3b8").pack(anchor="w", padx=12)
        ctk.CTkLabel(win, text=n["body"], wraplength=660, justify="left", text_color=THEME["FG"]).pack(padx=12, pady=12)

    def edit_news(self, news_id):
        n = get_news(news_id)
        if not n:
            tkmb.showerror("Not found", "News not found.")
            return
        title = simpledialog.askstring("Title", "Edit title:", initialvalue=n["title"], parent=self)
        if title is None: return
        body = simpledialog.askstring("Body (min 20 words)", "Edit body:", initialvalue=n["body"], parent=self)
        if body is None: return
        try:
            update_news(news_id, title, body)
        except ValueError as ve:
            tkmb.showerror("Validation", str(ve))
            return
        tkmb.showinfo("Saved", "News updated.")
        self.load_news()

    def delete_news(self, news_id):
        if tkmb.askyesno("Confirm", "Delete this news?"):
            delete_news(news_id)
            tkmb.showinfo("Deleted", "News deleted.")
            self.load_news()

    def logout(self):
        self.destroy()
        self.login_window.deiconify()

    def on_search(self):
        q = self.search_var.get().strip()
        self.load_users(q)
        self.load_news(q)

    def on_close(self):
        self.login_window.destroy()
        self.destroy()
        sys.exit(0)


if __name__ == "__main__":
    login = LoginWindow()
    login.mainloop()
