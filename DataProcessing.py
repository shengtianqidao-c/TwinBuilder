import os
import re
import shutil

def process_csv_files(source_dir, target_dir):
    """
    处理CSV文件，包括修复格式和组织文件结构
    """
    # 确保目标目录存在
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
    
    # 遍历源目录中的所有场景文件夹
    scenario_folders = []
    for item in os.listdir(source_dir):
        item_path = os.path.join(source_dir, item)
        if os.path.isdir(item_path):
            # 检查是否为场景文件夹（如Scenario_1, s1等）
            if re.match(r'(Scenario_|s)\d+', item):
                scenario_folders.append(item)
    
    # 按场景编号排序
    def sort_key(folder):
        match = re.search(r'\d+', folder)
        return int(match.group()) if match else 0
    scenario_folders.sort(key=sort_key)
    
    # 处理每个场景文件夹
    for scenario_folder in scenario_folders:
        scenario_path = os.path.join(source_dir, scenario_folder)
        target_scenario_path = os.path.join(target_dir, scenario_folder)
        if not os.path.exists(target_scenario_path):
            os.makedirs(target_scenario_path)
        
        # 处理场景文件夹中的CSV文件
        for file_name in os.listdir(scenario_path):
            if file_name.endswith('.csv'):
                file_path = os.path.join(scenario_path, file_name)
                target_file_path = os.path.join(target_scenario_path, file_name)
                
                # 读取并处理CSV文件内容
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 处理CSV内容
                processed_content = process_csv_content(content)
                
                # 写入处理后的文件
                with open(target_file_path, 'w', encoding='utf-8') as f:
                    f.write(processed_content)
                
                print(f"处理完成: {os.path.relpath(file_path, os.getcwd())} -> {os.path.relpath(target_file_path, os.getcwd())}")
    
    # 清理目标目录中的额外文件
    clean_extra_files(target_dir)
    
    print(f"\n所有文件处理完成！")
    print(f"处理后的文件保存在: {target_dir}")

def process_csv_content(content):
    """
    处理CSV文件内容，包括修复标题行和数据格式
    """
    lines = content.strip().split('\n')
    if not lines:
        return content
    
    # 修复标题行
    header_line = fix_header_line(lines[0])
    
    # 修复数据行
    data_lines = []
    for line in lines[1:]:
        fixed_line = fix_data_format(line)
        if fixed_line:
            data_lines.append(fixed_line)
    
    # 确保时间值单调递增
    data_lines = ensure_time_growing(header_line, data_lines)
    
    # 重新组合内容
    return '\n'.join([header_line] + data_lines)

def ensure_time_growing(header_line, data_lines):
    """
    确保时间值单调递增
    """
    if not data_lines:
        return data_lines
    
    # 查找时间列的索引
    headers = header_line.split(',')
    time_col_index = -1
    for i, header in enumerate(headers):
        if 'Time' in header.strip():
            time_col_index = i
            break
    
    if time_col_index == -1:
        return data_lines
    
    # 处理数据行，确保时间值单调递增
    processed_lines = []
    prev_time = -float('inf')
    
    for line in data_lines:
        items = line.split(',')
        if len(items) <= time_col_index:
            continue
        
        time_str = items[time_col_index].strip()
        try:
            time_val = float(time_str)
            # 确保时间值大于前一个时间值
            if time_val > prev_time:
                processed_lines.append(line)
                prev_time = time_val
        except ValueError:
            continue
    
    return processed_lines

def fix_header_line(header_line):
    """
    修复标题行，处理可能的格式问题
    """
    # 替换分号为逗号
    header_line = header_line.replace(';', ',')
    
    # 处理可能的驼峰命名（如TimeForce -> Time,Force）
    # 查找以Time开头，后跟大写字母的模式
    if 'Time' in header_line:
        # 使用正则表达式分割驼峰命名
        def split_camel_case(s):
            return re.sub('([a-z0-9])([A-Z])', r'\1,\2', s)
        
        # 分割每个标题项
        headers = header_line.split(',')
        fixed_headers = []
        for header in headers:
            header = header.strip()
            # 特别处理Time开头的项
            if header.startswith('Time') and len(header) > 4:
                # 分割Time和后续内容
                fixed_header = 'Time,' + header[4:]
                # 进一步分割后续的驼峰命名
                fixed_header = split_camel_case(fixed_header)
            else:
                fixed_header = split_camel_case(header)
            fixed_headers.append(fixed_header)
        
        # 重新组合标题行
        header_line = ','.join(fixed_headers)
    
    return header_line

def fix_data_format(line):
    """
    修复数据行格式，确保数字格式正确
    """
    # 替换分号为逗号
    line = line.replace(';', ',')
    
    # 清理数据项
    items = line.split(',')
    fixed_items = []
    
    for item in items:
        item = item.strip()
        # 移除可能的非数字字符（保留负号和小数点）
        item = re.sub(r'[^\d.-]', '', item)
        fixed_items.append(item)
    
    return ','.join(fixed_items)

def clean_extra_files(directory):
    """
    清理目录中的额外文件（如txt、md等）
    """
    for root, dirs, files in os.walk(directory):
        for file_name in files:
            if file_name.endswith(('.txt', '.md', '.log')):
                file_path = os.path.join(root, file_name)
                os.remove(file_path)
                print(f"删除额外文件: {os.path.relpath(file_path, os.getcwd())}")

if __name__ == "__main__":
    # 输入和输出路径（仅这两个为绝对路径）
    input_dir = "D:\\software\\ANSYS\\Programme\\TransientStructural_0222\\TransientStructural_0222_files\\dp0\\SYS-1\\MECH"
    output_dir = "D:\\software\\ANSYS\\Programme\\TransientStructural_0222\\TransientStructural_0222_files\\dp0\\SYS-1\\PROCESS"
    
    print("开始处理CSV文件...")
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    
    # 执行处理
    process_csv_files(input_dir, output_dir)