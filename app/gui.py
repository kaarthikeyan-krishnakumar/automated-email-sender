import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os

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

        self.username_entry = ctk.CTkEntry(self, placeholder_text="Username", width=250)
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=250)
        self.password_entry.pack(pady=10)

        login_btn = ctk.CTkButton(self, text="Login", command=self.check_login, width=200)
        login_btn.pack(pady=20)

    def check_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        if username == "admin" and password == "admin":
            self.login_success_callback()
        else:
            messagebox.showerror("Login Failed", "Invalid credentials")

class EmailSenderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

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
            banner = ctk.CTkLabel(dashboard, image=ctk.CTkImage(light_image=banner_img, size=(500, 200)), text="")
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
        self.clear_main()
        self.frames[frame_name].pack(fill="both", expand=True)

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
        login = LoginPage(self.main_content, self.show_dashboard)
        login.pack(expand=True, fill="both")

    def upload_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if file_path:
            self.file_label.configure(text=file_path)

    def send_emails(self):
        subject = self.subject_entry.get()
        body = self.body_text.get("1.0", "end-1c")
        file = self.file_label.cget("text")
        if file.endswith(".csv"):
            messagebox.showinfo("Sending", f"Sending emails to recipients in:\n{file}")
            self.log_text.insert("end", f"Sent emails with subject: {subject}\n")
        else:
            messagebox.showerror("Error", "Please upload a valid CSV file.")

def launch_gui():
    app = EmailSenderApp()
    app.mainloop()

if __name__ == "__main__":
    launch_gui()
