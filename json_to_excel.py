import pandas as pd
import json
import os

def extract_value_from_cell(cell):
    """从单元格对象中提取有效值"""
    if not isinstance(cell, dict):
        return cell
    # 优先取 value
    if "value" in cell:
        return cell["value"]
    return str(cell)

def parse_ali_report_data(json_data):
    """解析阿里/Lazada 报表的特殊结构 (columns + rows)"""
    try:
        # 1. 定位到核心数据节点 (value)
        # 可能的路径: data -> value, 或者 result -> data -> value 等
        # 我们先尝试找 value 节点
        root = json_data
        
        # 处理用户粘贴在 "name" 字段里的情况
        if isinstance(root, list) and len(root) == 1 and "name" in root[0] and isinstance(root[0]["name"], dict):
            print("💡 检测到数据被粘贴在 placeholder 的 name 字段中，正在自动提取...")
            root = root[0]["name"]

        # 逐层向下找 data -> value
        target_node = root
        if isinstance(target_node, dict) and "data" in target_node:
            target_node = target_node["data"]
        
        # 有时候 data 下面直接是 value，有时候 data 就是 value
        if isinstance(target_node, dict) and "value" in target_node:
            target_node = target_node["value"]
            
        # 此时 target_node 应该是包含 columns 和 rows 的字典
        if not isinstance(target_node, dict) or "rows" not in target_node or "columns" not in target_node:
            print("⚠️ 未识别到标准的报表结构 (含 columns 和 rows)，将尝试直接提取列表...")
            return None

        # 2. 提取表头 (Headers)
        # columns 通常是一个嵌套结构，我们需要找到最底层的 cells
        # columns: [{ cells: [ { label: "日期" }, { label: "展现" } ... ] }]
        headers = []
        if "columns" in target_node and isinstance(target_node["columns"], list):
            # 通常取第一组 columns 的 cells
            col_group = target_node["columns"][0]
            if "cells" in col_group:
                for cell in col_group["cells"]:
                    # 尝试获取 label
                    label = cell.get("label")
                    if not label and "props" in cell:
                        label = cell["props"].get("label")
                    if not label:
                        label = f"Column_{len(headers)}"
                    headers.append(label)
        
        print(f"✅ 识别到 {len(headers)} 个表头字段: {headers}")

        # 3. 提取行数据 (Rows)
        rows_data = []
        if "rows" in target_node and isinstance(target_node["rows"], list):
            for row in target_node["rows"]:
                current_row_data = {}
                if "cells" in row:
                    cells = row["cells"]
                    # 按照表头顺序提取
                    for i, cell in enumerate(cells):
                        if i < len(headers):
                            col_name = headers[i]
                            val = extract_value_from_cell(cell)
                            current_row_data[col_name] = val
                rows_data.append(current_row_data)

        return rows_data

    except Exception as e:
        print(f"⚠️ 解析报表结构时出错: {e}")
        return None

def json_to_excel():
    json_file = "data.json"
    excel_file = "manual_export.xlsx"

    print(f"📂 正在读取 {json_file} ...")
    
    if not os.path.exists(json_file):
        print(f"❌ 找不到 {json_file}")
        return

    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 尝试解析阿里报表结构
        target_list = parse_ali_report_data(data)
        
        # 如果解析失败，回退到普通列表提取
        if not target_list:
            print("🔄 尝试作为普通列表解析...")
            if isinstance(data, list):
                target_list = data
            elif isinstance(data, dict):
                # 常见包裹字段
                for key in ["data", "result", "list", "value", "rows"]:
                    if key in data and isinstance(data[key], list):
                        target_list = data[key]
                        break
        
        if not target_list:
            print("❌ 无法识别出有效的数据列表。请检查 JSON 结构。")
            return

        print(f"✅ 准备导出 {len(target_list)} 条数据...")
        
        df = pd.DataFrame(target_list)
        df.to_excel(excel_file, index=False)
        
        print(f"🎉 导出成功！文件: {os.path.abspath(excel_file)}")

    except json.JSONDecodeError:
        print("❌ JSON 格式错误。")
    except Exception as e:
        print(f"❌ 发生未知错误: {e}")

if __name__ == "__main__":
    json_to_excel()
