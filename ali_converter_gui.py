import tkinter as tk
from tkinter import messagebox, scrolledtext
import pandas as pd
import json
import os
import datetime

def convert_data():
    # 1. 获取文本框内容
    json_str = text_area.get("1.0", tk.END).strip()
    if not json_str:
        messagebox.showwarning("提示", "请先粘贴 JSON 数据！")
        return

    try:
        # 2. 解析 JSON
        try:
            raw_data = json.loads(json_str)
        except json.JSONDecodeError:
            # 尝试修复常见的复制错误（比如复制了多余的字符）
            if json_str.startswith("var") or "=" in json_str[:20]:
                # 可能是 var x = {...}
                json_str = json_str.split("=", 1)[1].strip()
                if json_str.endswith(";"):
                    json_str = json_str[:-1]
                raw_data = json.loads(json_str)
            else:
                raise

        # 3. 核心处理逻辑 (复用之前的高级解析逻辑)
        root = raw_data
        # 处理 list 包裹的情况
        if isinstance(root, list) and len(root) > 0 and "name" in root[0]:
            root = root[0]["name"]
        
        # 寻找 data.value
        core_data = None
        # 路径探测
        if isinstance(root, dict):
            if "data" in root and isinstance(root["data"], dict) and "value" in root["data"]:
                core_data = root["data"]["value"]
            elif "value" in root:
                core_data = root["value"]
            elif "data" in root and isinstance(root["data"], dict) and "rows" in root["data"]:
                core_data = root["data"] # 有些结构直接在 data 下
        
        if not core_data or "rows" not in core_data:
            messagebox.showerror("错误", "无法识别报表结构！\n请确认复制的是 Network 面板中 Preview/Response 的完整 JSON 对象。")
            return

        # 4. 提取列头
        date_column_name = "数值"
        if "columns" in core_data and core_data["columns"]:
            col_cells = core_data["columns"][0].get("cells", [])
            if col_cells:
                date_column_name = col_cells[0].get("value", "数值")

        rows = core_data.get("rows", [])
        values = core_data.get("values", [])
        
        final_data = []
        last_record = None
        
        # 5. 遍历合并
        for i, row in enumerate(rows):
            cells = row.get("cells", [])
            dims = []
            metric_name = "未知指标"
            
            if cells:
                for cell in cells[:-1]:
                    val = cell.get("value")
                    if val is None and "props" in cell:
                        val = cell["props"].get("label")
                    dims.append(val)
                
                last_cell = cells[-1]
                metric_name = last_cell.get("value")
                if metric_name is None and "props" in last_cell:
                    metric_name = last_cell["props"].get("label")
                if metric_name is None:
                    metric_name = "未知指标"
            
            # 获取数值
            val_list = values[i] if i < len(values) else []
            val_obj = val_list[0] if val_list else {}
            val = val_obj.get("v") if isinstance(val_obj, dict) else val_obj
            if val is None:
                val = "-"
            
            # 逻辑判断
            if "(日环比)" in str(metric_name):
                if last_record:
                    last_record["日环比"] = val
                else:
                    record = {
                        "campaign_id": dims[0] if len(dims) > 0 else "",
                        "publisher_id": dims[1] if len(dims) > 1 else "",
                        "country_id": dims[2] if len(dims) > 2 else "",
                        "os_type": dims[3] if len(dims) > 3 else "",
                        "指标": metric_name,
                        date_column_name: "-",
                        "日环比": val
                    }
                    final_data.append(record)
            else:
                record = {
                    "campaign_id": dims[0] if len(dims) > 0 else "",
                    "publisher_id": dims[1] if len(dims) > 1 else "",
                    "country_id": dims[2] if len(dims) > 2 else "",
                    "os_type": dims[3] if len(dims) > 3 else "",
                    "指标": metric_name,
                    date_column_name: val,
                    "日环比": "-"
                }
                final_data.append(record)
                last_record = record

        # 6. 导出
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"阿里报表_{timestamp}.xlsx"
        
        df = pd.DataFrame(final_data)
        cols = ["campaign_id", "publisher_id", "country_id", "os_type", "指标", date_column_name, "日环比"]
        for c in cols:
            if c not in df.columns:
                df[c] = ""
        df = df[cols]
        
        df.to_excel(filename, index=False)
        
        messagebox.showinfo("成功", f"转换成功！\n\n已保存为:\n{filename}\n\n共导出 {len(final_data)} 条数据。")

    except Exception as e:
        messagebox.showerror("错误", f"发生错误:\n{str(e)}")

# ================= GUI 界面构建 =================
window = tk.Tk()
window.title("阿里/Lazada 数据转换小工具")
window.geometry("600x500")

# 说明标签
label = tk.Label(window, text="步骤：\n1. 在浏览器 F12 Network 中右键 Copy Object 复制 JSON\n2. 粘贴到下方文本框\n3. 点击转换按钮", justify=tk.LEFT, padx=10, pady=10)
label.pack(anchor="w")

# 文本框
text_area = scrolledtext.ScrolledText(window, width=70, height=20)
text_area.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

# 按钮
btn_convert = tk.Button(window, text="开始转换 (Convert)", command=convert_data, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), height=2)
btn_convert.pack(padx=10, pady=10, fill=tk.X)

# 启动
if __name__ == "__main__":
    window.mainloop()
