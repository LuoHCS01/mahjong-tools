# src/stats/excel_util.py

import pandas as pd

def get_length(element):
    """计算单元格内容长度，中文算2，ASCII算1"""
    length = 0
    for c in str(element):
        if ord(c) <= 256:length += 1
        else: length += 2
    return length

def number_to_excel_column(n: int) -> str:
    """将数字索引转换为 Excel 列名"""
    column_name = ""
    n += 1
    while n > 0:
        n -= 1
        column_name = chr(n % 26 + ord('A')) + column_name
        n //= 26
    return column_name

def excel_writer(filename: str, sheets: dict):
    """
    将多个 DataFrame 输出到 Excel，并自动调整列宽
    sheets: dict, {sheet_name: DataFrame}
    """
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        for sheet_name, df in sheets.items():
            df.to_excel(writer, sheet_name=sheet_name)
            worksheet = writer.sheets[sheet_name]

            # 调整列宽
            for idx, col in enumerate(df.columns):
                max_len = get_length(col)
                for val in df[col]:
                    max_len = max(max_len, get_length(val))
                worksheet.column_dimensions[number_to_excel_column(idx + 1)].width = max_len + 2

            # 调整索引列宽
            max_len = max([get_length(i) for i in df.index] + [0])
            worksheet.column_dimensions[number_to_excel_column(0)].width = max_len + 2