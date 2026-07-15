#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code 一键安装配置工具
Windows 桌面 GUI 工具，帮助零命令行用户完成 Claude Code + DeepSeek 的环境搭建。
"""

import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import webbrowser
import threading

# ═══════════════════════════════════════════════════════════════
# 配色方案
# ═══════════════════════════════════════════════════════════════

PRIMARY       = "#4F46E5"   # 主色调：靛蓝
PRIMARY_DARK  = "#3730A3"   # 深色变体
PRIMARY_LIGHT = "#EEF2FF"   # 极浅背景
SUCCESS       = "#10B981"   # 成功
SUCCESS_LIGHT = "#ECFDF5"   # 成功浅背景
WARNING       = "#F59E0B"   # 警告
WARNING_LIGHT = "#FFFBEB"   # 警告浅背景
ERROR         = "#EF4444"   # 错误
ERROR_LIGHT   = "#FEF2F2"   # 错误浅背景
BG            = "#F1F5F9"   # 全局背景
CARD_BG       = "#FFFFFF"   # 卡片背景
TEXT_PRIMARY  = "#1E293B"   # 主文字
TEXT_SECONDARY= "#64748B"   # 次要文字
BORDER        = "#E2E8F0"   # 边框/分割线

# ═══════════════════════════════════════════════════════════════
# 占位符函数 —— 后续实现具体逻辑
# ═══════════════════════════════════════════════════════════════

NODE_VERSION_BUNDLED = "v24.18.0"
NODE_MIN_VERSION     = "v18.0.0"

def detect_nodejs():
    """占位符：检测本机 Node.js 版本。

    后续实现：subprocess.run(['node', '--version'], ...)
    返回值：(是否已安装: bool, 版本号: str, 错误信息: str)
    """
    pass

def install_nodejs(log_callback):
    """占位符：静默安装内置 Node.js MSI。

    后续实现：msiexec /i node-v24.18.0-x64.msi /qn ...
    log_callback(msg) 推送实时日志到 GUI。
    返回值：(成功: bool, 错误码: int, 消息: str)
    """
    pass

def install_claude_code(log_callback):
    """占位符：通过国内 npm 镜像安装 Claude Code。

    后续实现：
    1. npm config set registry https://registry.npmmirror.com
    2. npm install -g @anthropic-ai/claude-code
    log_callback(msg) 推送实时 npm 输出。
    返回值：(成功: bool, 错误信息: str)
    """
    pass

def save_api_key(api_key):
    """占位符：将 API Key 写入 ~/.claude/settings.json。

    后续实现：
    1. 确保 ~/.claude/ 目录存在
    2. 写入 settings.json，包含 ANTHROPIC_BASE_URL 等环境变量
    返回值：(成功: bool, 错误信息: str)
    """
    pass

def verify_claude():
    """占位符：验证 claude --version 能否正常执行。

    后续实现：subprocess.run(['claude', '--version'], ...)
    返回值：(成功: bool, 版本输出: str)
    """
    pass

def verify_api_key_connectivity(api_key):
    """占位符：验证 API Key 能否连通 DeepSeek 服务。

    后续实现：
    1. 发送 POST 请求到 https://api.deepseek.com/anthropic/v1/messages
       携带 Authorization: Bearer {api_key}
    2. 检查响应状态码和内容
    返回值：(成功: bool, 错误信息: str)
       - 成功时错误信息为空字符串
       - 失败时错误信息包含具体原因，如 "连接超时" / "401 无效的 API Key" / "DNS 解析失败" 等
    """
    pass

# ═══════════════════════════════════════════════════════════════
# 自定义步骤条组件（Canvas 绘制）
# ═══════════════════════════════════════════════════════════════

class StepIndicator(tk.Canvas):
    """自定义步骤条：圆点 + 连接线 + 标签，四步进度可视化。"""

    STEP_LABELS = ["检测环境", "安装 Claude Code", "配置 API Key", "完成"]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, height=80, bg=BG, highlightthickness=0, **kwargs)
        self._status = [0, 0, 0, 0]  # 0=未完成 1=当前 2=已完成
        self._status[0] = 1          # 第一步默认当前
        self.bind("<Configure>", self._redraw)

    def set_status(self, step_status: list):
        """更新步骤状态列表，e.g. [2, 2, 1, 0] = 第三步当前。"""
        self._status = step_status
        self._redraw()

    def _redraw(self, event=None):
        self.delete("all")
        w = self.winfo_width()
        if w < 100:
            return
        margin = 60
        step_w = (w - margin * 2) / 3
        y_center = 30
        r = 14  # 圆点半径

        for i in range(4):
            x = int(margin + i * step_w)
            status = self._status[i]

            # 圆点颜色
            if status == 2:      # 已完成
                fill, outline, text_color = SUCCESS, SUCCESS, SUCCESS
                symbol = "✓"
            elif status == 1:    # 当前
                fill, outline, text_color = PRIMARY, PRIMARY, PRIMARY
                symbol = str(i + 1)
            else:                # 未完成
                fill, outline, text_color = CARD_BG, BORDER, TEXT_SECONDARY
                symbol = str(i + 1)

            # 连接线（非最后一格）
            if i < 3:
                next_x = int(margin + (i + 1) * step_w)
                line_color = SUCCESS if status == 2 else BORDER
                self.create_line(x + r + 4, y_center, next_x - r - 4, y_center,
                                 fill=line_color, width=2, dash=(4, 3) if status != 2 else None)

            # 圆点
            self.create_oval(x - r, y_center - r, x + r, y_center + r,
                             fill=fill, outline=outline, width=2)
            self.create_text(x, y_center, text=symbol, fill=CARD_BG if status == 1 else text_color,
                             font=("Microsoft YaHei", 10, "bold"))

            # 标签
            label_color = TEXT_PRIMARY if status >= 1 else TEXT_SECONDARY
            font_weight = "bold" if status == 1 else "normal"
            self.create_text(x, y_center + 30, text=self.STEP_LABELS[i],
                             fill=label_color, font=("Microsoft YaHei", 10, font_weight))

# ═══════════════════════════════════════════════════════════════
# 各步骤左侧内容面板
# ═══════════════════════════════════════════════════════════════

class StepContentFrame(ttk.Frame):
    """管理四个步骤的左侧操作区，按当前步骤显示/隐藏对应面板。"""

    def __init__(self, parent, app_ref):
        super().__init__(parent, style="Card.TFrame")
        self.app = app_ref  # 主 App 引用，用于状态互通
        self.panels = []
        self._build_panels()
        self.show_panel(0)

    def _build_panels(self):
        # ── Step 0: 检测 Node.js 环境 ──
        p0 = ttk.Frame(self, style="Card.TFrame")
        ttk.Label(p0, text="Node.js 运行环境", font=("Microsoft YaHei", 16, "bold"),
                  foreground=TEXT_PRIMARY, background=CARD_BG).pack(anchor="w", pady=(10, 4))
        self.node_status_icon = ttk.Label(p0, text="⏳", font=("Microsoft YaHei", 36),
                                          background=CARD_BG, foreground=TEXT_SECONDARY)
        self.node_status_icon.pack(anchor="w", pady=(10, 4))
        self.node_status_text = ttk.Label(p0, text="尚未检测", font=("Microsoft YaHei", 12),
                                          background=CARD_BG, foreground=TEXT_SECONDARY)
        self.node_status_text.pack(anchor="w")
        self.node_version_label = ttk.Label(p0, text="", font=("Microsoft YaHei", 20, "bold"),
                                            background=CARD_BG, foreground=PRIMARY)
        self.node_version_label.pack(anchor="w", pady=(6, 0))

        btn_frame0 = ttk.Frame(p0, style="Card.TFrame")
        btn_frame0.pack(anchor="w", pady=(20, 10))
        self.btn_detect = ttk.Button(btn_frame0, text="🔍  开始检测",
                                     style="Accent.TButton",
                                     command=self.app.on_detect_nodejs)
        self.btn_detect.pack(side="left", padx=(0, 10))
        self.btn_install_node = ttk.Button(btn_frame0, text="📥  安装 Node.js",
                                           style="Accent.TButton",
                                           command=self.app.on_install_nodejs)
        self.panels.append(p0)

        # ── Step 1: 安装 Claude Code ──
        p1 = ttk.Frame(self, style="Card.TFrame")
        ttk.Label(p1, text="安装 Claude Code", font=("Microsoft YaHei", 16, "bold"),
                  foreground=TEXT_PRIMARY, background=CARD_BG).pack(anchor="w", pady=(10, 4))
        self.cc_status_icon = ttk.Label(p1, text="📦", font=("Microsoft YaHei", 36),
                                        background=CARD_BG)
        self.cc_status_icon.pack(anchor="w", pady=(10, 4))
        self.cc_status_text = ttk.Label(p1, text="准备通过国内 npm 镜像安装",
                                        font=("Microsoft YaHei", 12),
                                        background=CARD_BG, foreground=TEXT_SECONDARY)
        self.cc_status_text.pack(anchor="w")

        # 进度条
        self.cc_progress = ttk.Progressbar(p1, mode="indeterminate",
                                           style="Accent.Horizontal.TProgressbar")
        self.cc_progress.pack(anchor="w", fill="x", pady=(16, 4))
        self.cc_detail = ttk.Label(p1, text="", font=("Microsoft YaHei", 9),
                                   background=CARD_BG, foreground=TEXT_SECONDARY)
        self.cc_detail.pack(anchor="w")

        btn_frame1 = ttk.Frame(p1, style="Card.TFrame")
        btn_frame1.pack(anchor="w", pady=(20, 10))
        self.btn_install_cc = ttk.Button(btn_frame1, text="🚀  开始安装",
                                         style="Accent.TButton",
                                         command=self.app.on_install_claude)
        self.btn_install_cc.pack(side="left")
        self.panels.append(p1)

        # ── Step 2: 配置 API Key ──
        p2 = ttk.Frame(self, style="Card.TFrame")
        ttk.Label(p2, text="配置 DeepSeek API Key", font=("Microsoft YaHei", 16, "bold"),
                  foreground=TEXT_PRIMARY, background=CARD_BG).pack(anchor="w", pady=(10, 4))
        ttk.Label(p2, text="请输入你的 DeepSeek API Key",
                  font=("Microsoft YaHei", 12),
                  background=CARD_BG, foreground=TEXT_SECONDARY).pack(anchor="w", pady=(4, 12))

        # 输入区域
        entry_frame = tk.Frame(p2, bg=CARD_BG)
        entry_frame.pack(anchor="w", fill="x", pady=(0, 8))
        self.api_key_var = tk.StringVar()
        self.api_key_entry = tk.Entry(entry_frame, textvariable=self.api_key_var,
                                      show="•", font=("Consolas", 12),
                                      bg=CARD_BG, fg=TEXT_PRIMARY,
                                      insertbackground=PRIMARY,
                                      relief="solid", bd=1, highlightthickness=0)
        self.api_key_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.show_key_btn = ttk.Button(entry_frame, text="👁  显示",
                                       command=self._toggle_key_visibility)
        self.show_key_btn.pack(side="left", padx=(8, 0))
        self._key_visible = False

        # 格式校验反馈
        self.key_feedback = ttk.Label(p2, text="",
                                      font=("Microsoft YaHei", 9),
                                      background=CARD_BG)
        self.key_feedback.pack(anchor="w")
        # 实时校验 + 修改时清除历史验证结果
        self.api_key_var.trace_add("write", lambda *_: (
            self._validate_key_format(),
            self.connectivity_feedback.config(text=""),
        ))
        # 绑定回车键触发连通性验证
        self.api_key_entry.bind("<Return>", lambda e: self.app.on_verify_connectivity())

        # 连通性验证反馈
        self.connectivity_feedback = ttk.Label(p2, text="",
                                               font=("Microsoft YaHei", 10),
                                               background=CARD_BG)
        self.connectivity_feedback.pack(anchor="w", pady=(12, 0))

        # 按钮区
        btn_frame2 = ttk.Frame(p2, style="Card.TFrame")
        btn_frame2.pack(anchor="w", pady=(16, 10))
        self.btn_verify_key = ttk.Button(btn_frame2, text="🔗  连通性验证",
                                         style="Accent.TButton",
                                         command=self.app.on_verify_connectivity)
        self.btn_verify_key.pack(side="left", padx=(0, 10))
        self.btn_save_key = ttk.Button(btn_frame2, text="💾  保存配置（跳过验证）",
                                       command=self.app.on_save_api_key)
        self.btn_save_key.pack(side="left")
        self.panels.append(p2)

        # ── Step 3: 完成 ──
        p3 = ttk.Frame(self, style="Card.TFrame")
        self.done_icon = ttk.Label(p3, text="✅", font=("Microsoft YaHei", 48),
                                   background=CARD_BG)
        self.done_icon.pack(anchor="w", pady=(10, 4))
        self.done_title = ttk.Label(p3, text="安装完成！",
                                    font=("Microsoft YaHei", 18, "bold"),
                                    background=CARD_BG, foreground=SUCCESS)
        self.done_title.pack(anchor="w")
        self.done_detail = ttk.Label(p3, text="",
                                     font=("Microsoft YaHei", 11),
                                     background=CARD_BG, foreground=TEXT_SECONDARY,
                                     wraplength=380, justify="left")
        self.done_detail.pack(anchor="w", pady=(8, 4))

        btn_frame3 = ttk.Frame(p3, style="Card.TFrame")
        btn_frame3.pack(anchor="w", pady=(20, 10))
        ttk.Button(btn_frame3, text="🚪  退出", command=self.app.on_exit).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame3, text="💻  打开终端体验", style="Accent.TButton",
                   command=self.app.on_open_terminal).pack(side="left")
        self.panels.append(p3)

        # 全部放入 grid 同一位置，通过 lift 切换
        for i, panel in enumerate(self.panels):
            panel.place(in_=self, x=0, y=0, relwidth=1, relheight=1)

    def show_panel(self, index):
        self.panels[index].tkraise()

    def _toggle_key_visibility(self):
        self._key_visible = not self._key_visible
        self.api_key_entry.config(show="" if self._key_visible else "•")
        self.show_key_btn.config(text="🙈  隐藏" if self._key_visible else "👁  显示")

    def _validate_key_format(self):
        key = self.api_key_var.get().strip()
        if not key:
            self.key_feedback.config(text="", foreground=TEXT_SECONDARY)
        elif len(key) < 20:
            self.key_feedback.config(text="⚠ API Key 长度不足 20 个字符", foreground=WARNING)
        elif any(c.isspace() for c in key) or any(ord(c) < 32 for c in key):
            self.key_feedback.config(text="⚠ API Key 包含空格或控制字符", foreground=ERROR)
        else:
            self.key_feedback.config(text="✓ 格式校验通过", foreground=SUCCESS)

# ═══════════════════════════════════════════════════════════════
# 右侧信息面板
# ═══════════════════════════════════════════════════════════════

class InfoPanel(ttk.Frame):
    """右侧信息面板，根据当前步骤显示对应的提示和引导。"""

    INFO = [
        {  # Step 0
            "icon": "⚙️",
            "title": "第一步：Node.js 环境",
            "desc": (
                "Claude Code 是基于 Node.js 运行的命令行工具，"
                "需要先安装 Node.js 运行环境。\n\n"
                f"本工具内置了 Node.js {NODE_VERSION_BUNDLED} "
                "离线安装包，全程无需联网下载。"
            ),
            "tips": [
                "检测快则一秒，慢则三秒",
                "已安装且版本达标则自动跳过",
                "旧版本会提示你确认后再升级",
            ],
        },
        {  # Step 1
            "icon": "📦",
            "title": "第二步：安装 Claude Code",
            "desc": (
                "通过 npm 安装 Claude Code 命令行工具，"
                "使用国内镜像 registry.npmmirror.com，\n"
                "全程无需翻墙，几分钟即可完成。"
            ),
            "tips": [
                "安装过程约 1-3 分钟，请耐心等待",
                "日志区会实时显示安装进度",
                "如果失败，请检查网络连接后重试",
            ],
        },
        {  # Step 2
            "icon": "🔑",
            "title": "第三步：配置 API Key",
            "desc": (
                "Claude Code 将通过 DeepSeek 提供的 "
                "Anthropic 兼容接口来运行。\n\n"
                "你需要一个 DeepSeek API Key，"
                "可前往 DeepSeek 控制台获取。"
            ),
            "tips": [
                "点击「连通性验证」测试 Key 是否可用",
                "验证通过将自动保存并进入下一步",
                "验证失败会显示具体原因，不会丢失输入",
                "API Key 只保存在本机，不会上传",
                "后续可在 ~/.claude/settings.json 中修改",
            ],
            "link": ("🔗 前往 DeepSeek 控制台获取 Key →",
                     "https://platform.deepseek.com/api_keys"),
        },
        {  # Step 3
            "icon": "🎉",
            "title": "一切就绪！",
            "desc": (
                "Claude Code 已安装完成，DeepSeek API Key 已配置。\n\n"
                "现在可以在任意位置打开命令行，\n"
                "输入 claude 开始使用。\n\n"
                "本工具可以安全删除，\n"
                "不影响 Claude Code 的正常使用。"
            ),
            "tips": [
                "打开终端（cmd 或 PowerShell）",
                "输入 claude 并回车",
                "开始你的 AI 编程之旅！",
            ],
        },
    ]

    def __init__(self, parent):
        super().__init__(parent, style="Card.TFrame")
        self._widgets = []
        self._build()

    def _build(self):
        # 图标
        self.icon_label = ttk.Label(self, text="", font=("Microsoft YaHei", 40),
                                    background=CARD_BG)
        self.icon_label.pack(anchor="center", pady=(20, 8))

        # 标题
        self.title_label = ttk.Label(self, text="", font=("Microsoft YaHei", 14, "bold"),
                                     background=CARD_BG, foreground=TEXT_PRIMARY,
                                     wraplength=280, justify="center")
        self.title_label.pack(anchor="center", pady=(0, 8))

        # 分割线
        self.sep = tk.Frame(self, height=1, bg=BORDER)
        self.sep.pack(fill="x", padx=20, pady=(0, 8))

        # 描述
        self.desc_label = ttk.Label(self, text="", font=("Microsoft YaHei", 10),
                                    background=CARD_BG, foreground=TEXT_SECONDARY,
                                    wraplength=280, justify="left")
        self.desc_label.pack(anchor="center", padx=16, pady=(0, 6))

        # 小贴士
        self.tips_frame = ttk.Frame(self, style="Card.TFrame")
        self.tips_frame.pack(anchor="center", fill="x", padx=16, pady=(4, 0))

        # 链接（仅 Step 2 用到）
        self.link_label = ttk.Label(self, text="", font=("Microsoft YaHei", 10, "underline"),
                                    background=CARD_BG, foreground=PRIMARY, cursor="hand2")
        self.link_label.pack(anchor="center", pady=(10, 16))

    def update_for_step(self, index: int):
        info = self.INFO[index]
        self.icon_label.config(text=info["icon"])
        self.title_label.config(text=info["title"])
        self.desc_label.config(text=info["desc"])

        # 重建小贴士
        for w in self.tips_frame.winfo_children():
            w.destroy()
        for tip in info["tips"]:
            ttk.Label(self.tips_frame, text=f"💡 {tip}",
                      font=("Microsoft YaHei", 9),
                      background=CARD_BG, foreground=TEXT_SECONDARY,
                      wraplength=270, justify="left").pack(anchor="w", pady=2)

        # 链接
        if "link" in info:
            text, url = info["link"]
            self.link_label.config(text=text)
            self.link_label.bind("<Button-1>", lambda e: webbrowser.open(url))
            self.link_label.pack(anchor="center", pady=(10, 16))
        else:
            self.link_label.pack_forget()

# ═══════════════════════════════════════════════════════════════
# 日志面板
# ═══════════════════════════════════════════════════════════════

class LogPanel(ttk.LabelFrame):
    """底部日志区：可滚动、可复制。"""

    def __init__(self, parent):
        super().__init__(parent, text="  安装日志  ", padding=(8, 4))
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.text = tk.Text(self, height=8, wrap="word",
                            font=("Consolas", 9),
                            bg="#1E293B", fg="#E2E8F0",
                            insertbackground="#E2E8F0",
                            relief="flat", borderwidth=0,
                            padx=8, pady=6,
                            state="disabled")
        self.text.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.text.configure(yscrollcommand=scrollbar.set)

        # 左下角操作按钮
        btn_row = ttk.Frame(self)
        btn_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(btn_row, text="📋  复制日志", command=self.copy_log).pack(side="left")
        ttk.Button(btn_row, text="🗑  清空", command=self.clear_log).pack(side="left", padx=(8, 0))
        self.line_count_label = ttk.Label(btn_row, text="0 行",
                                          font=("Microsoft YaHei", 9),
                                          foreground=TEXT_SECONDARY)
        self.line_count_label.pack(side="right")
        self._line_count = 0

    def write(self, msg: str):
        """追加一行日志。"""
        self.text.configure(state="normal")
        self.text.insert("end", msg + "\n")
        self.text.see("end")
        self.text.configure(state="disabled")
        self._line_count += 1
        self.line_count_label.config(text=f"{self._line_count} 行")

    def clear_log(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")
        self._line_count = 0
        self.line_count_label.config(text="0 行")

    def copy_log(self):
        text = self.text.get("1.0", "end-1c")
        if text.strip():
            self.text.clipboard_clear()
            self.text.clipboard_append(text)
            self.write("[系统] 日志已复制到剪贴板")
        else:
            messagebox.showinfo("提示", "日志为空，没有可复制的内容。")

# ═══════════════════════════════════════════════════════════════
# 主应用
# ═══════════════════════════════════════════════════════════════

class App:
    """主应用窗口，管理所有 UI 组件和步骤切换。"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Claude Code 一键安装配置工具")
        self.root.geometry("900x620")
        self.root.minsize(800, 550)
        self.root.configure(bg=BG)

        # 居中显示
        self.root.update_idletasks()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        w, h = 900, 620
        self.root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

        # 当前步骤
        self.current_step = 0
        self.steps_status = [1, 0, 0, 0]  # 0=未开始 1=当前 2=已完成

        # 主题
        self._setup_theme()
        self._build_ui()

        # 写一条启动日志
        self.log.write("[系统] 工具启动，等待操作...")

    def _setup_theme(self):
        style = ttk.Style()
        available = style.theme_names()
        # clam 在所有平台可用且支持充分自定义
        style.theme_use("clam" if "clam" in available else available[0])

        # 全局字体
        default_font = ("Microsoft YaHei", 10)
        self.root.option_add("*Font", default_font)

        # 卡片 Frame
        style.configure("Card.TFrame", background=CARD_BG)

        # 普通按钮
        style.configure("TButton",
                        font=("Microsoft YaHei", 10),
                        padding=(16, 6),
                        borderwidth=0,
                        relief="flat")
        style.map("TButton",
                  background=[("active", "#E2E8F0")])

        # 主按钮（蓝色）
        style.configure("Accent.TButton",
                        font=("Microsoft YaHei", 10, "bold"),
                        padding=(16, 6),
                        borderwidth=0,
                        relief="flat",
                        background=PRIMARY,
                        foreground="white")
        style.map("Accent.TButton",
                  background=[("active", PRIMARY_DARK), ("disabled", BORDER)],
                  foreground=[("disabled", TEXT_SECONDARY)])

        # 成功按钮（绿色）
        style.configure("Success.TButton",
                        font=("Microsoft YaHei", 10, "bold"),
                        padding=(16, 6),
                        borderwidth=0,
                        relief="flat",
                        background=SUCCESS,
                        foreground="white")
        style.map("Success.TButton",
                  background=[("active", "#059669"), ("disabled", BORDER)])

        # 进度条
        style.configure("Accent.Horizontal.TProgressbar",
                        background=PRIMARY,
                        troughcolor=BORDER)

    def _build_ui(self):
        # ── 顶部标题栏 ──
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(16, 0))
        tk.Label(header, text="Claude Code 一键安装配置工具",
                 font=("Microsoft YaHei", 18, "bold"),
                 fg=TEXT_PRIMARY, bg=BG).pack(anchor="w")
        tk.Label(header, text="零命令行 · 全程国内网络 · 傻瓜式操作",
                 font=("Microsoft YaHei", 10),
                 fg=TEXT_SECONDARY, bg=BG).pack(anchor="w", pady=(2, 0))

        # ── 步骤条 ──
        self.step_indicator = StepIndicator(self.root)
        self.step_indicator.pack(fill="x", padx=24, pady=(8, 0))

        # ── 主内容区：左侧内容 + 右侧信息 ──
        main_area = tk.Frame(self.root, bg=BG)
        main_area.pack(fill="both", expand=True, padx=24, pady=(8, 8))
        main_area.columnconfigure(0, weight=6)  # 左侧 60%
        main_area.columnconfigure(1, weight=4)  # 右侧 40%
        main_area.rowconfigure(0, weight=1)

        # 左侧：步骤操作区
        left_container = ttk.Frame(main_area, style="Card.TFrame", padding=(20, 16))
        left_container.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        left_container.rowconfigure(0, weight=1)
        left_container.columnconfigure(0, weight=1)
        self.step_content = StepContentFrame(left_container, self)
        self.step_content.grid(row=0, column=0, sticky="nsew")

        # 右侧：信息面板
        right_container = ttk.Frame(main_area, style="Card.TFrame", padding=(0, 0))
        right_container.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        right_container.rowconfigure(0, weight=1)
        right_container.columnconfigure(0, weight=1)
        self.info_panel = InfoPanel(right_container)
        self.info_panel.grid(row=0, column=0, sticky="nsew")
        self.info_panel.update_for_step(0)

        # ── 日志区 ──
        self.log = LogPanel(self.root)
        self.log.pack(fill="x", padx=24, pady=(0, 4))

        # ── 底部按钮栏 ──
        btn_bar = tk.Frame(self.root, bg=BG)
        btn_bar.pack(fill="x", padx=24, pady=(0, 12))

        self.btn_back = ttk.Button(btn_bar, text="◀  上一步",
                                   command=self.on_back)
        self.btn_back.pack(side="left")

        ttk.Button(btn_bar, text="🚪  退出", command=self.on_exit).pack(side="right")

        self.btn_next = ttk.Button(btn_bar, text="下一步  ▶",
                                   style="Accent.TButton",
                                   command=self.on_next)
        self.btn_next.pack(side="right", padx=(0, 10))

        self._update_nav_buttons()

    # ═══════════════════════════════════════════════════════════
    # 导航逻辑
    # ═══════════════════════════════════════════════════════════

    def _update_nav_buttons(self):
        self.btn_back.config(state="normal" if self.current_step > 0 else "disabled")
        if self.current_step < 3:
            self.btn_next.config(text="下一步  ▶", state="normal")
        else:
            self.btn_next.config(text="完成  ✨", state="disabled")

    def _set_step(self, index: int):
        self.current_step = index
        self.steps_status = [2 if i < index else (1 if i == index else 0) for i in range(4)]
        self.step_indicator.set_status(self.steps_status)
        self.step_content.show_panel(index)
        self.info_panel.update_for_step(index)
        self._update_nav_buttons()

    def on_back(self):
        if self.current_step > 0:
            self._set_step(self.current_step - 1)

    def on_next(self):
        if self.current_step < 3:
            self._set_step(self.current_step + 1)

    def on_exit(self):
        if messagebox.askyesno("退出确认", "确定要退出安装工具吗？\n\n已完成的步骤不会受影响。"):
            self.root.destroy()

    # ═══════════════════════════════════════════════════════════
    # 各步骤业务逻辑（占位符）
    # ═══════════════════════════════════════════════════════════

    def on_detect_nodejs(self):
        """Step 0: 检测 Node.js 环境。"""
        sc = self.step_content
        self.log.write("[检测] 开始检测本机 Node.js 环境...")

        def _run():
            import time
            self.root.after(0, lambda: sc.btn_detect.config(state="disabled"))
            time.sleep(0.8)  # 模拟检测耗时

            # TODO: 替换为 detect_nodejs() 实际调用
            # installed, version, error = detect_nodejs()
            installed, version = False, ""  # 占位：模拟未安装

            if installed:
                self.root.after(0, lambda: self._on_detect_success(version))
            else:
                self.root.after(0, self._on_detect_not_found)

        threading.Thread(target=_run, daemon=True).start()

    def _on_detect_success(self, version):
        sc = self.step_content
        sc.btn_detect.config(state="normal")
        sc.node_status_icon.config(text="✅", foreground=SUCCESS)
        sc.node_status_text.config(
            text=f"Node.js 已安装，版本达标",
            foreground=SUCCESS)
        sc.node_version_label.config(text=version)
        self.log.write(f"[检测] ✓ Node.js 已安装，版本 {version}，跳过安装")
        sc.btn_detect.pack_forget()
        sc.btn_install_node.pack_forget()
        # 标记完成，自动跳到下一步
        self._set_step(1)

    def _on_detect_not_found(self):
        sc = self.step_content
        sc.btn_detect.config(state="normal")
        sc.node_status_icon.config(text="❌", foreground=ERROR)
        sc.node_status_text.config(
            text="未检测到 Node.js，需要安装",
            foreground=TEXT_SECONDARY)
        sc.node_version_label.config(
            text=f"内置版本：{NODE_VERSION_BUNDLED}",
            foreground=PRIMARY)
        sc.btn_detect.pack_forget()
        sc.btn_install_node.pack(anchor="w", pady=(20, 10))
        self.log.write("[检测] ✗ 本机未安装 Node.js，请点击安装按钮")

    def on_install_nodejs(self):
        """Step 0: 安装内置 Node.js MSI。"""
        sc = self.step_content
        sc.btn_install_node.config(state="disabled")
        self.log.write(f"[安装] 开始安装 Node.js {NODE_VERSION_BUNDLED}（离线 MSI）...")
        self.log.write("[安装] ⚠ 将弹出 UAC 窗口，请点击「是」授权安装")

        # TODO: 替换为 install_nodejs(lambda msg: self.root.after(0, self.log.write, msg))
        # success, code, message = install_nodejs(...)
        messagebox.showinfo("占位符",
                            "此处将执行 Node.js MSI 静默安装。\n\n"
                            "后续实现：\n"
                            "1. 检测 node-v24.18.0-x64.msi 是否存在\n"
                            "2. subprocess.run msiexec /i ...\n"
                            "3. 从注册表刷新 PATH\n"
                            "4. 验证 node --version")

        # 占位：模拟安装成功
        self.log.write("[安装] ✓ Node.js 安装成功")
        sc.node_status_icon.config(text="✅", foreground=SUCCESS)
        sc.node_status_text.config(text="Node.js 安装完成", foreground=SUCCESS)
        sc.btn_install_node.pack_forget()
        self._set_step(1)

    def on_install_claude(self):
        """Step 1: 安装 Claude Code。"""
        sc = self.step_content
        sc.btn_install_cc.config(state="disabled")
        sc.cc_progress.start(10)
        self.log.write("[安装] 设置 npm registry → https://registry.npmmirror.com")
        self.log.write("[安装] npm install -g @anthropic-ai/claude-code ...")

        # TODO: 替换为 install_claude_code(lambda msg: self.root.after(0, self.log.write, msg))
        # success, error = install_claude_code(...)
        messagebox.showinfo("占位符",
                            "此处将安装 Claude Code。\n\n"
                            "后续实现：\n"
                            "1. npm config set registry ...\n"
                            "2. npm install -g @anthropic-ai/claude-code\n"
                            "3. 捕获 stdout/stderr 实时输出到日志\n"
                            "4. 验证 claude --version")

        # 占位：模拟安装成功
        sc.cc_progress.stop()
        sc.cc_status_icon.config(text="✅", foreground=SUCCESS)
        sc.cc_status_text.config(text="Claude Code 安装成功", foreground=SUCCESS)
        sc.cc_detail.config(text="")
        sc.cc_progress.pack_forget()
        self.log.write("[安装] ✓ Claude Code 安装成功")
        self._set_step(2)

    def on_verify_connectivity(self):
        """Step 2: 连通性验证 → 通过则自动保存并跳转，失败则提示并停留。"""
        sc = self.step_content
        key = sc.api_key_var.get().strip()

        # 格式预检
        if len(key) < 20:
            sc.connectivity_feedback.config(
                text="⚠ 请先输入完整的 API Key（至少 20 个字符）",
                foreground=WARNING)
            return
        if any(c.isspace() for c in key) or any(ord(c) < 32 for c in key):
            sc.connectivity_feedback.config(
                text="⚠ API Key 包含空格或非法控制字符",
                foreground=ERROR)
            return

        # 进入验证状态
        sc.btn_verify_key.config(state="disabled")
        sc.btn_save_key.config(state="disabled")
        sc.connectivity_feedback.config(
            text="⏳ 正在验证连通性，请稍候...",
            foreground=PRIMARY)
        self.log.write("[验证] 正在测试 DeepSeek API 连通性...")

        def _run():
            import time
            time.sleep(0.6)  # 模拟网络延迟

            # TODO: 替换为 verify_api_key_connectivity(key)
            # success, error_msg = verify_api_key_connectivity(key)
            success, error_msg = True, ""  # 占位：模拟验证通过
            # 模拟失败场景可改为：success, error_msg = False, "连接超时：无法访问 api.deepseek.com"

            if success:
                self.root.after(0, self._on_connectivity_pass)
            else:
                self.root.after(0, lambda: self._on_connectivity_fail(error_msg))

        threading.Thread(target=_run, daemon=True).start()

    def _on_connectivity_pass(self):
        """连通性验证通过 → 自动保存配置 → 跳转到完成页。"""
        sc = self.step_content
        key = sc.api_key_var.get().strip()

        sc.connectivity_feedback.config(
            text="✓ 连通性验证通过，正在保存配置...",
            foreground=SUCCESS)
        self.log.write("[验证] ✓ DeepSeek API 连通性验证通过")

        # TODO: 替换为 save_api_key(key) 实际调用
        # success, error = save_api_key(key)
        self.log.write("[配置] 正在写入 ~/.claude/settings.json ...")
        self.log.write("[配置] ✓ 配置已写入 ~/.claude/settings.json")

        sc.btn_verify_key.config(state="disabled")
        sc.btn_save_key.config(state="disabled")
        sc.api_key_entry.config(state="disabled")

        # 更新完成页面详情
        sc.done_detail.config(
            text="Claude Code 已安装完成\n"
                 "DeepSeek API Key 已配置且验证通过\n\n"
                 "现在可以在任意位置打开命令行\n"
                 "输入 claude 开始使用。\n\n"
                 "本工具可以安全删除，\n"
                 "不影响 Claude Code 的正常使用。")
        self._set_step(3)

    def _on_connectivity_fail(self, error_msg):
        """连通性验证失败 → 显示错误信息，停留在当前步骤。"""
        sc = self.step_content
        sc.connectivity_feedback.config(
            text=f"✗ 连接失败：{error_msg}",
            foreground=ERROR)
        self.log.write(f"[验证] ✗ 连通性验证失败：{error_msg}")

        sc.btn_verify_key.config(state="normal")
        sc.btn_save_key.config(state="normal")
        # 恢复格式校验状态（不覆盖连通性反馈，但用户修改 key 时会自动清除）

    def on_save_api_key(self):
        """Step 2: 保存 API Key 到 settings.json。"""
        sc = self.step_content
        key = sc.api_key_var.get().strip()

        if len(key) < 20:
            messagebox.showwarning("格式校验", "API Key 长度不足，请检查后重试。")
            return
        if any(c.isspace() for c in key) or any(ord(c) < 32 for c in key):
            messagebox.showwarning("格式校验",
                                   "API Key 包含空格或非法控制字符，请检查后重试。")
            return

        self.log.write("[配置] 正在写入 ~/.claude/settings.json ...")

        # TODO: 替换为 save_api_key(key)
        # success, error = save_api_key(key)
        messagebox.showinfo("占位符",
                            "此处将保存 API Key 配置。\n\n"
                            "后续实现：\n"
                            "1. 确保 ~/.claude/ 目录存在\n"
                            "2. 写入 settings.json：\n"
                            "   - ANTHROPIC_BASE_URL\n"
                            "   - ANTHROPIC_AUTH_TOKEN\n"
                            "   - ANTHROPIC_MODEL\n"
                            "   - ANTHROPIC_SMALL_FAST_MODEL\n"
                            "3. 验证文件写入成功")

        self.log.write("[配置] ✓ 配置已写入 ~/.claude/settings.json")
        sc.btn_save_key.config(state="disabled")
        self._set_step(3)

        # 更新完成页面的详情
        sc.done_detail.config(
            text="Claude Code 已安装完成\n"
                 "DeepSeek API Key 已配置\n\n"
                 "现在可以在任意位置打开命令行\n"
                 "输入 claude 开始使用。\n\n"
                 "本工具可以安全删除，\n"
                 "不影响 Claude Code 的正常使用。")

    def on_open_terminal(self):
        """Step 3: 打开终端。"""
        # TODO: 用 subprocess 启动 cmd / PowerShell
        messagebox.showinfo("占位符", "此处将打开系统终端（cmd 或 PowerShell）。\n用户可以输入 claude 开始使用。")

    def run(self):
        self.root.mainloop()

# ═══════════════════════════════════════════════════════════════
# 入口
# ═══════════════════════════════════════════════════════════════

def main():
    app = App()
    app.run()

if __name__ == "__main__":
    main()
