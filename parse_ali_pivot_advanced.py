import pandas as pd
import json
import os

def parse_ali_advanced():
    json_file = "data.json"
    excel_file = "ali_report_fixed.xlsx"
    
    print(f"📂 正在读取 {json_file} ...")
    
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # 1. 定位到 data.value
        root = raw_data
        if isinstance(root, list):
            root = root[0]["name"]
        
        if "data" not in root or "value" not in root["data"]:
            print("❌ JSON 结构不符合预期 (找不到 data.value)")
            return

        core_data = root["data"]["value"]
        
        # 2. 提取列头 (日期)
        # columns -> cells -> value
        date_column_name = "数值" # 默认
        if "columns" in core_data and core_data["columns"]:
            col_cells = core_data["columns"][0].get("cells", [])
            if col_cells:
                date_column_name = col_cells[0].get("value", "数值")
        
        print(f"✅ 识别到日期列: {date_column_name}")

        rows = core_data.get("rows", [])
        values = core_data.get("values", [])
        
        if len(rows) != len(values):
            print(f"⚠️ 行数不匹配: rows={len(rows)}, values={len(values)}")
        
        final_data = []
        
        # 3. 遍历并合并数据
        # 逻辑：有些行是“日环比”数据，需要合并到上一行
        
        last_record = None
        
        for i, row in enumerate(rows):
            # 获取当前行的维度信息
            cells = row.get("cells", [])
            dims = []
            metric_name = "未知指标"
            
            # 前 n-1 个是维度，最后一个是指标名
            if cells:
                for cell in cells[:-1]:
                    # 维度的 value 通常不为空
                    val = cell.get("value")
                    # 如果 value 为空，尝试从 props.label 获取（虽然不太可能）
                    if val is None and "props" in cell:
                        val = cell["props"].get("label")
                    dims.append(val)
                
                # 指标名可能在 value 中，也可能在 props.label 中
                last_cell = cells[-1]
                metric_name = last_cell.get("value")
                if metric_name is None and "props" in last_cell:
                    metric_name = last_cell["props"].get("label")
                if metric_name is None:
                    metric_name = "未知指标"
            
            # 获取当前行的数值
            # values[i] 是一个数组，对应每一列的值。这里只有一列日期，所以取 values[i][0]
            val_list = values[i] if i < len(values) else []
            val_obj = val_list[0] if val_list else {}
            val = val_obj.get("v") if isinstance(val_obj, dict) else val_obj
            
            # 处理数值格式 (null -> -)
            if val is None:
                val = "-"
            
            # 判断是否是环比数据
            if "(日环比)" in str(metric_name):
                # 这是一个环比行，应该合并到上一条记录
                if last_record:
                    # 检查维度是否一致（除了指标名）
                    # 简单起见，假设紧跟在主数据后面
                    last_record["日环比"] = val
                else:
                    # 孤立的环比数据？当作新行处理，但标记一下
                    record = {
                        "campaign_id": dims[0] if len(dims) > 0 else "",
                        "publisher_id": dims[1] if len(dims) > 1 else "",
                        "country_id": dims[2] if len(dims) > 2 else "",
                        "os_type": dims[3] if len(dims) > 3 else "",
                        "指标": metric_name,
                        date_column_name: "-", # 主数值为空
                        "日环比": val
                    }
                    final_data.append(record)
            else:
                # 这是一个主数据行
                record = {
                    "campaign_id": dims[0] if len(dims) > 0 else "",
                    "publisher_id": dims[1] if len(dims) > 1 else "",
                    "country_id": dims[2] if len(dims) > 2 else "",
                    "os_type": dims[3] if len(dims) > 3 else "",
                    "指标": metric_name,
                    date_column_name: val,
                    "日环比": "-" # 默认空，等待下一行填充
                }
                final_data.append(record)
                last_record = record # 更新上一条记录引用

        # 4. 导出 Excel
        df = pd.DataFrame(final_data)
        
        # 调整列顺序
        cols = ["campaign_id", "publisher_id", "country_id", "os_type", "指标", date_column_name, "日环比"]
        # 确保所有列都存在
        for c in cols:
            if c not in df.columns:
                df[c] = ""
        
        df = df[cols]
        
        df.to_excel(excel_file, index=False)
        print(f"🎉 导出成功！文件: {os.path.abspath(excel_file)}")
        print(f"共处理 {len(rows)} 行原始数据，生成 {len(final_data)} 行表格数据。")

    except Exception as e:
        print(f"❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    parse_ali_advanced()
