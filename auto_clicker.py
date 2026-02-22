import tkinter as tk
from tkinter import messagebox
import threading
import time
import pyautogui
from pynput import mouse
import json
import os

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("自动看广告工具")
        self.root.geometry("500x750")
        self.root.minsize(450, 600)
        self.root.resizable(True, True)

        self.running = False
        self.selecting = False
        self.current_select_index = None
        self.listener = None
        
        # 6个位置配置
        self.positions = {
            "触发广告按钮": None,
            "确认按钮": None,
            "关闭按钮(右上)": None,
            "关闭按钮(左上)": None,
            "翻倍按钮": None,
        }

        # 配置文件路径
        self.config_file = "config.json"

        # 时间设置
        self.ad_time = tk.IntVar(value=32)
        self.loop_count = tk.IntVar(value=0)

        self.setup_ui()

        # 加载配置
        self.load_config()

    def setup_ui(self):
        # 标题
        tk.Label(self.root, text="自动看广告工具", font=("微软雅黑", 18, "bold")).pack(pady=10)
        tk.Label(self.root, text="自动化完成游戏广告观看流程", font=("微软雅黑", 10), fg="gray").pack()

        # 坐标配置区域
        config_frame = tk.LabelFrame(self.root, text="坐标配置", font=("微软雅黑", 11, "bold"), padx=10, pady=10)
        config_frame.pack(fill=tk.X, padx=15, pady=10)

        self.position_vars = {}
        position_names = [
            ("触发广告按钮", "点击后触发广告弹窗"),
            ("确认按钮", "弹窗确认看广告"),
            ("关闭按钮(右上)", "右上角关闭按钮"),
            ("关闭按钮(左上)", "左上角关闭按钮"),
            ("翻倍按钮", "随机翻倍按钮"),
            ("翻倍确认按钮", "翻倍后的确认按钮"),
        ]

        for i, (name, desc) in enumerate(position_names):
            row = tk.Frame(config_frame)
            row.pack(fill=tk.X, pady=3)

            # 序号
            tk.Label(row, text=f"{i+1}.", font=("微软雅黑", 10), fg="blue", width=3).pack(side=tk.LEFT)

            # 名称和描述
            info_frame = tk.Frame(row)
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
            tk.Label(info_frame, text=name, font=("微软雅黑", 10, "bold")).pack(anchor=tk.W)
            tk.Label(info_frame, text=desc, font=("微软雅黑", 9), fg="gray").pack(anchor=tk.W)

            # 坐标显示和按钮
            right_frame = tk.Frame(row)
            right_frame.pack(side=tk.RIGHT)

            self.position_vars[name] = tk.StringVar(value="未设置")
            coord_label = tk.Label(right_frame, textvariable=self.position_vars[name], 
                                   font=("Consolas", 9), fg="red", bg="#f0f0f0", width=12)
            coord_label.pack(side=tk.LEFT, padx=5)

            btn = tk.Button(right_frame, text="选取", width=6, 
                          command=lambda n=name: self.start_select(n))
            btn.pack(side=tk.LEFT)

        # 设置区域
        settings_frame = tk.LabelFrame(self.root, text="运行设置", font=("微软雅黑", 11, "bold"), padx=10, pady=10)
        settings_frame.pack(fill=tk.X, padx=15, pady=5)

        # 时间设置
        time_row = tk.Frame(settings_frame)
        time_row.pack(fill=tk.X, pady=5)
        tk.Label(time_row, text="广告等待时间:", font=("微软雅黑", 10)).pack(side=tk.LEFT)
        tk.Spinbox(time_row, from_=5, to=120, width=6, textvariable=self.ad_time, 
                  font=("Consolas", 10)).pack(side=tk.LEFT, padx=5)
        tk.Label(time_row, text="秒 (5-120)", font=("微软雅黑", 9), fg="gray").pack(side=tk.LEFT)

        # 循环次数设置
        loop_row = tk.Frame(settings_frame)
        loop_row.pack(fill=tk.X, pady=5)
        tk.Label(loop_row, text="循环次数:", font=("微软雅黑", 10)).pack(side=tk.LEFT)
        tk.Spinbox(loop_row, from_=0, to=999, width=6, textvariable=self.loop_count,
                  font=("Consolas", 10)).pack(side=tk.LEFT, padx=5)
        tk.Label(loop_row, text="次 (0=无限)", font=("微软雅黑", 9), fg="gray").pack(side=tk.LEFT)

        # 控制区域
        control_frame = tk.LabelFrame(self.root, text="控制面板", font=("微软雅黑", 11, "bold"), padx=10, pady=10)
        control_frame.pack(fill=tk.X, padx=15, pady=10)

        # 按钮行
        btn_row = tk.Frame(control_frame)
        btn_row.pack(fill=tk.X, pady=5)

        self.start_btn = tk.Button(btn_row, text="开始运行", bg="#4CAF50", fg="white",
                                  font=("微软雅黑", 10, "bold"), width=12,
                                  command=self.start_running)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = tk.Button(btn_row, text="停止", bg="#f44336", fg="white",
                                 font=("微软雅黑", 10, "bold"), width=12,
                                 command=self.stop_running, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = tk.Button(btn_row, text="重置坐标", bg="#2196F3", fg="white",
                                  font=("微软雅黑", 10, "bold"), width=12,
                                  command=self.reset_positions)
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        # 保存和加载按钮
        save_btn = tk.Button(btn_row, text="保存配置", bg="#FF9800", fg="white",
                           font=("微软雅黑", 10, "bold"), width=12,
                           command=self.save_config)
        save_btn.pack(side=tk.LEFT, padx=5)

        # 状态显示
        self.status_var = tk.StringVar(value="状态：等待配置")
        self.status_label = tk.Label(control_frame, textvariable=self.status_var,
                                    font=("微软雅黑", 11, "bold"), fg="orange")
        self.status_label.pack(pady=5)

        # 进度显示
        self.progress_var = tk.StringVar(value="")
        self.progress_label = tk.Label(control_frame, textvariable=self.progress_var,
                                      font=("微软雅黑", 10), fg="gray")
        self.progress_label.pack()

        # 日志区域
        log_frame = tk.LabelFrame(self.root, text="运行日志", font=("微软雅黑", 11, "bold"), padx=10, pady=5)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # 日志文本框
        self.log_text = tk.Text(log_frame, font=("Consolas", 9), height=8,
                               wrap=tk.WORD, bg="#fafafa")
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)

        # 初始化日志
        self.log("程序已启动")
        self.log("使用说明：")
        self.log("1. 点击每个位置的【选取】按钮设置坐标")
        self.log("2. 设置广告等待时间（默认32秒）")
        self.log("3. 点击【开始运行】启动自动化")

    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)

    def start_select(self, name):
        self.selecting = True
        self.current_select_index = name
        self.status_var.set(f"请点击屏幕上的 [{name}] 位置")
        self.log(f"开始选取 [{name}]...")
        self.root.iconify()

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

        # 检查是否全部设置完成
        all_set, _ = self.check_all_positions_set()
        if all_set:
            self.status_var.set("状态：准备就绪")
            self.status_label.config(fg="green")
            self.log("所有坐标已设置完成，可以开始运行！")

    def reset_positions(self):
        for name in self.positions:
            self.positions[name] = None
            self.position_vars[name].set("未设置")
        self.status_var.set("状态：等待配置")
        self.status_label.config(fg="orange")
        self.progress_var.set("")
        self.log("所有坐标已重置")

    def check_all_positions_set(self):
        for name, pos in self.positions.items():
            if pos is None:
                return False, name
        return True, None

    def start_running(self):
        ad_time = self.ad_time.get()
        if ad_time < 5 or ad_time > 120:
            messagebox.showerror("错误", "广告时间应在5-120秒之间！")
            return

        all_set, missing = self.check_all_positions_set()
        if not all_set:
            messagebox.showerror("错误", f"请先设置 [{missing}] 的位置！")
            return

        self.running = True
        self.current_loop = 0
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.reset_btn.config(state=tk.DISABLED)
        self.status_var.set("状态：运行中...")
        self.status_label.config(fg="red")
        self.log(f"开始自动运行（广告时间: {ad_time}秒）")

        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()

    def stop_running(self):
        self.running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.NORMAL)
        self.status_var.set("状态：已停止")
        self.status_label.config(fg="orange")
        self.progress_var.set("")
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
        before_color = pyautogui.pixel(right_pos[0], right_pos[1])
        self.click_position(right_pos, "关闭按钮(右上)")
        time.sleep(2)

        try:
            after_color = pyautogui.pixel(right_pos[0], right_pos[1])
            if before_color != after_color:
                self.log("右上角关闭成功")
                return
        except:
            self.log("右上角关闭成功")
            return

        self.log("右上角未成功，尝试左上角...")
        self.click_position(left_pos, "关闭按钮(左上)")
        time.sleep(1)

    def update_progress(self):
        loop_count = self.loop_count.get()
        if loop_count > 0:
            self.progress_var.set(f"进度: {self.current_loop} / {loop_count} 次")
        else:
            self.progress_var.set(f"已运行: {self.current_loop} 次")

    def save_config(self):
        """保存配置到文件"""
        config = {
            "positions": self.positions,
            "ad_time": self.ad_time.get(),
            "loop_count": self.loop_count.get()
        }
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            self.log(f"配置已保存到 {self.config_file}")
            messagebox.showinfo("成功", "配置已保存！")
        except Exception as e:
            self.log(f"保存配置失败: {e}")
            messagebox.showerror("错误", f"保存配置失败: {e}")

    def load_config(self):
        """从文件加载配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 加载坐标配置
                if "positions" in config:
                    for name, pos in config["positions"].items():
                        if name in self.positions:
                            self.positions[name] = pos
                            # 更新UI显示
                            if name in self.position_vars:
                                if pos:
                                    self.position_vars[name].set(f"({pos[0]}, {pos[1]})")
                                else:
                                    self.position_vars[name].set("未设置")
                
                # 加载时间设置
                if "ad_time" in config:
                    self.ad_time.set(config["ad_time"])
                
                # 加载循环次数
                if "loop_count" in config:
                    self.loop_count.set(config["loop_count"])
                
                self.log(f"已从 {self.config_file} 加载配置")
                
                # 检查是否全部设置完成
                all_set, _ = self.check_all_positions_set()
                if all_set:
                    self.status_var.set("状态：准备就绪")
                    self.status_label.config(fg="green")
                    self.log("所有坐标已设置完成，可以开始运行！")
            except Exception as e:
                self.log(f"加载配置失败: {e}")

    def run_loop(self):
        ad_time = self.ad_time.get()
        max_loops = self.loop_count.get()

        while self.running:
            try:
                self.current_loop += 1
                self.root.after(0, self.update_progress)

                if max_loops > 0 and self.current_loop > max_loops:
                    self.log(f"已完成 {max_loops} 次循环，自动停止")
                    self.root.after(0, self.stop_running)
                    break

                self.log(f"--- 第 {self.current_loop} 次循环开始 ---")

                self.log("点击触发广告按钮...")
                self.click_position(self.positions["触发广告按钮"], "触发广告按钮")
                time.sleep(1)

                self.log("点击确认按钮...")
                self.click_position(self.positions["确认按钮"], "确认按钮")
                time.sleep(1)

                self.status_var.set(f"等待广告({ad_time}秒)...")
                self.log(f"等待广告播放({ad_time}秒)...")
                time.sleep(ad_time)

                if not self.running:
                    break

                self.try_close_ad()
                time.sleep(1)

                if not self.running:
                    break

                self.log("点击翻倍按钮...")
                self.click_position(self.positions["翻倍按钮"], "翻倍按钮")
                time.sleep(1)

                self.status_var.set(f"等待翻倍广告({ad_time}秒)...")
                self.log(f"等待翻倍广告播放({ad_time}秒)...")
                time.sleep(ad_time)

                if not self.running:
                    break

                self.try_close_ad()
                time.sleep(1)

                self.log("点击翻倍确认按钮...")
                self.click_position(self.positions["翻倍确认按钮"], "翻倍确认按钮")
                time.sleep(1)

                self.log(f"第 {self.current_loop} 次循环完成！")

            except Exception as e:
                self.log(f"错误: {str(e)}")
                time.sleep(2)

def main():
    root = tk.Tk()
    app = AutoClicker(root)
    root.mainloop()

if __name__ == "__main__":
    main()
