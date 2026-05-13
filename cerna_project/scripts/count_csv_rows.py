#!/usr/bin/env python
"""
计算CSV文件总行数
"""
import csv
import os

CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'ceRNA_ref.csv')

def count_rows():
    print(f"CSV文件: {CSV_FILE_PATH}")
    try:
        with open(CSV_FILE_PATH, 'r', encoding='utf-8-sig') as f:
            # 跳过标题行
            reader = csv.reader(f)
            # 计算行数（包括标题行）
            row_count = sum(1 for row in reader)
            print(f"总行数（包括标题）: {row_count:,}")
            print(f"数据行数: {row_count-1:,}")
    except Exception as e:
        print(f"错误: {str(e)}")

if __name__ == '__main__':
    count_rows()