import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

N = 15
DEFAULT_NAMES = [chr(ord('A') + i) for i in range(N)]
MAX_STEPS = 3
CONFIG_FILE = "config.json"  # 保存配置的文件名

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("最优兑换计算器（15项，最多3步）")
        self.names = DEFAULT_NAMES[:]
        self.visible = [True] * N
        self.edge_rows = []
        
        self.build_ui()
        self.load_config()  # 启动时读取上次的记录
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)  # 绑定关闭事件

    # ---------- UI ----------
    def build_ui(self):
        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="x")

        ttk.Label(top, text="起始项:").grid(row=0, column=0, sticky="w")
        self.start_var = tk.StringVar(value="A")
        self.start_cb = ttk.Combobox(top, textvariable=self.start_var, width=8, state="readonly")
        self.start_cb.grid(row=0, column=1, padx=4)

        ttk.Label(top, text="数量:").grid(row=0, column=2, sticky="w")
        self.qty_var = tk.StringVar(value="55")
        ttk.Entry(top, textvariable=self.qty_var, width=10).grid(row=0, column=3, padx=4)

        ttk.Label(top, text="目标项:").grid(row=0, column=4, sticky="w")
        self.target_var = tk.StringVar(value="D")
        self.target_cb = ttk.Combobox(top, textvariable=self.target_var, width=8, state="readonly")
        self.target_cb.grid(row=0, column=5, padx=4)

        ttk.Button(top, text="计算最优兑换", command=self.solve).grid(row=0, column=6, padx=8)
        ttk.Button(top, text="重命名各项", command=self.rename_dialog).grid(row=0, column=7, padx=4)
        ttk.Button(top, text="隐藏/显示项", command=self.visibility_dialog).grid(row=0, column=8, padx=4)

        mid = ttk.LabelFrame(self.root, text="兑换比例输入（只填关心的边，未填=不可兑；格式 88:1 代表 88个换1个）", padding=6)
        mid.pack(fill="both", expand=True, padx=8, pady=4)

        canvas = tk.Canvas(mid, height=260)
        scroll = ttk.Scrollbar(mid, orient="vertical", command=canvas.yview)
        self.edge_frame = ttk.Frame(canvas)
        self.edge_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.edge_frame, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        ttk.Button(mid, text="+ 添加兑换对", command=self.add_edge_row).pack(pady=4)

        out = ttk.LabelFrame(self.root, text="结果", padding=6)
        out.pack(fill="both", expand=True, padx=8, pady=4)
        self.output = tk.Text(out, height=12, wrap="word")
        self.output.pack(fill="both", expand=True)

        self.refresh_combos()

    def refresh_combos(self):
        vals = [self.names[i] for i in range(N) if self.visible[i]]
        for cb in (self.start_cb, self.target_cb):
            cb["values"] = vals
            if cb.get() not in vals and vals:
                cb.set(vals[0])
        for f, t, r, fr in self.edge_rows:
            for cb in (f, t):
                cb["values"] = vals
                if cb.get() not in vals and vals:
                    cb.set(vals[0])

    def add_edge_row(self, fn="", tn="", ratio=""):
        fr = ttk.Frame(self.edge_frame)
        fr.pack(fill="x", pady=1)
        vals = [self.names[i] for i in range(N) if self.visible[i]]
        f = ttk.Combobox(fr, width=6, values=vals, state="readonly")
        f.set(fn if fn else (vals[0] if vals else ""))
        t = ttk.Combobox(fr, width=6, values=vals, state="readonly")
        t.set(tn if tn else (vals[1] if len(vals) > 1 else (vals[0] if vals else "")))
        r = tk.StringVar(value=ratio)
        f.pack(side="left", padx=2)
        ttk.Label(fr, text="→").pack(side="left")
        t.pack(side="left", padx=2)
        ttk.Label(fr, text="比例").pack(side="left")
        ttk.Entry(fr, textvariable=r, width=12).pack(side="left", padx=2)
        ttk.Button(fr, text="删除", command=lambda: self.remove_edge_row(fr)).pack(side="left", padx=2)
        self.edge_rows.append((f, t, r, fr))

    def remove_edge_row(self, fr):
        self.edge_rows = [x for x in self.edge_rows if x[3] is not fr]
        fr.destroy()

    def rename_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("重命名各项")
        entries = []
        for i in range(N):
            ttk.Label(win, text=f"项{i+1}:").grid(row=i, column=0, sticky="w", padx=4, pady=1)
            v = tk.StringVar(value=self.names[i])
            ttk.Entry(win, textvariable=v, width=10).grid(row=i, column=1, padx=4, pady=1)
            entries.append(v)
        def ok():
            new = [v.get().strip() for v in entries]
            if len(set(new)) != N or any(not x for x in new):
                messagebox.showerror("错误", "名称不能为空且不能重复")
                return
            self.names = new
            self.refresh_combos()
            win.destroy()
        ttk.Button(win, text="确定", command=ok).grid(row=N, column=0, columnspan=2, pady=6)

    def visibility_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("隐藏/显示项")
        vars_ = []
        for i in range(N):
            v = tk.BooleanVar(value=self.visible[i])
            ttk.Checkbutton(win, text=self.names[i], variable=v).grid(row=i//3, column=i%3, sticky="w", padx=6, pady=2)
            vars_.append(v)
        def ok():
            self.visible = [v.get() for v in vars_]
            self.refresh_combos()
            win.destroy()
        ttk.Button(win, text="确定", command=ok).grid(row=(N+2)//3, column=0, columnspan=3, pady=6)

    # ---------- 配置保存与读取 ----------
    def on_close(self):
        config = {
            "names": self.names,
            "visible": self.visible,
            "start": self.start_var.get(),
            "target": self.target_var.get(),
            "qty": self.qty_var.get(),
            "edges": []
        }
        for f, t, r, fr in self.edge_rows:
            fn, tn, rs = f.get(), t.get(), r.get().strip()
            if rs:  # 只保存填了比例的
                config["edges"].append({"from": fn, "to": tn, "ratio": rs})
        
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("保存失败", f"无法保存配置：{e}")
            
        self.root.destroy()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    config = json.load(f)
                
                self.names = config.get("names", DEFAULT_NAMES[:])
                self.visible = config.get("visible", [True] * N)
                self.start_var.set(config.get("start", self.names[0]))
                self.target_var.set(config.get("target", self.names[3] if N > 3 else self.names[0]))
                self.qty_var.set(config.get("qty", "55"))
                
                self.refresh_combos()
                
                for edge in config.get("edges", []):
                    self.add_edge_row(edge["from"], edge["to"], edge["ratio"])
                    
                if not self.edge_rows:
                    for _ in range(5):
                        self.add_edge_row()
            except Exception as e:
                print("读取配置失败:", e)
                for _ in range(5):
                    self.add_edge_row()
        else:
            for _ in range(5):
                self.add_edge_row()

    # ---------- 求解 ----------
    def parse_ratios(self):
        name_to_idx = {self.names[i]: i for i in range(N)}
        ratios = {}
        for f, t, r, fr in self.edge_rows:
            fn, tn, rs = f.get(), t.get(), r.get().strip()
            if not rs or fn == tn:
                continue
            if fn not in name_to_idx or tn not in name_to_idx:
                continue
            try:
                a, b = rs.replace("：", ":").split(":")
                a, b = float(a), float(b)
                if a <= 0 or b <= 0:
                    raise ValueError
            except Exception:
                messagebox.showerror("比例格式错误", f"无法解析比例：{rs}（应为 88:1 形式）")
                return None
            # 公式：右侧数字 ÷ 左侧数字。即 88:1 意思是 88个换1个
            ratios[(name_to_idx[fn], name_to_idx[tn])] = b / a
        return ratios

    def solve(self):
        self.output.delete("1.0", "end")
        name_to_idx = {self.names[i]: i for i in range(N)}
        s_name, t_name = self.start_var.get(), self.target_var.get()
        if s_name not in name_to_idx or t_name not in name_to_idx:
            messagebox.showerror("错误", "起始项或目标项无效")
            return
        s, t = name_to_idx[s_name], name_to_idx[t_name]
        try:
            qty = float(self.qty_var.get())
            if qty <= 0:
                raise ValueError
        except Exception:
            messagebox.showerror("错误", "数量必须是正数")
            return

        ratios = self.parse_ratios()
        if ratios is None:
            return
        if not ratios:
            self.output.insert("end", "没有可用的兑换对，请先添加比例。\n")
            return

        adj = {i: [] for i in range(N)}
        for (u, v), r in ratios.items():
            adj[u].append((v, r))

        best = {"qty": -1.0, "path": None}
        path = []

        def dfs(u, cur, steps):
            if u == t and (best["path"] is None or cur > best["qty"]):
                best["qty"] = cur
                best["path"] = path[:]
            if steps == MAX_STEPS:
                return
            for v, r in adj[u]:
                path.append((u, v, r))
                dfs(v, cur * r, steps + 1)
                path.pop()

        dfs(s, qty, 0)

        if best["path"] is None:
            self.output.insert("end", f"在最多 {MAX_STEPS} 步内，无法从 {s_name} 兑换到 {t_name}。\n")
            return

        self.output.insert("end", f"最优路径（最多 {MAX_STEPS} 步）：\n")
        cur = qty
        seq = [s_name]
        for u, v, r in best["path"]:
            self.output.insert("end", f"  {self.names[u]} → {self.names[v]}  比例 1:{1/r:.6g}  当前 {cur:.6g} {self.names[u]}\n")
            cur *= r
            seq.append(self.names[v])
        self.output.insert("end", "\n路径：" + " → ".join(seq) + "\n")
        self.output.insert("end", f"最终得到 {best['qty']:.6g} {t_name}\n")

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x700")
    App(root)
    root.mainloop()
