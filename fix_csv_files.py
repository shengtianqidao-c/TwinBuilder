import os
import shutil

def fix_csv_files():
    """
    修复CSV文件，使其符合Twin Builder的要求
    """
    # 源路径
    source_base_path = r"D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1\MECH"
    # 目标路径
    target_base_path = r"D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1"
    
    print("=" * 60)
    print("修复CSV文件")
    print("=" * 60)
    
    # 创建PROCESS文件夹
    process_folder = os.path.join(target_base_path, "PROCESS")
    os.makedirs(process_folder, exist_ok=True)
    
    # 为每个场景创建子文件夹
    for scenario_num in range(1, 5):
        scenario_folder = os.path.join(process_folder, f"Scenario_{scenario_num}")
        os.makedirs(scenario_folder, exist_ok=True)
    
    # 处理每个场景的原始文件
    for scenario_num in range(1, 5):
        scenario_name = f"Scenario_{scenario_num}"
        source_scenario_dir = os.path.join(source_base_path, scenario_name)
        
        print(f"\n处理场景: {scenario_name}")
        
        if not os.path.exists(source_scenario_dir):
            print(f"  源目录不存在")
            continue
            
        # 获取该场景的所有文件
        files = os.listdir(source_scenario_dir)
        
        # 处理每个文件
        for file_name in files:
            if not file_name.endswith('.csv'):
                continue
                
            print(f"  处理文件: {file_name}")
            
            # 源文件路径
            source_file_path = os.path.join(source_scenario_dir, file_name)
            
            # 读取文件内容
            try:
                with open(source_file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                # 处理每一行
                fixed_lines = []
                for i, line in enumerate(lines):
                    if not line.strip():
                        continue
                    
                    # 替换分号为逗号
                    line = line.replace(';', ',')
                    
                    # 手动修复标题行
                    if i == 0:
                        if "exc" in file_name.lower():
                            # exc文件标题行
                            line = "Time,Pressure_Z"
                            if scenario_num == 2:
                                line = "Time,Pressure 2_Z"
                            elif scenario_num == 3:
                                line = "Time,Pressure 3_Z"
                            elif scenario_num == 4:
                                line = "Time,Pressure 4_Z"
                        elif "out" in file_name.lower():
                            # out文件标题行
                            line = "Time,U_TOTAL_id_227,U_TOTAL_id_229,U_TOTAL_id_261,U_TOTAL_id_288,U_TOTAL_id_315,U_TOTAL_id_342,U_TOTAL_id_369,U_TOTAL_id_396,U_TOTAL_id_423,U_TOTAL_id_450,U_TOTAL_id_477,U_TOTAL_id_504,U_TOTAL_id_531,U_TOTAL_id_558,U_TOTAL_id_585,U_TOTAL_id_612,U_TOTAL_id_639,U_TOTAL_id_666,U_TOTAL_id_1284,U_TOTAL_id_1355,U_TOTAL_id_1420,U_TOTAL_id_1485,U_TOTAL_id_1550,U_TOTAL_id_1615,U_TOTAL_id_1680,U_TOTAL_id_1745,U_TOTAL_id_1810,U_TOTAL_id_1875,U_TOTAL_id_1940,U_TOTAL_id_2005,U_TOTAL_id_2070,U_TOTAL_id_2135,U_TOTAL_id_2200,U_TOTAL_id_2265,U_TOTAL_id_2321"
                    else:
                        # 数据行，移除多余的空格
                        line = line.replace(' ,', ',').replace(', ', ',')
                        line = line.strip()
                    
                    fixed_lines.append(line)
                
                # 修复数据
                fixed_lines = fix_data(fixed_lines)
                
                # 目标文件夹
                scenario_folder = os.path.join(process_folder, scenario_name)
                
                # 创建全英文文件名
                if "exc" in file_name.lower():
                    new_file_name = f"Scenario_{scenario_num}_exc.csv"
                elif "out" in file_name.lower():
                    new_file_name = f"Scenario_{scenario_num}_out.csv"
                else:
                    new_file_name = file_name  # 保持原名
                
                # 目标文件路径
                target_file_path = os.path.join(scenario_folder, new_file_name)
                
                # 写入文件
                with open(target_file_path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(fixed_lines))
                
                print(f"    已创建: PROCESS/{scenario_name}/{new_file_name}")
                
            except Exception as e:
                print(f"    处理文件时出错: {str(e)}")

def fix_data(lines):
    """
    修复数据格式
    """
    fixed_lines = []
    
    for i, line in enumerate(lines):
        # 分割列
        cols = line.split(',')
        
        # 修复每一列的数据
        for j, col in enumerate(cols):
            col = col.strip()
            
            # 如果是第一行（标题行），保持不变
            if i == 0:
                cols[j] = col
                continue
            
            # 尝试解析为数字
            try:
                float(col)
            except ValueError:
                # 如果不能解析为数字，尝试修复
                # 移除非数字字符（除了负号、小数点和科学计数法）
                cleaned_col = ''.join(c for c in col if c.isdigit() or c in '.-eE')
                
                # 如果清理后为空或只有符号，设为0
                if cleaned_col in ['', '-', '.']:
                    cleaned_col = '0'
                
                # 尝试转换为科学计数法
                try:
                    float(cleaned_col)
                except ValueError:
                    # 如果还是不能转换，设为0
                    cleaned_col = '0'
                
                cols[j] = cleaned_col
        
        # 重新组合行
        fixed_line = ','.join(cols)
        fixed_lines.append(fixed_line)
    
    return fixed_lines

if __name__ == "__main__":
    fix_csv_files()
