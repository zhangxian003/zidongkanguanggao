import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import pyautogui
import pynput
from pynput import mouse

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("自动看广告工具")
        self.root.geometry("450x1000")
        self.root.resizable(False, False)
        
        self.running = False
        self.selecting = False
        self.current_select_index = None
        self.listener = None
        
        self.positions = {
            "触发广告按钮": None,
            "确认按钮": None,
            "关闭按钮(右上)": None,
            "关闭按钮(左上)": None,
            "翻倍按钮": None,
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        title_label = ttk.Label(self.root, text="自动看广告工具", font=("微软雅黑", 16, "bold"))
        title_label.pack(pady=10)
        
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.position_vars = {}
        
        position_names = [
            ("触发广告按钮", "点击后触发广告弹窗"),
            ("确认按钮", "弹窗确认看广告"),
            ("关闭按钮(右上)", "右上角关闭按钮"),
            ("关闭按钮(左上)", "左上角关闭按钮"),
            ("翻倍按钮", "随机翻倍按钮"),
        ]
        
        for i, (name, desc) in enumerate(position_names):
            frame = ttk.LabelFrame(main_frame, text=f"{name}", padding="5")
            frame.pack(fill=tk.X, pady=3)
            
            desc_label = ttk.Label(frame, text=desc, font=("微软雅黑", 8), foreground="gray")
            desc_label.pack(anchor=tk.W)
            
            btn_frame = ttk.Frame(frame)
            btn_frame.pack(fill=tk.X, pady=2)
            
            self.position_vars[name] = tk.StringVar(value="未设置")
            pos_label = ttk.Label(btn_frame, textvariable=self.position_vars[name], 
                                  font=("微软雅黑", 9), width=20)
            pos_label.pack(side=tk.LEFT, padx=5)
            
            select_btn = ttk.Button(btn_frame, text="选取", width=8,
                                    command=lambda n=name: self.start_select(n))
            select_btn.pack(side=tk.RIGHT, padx=5)
        
        control_frame = ttk.LabelFrame(main_frame, text="控制", padding="10")
        control_frame.pack(fill=tk.X, pady=10)
        
        self.start_btn = ttk.Button(control_frame, text="开始运行", 
                                     command=self.start_running, width=15)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = ttk.Button(control_frame, text="停止", 
                                    command=self.stop_running, width=15, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.RIGHT, padx=10)
        
        self.status_var = tk.StringVar(value="状态：等待配置")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                  font=("微软雅黑", 10), foreground="blue")
        status_label.pack(pady=10)
        
        log_frame = ttk.LabelFrame(main_frame, text="运行日志", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = tk.Text(log_frame, height=6, font=("微软雅黑", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(self.log_text, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        
    def start_select(self, name):
        self.selecting = True
        self.current_select_index = name
        self.status_var.set(f"状态：请点击屏幕上的 [{name}] 位置")
        self.log(f"开始选取 [{name}]...")
        self.root.minimize()
        
        def on_click(x, y, button, pressed):
            if pressed and self.selecting:
                self.positions[self.current_select_index] = (int(x), int(y))
                self.root.after(0, self.update_position_ui, self.current_select_index, int(x), int(y))
                self.selecting = False
                self.current_select_index = None
                return False
            return True
        
        self.listener = mouse.Listener(on_click=on_click)
        self.listener.start()
        
    def update_position_ui(self, name, x, y):
        self.position_vars[name].set(f"({x}, {y})")
        self.log(f"[{name}] 已设置: ({x}, {y})")
        self.status_var.set("状态：等待配置")
        self.root.deiconify()
        
    def check_all_positions_set(self):
        for name, pos in self.positions.items():
            if pos is None:
                return False, name
        return True, None
        
    def start_running(self):
        all_set, missing = self.check_all_positions_set()
        if not all_set:
            messagebox.showerror("错误", f"请先设置 [{missing}] 的位置！")
            return
            
        self.running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_var.set("状态：运行中...")
        self.log("开始自动运行")
        
        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()
        
    def stop_running(self):
        self.running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_var.set("状态：已停止")
        self.log("已停止运行")
        
    def click_position(self, pos, desc):
        if pos:
            self.log(f"点击 [{desc}]: {pos}")
            pyautogui.click(pos[0], pos[1])
            return True
        return False
        
    def try_close_ad(self):
        right_pos = self.positions["关闭按钮(右上)"]
        left_pos = self.positions["关闭按钮(左上)"]
        
        self.log("尝试关闭广告(右上角)...")
        self.click_position(right_pos, "关闭按钮(右上)")
        time.sleep(1)
        
        self.log("尝试关闭广告(左上角)...")
        self.click_position(left_pos, "关闭按钮(左上)")
        time.sleep(1)
        
    def run_loop(self):
        while self.running:
            try:
                self.log("--- 新循环开始 ---")
                
                self.log("点击触发广告按钮...")
                self.click_position(self.positions["触发广告按钮"], "触发广告按钮")
                time.sleep(1)
                
                self.log("点击确认按钮...")
                self.click_position(self.positions["确认按钮"], "确认按钮")
                time.sleep(1)
                
                self.status_var.set("状态：等待广告(32秒)...")
                self.log("等待广告播放(32秒)...")
                time.sleep(32)
                
                if not self.running:
                    break
                    
                self.try_close_ad()
                time.sleep(1)
                
                if not self.running:
                    break
                    
                self.log("点击翻倍按钮...")
                self.click_position(self.positions["翻倍按钮"], "翻倍按钮")
                time.sleep(1)
                
                self.status_var.set("状态：等待翻倍广告(32秒)...")
                self.log("等待翻倍广告播放(32秒)...")
                time.sleep(32)
                
                if not self.running:
                    break
                    
                self.try_close_ad()
                time.sleep(1)
                
                self.log("循环完成，准备下一轮...")
                
            except Exception as e:
                self.log(f"错误: {str(e)}")
                time.sleep(2)

def main():
    root = tk.Tk()
    app = AutoClicker(root)
    root.mainloop()

if __name__ == "__main__":
    main()
