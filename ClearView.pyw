#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中间件 JSON 表格查看器（通用版）
- 12tuple格式 → 12列专用表格
- 其他格式 → 自动识别字段名，动态展示
双击运行，直接看到表格样式
"""

import json
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from datetime import datetime

# ========== 基础路径（兼容 exe 打包环境） ==========
if getattr(sys, 'frozen', False):
    _BASE = sys._MEIPASS
else:
    _BASE = os.path.dirname(os.path.abspath(__file__))

# ========== 应用图标 ==========
_ICO_PATH = os.path.join(_BASE, "icons", "ClearView.ico")
if not os.path.isfile(_ICO_PATH):
    _ICO_PATH = None

# ========== 配置 ==========
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_12TUPLE_LOCAL = os.path.join(_SCRIPT_DIR, "_12tuple")
# 优先使用本地目录，不存在则查找桌面/output/_12tuple
if os.path.isdir(_12TUPLE_LOCAL):
    JSON_DIR = _12TUPLE_LOCAL
else:
    _desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    _fallback = os.path.join(_desktop, "output", "_12tuple")
    JSON_DIR = _fallback if os.path.isdir(_fallback) else _12TUPLE_LOCAL

# 12tuple 固定列定义
TUPLE12_COLUMNS = [
    ("序号", 50),
    ("品名", 100),
    ("材质", 80),
    ("规格", 180),
    ("数量", 70),
    ("单位", 60),
    ("重量", 70),
    ("用途", 100),
    ("OCR品名", 120),
    ("OCR规格", 180),
    ("OCR数量", 70),
    ("OCR单位", 60),
]


def list_json_files():
    """列出目录下所有 JSON 文件"""
    if not os.path.isdir(JSON_DIR):
        return []
    files = [f for f in os.listdir(JSON_DIR) if f.endswith(".json")]
    files.sort(key=lambda f: os.path.getmtime(os.path.join(JSON_DIR, f)), reverse=True)
    return files


def safe_str(v):
    """任意值转安全字符串（嵌套结构变JSON字符串）"""
    if v is None:
        return ""
    if isinstance(v, (str, int, float, bool)):
        return str(v)
    return json.dumps(v, ensure_ascii=False)


class ViewerApp:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.root.title(f"ClearView v1.1")
        if os.path.isfile(_ICO_PATH):
            try:
                self.root.iconbitmap(_ICO_PATH)
            except:
                pass
        self.root.geometry("1200x650")

        self.current_data = []
        self.current_filename = None
        self.current_filepath = None
        self.current_mode = ""
        self.display_columns = []
        self.initial_file = initial_file

        # ========== 现代化配色方案 ==========
        self.C = {
            "bg": "#f0f2f5",
            "card": "#ffffff",
            "header_bg": "#1a365d",
            "header_fg": "#ffffff",
            "row1": "#ffffff",
            "row2": "#f7fafc",
            "select": "#3182ce",
            "select_fg": "#ffffff",
            "border": "#e2e8f0",
            "accent": "#2b6cb0",
            "text": "#2d3748",
            "text_light": "#718096",
            "success": "#38a169",
            "warn": "#d69e2e",
        }
        self.root.configure(bg=self.C["bg"])

        # ========== ttk 样式 ==========
        style = ttk.Style()
        style.theme_use("clam")

        # 全局
        style.configure(".", background=self.C["bg"], foreground=self.C["text"], font=("Microsoft YaHei", 10))
        style.configure("TFrame", background=self.C["bg"])
        style.configure("Card.TLabelframe", background=self.C["card"], foreground=self.C["text"], relief="solid", borderwidth=1)
        style.configure("Card.TLabelframe.Label", background=self.C["card"], foreground=self.C["accent"], font=("Microsoft YaHei", 10, "bold"))

        # Treeview
        style.configure("Treeview", background=self.C["row1"], foreground=self.C["text"], fieldbackground=self.C["row1"], rowheight=30, font=("Microsoft YaHei", 10), borderwidth=0)
        style.map("Treeview", background=[("selected", self.C["select"])], foreground=[("selected", self.C["select_fg"])])

        # Treeview 表头
        style.configure("Treeview.Heading", background=self.C["header_bg"], foreground=self.C["header_fg"], font=("Microsoft YaHei", 10, "bold"), relief="flat", borderwidth=0)
        style.map("Treeview.Heading", background=[("active", "#2a4a7f")])

        # 按钮
        style.configure("Modern.TButton", background=self.C["accent"], foreground="#ffffff", font=("Microsoft YaHei", 9), borderwidth=0, focusthickness=0, padding=(14, 5))
        style.map("Modern.TButton", background=[("active", "#2a4a7f"), ("pressed", "#1a365d")])
        style.configure("Light.TButton", background=self.C["card"], foreground=self.C["text"], font=("Microsoft YaHei", 9), borderwidth=1, focusthickness=0, padding=(14, 5))
        style.map("Light.TButton", background=[("active", "#edf2f7")])

        # Combobox
        style.configure("Modern.TCombobox", fieldbackground=self.C["card"], background=self.C["card"], foreground=self.C["text"], arrowcolor=self.C["accent"], font=("Microsoft YaHei", 10), padding=(6, 3))
        style.map("Modern.TCombobox", fieldbackground=[("readonly", self.C["card"])])

        # Label & 状态文字
        style.configure("Info.TLabel", background=self.C["bg"], foreground=self.C["text_light"], font=("Microsoft YaHei", 9))
        style.configure("Status.TLabel", background=self.C["bg"], foreground=self.C["text"], font=("Microsoft YaHei", 10, "bold"))

        # ========== 第1行：文件选择卡片（双击打开时隐藏）==========
        self.card = ttk.LabelFrame(root, text="📂  选择文件", style="Card.TLabelframe")
        self.card.pack(fill=tk.X, padx=12, pady=(12, 0))

        sel_row = ttk.Frame(self.card, style="Card.TLabelframe")
        sel_row.pack(fill=tk.X, padx=10, pady=8)

        ttk.Label(sel_row, text="文件：", font=("Microsoft YaHei", 10), background=self.C["card"]).pack(side=tk.LEFT)

        self.file_combo = ttk.Combobox(sel_row, state="readonly", style="Modern.TCombobox", width=80)
        self.file_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.file_combo.bind("<<ComboboxSelected>>", self.on_file_selected)

        refresh_btn = ttk.Button(sel_row, text="⟳ 刷新", style="Light.TButton", command=self.refresh_file_list)
        refresh_btn.pack(side=tk.LEFT, padx=(8, 0))

        # ========== 第2行：状态栏 ==========
        status_frame = ttk.Frame(root)
        status_frame.pack(fill=tk.X, padx=12, pady=(8, 2))

        self.info_label = ttk.Label(status_frame, text="正在加载...", style="Info.TLabel")
        self.info_label.pack(side=tk.LEFT)

        self.mode_label = ttk.Label(status_frame, text="", style="Info.TLabel", foreground=self.C["accent"])
        self.mode_label.pack(side=tk.LEFT, padx=(16, 0))

        self.status_label = ttk.Label(status_frame, text="", style="Info.TLabel")
        self.status_label.pack(side=tk.RIGHT)

        # ========== 第3行：操作按钮 ==========
        btn_row = ttk.Frame(root)
        btn_row.pack(fill=tk.X, padx=12, pady=(2, 4))

        ttk.Button(btn_row, text="📋 复制行", style="Light.TButton", command=self.copy_row).pack(side=tk.LEFT)
        ttk.Button(btn_row, text="📋 复制全部", style="Light.TButton", command=self.copy_all).pack(side=tk.LEFT, padx=(6, 0))
        ttk.Button(btn_row, text="↔ 自适应列宽", style="Light.TButton", command=self.auto_fit_columns).pack(side=tk.LEFT, padx=(6, 0))
        ttk.Button(btn_row, text="📁 打开目录", style="Light.TButton", command=self.open_dir).pack(side=tk.LEFT, padx=(6, 0))

        # ========== 表格区域 ==========
        self.table_frame = ttk.Frame(root)
        self.table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.tree = None
        self.v_scroll = None
        self.h_scroll = None

        # 右键菜单
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="复制选中行", command=self.copy_row)
        self.context_menu.add_command(label="复制全部", command=self.copy_all)
        if self.tree:
            self.tree.bind("<Button-3>", self.show_context_menu)

        # 加载数据：双击文件传入时隐藏选择器，直接加载
        if initial_file and os.path.isfile(initial_file):
            self.card.pack_forget()
            self._do_load(initial_file, os.path.basename(initial_file))
        else:
            self.refresh_file_list()

    # ==================== 表格重建 ====================

    def rebuild_table(self, columns, rows=None):
        """销毁旧表格，按新列重建；rows传入后自动计算列宽"""
        # 销毁旧控件
        for w in self.table_frame.winfo_children():
            w.destroy()

        # 滚动条
        self.v_scroll = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.h_scroll = ttk.Scrollbar(self.table_frame, orient=tk.HORIZONTAL)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        # 列名
        col_names = [c[0] for c in columns]
        self.display_columns = columns

        self.tree = ttk.Treeview(
            self.table_frame,
            columns=col_names,
            show="headings",
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set,
        )
        self.tree.pack(fill=tk.BOTH, expand=True)

        # 交替行颜色
        self.tree.tag_configure("even", background=self.C["row2"])
        self.tree.tag_configure("odd", background=self.C["row1"])

        self.v_scroll.config(command=self.tree.yview)
        self.h_scroll.config(command=self.tree.xview)

        # 自动计算列宽（基于内容）
        widths = self._calc_column_widths(columns, rows)

        # 设置列宽、对齐、拉伸
        # 前 N-1 列按内容宽度固定，最后一列拉伸填满剩余空间
        last_idx = len(columns) - 1
        for i, (name, _) in enumerate(columns):
            w = widths[i]
            self.tree.heading(col_names[i], text=name)
            self.tree.column(
                col_names[i],
                width=w,
                minwidth=w,
                stretch=(i == last_idx),
                anchor="center",
            )

        # 绑定事件
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Double-1>", self.show_detail)

        # 根据列宽调整窗口宽度
        self._resize_window_to_fit(widths)

    def _resize_window_to_fit(self, col_widths):
        """根据列总宽度调整窗口宽度"""
        if not col_widths:
            return
        total_col = sum(col_widths)
        # 固定部分：左右pad(24) + 滚动条(20) + 边框(4) + 右侧余量(20)
        extra = 68
        new_w = max(800, min(total_col + extra, 1600))
        cur_w = self.root.winfo_width()
        if abs(new_w - cur_w) > 20:
            self.root.geometry(f"{new_w}x650")

    def _calc_column_widths(self, columns, rows):
        """根据内容计算每列宽度，最多不超过800像素"""
        if not rows:
            return [width for _, width in columns]

        # 测量字体
        font = tkfont.Font(family="Microsoft YaHei", size=10)
        padding = 18  # 左右留白（紧凑一些）
        max_col_width = 700  # 单列最大700，避免单行太宽
        min_col_width = 40   # 最小宽度

        result = []
        for col_idx, (name, default_w) in enumerate(columns):
            # 表头宽度
            header_text = str(name)
            max_w = font.measure(header_text)

            # 取前100行数据测量，避免大数据集太慢
            for row in rows[:100]:
                if col_idx < len(row):
                    text = str(row[col_idx]) if row[col_idx] is not None else ""
                    # 按换行符只取第一行
                    text = text.split("\n")[0]
                    w = font.measure(text)
                    if w > max_w:
                        max_w = w

            final_w = max(min_col_width, min(max_w + padding, max_col_width))
            result.append(final_w)

        return result

    def auto_fit_columns(self):
        """手动触发：根据当前表格数据重新自适应列宽"""
        if not self.tree or not self.display_columns:
            return
        widths = self._calc_column_widths(self.display_columns, self.current_data)
        for i, col_name in enumerate(self.tree["columns"]):
            self.tree.column(col_name, width=widths[i], minwidth=widths[i])
        self._resize_window_to_fit(widths)

    # ==================== 文件操作 ====================

    def refresh_file_list(self, preselect_file=None):
        """刷新文件下拉列表，preselect_file 优先选中（双击传入的文件）"""
        files = list_json_files()
        if not files:
            self.info_label.config(text="⚠ 未找到 JSON 文件", foreground="red")
            self.status_label.config(text="")
            self.mode_label.config(text="")
            self.file_combo["values"] = []
            self.file_combo.set("")
            return

        self.file_combo["values"] = files

        if preselect_file and os.path.isfile(preselect_file):
            target_name = os.path.basename(preselect_file)
            matched = None
            for f in files:
                if f == target_name or os.path.join(JSON_DIR, f) == preselect_file:
                    matched = f
                    break
            if matched:
                self.file_combo.set(matched)
                self._do_load(os.path.join(JSON_DIR, matched), matched)
            else:
                self.file_combo.set(target_name)
                self._do_load(preselect_file, target_name)
        else:
            self.file_combo.set(files[0])
            self._do_load(os.path.join(JSON_DIR, files[0]), files[0])

    def on_file_selected(self, event=None):
        """下拉框切换文件时触发"""
        filename = self.file_combo.get()
        if not filename:
            return
        # 先查 JSON_DIR
        filepath = os.path.join(JSON_DIR, filename)
        if os.path.exists(filepath):
            self._do_load(filepath, filename)
        # 再查当前打开文件的完整路径
        elif self.current_filepath and os.path.basename(self.current_filepath) == filename:
            self._do_load(self.current_filepath, filename)

    def _do_load(self, filepath, display_name):
        """核心加载逻辑"""
        if not os.path.exists(filepath):
            self.info_label.config(text=f"❌ 文件不存在: {display_name}", foreground="red")
            return

        self.current_filepath = filepath

        try:
            # 大文件守护
            _fsize = os.path.getsize(filepath)
            _MB = 1024 * 1024
            if _fsize > 200 * _MB:
                self.info_label.config(
                    text=f"❌ 文件过大({_fsize/_MB:.0f}MB > 200MB)，请用专业工具打开",
                    foreground="red")
                return
            if _fsize > 50 * _MB:
                _ok = messagebox.askokcancel(
                    "大文件警告",
                    f"文件较大({_fsize/_MB:.0f}MB)，加载可能卡顿。\n\n是否继续？",
                    parent=self.root)
                if not _ok:
                    return

            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            # ---- 自动识别数据结构 ----
            rows, columns, mode, extra_info = self.auto_detect_structure(data)

            self.current_data = rows
            self.current_filename = display_name
            self.current_mode = mode

            # 重建表格
            self.rebuild_table(columns, rows)

            # 填充数据（带交替行颜色）
            for i, row in enumerate(rows):
                tag = "odd" if i % 2 == 0 else "even"
                self.tree.insert("", tk.END, values=row, tags=(tag,))

            # 状态栏
            mtime = datetime.fromtimestamp(os.path.getmtime(filepath)).strftime("%H:%M:%S")
            self.info_label.config(
                text=f"📄 {display_name}  |  {len(rows)} 条记录  |  更新时间 {mtime}",
                foreground=self.C["text"],
            )
            self.mode_label.config(text=f"📐 {mode}模式", foreground=self.C["accent"])
            self.status_label.config(text=extra_info, foreground=self.C["success"] if "✓" in extra_info else self.C["warn"])

        except Exception as e:
            self.info_label.config(text=f"❌ 加载失败: {e}", foreground="red")
            self.mode_label.config(text="")
            self.status_label.config(text="")

    # ==================== 智能识别 ====================

    def auto_detect_structure(self, data):
        """
        自动识别JSON结构，返回 (rows, columns, mode_name, extra_info)
        rows: list of tuple/list（每行数据）
        columns: list of (name, width)
        """
        # ---- 情况1：12tuple格式 ----
        # data = {"items": [[...12个元素...], ...], "verify_status": "passed"}
        if isinstance(data, dict) and "items" in data:
            items = data["items"]
            verify = data.get("verify_status", "")
            if isinstance(items, list) and len(items) > 0 and isinstance(items[0], list) and len(items[0]) == 12:
                rows = [item[:12] for item in items]
                extra = "✓ 已通过" if verify == "passed" else f"⚠ {verify}"
                return rows, TUPLE12_COLUMNS, "12tuple", extra

        # ---- 情况2：数组格式（list of dict / list of list） ----
        if isinstance(data, list):
            return self._build_from_list(data, "")

        # ---- 情况3：纯dict（多个key，值可以是嵌套的） ----
        if isinstance(data, dict):
            # 检查值是否有list→尝试展开
            for key, val in data.items():
                if isinstance(val, list) and len(val) > 0:
                    return self._build_from_list(val, f"📂 {key}")
            # 纯key-value对 → 两列表
            cols = [("键", 200), ("值", 400)]
            rows = [[safe_str(k), safe_str(v)] for k, v in data.items()]
            return rows, cols, "通用", "📂 根对象"

        return [], [("数据", 400)], "通用", "⚠ 空数据"

    def _build_from_list(self, items, prefix):
        """从 list 构建表格"""
        if not items:
            return [], [("数据", 400)], "通用", "⚠ 空列表"

        first = items[0]
        # list of list
        if isinstance(first, list):
            max_cols = max((len(item) for item in items), default=1)
            cols = [(f"列{i+1}", 120) for i in range(max_cols)]
            rows = [list(item) + [""] * (max_cols - len(item)) for item in items]
            return rows, cols, "通用", f"{prefix} 列表嵌套"

        # list of dict → 动态提取所有字段
        if isinstance(first, dict):
            all_keys = []
            seen = set()
            for item in items:
                for k in item:
                    if k not in seen:
                        all_keys.append(k)
                        seen.add(k)
            cols = [(k, 130) for k in all_keys[:30]]  # 最多30列
            rows = []
            for item in items:
                row = [safe_str(item.get(k, "")) for k in all_keys[:30]]
                rows.append(row)
            return rows, cols, "通用", f"{prefix} {len(all_keys)}字段"

        # list of 标量
        cols = [("值", 400)]
        rows = [[safe_str(x)] for x in items]
        return rows, cols, "通用", f"{prefix} 标量列表"

    # ==================== 工具方法 ====================

    def open_dir(self):
        """打开当前JSON文件所在目录"""
        if self.current_filepath and os.path.exists(self.current_filepath):
            os.startfile(os.path.dirname(self.current_filepath))
        else:
            os.startfile(JSON_DIR)

    def copy_row(self):
        """复制选中行到剪贴板"""
        if not self.tree:
            return
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        text = "\t".join(str(v) for v in values)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.status_label.config(text="✓ 已复制", foreground=self.C["success"])

    def copy_all(self):
        """复制全部数据到剪贴板"""
        if not self.current_data or not self.display_columns:
            return
        lines = []
        lines.append("\t".join(c[0] for c in self.display_columns))
        for row in self.current_data:
            lines.append("\t".join(str(x) for x in row))
        self.root.clipboard_clear()
        self.root.clipboard_append("\n".join(lines))
        self.status_label.config(text=f"✓ 已复制全部 {len(self.current_data)} 行", foreground=self.C["success"])

    def show_context_menu(self, event):
        """右键菜单"""
        if not self.tree:
            return
        self.tree.selection_set(self.tree.identify_row(event.y))
        self.context_menu.post(event.x_root, event.y_root)

    def show_detail(self, event):
        """双击查看详情"""
        if not self.tree or not self.display_columns:
            return
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        detail = "\n".join(
            f"{self.display_columns[i][0]}: {values[i]}"
            for i in range(min(len(values), len(self.display_columns)))
        )
        messagebox.showinfo("行详情", detail)


if __name__ == "__main__":
    root = tk.Tk()
    # 接收命令行参数（双击 .json 文件时系统传入文件路径）
    initial_file = sys.argv[1] if len(sys.argv) > 1 else None
    app = ViewerApp(root, initial_file=initial_file)
    root.mainloop()
