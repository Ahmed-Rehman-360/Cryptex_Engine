import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import hashlib
import json
import ctypes
import win32con
import win32api
from file_protector_logger import FileProtectorLogger

# GUI Colors
bg_color = "#2d2d2d"
text_color = "#e0e0e0"
button_color = "#3a3a3a"
highlight_color = "#4a6fa5"
success_color = "#5cb85c"
danger_color = "#d9534f"

class FileProtectorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AESProtect")
        self.root.geometry("1000x650")
        self.root.config(bg=bg_color)
        self.root.resizable(True, True)
        
        self.db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "file_passwords.json")
        self.password_db = {}
        
        # Initialize logger
        self.logger = FileProtectorLogger()
        
        self.load_password_db()
        self.setup_ui()
        
    def load_password_db(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    self.password_db = json.load(f)
            except:
                self.password_db = {}
    
    def save_password_db(self):
        with open(self.db_path, "w") as f:
            json.dump(self.password_db, f)
    
    def setup_ui(self):
        main_frame = tk.Frame(self.root, bg=bg_color, padx=20, pady=20)
        main_frame.pack(expand=True, fill="both")

        # Header
        header_frame = tk.Frame(main_frame, bg=bg_color)
        header_frame.pack(pady=(0, 20))

        tk.Label(header_frame, text="Cryptex Engine", 
                font=("Segoe UI", 18, "bold"), fg=highlight_color, bg=bg_color).pack()

        # Password Frame
        password_frame = tk.Frame(main_frame, bg=bg_color)
        password_frame.pack(pady=(10, 5), fill="x")

        tk.Label(password_frame, text="Enter Password (exactly 2 characters):", 
                font=("Segoe UI", 12), fg=text_color, bg=bg_color).pack(anchor="w")

        self.password_entry = tk.Entry(password_frame, show="•", font=("Segoe UI", 12), 
                                    width=30, bd=2, relief="flat", highlightthickness=1,
                                    highlightbackground=button_color, highlightcolor=highlight_color)
        self.password_entry.pack(fill="x", pady=(5, 0))
        
        # File Frame
        file_frame = tk.Frame(main_frame, bg=bg_color)
        file_frame.pack(fill="x", pady=(20, 10))

        self.status_label = tk.Label(file_frame, text="No file selected", 
                                   font=("Segoe UI", 10), fg=danger_color, bg=bg_color)
        self.status_label.pack(anchor="w")

        self.file_size_label = tk.Label(file_frame, text="", 
                                      font=("Segoe UI", 9), fg=text_color, bg=bg_color)
        self.file_size_label.pack(anchor="w")

        # Buttons Frame
        button_frame = tk.Frame(main_frame, bg=bg_color)
        button_frame.pack(pady=20)

        button_style = {
            "font": ("Segoe UI", 11),
            "fg": text_color,
            "bd": 0,
            "padx": 15,
            "pady": 8,
            "activebackground": highlight_color,
            "activeforeground": text_color
        }

        upload_btn = tk.Button(button_frame, text="📁 Upload File", command=self.browse_file,
                              bg=button_color, **button_style)
        upload_btn.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        encrypt_btn = tk.Button(button_frame, text="🔒 Protect File", command=self.protect_file,
                               bg=highlight_color, **button_style)
        encrypt_btn.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        decrypt_btn = tk.Button(button_frame, text="🔓 Remove Protection", command=self.remove_protection,
                               bg=success_color, **button_style)
        decrypt_btn.grid(row=0, column=2, padx=10, pady=5, sticky="ew")

        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)

        # New Logging Buttons Frame
        log_button_frame = tk.Frame(main_frame, bg=bg_color)
        log_button_frame.pack(pady=10)

        log_btn_style = {
            "font": ("Segoe UI", 9),
            "fg": text_color,
            "bd": 0,
            "padx": 10,
            "pady": 5,
            "activebackground": highlight_color,
            "activeforeground": text_color
        }

        tk.Button(log_button_frame, text="📊 View Activity Log", command=self.view_activity_log,
                 bg="#6c757d", **log_btn_style).grid(row=0, column=0, padx=5)

        tk.Button(log_button_frame, text="📄 Generate PDF Report", command=self.generate_pdf_report,
                 bg="#6c757d", **log_btn_style).grid(row=0, column=1, padx=5)

        tk.Button(log_button_frame, text="📂 Open Log Folder", command=self.open_log_folder,
                 bg="#6c757d", **log_btn_style).grid(row=0, column=2, padx=5)

        # Footer
        footer_frame = tk.Frame(main_frame, bg=bg_color)
        footer_frame.pack(side="bottom", pady=(20, 0))

        tk.Button(footer_frame, text="📋 View Protected Files", command=self.view_protected_files,
                 font=("Segoe UI", 10), bg=button_color, fg=text_color, 
                 relief="flat", padx=10, pady=5, bd=0).pack()

        # File path variable
        self.file_path = ""
    
    def browse_file(self):
        filetypes = [
            ("Supported files", "*.pdf *.ppt *.pptx *.txt"),
            ("PDF files", "*.pdf"),
            ("PowerPoint files", "*.ppt *.pptx"),
            ("Text files", "*.txt"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.file_path = os.path.abspath(filename)
            self.status_label.config(text=f"Selected: {os.path.basename(filename)}", fg=text_color)
            
            # Update file size
            size = os.path.getsize(filename)
            if size < 1024:
                size_str = f"{size} bytes"
            elif size < 1024*1024:
                size_str = f"{size/1024:.1f} KB"
            else:
                size_str = f"{size/(1024*1024):.1f} MB"
            self.file_size_label.config(text=f"Size: {size_str}")
    
    def protect_file(self):
        if not self.file_path:
            messagebox.showerror("Error", "Please select a file first")
            return
            
        password = self.password_entry.get()
        
        # Validate password length - must be exactly 2 characters
        if len(password) != 2:
            # Log the validation error
            self.logger.log_password_validation_error(self.file_path, len(password))
            messagebox.showerror("Invalid Password", 
                "Password must be exactly 2 characters long.\n"
                f"Current length: {len(password)} characters")
            return
        
        if not password:
            messagebox.showerror("Error", "Please enter a password")
            return
        
        try:
            abs_filename = os.path.abspath(self.file_path)
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            # Store in database
            self.password_db[abs_filename] = password_hash
            self.save_password_db()
            
            # Hide the original file
            self.set_hidden_attribute(abs_filename, True)
            
            # Create launcher
            self.create_launcher(abs_filename)
            
            # Log the protection activity
            file_size = os.path.getsize(abs_filename)
            self.logger.log_protection_added(abs_filename, file_size)
            
            self.status_label.config(text="File protected successfully!", fg=success_color)
            messagebox.showinfo("Success", 
                f"File has been password protected.\n"
                f"Double-click the file to access it (password prompt will appear).\n"
                f"Activity has been logged.")
            
        except Exception as e:
            # Log the error
            self.logger.log_error("PROTECTION_FAILED", self.file_path, str(e))
            messagebox.showerror("Error", f"Failed to protect file: {str(e)}")
    
    def remove_protection(self):
        if not self.file_path:
            messagebox.showerror("Error", "Please select a file first")
            return
            
        password = self.password_entry.get()
        
        # Validate password length - must be exactly 2 characters
        if len(password) != 2:
            # Log the validation error
            self.logger.log_password_validation_error(self.file_path, len(password))
            messagebox.showerror("Invalid Password", 
                "Password must be exactly 2 characters long.\n"
                f"Current length: {len(password)} characters")
            return
        
        if not password:
            messagebox.showerror("Error", "Please enter the password")
            return
        
        try:
            abs_filename = os.path.abspath(self.file_path)
            input_hash = hashlib.sha256(password.encode()).hexdigest()
            
            stored_hash = self.password_db.get(abs_filename)
            
            if not stored_hash:
                messagebox.showerror("Error", "This file is not protected")
                return
                
            if input_hash != stored_hash:
                # Log failed attempt
                self.logger.log_access_attempt(abs_filename, success=False)
                messagebox.showerror("Error", "Incorrect password")
                return
            
            # Remove from database
            del self.password_db[abs_filename]
            self.save_password_db()
            
            # Unhide the file
            self.set_hidden_attribute(abs_filename, False)
            
            # Remove launcher
            launcher = self.get_launcher_name(abs_filename)
            if os.path.exists(launcher):
                os.remove(launcher)
            
            # Log the removal activity
            self.logger.log_protection_removed(abs_filename)
            
            self.status_label.config(text="Protection removed successfully!", fg=success_color)
            messagebox.showinfo("Success", "File protection has been removed.\nActivity has been logged.")
            
        except Exception as e:
            # Log the error
            self.logger.log_error("REMOVAL_FAILED", self.file_path, str(e))
            messagebox.showerror("Error", f"Failed to remove protection: {str(e)}")
    
    def set_hidden_attribute(self, path, hidden):
        """Set the hidden attribute of a file on Windows"""
        try:
            if os.name == 'nt':
                if hidden:
                    win32api.SetFileAttributes(path, win32con.FILE_ATTRIBUTE_HIDDEN)
                else:
                    win32api.SetFileAttributes(path, win32con.FILE_ATTRIBUTE_NORMAL)
        except:
            pass
    
    def create_launcher(self, original_filename):
        launcher_name = self.get_launcher_name(original_filename)
        
        script_content = f'''import os
import sys
import hashlib
import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import ctypes
import win32con
import win32api

MAX_ATTEMPTS = 3
ORIGINAL_FILE = r"{original_filename}"
DB_PATH = r"{self.db_path}"

def check_password(password):
    try:
        with open(DB_PATH, "r") as f:
            password_db = json.load(f)
        
        stored_hash = password_db.get(ORIGINAL_FILE)
        if not stored_hash:
            return False
            
        return hashlib.sha256(password.encode()).hexdigest() == stored_hash
    except:
        return False

def log_access_attempt(success, attempts):
    """Log access attempt to the main logger"""
    try:
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from file_protector_logger import FileProtectorLogger
        
        logger = FileProtectorLogger()
        logger.log_access_attempt(ORIGINAL_FILE, success, attempts)
    except:
        pass  # Fail silently if logging fails

def main():
    attempts = 0
    
    while attempts < MAX_ATTEMPTS:
        root = tk.Tk()
        root.withdraw()
        
        password = simpledialog.askstring("Password Required", 
            f"Enter password for {{os.path.basename(ORIGINAL_FILE)}}\\n"
            f"Attempt {{attempts + 1}} of {{MAX_ATTEMPTS}}:",
            show="*")
        
        if password is None:
            break
            
        attempts += 1
        
        if check_password(password):
            try:
                # Log successful access
                log_access_attempt(True, attempts)
                
                # Temporarily unhide the file
                if os.name == 'nt':
                    win32api.SetFileAttributes(ORIGINAL_FILE, win32con.FILE_ATTRIBUTE_NORMAL)
                
                # Open the file
                os.startfile(ORIGINAL_FILE)
                
                # Re-hide the file after 3 seconds
                if os.name == 'nt':
                    os.system(f'ping 127.0.0.1 -n 3 > nul & ' +
                             f'python -c "import win32con,win32api;' +
                             f'win32api.SetFileAttributes(r\\'{{ORIGINAL_FILE}}\\', win32con.FILE_ATTRIBUTE_HIDDEN)"')
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open file: {{str(e)}}")
            break
            
        if attempts >= MAX_ATTEMPTS:
            # Log failed attempts
            log_access_attempt(False, attempts)
            messagebox.showerror("Access Denied", 
                "Maximum attempts reached. The file will be permanently deleted.")
            try:
                os.remove(ORIGINAL_FILE)
                os.remove(sys.argv[0])
            except:
                pass
            break

if __name__ == "__main__":
    main()
'''
        
        with open(launcher_name, "w") as f:
            f.write(script_content)
        
        # On Windows, create a batch file with the original filename
        if os.name == 'nt':
            batch_file = original_filename + ".cmd"
            with open(batch_file, "w") as f:
                f.write(f'''@echo off
pythonw "{launcher_name}" %*
''')
            
            # Copy the original file's icon to the batch file
            try:
                ico_path = os.path.join(os.path.dirname(sys.executable), "DLLs", "py.ico")
                if os.path.exists(ico_path):
                    ctypes.windll.shell32.ShellExecuteW(
                        None, "runas", "cmd.exe", 
                        f'/c copy "{ico_path}" "{batch_file}.ico" && ' +
                        f'powershell -command "$sh=New-Object -ComObject WScript.Shell;' +
                        f'$s=$sh.CreateShortcut(\'{batch_file}.lnk\');' +
                        f'$s.TargetPath=\'{batch_file}\';' +
                        f'$s.IconLocation=\'{batch_file}.ico\';' +
                        f'$s.Save()"', 
                        None, 0)
            except:
                pass
    
    def get_launcher_name(self, filename):
        return filename + "_protector.py"
    
    def view_protected_files(self):
        if not self.password_db:
            messagebox.showinfo("Protected Files", "No files are currently protected.")
            return
        
        files_list = "\n".join([f"• {os.path.basename(path)}" for path in self.password_db.keys()])
        messagebox.showinfo("Protected Files", f"Protected Files:\n\n{files_list}")
    
    # New logging-related methods
    def view_activity_log(self):
        """Display recent activity log in a message box"""
        summary = self.logger.get_log_summary()
        messagebox.showinfo("Activity Log", summary)
    
    def generate_pdf_report(self):
        """Generate and open PDF report"""
        try:
            self.logger.generate_pdf_report()
            messagebox.showinfo("Success", "PDF report generated successfully!\nCheck the logs folder.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF report: {str(e)}")
    
    def open_log_folder(self):
        """Open the logs folder"""
        try:
            self.logger.open_log_folder()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open log folder: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FileProtectorApp(root)
    root.mainloop()
