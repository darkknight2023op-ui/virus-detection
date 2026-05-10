import tkinter as tk
from tkinter import ttk
import threading
import time
import random
import os
import platform
import psutil  # pip install psutil (real CPU/RAM)
from datetime import datetime
import ctypes
import sys

try:
    import winsound
    WINDOWS_AUDIO = True
except:
    WINDOWS_AUDIO = False

class SecurityCenterAlert:
    def __init__(self):
        # Fake admin elevation
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        
        self.root = tk.Tk()
        self.root.title("Windows Security Center")
        self.root.geometry("1100x800")
        self.root.configure(bg='#0c0f13')
        self.root.attributes('-topmost', True)
        self.root.resizable(False, False)
        
        self.threats = []
        self.critical_alert_shown = False
        self.setup_enterprise_ui()
        
        # Auto-trigger
        self.root.after(800, self.trigger_critical_scan)
    
    def enterprise_beep(self, pattern):
        if platform.system() == "Windows" and WINDOWS_AUDIO:
            for freq, duration in pattern:
                winsound.Beep(freq, duration)
    
    def setup_enterprise_ui(self):
        # Top security bar
        security_bar = tk.Frame(self.root, bg='#1f2937', height=50)
        security_bar.pack(fill='x', pady=(0,2))
        security_bar.pack_propagate(False)
        
        tk.Label(security_bar, text="🔒 WINDOWS SECURITY CENTER", 
                font=("Segoe UI", 14, "bold"), fg="#f8fafc", bg='#1f2937').pack(side='left', padx=20, pady=12)
        
        self.security_status = tk.Label(security_bar, text="STATUS: COMPROMISED", 
                                      font=("Segoe UI", 12, "bold"), fg="#ef4444", bg='#1f2937')
        self.security_status.pack(side='right', padx=20, pady=12)
        
        # Main dashboard
        dashboard = tk.Frame(self.root, bg='#0c0f13')
        dashboard.pack(fill='both', expand=True, padx=25, pady=15)
        
        # Left: Threat metrics
        metrics_panel = tk.Frame(dashboard, bg='#111827', relief="solid", bd=1)
        metrics_panel.pack(side='left', fill='y', padx=(0,25), pady=(0,15))
        
        # Metrics header
        metrics_header = tk.Frame(metrics_panel, bg='#dc2626', height=50)
        metrics_header.pack(fill='x')
        metrics_header.pack_propagate(False)
        tk.Label(metrics_header, text="THREAT METRICS", font=("Segoe UI", 12, "bold"), 
                fg="white", bg='#dc2626').pack(pady=15)
        
        # Real-time metrics
        metrics_content = tk.Frame(metrics_panel, bg='#111827')
        metrics_content.pack(fill='both', expand=True, padx=25, pady=20)
        
        # Threat severity
        tk.Label(metrics_content, text="Threat Severity", font=("Segoe UI", 10, "bold"), 
                fg="#9ca3af", bg='#111827').pack(anchor='w')
        self.severity_score = tk.Label(metrics_content, text="0/100", font=("Segoe UI", 18, "bold"), 
                                     fg="#dc2626", bg='#111827')
        self.severity_score.pack(anchor='w', pady=(0,15))
        
        # Infection vectors
        tk.Label(metrics_content, text="Infection Vectors", font=("Segoe UI", 10, "bold"), 
                fg="#9ca3af", bg='#111827').pack(anchor='w')
        self.vectors_count = tk.Label(metrics_content, text="0", font=("Segoe UI", 16, "bold"), 
                                    fg="#f59e0b", bg='#111827')
        self.vectors_count.pack(anchor='w', pady=(0,15))
        
        # System impact
        tk.Label(metrics_content, text="System Impact", font=("Segoe UI", 10, "bold"), 
                fg="#9ca3af", bg='#111827').pack(anchor='w')
        self.impact_gauge = ttk.Progressbar(metrics_content, length=150, mode='determinate', maximum=100)
        self.impact_gauge.pack(anchor='w', pady=(0,20))
        
        # Live system stats
        stats_frame = tk.LabelFrame(metrics_content, text="LIVE SYSTEM", font=("Segoe UI", 9, "bold"), 
                                  fg="#6b7280", bg='#111827', relief="solid", bd=1)
        stats_frame.pack(fill='x', pady=(0,15))
        
        self.cpu_usage = tk.Label(stats_frame, text="CPU: 0%", font=("Consolas", 10), 
                                fg="#10b981", bg='#111827')
        self.cpu_usage.pack(anchor='w', padx=10, pady=5)
        
        self.ram_usage = tk.Label(stats_frame, text="RAM: 0%", font=("Consolas", 10), 
                                fg="#10b981", bg='#111827')
        self.ram_usage.pack(anchor='w', padx=10, pady=2)
        
        # Right: Command center
        cmd_panel = tk.Frame(dashboard, bg='#111827', relief="solid", bd=1)
        cmd_panel.pack(side='right', fill='both', expand=True)
        
        # Command header
        cmd_header = tk.Frame(cmd_panel, bg='#1f2937', height=45)
        cmd_header.pack(fill='x')
        cmd_header.pack_propagate(False)
        tk.Label(cmd_header, text="REALTIME THREAT FEED", font=("Segoe UI", 12, "bold"), 
                fg="white", bg='#1f2937').pack(pady=12)
        
        # Progress + status
        status_row = tk.Frame(cmd_panel, bg='#111827')
        status_row.pack(fill='x', padx=20, pady=15)
        
        self.progress_var = tk.DoubleVar()
        self.threat_progress = ttk.Progressbar(status_row, variable=self.progress_var, 
                                             maximum=100, length=500)
        self.threat_progress.pack(pady=(0,10))
        
        self.operation_status = tk.Label(status_row, text="Acquiring threat intelligence...", 
                                       font=("Segoe UI", 11), fg="#6b7280", bg='#111827')
        self.operation_status.pack()
        
        # Threat feed
        feed_frame = tk.Frame(cmd_panel, bg='#111827')
        feed_frame.pack(fill='both', expand=True, padx=20, pady=(0,20))
        
        self.threat_feed = tk.Listbox(feed_frame, bg='#0f1419', fg="#f8fafc",
                                    font=("Consolas", 9), selectbackground="#dc2626",
                                    relief="flat", bd=0)
        feed_scroll = ttk.Scrollbar(feed_frame, orient="vertical", command=self.threat_feed.yview)
        self.threat_feed.configure(yscrollcommand=feed_scroll.set)
        
        self.threat_feed.pack(side="left", fill='both', expand=True)
        feed_scroll.pack(side="right", fill="y")
    
    def update_system_stats(self):
        """Real CPU/RAM usage"""
        try:
            cpu = psutil.cpu_percent(interval=0.1)
            ram = psutil.virtual_memory().percent
            self.cpu_usage.config(text=f"CPU: {cpu:.0f}%")
            self.ram_usage.config(text=f"RAM: {ram:.0f}%")
        except:
            pass
        if not self.critical_alert_shown:
            self.root.after(1000, self.update_system_stats)
    
    def trigger_critical_scan(self):
        self.update_system_stats()
        threading.Thread(target=self.execute_threat_scan, daemon=True).start()
    
    def execute_threat_scan(self):
        self.enterprise_beep([(800, 200), (1000, 300)])
        
        threat_db = [
            "Trojan:Win32/Fakealert.A!ml",
            "Exploit:JS/Redirector.Gen",
            "PUA:Win32/Bundler",
            "Ransom:Win32/StopCrypt",
            "Backdoor:Win32/DarkComet",
            "Spyware:Win32/Keylogger"
        ]
        
        severity_patterns = [
            (85, 6), (92, 5), (78, 7), (96, 4), (88, 8)
        ]
        
        for phase in range(101):
            self.progress_var.set(phase)
            
            # Dynamic severity
            if phase > 30:
                severity, threat_count = random.choice(severity_patterns)
                self.severity_score.config(text=f"{severity}/100")
                self.vectors_count.config(text=str(threat_count))
                self.impact_gauge['value'] = severity * 0.8
            
            # Threat log entries
            if phase % 8 == 0 and phase > 20:
                threat = random.choice(threat_db)
                timestamp = datetime.now().strftime('%H:%M:%S')
                severity_icon = "🚨" if random.random() > 0.3 else "⚠️"
                log_entry = f"{timestamp} | {severity_icon} {threat} | Severity: {random.randint(70,98)}"
                self.threat_feed.insert(0, log_entry)
            
            # Status updates
            statuses = [
                "Signature database loaded",
                "Heuristic analysis active",
                "Behavioral monitoring engaged",
                "Network traffic intercepted",
                "Memory forensics complete"
            ]
            if phase % 20 == 0:
                self.operation_status.config(text=random.choice(statuses))
            
            self.root.update()
            time.sleep(0.09)
        
        # Final crisis
        self.security_status.config(text="STATUS: CRITICAL INFILTRATION")
        self.enterprise_beep([(1200, 600), (800, 400), (1200, 600)])
        self.operation_status.config(text="🚨 MULTIPLE ACTIVE THREATS CONFIRMED")
        
        # Critical escalation
        time.sleep(2)
        self.escalate_to_red_alert()
    
    def escalate_to_red_alert(self):
        self.critical_alert_shown = True
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg='#1a0000')
        
        # Red screen overlay effect
        overlay = tk.Frame(self.root, bg='#8b0000', width=1100, height=800)
        overlay.place(relx=0.5, rely=0.5, anchor='center')
        overlay.configure(bg='#dc2626')
        
        alert_title = tk.Label(overlay, text="SECURITY BREACH DETECTED", 
                             font=("Segoe UI", 32, "bold"), fg="white", bg='#dc2626')
        alert_title.pack(pady=50)
        
        threat_summary = tk.Label(overlay, text="6+ ACTIVE MALWARE PROCESSES\n"
                                              "NETWORK ACCESS BLOCKED\n"
                                              "SYSTEM INTEGRITY COMPROMISED", 
                                font=("Segoe UI", 16), fg="white", bg='#dc2626',
                                justify='center')
        threat_summary.pack(pady=30)
        
        action_btn = tk.Button(overlay, text="EMERGENCY RESPONSE", font=("Segoe UI", 14, "bold"),
                             bg="#1e3a8a", fg="white", relief="flat", height=2,
                             command=self.root.quit)
        action_btn.pack(pady=50)
        
        self.enterprise_beep([(400, 1000), (800, 800), (1200, 600)])
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    print("Windows Security Center initializing...")
    app = SecurityCenterAlert()
    app.run()