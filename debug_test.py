import tkinter as tk
from tkinter import ttk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from auto_clicker import AutoClicker

root = tk.Tk()
app = AutoClicker(root)
root.update()

start_state = app.start_btn.cget('state')
stop_state = app.stop_btn.cget('state')

print(f"开始按钮状态: '{start_state}' (类型: {type(start_state)})")
print(f"停止按钮状态: '{stop_state}' (类型: {type(stop_state)})")
print(f"tk.DISABLED: '{tk.DISABLED}'")
print(f"开始 == 'normal': {start_state == 'normal'}")
print(f"停止 == 'disabled': {stop_state == 'disabled'}")
print(f"停止 == tk.DISABLED: {stop_state == tk.DISABLED}")

# 检查实际值
print(f"\n实际值 repr:")
print(f"开始: {repr(start_state)}")
print(f"停止: {repr(stop_state)}")

root.destroy()
