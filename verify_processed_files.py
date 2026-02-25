import os

def verify_processed_files():
    """
    验证处理后的文件
    """
    target_base_path = r"D:\software\ANSYS\Programme\TransientStructural_0222\TransientStructural_0222_files\dp0\SYS-1"
    process_folder = os.path.join(target_base_path, "PROCESS")
    
    print("=" * 60)
    print("验证处理后的文件")
    print("=" * 60)
    
    # 检查每个场景
    for scenario_name in sorted(os.listdir(process_folder)):
        scenario_path = os.path.join(process_folder, scenario_name)
        if not os.path.isdir(scenario_path):
            continue
            
        print(f"\n{scenario_name}:")
        
        # 检查每个文件
        for file_name in sorted(os.listdir(scenario_path)):
            file_path = os.path.join(scenario_path, file_name)
            if not os.path.isfile(file_path) or not file_name.endswith('.csv'):
                continue
                
            print(f"  {file_name}:")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            if lines:
                header_line = lines[0].strip()
                print(f"    标题行: {header_line}")
                
                cols = header_line.split(',')
                print(f"    列数: {len(cols)}")
                for j in range(min(3, len(cols))):
                    print(f"      第{j}列: '{cols[j].strip()}'")
                
                # 检查数据行
                if len(lines) > 1:
                    data_line = lines[1].strip()
                    data_cols = data_line.split(',')
                    print(f"    第一行数据: {data_line}")
                    print(f"    数据列数: {len(data_cols)}")
                    if len(data_cols) >= 2:
                        try:
                            time_val = float(data_cols[0].strip())
                            print(f"      时间值: {time_val}")
                        except ValueError:
                            print(f"      时间值无法解析: '{data_cols[0].strip()}'")
    
    print("\n" + "=" * 60)
    print("验证完成！")
    print("=" * 60)

if __name__ == "__main__":
    verify_processed_files()