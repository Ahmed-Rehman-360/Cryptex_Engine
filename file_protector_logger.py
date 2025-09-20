import os
import json
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

class FileProtectorLogger:
    def __init__(self, log_dir=None):
        if log_dir is None:
            log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
        
        self.log_dir = log_dir
        self.ensure_log_directory()
        
        # Log file paths
        self.txt_log_path = os.path.join(self.log_dir, "file_protection_log.txt")
        self.json_log_path = os.path.join(self.log_dir, "file_protection_log.json")
        self.pdf_log_path = os.path.join(self.log_dir, "file_protection_log.pdf")
        
        # Initialize log files if they don't exist
        self.initialize_logs()
    
    def ensure_log_directory(self):
        """Create logs directory if it doesn't exist"""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
    
    def initialize_logs(self):
        """Initialize log files if they don't exist"""
        # Initialize JSON log
        if not os.path.exists(self.json_log_path):
            with open(self.json_log_path, 'w') as f:
                json.dump([], f)
        
        # Initialize TXT log
        if not os.path.exists(self.txt_log_path):
            with open(self.txt_log_path, 'w') as f:
                f.write("=== File Protection Activity Log ===\n")
                f.write(f"Log created: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
    
    def log_protection_added(self, file_path, file_size=None):
        """Log when a file is password protected"""
        timestamp = datetime.datetime.now()
        
        log_entry = {
            "timestamp": timestamp.isoformat(),
            "action": "PROTECTION_ADDED",
            "file_path": file_path,
            "file_name": os.path.basename(file_path),
            "file_size": file_size or self._get_file_size(file_path),
            "status": "SUCCESS"
        }
        
        self._write_to_logs(log_entry, timestamp)
    
    def log_protection_removed(self, file_path):
        """Log when file protection is removed"""
        timestamp = datetime.datetime.now()
        
        log_entry = {
            "timestamp": timestamp.isoformat(),
            "action": "PROTECTION_REMOVED",
            "file_path": file_path,
            "file_name": os.path.basename(file_path),
            "file_size": self._get_file_size(file_path),
            "status": "SUCCESS"
        }
        
        self._write_to_logs(log_entry, timestamp)
    
    def log_access_attempt(self, file_path, success=True, attempts=1):
        """Log file access attempts"""
        timestamp = datetime.datetime.now()
        
        log_entry = {
            "timestamp": timestamp.isoformat(),
            "action": "ACCESS_ATTEMPT",
            "file_path": file_path,
            "file_name": os.path.basename(file_path),
            "attempts": attempts,
            "status": "SUCCESS" if success else "FAILED"
        }
        
        self._write_to_logs(log_entry, timestamp)
    
    def log_error(self, action, file_path, error_message):
        """Log errors that occur during operations"""
        timestamp = datetime.datetime.now()
        
        log_entry = {
            "timestamp": timestamp.isoformat(),
            "action": action,
            "file_path": file_path,
            "file_name": os.path.basename(file_path) if file_path else "N/A",
            "error": error_message,
            "status": "ERROR"
        }
        
        self._write_to_logs(log_entry, timestamp)
    
    def log_password_validation_error(self, file_path, password_length):
        """Log password validation errors"""
        timestamp = datetime.datetime.now()
        
        log_entry = {
            "timestamp": timestamp.isoformat(),
            "action": "PASSWORD_VALIDATION_FAILED",
            "file_path": file_path,
            "file_name": os.path.basename(file_path) if file_path else "N/A",
            "password_length": password_length,
            "required_length": 2,
            "status": "VALIDATION_ERROR"
        }
        
        self._write_to_logs(log_entry, timestamp)
    
    def _write_to_logs(self, log_entry, timestamp):
        """Write log entry to all log formats"""
        # Write to JSON log
        self._write_json_log(log_entry)
        
        # Write to TXT log
        self._write_txt_log(log_entry, timestamp)
        
        # Update PDF log (done periodically for efficiency)
        self._schedule_pdf_update()
    
    def _write_json_log(self, log_entry):
        """Append entry to JSON log file"""
        try:
            # Read existing logs
            with open(self.json_log_path, 'r') as f:
                logs = json.load(f)
            
            # Append new entry
            logs.append(log_entry)
            
            # Keep only last 1000 entries for efficiency
            if len(logs) > 1000:
                logs = logs[-1000:]
            
            # Write back to file
            with open(self.json_log_path, 'w') as f:
                json.dump(logs, f, indent=2)
        except Exception as e:
            print(f"Error writing to JSON log: {e}")
    
    def _write_txt_log(self, log_entry, timestamp):
        """Append entry to text log file"""
        try:
            with open(self.txt_log_path, 'a', encoding='utf-8') as f:
                f.write(f"[{timestamp.strftime('%Y-%m-%d %H:%M:%S')}] ")
                f.write(f"{log_entry['action']} - {log_entry['file_name']}\n")
                
                if log_entry.get('file_size'):
                    f.write(f"  Size: {self._format_file_size(log_entry['file_size'])}\n")
                
                if log_entry.get('attempts'):
                    f.write(f"  Attempts: {log_entry['attempts']}\n")
                
                if log_entry.get('error'):
                    f.write(f"  Error: {log_entry['error']}\n")
                
                f.write(f"  Status: {log_entry['status']}\n")
                f.write(f"  Path: {log_entry['file_path']}\n")
                f.write("-" * 50 + "\n\n")
        except Exception as e:
            print(f"Error writing to TXT log: {e}")
    
    def _schedule_pdf_update(self):
        """Schedule PDF update (called after every 10 entries for efficiency)"""
        try:
            with open(self.json_log_path, 'r') as f:
                logs = json.load(f)
            
            # Update PDF every 10 entries or if it doesn't exist
            if len(logs) % 10 == 0 or not os.path.exists(self.pdf_log_path):
                self.generate_pdf_report()
        except:
            pass
    
    def generate_pdf_report(self):
        """Generate comprehensive PDF report of all activities"""
        try:
            # Read logs from JSON
            with open(self.json_log_path, 'r') as f:
                logs = json.load(f)
            
            if not logs:
                return
            
            # Create PDF document
            doc = SimpleDocTemplate(self.pdf_log_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            story.append(Paragraph("File Protection Activity Report", title_style))
            story.append(Spacer(1, 12))
            
            # Summary statistics
            summary = self._generate_summary_stats(logs)
            story.append(Paragraph("Summary Statistics", styles['Heading2']))
            story.append(Spacer(1, 6))
            
            for key, value in summary.items():
                story.append(Paragraph(f"<b>{key}:</b> {value}", styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Recent activities
            story.append(Paragraph("Recent Activities", styles['Heading2']))
            story.append(Spacer(1, 6))
            
            # Show last 50 entries
            recent_logs = logs[-50:] if len(logs) > 50 else logs
            
            for log_entry in reversed(recent_logs):  # Most recent first
                timestamp = datetime.datetime.fromisoformat(log_entry['timestamp'])
                
                # Format entry
                entry_text = f"<b>{timestamp.strftime('%Y-%m-%d %H:%M:%S')}</b> - "
                entry_text += f"{log_entry['action'].replace('_', ' ').title()}<br/>"
                entry_text += f"File: {log_entry['file_name']}<br/>"
                entry_text += f"Status: {log_entry['status']}"
                
                if log_entry.get('file_size'):
                    entry_text += f"<br/>Size: {self._format_file_size(log_entry['file_size'])}"
                
                if log_entry.get('error'):
                    entry_text += f"<br/>Error: {log_entry['error']}"
                
                story.append(Paragraph(entry_text, styles['Normal']))
                story.append(Spacer(1, 10))
            
            # Build PDF
            doc.build(story)
            
        except Exception as e:
            print(f"Error generating PDF report: {e}")
    
    def _generate_summary_stats(self, logs):
        """Generate summary statistics from logs"""
        stats = {
            "Total Activities": len(logs),
            "Files Protected": len([l for l in logs if l['action'] == 'PROTECTION_ADDED']),
            "Protections Removed": len([l for l in logs if l['action'] == 'PROTECTION_REMOVED']),
            "Access Attempts": len([l for l in logs if l['action'] == 'ACCESS_ATTEMPT']),
            "Failed Attempts": len([l for l in logs if l['action'] == 'ACCESS_ATTEMPT' and l['status'] == 'FAILED']),
            "Errors": len([l for l in logs if l['status'] == 'ERROR'])
        }
        
        if logs:
            first_log = datetime.datetime.fromisoformat(logs[0]['timestamp'])
            last_log = datetime.datetime.fromisoformat(logs[-1]['timestamp'])
            stats["First Activity"] = first_log.strftime('%Y-%m-%d %H:%M:%S')
            stats["Last Activity"] = last_log.strftime('%Y-%m-%d %H:%M:%S')
        
        return stats
    
    def _get_file_size(self, file_path):
        """Get file size safely"""
        try:
            return os.path.getsize(file_path)
        except:
            return 0
    
    def _format_file_size(self, size):
        """Format file size in human readable format"""
        if size < 1024:
            return f"{size} bytes"
        elif size < 1024*1024:
            return f"{size/1024:.1f} KB"
        else:
            return f"{size/(1024*1024):.1f} MB"
    
    def get_log_summary(self):
        """Get a summary of recent activities for display in GUI"""
        try:
            with open(self.json_log_path, 'r') as f:
                logs = json.load(f)
            
            if not logs:
                return "No activities logged yet."
            
            recent = logs[-5:]  # Last 5 activities
            summary = "Recent Activities:\n\n"
            
            for log_entry in reversed(recent):
                timestamp = datetime.datetime.fromisoformat(log_entry['timestamp'])
                summary += f"• {timestamp.strftime('%m/%d %H:%M')} - "
                summary += f"{log_entry['action'].replace('_', ' ').title()}\n"
                summary += f"  {log_entry['file_name']} ({log_entry['status']})\n\n"
            
            return summary
            
        except Exception as e:
            return f"Error reading logs: {e}"
    
    def open_log_folder(self):
        """Open the logs folder in file explorer"""
        try:
            if os.name == 'nt':  # Windows
                os.startfile(self.log_dir)
            else:  # macOS/Linux
                os.system(f'open "{self.log_dir}"')
        except Exception as e:
            print(f"Error opening log folder: {e}")
