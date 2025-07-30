import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import os
import tkinter as tk  # Needed for tk.END

from app.file_parser import read_recipient_data
from app.logger import log_result
from app.email_sender import send_bulk_emails

# ------------------ GLOBAL SENDER CREDENTIALS ------------------ #
sender_email, sender_password = '', ''
# ------------------ GUI CONFIG ------------------ #
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class LoginPage(ctk.CTkFrame):
    def __init__(self, master, login_success_callback):
        super().__init__(master)
        self.master = master
        self.login_success_callback = login_success_callback

        logo_path = os.path.join("assets", "images", "logo.png")
        if os.path.exists(logo_path):
            logo_img = Image.open(logo_path).resize((150, 150))
            logo = ctk.CTkLabel(self, image=ctk.CTkImage(light_image=logo_img, size=(150, 150)), text="")
            logo.pack(pady=(40, 20))

        self.email_entry = ctk.CTkEntry(self, placeholder_text="Sender Email", width=250)
        self.email_entry.pack(pady=10)

        self.app_pass_entry = ctk.CTkEntry(self, placeholder_text="App Password", show="*", width=250)
        self.app_pass_entry.pack(pady=10)

        login_btn = ctk.CTkButton(self, text="Login", command=self.check_login, width=200)
        login_btn.pack(pady=20)

    def check_login(self):
        global sender_email, sender_password
        email = self.email_entry.get()
        password = self.app_pass_entry.get()
        if not email and password:
            
            messagebox.showerror("Login Failed", "Please enter both email and app password.")

        # Check if file exists
        if not os.path.exists("admins.txt"):
            messagebox.showerror("Error", "Admin file 'admins.txt' not found.")
            return

        # Read file and check credentials
        with open("admins.txt", "r") as f:
            for line in f:
                stored_email, stored_pass = map(str.strip, line.strip().split(","))
                if stored_email == email and stored_pass == password:
                    sender_email = email
                    sender_password = password
                    messagebox.showinfo("Login Successful", "Welcome!")
                    self.login_success_callback()
                    return

        # If no match found
        messagebox.showerror("Login Failed", "Provide correct credentials.")
        self.clear_entries()
    
    
    def clear_entries(self):
        self.email_entry.delete(0, tk.END)
        self.app_pass_entry.delete(0, tk.END)


class EmailSenderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.csv_path = None
        self.logged_in = False

        self.common_attachment_path = ctk.StringVar()
        self.use_individual_attachments = ctk.BooleanVar()

        self.title("Automated Email Sender")
        self.geometry("1000x650")
        self.resizable(False, False)

        self.sidebar_frame = ctk.CTkFrame(self, width=100, corner_radius=0, fg_color="#1f233e")
        self.sidebar_frame.pack(side="left", fill="y")

        profile_path = os.path.join("assets", "images", "profile.png")
        if os.path.exists(profile_path):
            profile_img = Image.open(profile_path).resize((70, 70))
            profile_label = ctk.CTkLabel(self.sidebar_frame, image=ctk.CTkImage(light_image=profile_img, size=(70, 70)), text="")
            profile_label.pack(pady=25)

        buttons = [
            ("Dashboard", "dashboard.png", self.show_dashboard),
            ("Upload", "upload.png", self.show_upload),
            ("Logs", "log.png", self.show_logs),
            ("Settings", "settings.png", self.show_settings),
            ("Logout", "logout.png", self.logout),
        ]

        self.sidebar_buttons = []
        for text, icon_file, command in buttons:
            icon = self.load_icon(icon_file)
            btn = ctk.CTkButton(self.sidebar_frame, text=text, image=icon, compound="left",
                                anchor="w", width=120, height=40, command=lambda cb=command: self.slide_to(cb),
                                fg_color="#2c2f4d", hover_color="#3a3f63")
            btn.pack(pady=8, padx=10, anchor="w")
            self.sidebar_buttons.append(btn)

        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.pack(expand=True, fill="both", padx=20, pady=20)

        self.frames = {}
        self.create_pages()
        self.show_login()

    def load_icon(self, name):
        path = os.path.join("assets", "icons", name)
        return ctk.CTkImage(Image.open(path), size=(24, 24)) if os.path.exists(path) else None

    def create_pages(self):
        # Dashboard
        dashboard = ctk.CTkFrame(self.main_content)
        banner_path = os.path.join("assets", "images", "banner.png")
        if os.path.exists(banner_path):
            banner_img = Image.open(banner_path).resize((500, 200))
            banner = ctk.CTkLabel(dashboard, image=ctk.CTkImage(light_image=banner_img, size=(500, 200)), text="")
            banner.pack(pady=20)
        welcome = ctk.CTkLabel(dashboard, text="Welcome to Email Sender Dashboard", font=("Arial", 22, "bold"))
        welcome.pack(pady=10)
        self.frames["dashboard"] = dashboard

        # Upload
        upload = ctk.CTkFrame(self.main_content)
        self.subject_entry = ctk.CTkEntry(upload, placeholder_text="Subject", width=400)
        self.subject_entry.pack(pady=10)

        self.body_text = ctk.CTkTextbox(upload, height=150, width=400)
        self.body_text.insert("1.0", "Hi {name},\nThis is a sample email.")
        self.body_text.pack(pady=10)

        # Common file upload button and checkbox
        def upload_common_file():
            path = filedialog.askopenfilename(filetypes=[("Files", "*.*")])
            if path:
                self.common_attachment_path.set(path)
                common_label.configure(text=f"Attached: {os.path.basename(path)}")

        common_label = ctk.CTkLabel(upload, text="No common attachment selected")
        common_label.pack()

        ctk.CTkButton(upload, text="Upload Common File", command=upload_common_file).pack(pady=5)

        ctk.CTkCheckBox(upload, text="Use Individual Attachments", variable=self.use_individual_attachments).pack(pady=5)

        self.file_label = ctk.CTkLabel(upload, text="No file chosen")
        self.file_label.pack()

        ctk.CTkButton(upload, text="Upload CSV", command=self.upload_csv).pack(pady=5)
        ctk.CTkButton(upload, text="Send Emails", command=self.send_emails).pack(pady=10)
        self.frames["upload"] = upload

        # Logs
        logs = ctk.CTkFrame(self.main_content)
        self.log_text = ctk.CTkTextbox(logs, height=300, width=700)
        self.log_text.insert("1.0", "Logs will be shown here...\n")
        self.log_text.pack(pady=20)
        self.frames["logs"] = logs

        # Settings
        settings = ctk.CTkFrame(self.main_content)
        ctk.CTkLabel(settings, text="Choose Theme").pack(pady=10)
        theme_switch = ctk.CTkSegmentedButton(settings, values=["Light", "Dark"], command=self.switch_theme)
        theme_switch.set("System")
        theme_switch.pack(pady=5)
        self.frames["settings"] = settings

    def switch_theme(self, mode):
        ctk.set_appearance_mode(mode)

    def clear_main(self):
        for widget in self.main_content.winfo_children():
            widget.pack_forget()

    def show_frame(self, frame_name):
        if not self.logged_in and frame_name != "dashboard":
            messagebox.showwarning("Access Denied", "Please login to access this section.")
            return
        self.clear_main()
        self.frames[frame_name].pack(fill="both", expand=True)
        if frame_name == "logs":
            self.load_logs()

    def slide_to(self, callback):
        self.main_content.after(100, callback)

    def show_dashboard(self):
        self.show_frame("dashboard")

    def show_upload(self):
        self.show_frame("upload")

    def show_logs(self):
        self.show_frame("logs")

    def show_settings(self):
        self.show_frame("settings")

    def show_login(self):
        self.clear_main()
        login = LoginPage(self.main_content, self.login_success)
        login.pack(expand=True, fill="both")

    def login_success(self):
        self.logged_in = True
        self.show_dashboard()

    def logout(self):
        global sender_email, sender_password
        sender_email = ""
        sender_password = ""
        self.logged_in = False
        self.show_login()
        if isinstance(self.main_content.winfo_children()[0], LoginPage):
            self.main_content.winfo_children()[0].clear_entries()
        messagebox.showinfo("Logged Out", "You have been logged out successfully.")

    def upload_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if path:
            self.csv_path = path
            self.file_label.configure(text=os.path.basename(path))

    def send_emails(self):
        global sender_email, sender_password
        if not self.csv_path:
            messagebox.showerror("Error", "Please upload a CSV file.")
            return

        subject = self.subject_entry.get().strip()
        body = self.body_text.get("1.0", tk.END).strip()

        if not subject or not body:
            messagebox.showerror("Error", "Subject and Body cannot be empty.")
            return

        recipients = read_recipient_data(self.csv_path)
        results = send_bulk_emails(
            subject,
            body,
            recipients,
            sender_email,
            sender_password,
            common_attachment_path=self.common_attachment_path.get() or None,
            use_individual_attachments=self.use_individual_attachments.get()
        )

        os.makedirs("logs", exist_ok=True)
        with open("logs/email_log.txt", "a") as f:
            for result in results:
                if isinstance(result, dict):
                    log_result(*result)
                    f.write(f"{result.get('email', 'unknown')}: {result.get('status', 'Failed')}\n")
                else:
                    f.write(result + "\n")

        self.load_logs()
        messagebox.showinfo("Done", "Emails sent! Check logs/email_log.txt for results.")

    def load_logs(self):
        try:
            with open("logs/email_log.txt", "r") as f:
                content = f.read()
                self.log_text.delete("1.0", tk.END)
                self.log_text.insert("1.0", content)
        except FileNotFoundError:
            self.log_text.delete("1.0", tk.END)
            self.log_text.insert("1.0", "No logs found.")
    
    


def launch_gui():
    app = EmailSenderApp()
    app.mainloop()

if __name__ == "__main__":
    launch_gui()
