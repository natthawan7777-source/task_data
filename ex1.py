import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime, timedelta

# ชื่อไฟล์สำหรับบันทึกข้อมูล
DATA_FILE = "task_data.json"

# ==========================================
# การกำหนดค่าคู่สีสดใส: สีฟ้า & สีส้ม (Blue & Orange)
# ==========================================
COLOR_MAIN_BG = "#E3F2FD"     # สีพื้นหลังหลักของหน้าต่าง (สีฟ้าอ่อนพาสเทล)
COLOR_ORANGE_BG = "#FFF3E0"   # สีพื้นหลังการ์ด/แดชบอร์ด (สีส้มอ่อนพาสเทล)
COLOR_BLUE_PRIMARY = "#1565C0" # สีน้ำเงินเข้มสดใส (สำหรับปุ่มหลัก และ หัวตาราง)
COLOR_ORANGE_ACCENT = "#E65100" # สีส้มเข้ม (สำหรับปุ่มเด่น หรือ จุดเน้นข้อความ)
COLOR_TEXT = "#263238"        # สีตัวอักษรทั่วไป (เทาเข้มเกือบดำ อ่านง่าย)
COLOR_WHITE = "#FFFFFF"       # สีขาวสำหรับพื้นหลังตารางและข้อความบนปุ่ม

class TaskTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Task Tracker Pro - Blue & Orange Edition")
        self.root.geometry("900x670")
        
        # ตั้งค่าสีพื้นหลังของหน้าต่างหลักเป็นสีฟ้าอ่อน
        self.root.configure(bg=COLOR_MAIN_BG)
        
        # จัดการสไตล์ (ttk Style)
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # เปลี่ยนเป็นฟอนต์มาตรฐานของระบบเพื่อป้องกันการรันไม่ได้ (Tahoma/Helvetica)
        FONT_NAME = "Tahoma" if os.name == "nt" else "Helvetica"
        self.root.option_add("*font", (FONT_NAME, 11))
        
        # ปรับแต่งส่วนประกอบของ TTK ให้เข้ากับธีมฟ้า-ส้ม
        self.style.configure("TLabel", background=COLOR_MAIN_BG, foreground=COLOR_TEXT)
        self.style.configure("TFrame", background=COLOR_MAIN_BG)
        
        # ปุ่มสไตล์สีน้ำเงินเข้ม (Primary Blue Button)
        self.style.configure("TButton", background=COLOR_BLUE_PRIMARY, foreground=COLOR_WHITE, borderwidth=0, focuscolor=COLOR_BLUE_PRIMARY)
        self.style.map("TButton", background=[("active", "#0D47A1")])
        
        # ปุ่มสไตล์สีส้มเข้ม (Orange Accent Button)
        self.style.configure("Orange.TButton", background=COLOR_ORANGE_ACCENT, foreground=COLOR_WHITE, borderwidth=0, focuscolor=COLOR_ORANGE_ACCENT)
        self.style.map("Orange.TButton", background=[("active", "#BF360C")])
        
        # สไตล์ตารางข้อมูล (Treeview)
        self.style.configure("Treeview", background=COLOR_WHITE, fieldbackground=COLOR_WHITE, foreground=COLOR_TEXT, rowheight=25)
        self.style.configure("Treeview.Heading", background=COLOR_BLUE_PRIMARY, foreground=COLOR_WHITE, font=(FONT_NAME, 11, "bold"))
        self.style.map("Treeview.Heading", background=[("active", "#0D47A1")])
        
        # ข้อมูลผู้ใช้งานระบบ (ล็อกอินได้ 2 คน)
        self.USER_DATA = {"admin1": "1234", "admin2": "7890"}
        self.current_user = None
        
        # ประกาศตัวแปรช่องกรองข้อมูลไว้ล่วงหน้าป้องกัน Bug
        self.search_entry = None
        self.filter_combobox = None
        
        # โหลดข้อมูลทั้งหมดจากไฟล์
        self.all_user_tasks = self.load_data()
        self.tasks = [] # งานของผู้ใช้ที่ล็อกอินปัจจุบัน
        
        # เริ่มทำงานที่หน้าล็อกอิน
        self.login_screen()

    def clear_screen(self):
        """ล้างคอมโพเนนต์ทั้งหมดบนหน้าจอเพื่อเปลี่ยนหน้าจอ"""
        for widget in self.root.winfo_children():
            widget.destroy()
        self.search_entry = None
        self.filter_combobox = None

    # ==========================================
    # 1. หน้าจอเข้าสู่ระบบ
    # ==========================================
    def login_screen(self):
        self.clear_screen()
        self.current_user = None
        self.tasks = []
        
        # สร้างกล่องล็อกอินสีส้มอ่อนตัดกับพื้นหลังสีฟ้าหลัก
        login_frame = tk.Frame(self.root, padx=35, pady=35, bg=COLOR_ORANGE_BG, relief="solid", borderwidth=1)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(login_frame, text="🍊 ระบบติดตามงาน 📋", font=(tk.StringVar().get(), 16, "bold"), foreground=COLOR_ORANGE_ACCENT, bg=COLOR_ORANGE_BG).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        tk.Label(login_frame, text="ชื่อผู้ใช้งาน:", bg=COLOR_ORANGE_BG, fg=COLOR_TEXT, font=(tk.StringVar().get(), 11, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(login_frame, width=25)
        self.username_entry.grid(row=1, column=1, pady=5)
        
        tk.Label(login_frame, text="รหัสผ่าน:", bg=COLOR_ORANGE_BG, fg=COLOR_TEXT, font=(tk.StringVar().get(), 11, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.password_entry = ttk.Entry(login_frame, width=25, show="*")
        self.password_entry.grid(row=2, column=1, pady=5)
        
        login_btn = ttk.Button(login_frame, text="เข้าสู่ระบบ", command=self.check_login, style="Orange.TButton")
        login_btn.grid(row=3, column=0, columnspan=2, pady=(20, 0), ipadx=25, ipady=3)

    def check_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if username in self.USER_DATA and self.USER_DATA[username] == password:
            self.current_user = username
            self.tasks = self.all_user_tasks.get(self.current_user, [])
            
            # เรียงลำดับข้อมูลและรันรหัสงานใหม่ตามวันที่
            self.sort_and_reassign_ids()
            
            self.main_screen()
            self.check_upcoming_deadlines()
        else:
            messagebox.showerror("ข้อผิดพลาด", "ชื่อผู้ใช้งานหรือรหัสผ่านไม่ถูกต้อง")

    def sort_and_reassign_ids(self):
        """เรียงลำดับงานตามกำหนดส่ง (Deadline) และรันรหัสงาน (id) ใหม่จาก 1, 2, 3..."""
        def get_date(task):
            try:
                return datetime.strptime(task["deadline"], "%Y-%m-%d").date()
            except ValueError:
                return datetime.max.date()
                
        # 1. เรียงลำดับตามวันที่
        self.tasks.sort(key=get_date)
        
        # 2. ทำการรันรหัสงาน (id) ใหม่ตามลำดับวันที่ที่เรียงแล้ว
        for index, task in enumerate(self.tasks, start=1):
            task["id"] = index

    # ==========================================
    # 2. หน้าจอหลักจัดการงาน (Main Dashboard)
    # ==========================================
    def main_screen(self):
        self.clear_screen()
        
        # แถบหัวข้อด้านบน
        header_frame = tk.Frame(self.root, padx=15, pady=10, bg=COLOR_BLUE_PRIMARY)
        header_frame.pack(fill="x", side="top")
        
        user_lbl = tk.Label(header_frame, text=f"👤 ผู้ใช้งานปัจจุบัน: {self.current_user}", font=(tk.StringVar().get(), 12, "bold"), bg=COLOR_BLUE_PRIMARY, fg=COLOR_WHITE)
        user_lbl.pack(side="left")
        
        logout_btn = ttk.Button(header_frame, text="ออกจากระบบ", command=self.login_screen, style="Orange.TButton")
        logout_btn.pack(side="right")

        # ส่วนแสดง Dashboard
        self.dash_frame = tk.LabelFrame(self.root, text=" 📊 สรุปภาพรวมงาน (Dashboard) ", font=(tk.StringVar().get(), 12, "bold"), bg=COLOR_ORANGE_BG, fg=COLOR_ORANGE_ACCENT, padx=15, pady=12, relief="solid", borderwidth=1)
        self.dash_frame.pack(fill="x", padx=20, pady=15)
        self.update_dashboard_view()

        # ส่วนจัดการข้อมูล ค้นหา และ ตาราง
        content_frame = tk.Frame(self.root, bg=COLOR_MAIN_BG)
        content_frame.pack(fill="both", expand=True, padx=20, pady=5)

        # แถบค้นหาและตัวกรอง
        control_frame = tk.Frame(content_frame, bg=COLOR_MAIN_BG)
        control_frame.pack(fill="x", pady=5)
        
        tk.Label(control_frame, text="🔍 ค้นหาชื่องาน:", bg=COLOR_MAIN_BG, fg=COLOR_TEXT, font=(tk.StringVar().get(), 11, "bold")).pack(side="left", padx=5)
        self.search_entry = ttk.Entry(control_frame, width=22)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_task_list())
        
        tk.Label(control_frame, text="⏳ กรองสถานะ:", bg=COLOR_MAIN_BG, fg=COLOR_TEXT, font=(tk.StringVar().get(), 11, "bold")).pack(side="left", padx=(20, 5))
        self.filter_combobox = ttk.Combobox(control_frame, values=["ทั้งหมด", "ยังไม่ได้ทำ", "กำลังทำ", "เสร็จสิ้น"], width=12, state="readonly")
        self.filter_combobox.set("ทั้งหมด")
        self.filter_combobox.pack(side="left", padx=5)
        self.filter_combobox.bind("<<ComboboxSelected>>", lambda event: self.refresh_task_list())

        # แถบปุ่มคำสั่งหลัก
        btn_frame = tk.Frame(content_frame, bg=COLOR_MAIN_BG)
        btn_frame.pack(fill="x", pady=10)
        
        ttk.Button(btn_frame, text="➕ เพิ่มงานใหม่", command=lambda: self.task_window("add")).pack(side="left", padx=5, ipady=2)
        ttk.Button(btn_frame, text="✏️ แก้ไขงาน", command=lambda: self.task_window("edit")).pack(side="left", padx=5, ipady=2)
        ttk.Button(btn_frame, text="❌ ลบงานออก", command=self.delete_task).pack(side="left", padx=5, ipady=2)
        ttk.Button(btn_frame, text="🔄 เปลี่ยนสถานะ", command=self.change_status_window, style="Orange.TButton").pack(side="left", padx=5, ipady=2)
        ttk.Button(btn_frame, text="🖨️ ออกรายงาน (.txt)", command=self.report_window).pack(side="right", padx=5, ipady=2)

        # ส่วนตารางรายการงาน
        table_frame = tk.Frame(content_frame, bg=COLOR_MAIN_BG)
        table_frame.pack(fill="both", expand=True, pady=5)
        
        columns = ("id", "title", "deadline", "status")
        self.task_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.task_tree.heading("id", text="รหัสงาน (เรียงตามวันที่)")
        self.task_tree.heading("title", text="ชื่องานที่ต้องทำ")
        self.task_tree.heading("deadline", text="กำหนดส่ง (Deadline) 📅")
        self.task_tree.heading("status", text="สถานะปัจจุบัน")
        
        self.task_tree.column("id", width=150, anchor="center")
        self.task_tree.column("title", width=320, anchor="w")
        self.task_tree.column("deadline", width=160, anchor="center")
        self.task_tree.column("status", width=140, anchor="center")
        
        self.task_tree.pack(fill="both", expand=True)
        self.refresh_task_list()

    def update_dashboard_view(self):
        if not hasattr(self, 'dash_frame') or not self.dash_frame.winfo_exists():
            return
            
        for widget in self.dash_frame.winfo_children():
            widget.destroy()
            
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t["status"] == "เสร็จสิ้น")
        pending = sum(1 for t in self.tasks if t["status"] in ["ยังไม่ได้ทำ", "กำลังทำ"])
        
        upcoming = 0
        today = datetime.now().date()
        for t in self.tasks:
            if t["status"] != "เสร็จสิ้น":
                try:
                    dl_date = datetime.strptime(t["deadline"], "%Y-%m-%d").date()
                    if today <= dl_date <= today + timedelta(days=3):
                        upcoming += 1
                except ValueError:
                    continue

        tk.Label(self.dash_frame, text=f"📋 งานทั้งหมด: {total} รายการ  |", font=(tk.StringVar().get(), 11, "bold"), bg=COLOR_ORANGE_BG, fg=COLOR_TEXT).pack(side="left", padx=10)
        tk.Label(self.dash_frame, text=f"✅ ทำเสร็จแล้ว: {completed}  |", font=(tk.StringVar().get(), 11, "bold"), bg=COLOR_ORANGE_BG, fg="#2E7D32").pack(side="left", padx=10)
        tk.Label(self.dash_frame, text=f"⏳ อยู่ระหว่างดำเนินการ: {pending}  |", font=(tk.StringVar().get(), 11, "bold"), bg=COLOR_ORANGE_BG, fg=COLOR_ORANGE_ACCENT).pack(side="left", padx=10)
        tk.Label(self.dash_frame, text=f"⚠️ งานเร่งด่วน (ภายใน 3 วัน): {upcoming}", font=(tk.StringVar().get(), 11, "bold"), bg=COLOR_ORANGE_BG, fg="#C62828").pack(side="left", padx=10)

    # ==========================================
    # 3. หน้าต่างป็อปอัป: เพิ่มและแก้ไขข้อมูลงาน
    # ==========================================
    def task_window(self, mode):
        selected_task = None
        if mode == "edit":
            selected_item = self.task_tree.selection()
            if not selected_item:
                messagebox.showwarning("คำเตือน", "กรุณาเลือกงานที่ต้องการแก้ไขในตารางก่อนค่ะ")
                return
            task_id = self.task_tree.item(selected_item)["values"][0]
            selected_task = next(t for t in self.tasks if t["id"] == task_id)

        win = tk.Toplevel(self.root)
        win.title("➕ เพิ่มงานชิ้นใหม่" if mode == "add" else "✏️ แก้ไขข้อมูลงาน")
        win.geometry("420x280")
        win.resizable(False, False)
        
        win_content = tk.Frame(win, padx=20, pady=20, bg=COLOR_MAIN_BG)
        win_content.pack(fill="both", expand=True)
        win.grab_set()
        
        tk.Label(win_content, text="หัวข้อ/ชื่องานที่ต้องทำ:", bg=COLOR_MAIN_BG, fg=COLOR_TEXT, font=(tk.StringVar().get(), 11, "bold")).pack(anchor="w", pady=(0, 5))
        title_entry = ttk.Entry(win_content, width=45)
        title_entry.pack(pady=(0, 15))
        
        tk.Label(win_content, text="กำหนดส่ง (รูปแบบ YYYY-MM-DD เช่น 2026-12-31):", bg=COLOR_MAIN_BG, fg=COLOR_TEXT, font=(tk.StringVar().get(), 11, "bold")).pack(anchor="w", pady=(0, 5))
        deadline_entry = ttk.Entry(win_content, width=45)
        deadline_entry.pack(pady=(0, 15))
        
        if mode == "add":
            deadline_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        else:
            title_entry.insert(0, selected_task["title"])
            deadline_entry.insert(0, selected_task["deadline"])
            
        def save_task():
            title = title_entry.get().strip()
            deadline = deadline_entry.get().strip()
            if not title or not deadline:
                messagebox.showerror("ข้อผิดพลาด", "กรุณากรอกข้อมูลให้ครบทุกช่องค่ะ")
                return
            try:
                datetime.strptime(deadline, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("ข้อผิดพลาด", "รูปแบบวันที่ไม่ถูกต้อง กรุณาพิมพ์เป็น ปปปป-ดด-วว")
                return
                
            if mode == "add":
                self.tasks.append({"id": 0, "title": title, "deadline": deadline, "status": "ยังไม่ได้ทำ"})
            else:
                selected_task["title"] = title
                selected_task["deadline"] = deadline
                
            # จัดเรียงและรัน ID ใหม่ตามลำดับวันที่
            self.sort_and_reassign_ids()
            
            self.save_data()
            self.update_dashboard_view()
            self.refresh_task_list()
            win.destroy()
            
        ttk.Button(win_content, text="💾 บันทึกข้อมูล", command=save_task, style="Orange.TButton").pack(pady=5, ipadx=10)

    # ==========================================
    # 4. ฟังก์ชันจัดการ: ลบงาน
    # ==========================================
    def delete_task(self):
        selected_item = self.task_tree.selection()
        if not selected_item:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกงานที่ต้องการลบในตารางก่อนค่ะ")
            return
            
        confirm = messagebox.askyesno("ยืนยันการลบ", "คุณแน่ใจใช่ไหมว่าต้องการลบงานชิ้นนี้ออกจากระบบ?")
        if confirm:
            task_id = self.task_tree.item(selected_item)["values"][0]
            self.tasks = [t for t in self.tasks if t["id"] != task_id]
            
            self.sort_and_reassign_ids()
            self.save_data()
            self.update_dashboard_view()
            self.refresh_task_list()

    # ==========================================
    # 5. หน้าต่างป็อปอัป: เปลี่ยนสถานะการทำงาน
    # ==========================================
    def change_status_window(self):
        selected_item = self.task_tree.selection()
        if not selected_item:
            messagebox.showwarning("คำเตือน", "กรุณาเลือกงานที่ต้องการเปลี่ยนสถานะในตารางก่อนค่ะ")
            return
            
        task_id = self.task_tree.item(selected_item)["values"][0]
        selected_task = next(t for t in self.tasks if t["id"] == task_id)
        
        win = tk.Toplevel(self.root)
        win.title("🔄 อัปเดตสถานะงาน")
        win.geometry("340x200")
        win.resizable(False, False)
        
        win_content = tk.Frame(win, padx=20, pady=20, bg=COLOR_ORANGE_BG)
        win_content.pack(fill="both", expand=True)
        win.grab_set()
        
        tk.Label(win_content, text=f"งาน: {selected_task['title']}", wraplength=280, font=(tk.StringVar().get(), 11, "bold"), bg=COLOR_ORANGE_BG, fg=COLOR_TEXT).pack(pady=10)
        
        status_cb = ttk.Combobox(win_content, values=["ยังไม่ได้ทำ", "กำลังทำ", "เสร็จสิ้น"], state="readonly")
        status_cb.set(selected_task["status"])
        status_cb.pack(pady=5)
        
        def update_status():
            selected_task["status"] = status_cb.get()
            self.save_data()
            self.update_dashboard_view()
            self.refresh_task_list()
            win.destroy()
            
        ttk.Button(win_content, text="🔄 อัปเดตสถานะ", command=update_status).pack(pady=10)

    # ==========================================
    # 6. หน้าต่างป็อปอัป: ระบบออกรายงาน
    # ==========================================
    def report_window(self):
        win = tk.Toplevel(self.root)
        win.title("🖨️ ระบบออกรายงานข้อมูลงาน")
        win.geometry("400x230")
        win.resizable(False, False)
        
        win_content = tk.Frame(win, padx=20, pady=20, bg=COLOR_MAIN_BG)
        win_content.pack(fill="both", expand=True)
        win.grab_set()
        
        tk.Label(win_content, text="เลือกประเภทรายงานเพื่อบันทึกเป็นไฟล์ข้อความ (.txt)", font=(tk.StringVar().get(), 11, "bold"), bg=COLOR_MAIN_BG, fg=COLOR_BLUE_PRIMARY).pack(pady=15)
        
        def print_status_report():
            file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
            if file_path:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(f"=== รายงานสถานะงาน ({self.current_user}) ===\n")
                    f.write(f"วันที่ออกรายงาน: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
                    for status in ["ยังไม่ได้ทำ", "กำลังทำ", "เสร็จสิ้น"]:
                        f.write(f"\n📌 สถานะ: {status}\n" + "-"*40 + "\n")
                        sub_tasks = [t for t in self.tasks if t["status"] == status]
                        if not sub_tasks: f.write(" ไม่มีงานในกลุ่มนี้\n")
                        for t in sub_tasks:
                            f.write(f" รหัส [{t['id']}] {t['title']} (Deadline: {t['deadline']})\n")
                messagebox.showinfo("สำเร็จ", "บันทึกรายงานสถานะลงไฟล์เรียบร้อยแล้วค่ะ!")

        def print_time_report():
            file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
            if file_path:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(f"=== รายงานงานตามช่วงเวลา ({self.current_user}) ===\n")
                    f.write(f"วันที่ออกรายงาน: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
                    for t in self.tasks:
                        f.write(f"⏰ [{t['deadline']}] | รหัสงาน: {t['id']} | สถานะ: {t['status']} | งาน: {t['title']}\n")
                messagebox.showinfo("สำเร็จ", "บันทึกรายงานเรียงตามกำหนดส่งเรียบร้อยแล้วค่ะ!")

        ttk.Button(win_content, text="📊 1. ออกรายงานจำแนกตามกลุ่มสถานะ", command=print_status_report, width=35).pack(pady=5)
        ttk.Button(win_content, text="📅 2. ออกรายงานเรียงตามเส้นตาย (Timeline)", command=print_time_report, width=35).pack(pady=5)

    # ==========================================
    # ฟังก์ชันเสริมการทำงานเบื้องหลัง
    # ==========================================
    def check_upcoming_deadlines(self):
        today = datetime.now().date()
        alert_tasks = []
        for t in self.tasks:
            if t["status"] != "เสร็จสิ้น":
                try:
                    dl_date = datetime.strptime(t["deadline"], "%Y-%m-%d").date()
                    if today <= dl_date <= today + timedelta(days=3):
                        alert_tasks.append(f"- รหัส [{t['id']}] {t['title']} (กำหนดส่ง: {t['deadline']})")
                except ValueError:
                    continue
        if alert_tasks:
            alert_msg = "🚨 มีงานด่วนใกล้ถึงกำหนดส่งภายใน 3 วันนี้:\n" + "\n".join(alert_tasks)
            messagebox.showwarning("แจ้งเตือนงานเร่งด่วน", alert_msg)

    def refresh_task_list(self):
        # ตรวจสอบว่าตารางข้อมูลและช่องค้นหาพร้อมใช้งานหรือไม่ ป้องกัน Bug จอดำตอนสลับหน้าจอ
        if not hasattr(self, 'task_tree') or not self.task_tree.winfo_exists():
            return
        if self.search_entry is None or not self.search_entry.winfo_exists():
            return
            
        for row in self.task_tree.get_children():
            self.task_tree.delete(row)
            
        search_keyword = self.search_entry.get().lower()
        filter_status = self.filter_combobox.get() if self.filter_combobox else "ทั้งหมด"
        
        for t in self.tasks:
            if search_keyword and search_keyword not in t["title"].lower():
                continue
            if filter_status != "ทั้งหมด" and t["status"] != filter_status:
                continue
            self.task_tree.insert("", "end", values=(t["id"], t["title"], t["deadline"], t["status"]))

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
                    else:
                        return {}
            except:
                return {}
        return {}

    def save_data(self):
        if self.current_user:
            self.all_user_tasks[self.current_user] = self.tasks
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.all_user_tasks, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskTrackerApp(root)
    root.mainloop()