import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import csv
import smtplib
from email.message import EmailMessage
import tkinter as tk  # Needed for .END in Textbox

from app.file_parser import read_recipient_data
from app.email_template import render_template
from app.logger import log_result
from app.email_sender import send_bulk_emails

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
        email = self.email_entry.get()
        password = self.app_pass_entry.get()

        if not email or not password:
            messagebox.showerror("Login Failed", "Please enter both email and app password.")
            return

        if self._validate_smtp_credentials(email, password):
            self.login_success_callback(email, password)
        else:
            messagebox.showerror("Login Failed", "Invalid email or app password.")

    def _validate_smtp_credentials(self, email, app_password):
        import smtplib
        try:
            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(email, app_password)
            return True
        except Exception as e:
            print("SMTP validation error:", e)
            return False

class EmailSenderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.sender_email = ""
        self.sender_pass = ""
        self.recipients = []
        self.csv_path = None
        self.attachment_path = None
        self.logged_in = False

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

        self.sidebar_buttons = []
        buttons_data = [
            ("Dashboard", "dashboard.png", self.show_dashboard),
            ("Upload", "upload.png", self.show_upload),
            ("Logs", "log.png", self.show_logs),
            ("Settings", "settings.png", self.show_settings),
            ("Logout", "logout.png", self.logout),
        ]

        for name, icon, callback in buttons_data:
            icon_img = self.load_icon(icon)
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=name,
                image=icon_img,
                compound="left",
                anchor="w",
                width=120,
                height=40,
                command=lambda cb=callback: self.slide_to(cb),
                fg_color="#2c2f4d",
                hover_color="#3a3f63"
            )
            btn.pack(pady=8, padx=10, anchor="w")
            self.sidebar_buttons.append(btn)

        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.pack(expand=True, fill="both", padx=20, pady=20)

        self.frames = {}
        self.create_pages()
        self.show_login()

    def load_icon(self, name):
        path = os.path.join("assets", "icons", name)
        if os.path.exists(path):
            return ctk.CTkImage(Image.open(path), size=(24, 24))
        return None

    def create_pages(self):
        dashboard = ctk.CTkFrame(self.main_content)
        banner_path = os.path.join("assets", "images", "banner.png")
        if os.path.exists(banner_path):
            banner_img = Image.open(banner_path).resize((500, 200))
            banner = ctk.CTkLabel(dashboard, image=ctk.CTkImage(light_image=banner_img, size=(750, 180)), text="")
            banner.pack(pady=20)
        label = ctk.CTkLabel(dashboard, text="Welcome to Email Sender Dashboard", font=("Arial", 22, "bold"))
        label.pack(pady=10)
        self.frames["dashboard"] = dashboard

        upload = ctk.CTkFrame(self.main_content)
        self.subject_entry = ctk.CTkEntry(upload, placeholder_text="Subject", width=400)
        self.subject_entry.pack(pady=10)

        self.body_text = ctk.CTkTextbox(upload, height=150, width=400, wrap="word")
        self.body_text.insert("1.0", "Hi {name},\nThis is a sample email.")
        self.body_text.pack(pady=10)

        self.file_label = ctk.CTkLabel(upload, text="No file chosen")
        self.file_label.pack()

        choose_btn = ctk.CTkButton(upload, text="Upload CSV", command=self.upload_csv)
        choose_btn.pack(pady=5)

        self.attachment_label = ctk.CTkLabel(upload, text="No attachment selected", text_color="gray")
        self.attachment_label.pack()

        attach_btn = ctk.CTkButton(upload, text="Attach File", command=self.browse_attachment)
        attach_btn.pack(pady=5)


        send_btn = ctk.CTkButton(upload, text="Send Emails", command=self.send_emails)
        send_btn.pack(pady=10)
        self.frames["upload"] = upload

        logs = ctk.CTkFrame(self.main_content)
        self.log_text = ctk.CTkTextbox(logs, height=300, width=700)
        self.log_text.insert("1.0", "Logs will be shown here...\n")
        self.log_text.pack(pady=20)
        self.frames["logs"] = logs

        settings = ctk.CTkFrame(self.main_content)
        theme_label = ctk.CTkLabel(settings, text="Choose Theme")
        theme_label.pack(pady=10)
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
        self.main_content.after(100, lambda: callback())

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

    def login_success(self, email, password):
        self.sender_email = email
        self.sender_pass = password
        self.logged_in = True
        self.show_dashboard()

    def logout(self):
        self.sender_email = ""
        self.sender_pass = ""
        self.logged_in = False
        self.show_login()
        messagebox.showinfo("Logged Out", "You have been logged out successfully.")

    def upload_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if path:
            self.csv_path = path
            self.file_label.configure(text=os.path.basename(path))

    def browse_attachment(self):
        file_path = filedialog.askopenfilename(title="Select a file to attach")
        if file_path:
            self.attachment_path = file_path
            messagebox.showinfo("Attachment Selected", f"File selected:\n{file_path}")
        else:
            self.attachment_path = None

    def send_emails(self):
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
            subject=subject,
            body=body,
            recipients=self.recipient_data,
            sender_email=self.logged_in_email,
            sender_password=self.logged_in_password,
            common_attachment_path=self.attachment_path,  
            use_individual_attachments=False              
        )


        log_path = os.path.join("logs", "email_log.txt")
        os.makedirs(os.path.dirname(log_path), exist_ok=True)

        with open(log_path, "a") as f:
            for result in results:
                if isinstance(result, str):
                    f.write(result + "\n")
                elif isinstance(result, dict):
                    log_result(result)
                    f.write(f"{result.get('email', 'unknown')}: {result.get('status', 'Failed')}\n")

        self.load_logs()
        messagebox.showinfo("Done", "Emails sent! Check logs/email_log.txt for results.")

    def load_logs(self):
        log_path = os.path.join("logs", "email_log.txt")
        try:
            with open(log_path, "r") as f:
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
