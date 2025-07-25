import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from app.file_parser import read_recipient_data
from app.email_sender import send_bulk_emails

# Global sender credentials
sender_email = "v7893500713@gmail.com"
sender_password = "szln sgjm sweq sapg"




def launch_gui():
    show_login_window()

def show_login_window():
    login_root = tk.Tk()
    login_root.title("Login to Email Sender")

    tk.Label(login_root, text="Sender Email:").grid(row=0, column=0, padx=10, pady=5)
    email_entry = tk.Entry(login_root, width=40)
    email_entry.grid(row=0, column=1, padx=10, pady=5)

    tk.Label(login_root, text="Password:").grid(row=1, column=0, padx=10, pady=5)
    password_entry = tk.Entry(login_root, width=40, show="*")
    password_entry.grid(row=1, column=1, padx=10, pady=5)

    def login():
        global sender_email, sender_password
        sender_email = email_entry.get().strip()
        sender_password = password_entry.get().strip()
        if not sender_email or not sender_password:
            messagebox.showerror("Error", "Please enter both email and password.")
            return
        login_root.destroy()
        show_main_window()

    tk.Button(login_root, text="Login", command=login).grid(row=2, column=0, columnspan=2, pady=10)
    login_root.mainloop()

def show_main_window():
    root = tk.Tk()
    root.title("Automated Email Sender")
    common_attachment_path = tk.StringVar()
    use_individual_attachments = tk.BooleanVar()

    tk.Label(root, text="Subject:").grid(row=0, column=0, sticky="w")
    subject_entry = tk.Entry(root, width=50)
    subject_entry.grid(row=0, column=1, padx=10, pady=5)

    tk.Label(root, text="Email Body (use {name}):").grid(row=1, column=0, columnspan=2, sticky="w")
    body_text = scrolledtext.ScrolledText(root, width=60, height=10)
    body_text.grid(row=2, column=0, columnspan=2, padx=10, pady=5)

    file_path = tk.StringVar()
    tk.Button(root, text="Upload CSV", command=lambda: upload_file(file_path)).grid(row=3, column=0, pady=5)
    path_label = tk.Label(root, textvariable=file_path, wraplength=400)
    path_label.grid(row=3, column=1, sticky="w")

    # Common Attachment Upload
    tk.Button(root, text="Attach File for All", command=lambda: select_common_file(common_attachment_path)).grid(row=4, column=0, pady=5)
    tk.Label(root, textvariable=common_attachment_path, wraplength=400).grid(row=4, column=1, sticky="w")

    # Checkbox for individual attachments
    tk.Checkbutton(root, text="Use individual attachments from CSV", variable=use_individual_attachments).grid(row=5, column=0, columnspan=2)

    def send_emails():
        if not file_path.get():
            messagebox.showerror("Error", "Please upload a CSV file.")
            return

        subject = subject_entry.get().strip()
        body = body_text.get("1.0", tk.END).strip()

        if not subject or not body:
            messagebox.showerror("Error", "Subject and Body cannot be empty.")
            return

        recipients = read_recipient_data(file_path.get())
        send_bulk_emails(subject, body, recipients, sender_email, sender_password,common_attachment_path=common_attachment_path.get() or None,
    use_individual_attachments=use_individual_attachments.get())
        messagebox.showinfo("Done", "Emails sent! Check logs/email_log.txt for results.")

    tk.Button(root, text="Send Emails", command=send_emails).grid(row=4, column=0, columnspan=2, pady=10)
    root.mainloop()

def upload_file(file_path_var):
    path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if path:
        file_path_var.set(path)

def select_common_file(path_var):
    path = filedialog.askopenfilename()
    if path:
        path_var.set(path)
