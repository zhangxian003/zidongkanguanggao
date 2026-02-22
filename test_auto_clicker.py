"""
自动看广告工具 - 自动化测试脚本
功能测试：界面元素检查、按钮响应、配置验证
"""
import tkinter as tk
from tkinter import ttk
import threading
import time
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from auto_clicker import AutoClicker


class AutoClickerTester:
    def __init__(self):
        self.test_results = []
        self.app = None
        self.root = None

    def log_test(self, test_name, passed, message=""):
        """记录测试结果"""
        result = "✓ 通过" if passed else "✗ 失败"
        self.test_results.append({
            "name": test_name,
            "passed": passed,
            "message": message
        })
        print(f"[{result}] {test_name}: {message}")
        return passed

    def test_window_creation(self):
        """测试窗口创建"""
        try:
            self.root = tk.Tk()
            self.app = AutoClicker(self.root)
            time.sleep(0.5)
            
            # 检查窗口标题
            title = self.root.title()
            passed = "自动看广告工具" in title
            self.log_test("窗口创建", passed, f"窗口标题: {title}")
            return passed
        except Exception as e:
            self.log_test("窗口创建", False, str(e))
            return False

    def test_window_geometry(self):
        """测试窗口尺寸"""
        try:
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            passed = width > 0 and height > 0
            self.log_test("窗口尺寸", passed, f"宽度: {width}, 高度: {height}")
            return passed
        except Exception as e:
            self.log_test("窗口尺寸", False, str(e))
            return False

    def test_position_config(self):
        """测试位置配置区域"""
        try:
            # 检查6个位置配置项
            expected_positions = [
                "触发广告按钮",
                "确认按钮",
                "关闭按钮(右上)",
                "关闭按钮(左上)",
                "翻倍按钮",
                "翻倍确认按钮"
            ]
            
            all_exist = True
            for pos_name in expected_positions:
                if pos_name not in self.app.position_vars:
                    all_exist = False
                    break
            
            self.log_test("位置配置项", all_exist, f"找到 {len(self.app.position_vars)} 个配置项")
            return all_exist
        except Exception as e:
            self.log_test("位置配置项", False, str(e))
            return False

    def test_time_setting(self):
        """测试时间设置"""
        try:
            default_time = self.app.ad_time.get()
            passed = 5 <= default_time <= 120
            self.log_test("时间设置", passed, f"默认值: {default_time}秒")
            return passed
        except Exception as e:
            self.log_test("时间设置", False, str(e))
            return False

    def test_loop_count_setting(self):
        """测试循环次数设置"""
        try:
            default_loop = self.app.loop_count.get()
            # 循环次数默认为0（无限循环）
            passed = default_loop >= 0
            self.log_test("循环次数设置", passed, f"默认值: {default_loop}次 (0=无限)")
            return passed
        except Exception as e:
            self.log_test("循环次数设置", False, str(e))
            return False

    def test_buttons(self):
        """测试按钮状态"""
        try:
            # 检查开始按钮 - 需要转换为字符串比较
            start_state = str(self.app.start_btn.cget('state'))
            # 检查停止按钮
            stop_state = str(self.app.stop_btn.cget('state'))
            # 检查重置按钮
            reset_state = str(self.app.reset_btn.cget('state'))
            
            # tkinter 中状态值：'normal', 'disabled', 'active'
            start_available = start_state == 'normal'
            stop_disabled = stop_state == 'disabled'
            reset_available = reset_state == 'normal'
            
            passed = start_available and stop_disabled and reset_available
            self.log_test("按钮状态", passed, 
                        f"开始: {start_state}(可用:{start_available}), "
                        f"停止: {stop_state}(禁用:{stop_disabled}), "
                        f"重置: {reset_state}(可用:{reset_available})")
            return passed
        except Exception as e:
            self.log_test("按钮状态", False, str(e))
            return False

    def test_log_area(self):
        """测试日志区域"""
        try:
            # 检查日志文本框是否存在
            log_exists = hasattr(self.app, 'log_text')
            
            # 测试添加日志
            if log_exists:
                self.app.log("测试日志消息")
                log_content = self.app.log_text.get("1.0", tk.END)
                has_content = "测试日志消息" in log_content
            else:
                has_content = False
            
            passed = log_exists and has_content
            self.log_test("日志区域", passed, "日志功能正常" if passed else "日志功能异常")
            return passed
        except Exception as e:
            self.log_test("日志区域", False, str(e))
            return False

    def test_status_display(self):
        """测试状态显示"""
        try:
            current_status = self.app.status_var.get()
            passed = len(current_status) > 0
            self.log_test("状态显示", passed, f"当前状态: {current_status}")
            return passed
        except Exception as e:
            self.log_test("状态显示", False, str(e))
            return False

    def test_progress_display(self):
        """测试进度显示"""
        try:
            # 检查进度变量是否存在
            has_progress = hasattr(self.app, 'progress_var')
            passed = has_progress
            self.log_test("进度显示", passed, "进度显示功能存在" if passed else "进度显示功能缺失")
            return passed
        except Exception as e:
            self.log_test("进度显示", False, str(e))
            return False

    def test_layout_visibility(self):
        """测试布局可见性"""
        try:
            # 等待分割位置设置完成
            self.root.after(200, lambda: None)
            self.root.update()
            
            # 获取窗口尺寸
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            
            # 检查 PanedWindow 的分割位置
            sash_pos = self.app.paned.sashpos(0)
            
            # 如果分割位置为0（未设置），手动调用设置
            if sash_pos == 0:
                self.app._set_sash_position()
                self.root.update()
                sash_pos = self.app.paned.sashpos(0)
            
            # 分割位置应该合理（配置区域应该可见）
            passed = sash_pos > 200 and sash_pos < height - 100
            self.log_test("布局可见性", passed, 
                        f"窗口: {width}x{height}, 分割位置: {sash_pos}")
            return passed
        except Exception as e:
            self.log_test("布局可见性", False, str(e))
            return False

    def test_spinbox_range(self):
        """测试时间输入范围"""
        try:
            # 测试有效值
            self.app.ad_time.set(30)
            val1 = self.app.ad_time.get()
            
            # 测试边界值
            self.app.ad_time.set(5)
            val2 = self.app.ad_time.get()
            
            self.app.ad_time.set(120)
            val3 = self.app.ad_time.get()
            
            passed = val1 == 30 and val2 == 5 and val3 == 120
            self.log_test("时间范围", passed, 
                        f"测试值: 30={val1}, 5={val2}, 120={val3}")
            return passed
        except Exception as e:
            self.log_test("时间范围", False, str(e))
            return False

    def test_loop_spinbox_range(self):
        """测试循环次数输入范围"""
        try:
            # 测试有效值
            self.app.loop_count.set(10)
            val1 = self.app.loop_count.get()
            
            # 测试0值（无限循环）
            self.app.loop_count.set(0)
            val2 = self.app.loop_count.get()
            
            # 测试大值
            self.app.loop_count.set(999)
            val3 = self.app.loop_count.get()
            
            passed = val1 == 10 and val2 == 0 and val3 == 999
            self.log_test("循环次数范围", passed, 
                        f"测试值: 10={val1}, 0={val2}, 999={val3}")
            return passed
        except Exception as e:
            self.log_test("循环次数范围", False, str(e))
            return False

    def test_reset_function(self):
        """测试重置功能"""
        try:
            # 先设置一些值
            self.app.positions["触发广告按钮"] = (100, 200)
            self.app.position_vars["触发广告按钮"].set("(100, 200)")
            
            # 调用重置
            self.app.reset_positions()
            
            # 检查是否重置
            pos_reset = self.app.positions["触发广告按钮"] is None
            var_reset = self.app.position_vars["触发广告按钮"].get() == "未设置"
            
            passed = pos_reset and var_reset
            self.log_test("重置功能", passed, "坐标已重置" if passed else "坐标未重置")
            return passed
        except Exception as e:
            self.log_test("重置功能", False, str(e))
            return False

    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 60)
        print("自动看广告工具 - 自动化测试")
        print("=" * 60)
        print()

        # 基础测试
        self.test_window_creation()
        self.test_window_geometry()
        
        # 功能测试
        self.test_position_config()
        self.test_time_setting()
        self.test_loop_count_setting()
        self.test_buttons()
        self.test_log_area()
        self.test_status_display()
        self.test_progress_display()
        self.test_layout_visibility()
        self.test_spinbox_range()
        self.test_loop_spinbox_range()
        self.test_reset_function()

        # 打印测试报告
        self.print_report()

    def print_report(self):
        """打印测试报告"""
        print()
        print("=" * 60)
        print("测试报告")
        print("=" * 60)
        
        passed_count = sum(1 for r in self.test_results if r["passed"])
        failed_count = len(self.test_results) - passed_count
        
        print(f"总测试数: {len(self.test_results)}")
        print(f"通过: {passed_count}")
        print(f"失败: {failed_count}")
        print()
        
        if failed_count > 0:
            print("失败的测试:")
            for r in self.test_results:
                if not r["passed"]:
                    print(f"  - {r['name']}: {r['message']}")
        
        print()
        print("=" * 60)
        
        # 关闭窗口
        if self.root:
            self.root.after(1000, self.root.destroy)
            self.root.mainloop()


def continuous_test(duration_minutes=5):
    """持续测试 - 多次启动和测试"""
    print(f"开始持续测试，时长: {duration_minutes}分钟")
    print()
    
    start_time = time.time()
    test_count = 0
    
    while time.time() - start_time < duration_minutes * 60:
        test_count += 1
        print(f"\n{'='*60}")
        print(f"第 {test_count} 次测试")
        print(f"{'='*60}")
        
        tester = AutoClickerTester()
        tester.run_all_tests()
        
        # 等待一段时间再开始下一次测试
        time.sleep(2)
    
    print(f"\n持续测试完成，共执行 {test_count} 次测试")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='自动看广告工具测试脚本')
    parser.add_argument('--continuous', '-c', action='store_true', 
                       help='持续测试模式')
    parser.add_argument('--duration', '-d', type=int, default=5,
                       help='持续测试时长（分钟），默认5分钟')
    
    args = parser.parse_args()
    
    if args.continuous:
        continuous_test(args.duration)
    else:
        tester = AutoClickerTester()
        tester.run_all_tests()
