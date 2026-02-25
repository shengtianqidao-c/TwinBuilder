import os
import re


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
    
    # 重新组合内容
    return '\n'.join([header_line] + data_lines)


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
    
    # 清理数据项（去除多余空格）
    items = line.split(',')
    fixed_items = []
    
    for item in items:
        item = item.strip()
        fixed_items.append(item)
    
    return ','.join(fixed_items)


if __name__ == "__main__":
    # 输入和输出路径（仅这两个为绝对路径）
    input_dir = "D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1\MECH2"
    output_dir = "D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1\PROCESS2"
    
    print("开始处理CSV文件...")
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    
    # 执行处理
    process_csv_files(input_dir, output_dir)