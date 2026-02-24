import os
import pandas as pd
import numpy as np
import re

def clean_csv_file(input_path, output_path):
    """
    清理CSV文件，去除空格和格式问题
    """
    try:
        # 读取原始文件
        with open(input_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 清理每一行
        cleaned_lines = []
        for line in lines:
            # 去除行首尾空格
            line = line.strip()
            # 规范化分隔符（去除分号前后的空格）
            line = re.sub(r'\s*;\s*', ';', line)
            # 确保科学计数法格式正确
            line = re.sub(r'(\d+E[+-]\d+)', lambda m: m.group(1).upper(), line)
            cleaned_lines.append(line)
        
        # 创建输出目录（如果不存在）
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 写入清理后的文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(cleaned_lines))
            
        print(f"成功处理: {input_path} -> {output_path}")
        return True
        
    except Exception as e:
        print(f"处理文件 {input_path} 时出错: {str(e)}")
        return False

def process_scenario_files():
    """
    处理所有Scenario文件
    """
    # 定义输入和输出路径
    base_input_path = r"D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1\MECH"
    base_output_path = r"D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1\PRCESS"
    
    # 确保输出目录存在
    os.makedirs(base_output_path, exist_ok=True)
    
    # 处理所有Scenario文件夹
    for scenario_num in range(1, 5):  # Scenario_1 到 Scenario_4
        scenario_name = f"Scenario_{scenario_num}"
        input_scenario_dir = os.path.join(base_input_path, scenario_name)
        output_scenario_dir = os.path.join(base_output_path, scenario_name)
        
        # 如果输入目录存在
        if os.path.exists(input_scenario_dir):
            # 创建对应的输出目录
            os.makedirs(output_scenario_dir, exist_ok=True)
            
            # 处理exc和out文件
            for file_type in ['exc', 'out']:
                input_file = os.path.join(input_scenario_dir, f"{scenario_name}_{file_type}.csv")
                output_file = os.path.join(output_scenario_dir, f"{scenario_name}_{file_type}_cleaned.csv")
                
                if os.path.exists(input_file):
                    clean_csv_file(input_file, output_file)
                else:
                    print(f"文件不存在: {input_file}")
        else:
            print(f"目录不存在: {input_scenario_dir}")

def validate_time_consistency(scenario_dir):
    """
    验证exc和out文件的时间列是否一致
    """
    exc_file = None
    out_file = None
    
    # 查找文件
    for file in os.listdir(scenario_dir):
        if file.endswith('_exc_cleaned.csv'):
            exc_file = os.path.join(scenario_dir, file)
        elif file.endswith('_out_cleaned.csv'):
            out_file = os.path.join(scenario_dir, file)
    
    if not exc_file or not out_file:
        print(f"在 {scenario_dir} 中找不到清理后的文件")
        return False
    
    try:
        # 读取时间列
        exc_df = pd.read_csv(exc_file, sep=';')
        out_df = pd.read_csv(out_file, sep=';')
        
        exc_time = exc_df.iloc[:, 0].values
        out_time = out_df.iloc[:, 0].values
        
        # 检查时间点是否一致
        if np.array_equal(exc_time, out_time):
            print(f"{os.path.basename(scenario_dir)}: 时间列一致")
            return True
        else:
            print(f"{os.path.basename(scenario_dir)}: 时间列不一致!")
            print(f"  exc文件时间点数: {len(exc_time)}")
            print(f"  out文件时间点数: {len(out_time)}")
            return False
            
    except Exception as e:
        print(f"验证时间一致性时出错: {str(e)}")
        return False

def main():
    """
    主函数
    """
    print("开始处理Scenario文件...")
    
    # 处理所有文件
    process_scenario_files()
    
    # 验证处理结果
    base_output_path = r"D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1\PROSSCEING"
    
    print("\n验证时间列一致性...")
    for scenario_num in range(1, 5):
        scenario_dir = os.path.join(base_output_path, f"Scenario_{scenario_num}")
        if os.path.exists(scenario_dir):
            validate_time_consistency(scenario_dir)
    
    print("\n处理完成!")
    print(f"处理后的文件保存在: {base_output_path}")

if __name__ == "__main__":
    main()
