# ANSYS TwinBuilder CSV数据处理器

## 项目背景

ANSYS Transient Structural分析中，使用DynamicRomPreprocessing插件导出的CSV数据文件常常无法直接在ANSYS TwinBuilder中加载，会出现以下错误：

- "Can't read number in csv" - CSV文件中的数字格式问题
- "time isn't growing" - 时间值不是单调递增的
- "Initial conditions differ between scenarios" - 不同场景的初始条件不一致

## 项目功能

本项目提供了一个简单易用的图形界面工具，用于处理ANSYS DynamicRomPreprocessing插件导出的CSV数据，解决其在TwinBuilder中无法加载的问题。

### 主要功能

1. **CSV格式修复**：
   - 自动将分号分隔符替换为逗号
   - 修复标题行的驼峰命名问题（如TimeForce -> Time,Force）
   - 清理数据项中的多余空格

2. **文件组织**：
   - 自动识别场景文件夹（如Scenario_1, s1等）
   - 保持原始文件结构，将处理后的文件保存到指定目录

3. **用户友好的界面**：
   - 支持拖放文件夹到界面
   - 点击浏览按钮选择文件夹
   - 默认输出路径为输入文件夹同路径下的PROCESS文件夹
   - 实时显示处理进度和状态

## 使用方法

### 方法一：使用图形界面

#### 方式1：使用启动脚本（推荐）
双击运行`启动GUI.bat`文件，脚本会自动：
- 检查并激活虚拟环境
- 安装必要的依赖包
- 启动GUI应用程序

#### 方式2：手动启动
1. 安装依赖：
   ```
   pip install -r requirements.txt
   ```

2. 运行GUI应用：
   ```
   python gui_app.py
   ```

3. 使用界面：
   - 拖放包含CSV文件的文件夹到输入区域，或点击"浏览..."按钮选择文件夹
   - 确认输出路径（默认为输入文件夹同路径下的PROCESS文件夹）
   - 点击"开始处理"按钮
   - 等待处理完成

### 方法二：使用命令行

1. 直接运行DataProcessing.py脚本：
   ```
   python DataProcessing.py
   ```

2. 修改脚本中的输入和输出路径：
   ```python
   input_dir = "你的输入文件夹路径"
   output_dir = "你的输出文件夹路径"
   ```

## 技术实现

### 核心处理逻辑

1. **标题行处理**：
   - 检测并分割驼峰命名的标题（如TimeForce -> Time,Force）
   - 将分号分隔符替换为逗号

2. **数据行处理**：
   - 将分号分隔符替换为逗号
   - 清理数据项中的多余空格
   - 保持原始数据的完整性和顺序

3. **文件结构处理**：
   - 自动识别场景文件夹
   - 保持原始文件结构
   - 确保所有数据都被保留

### 注意事项

- 本工具只进行基础的格式规范，不修改数据的具体值和位置
- 处理后的文件应该能够正常在ANSYS TwinBuilder中加载
- 如果仍有问题，可能需要检查数据本身的完整性

## 文件结构

```
TwinBuilder/
├── DataProcessing.py     # 核心数据处理脚本
├── gui_app.py           # 图形界面应用
├── 启动GUI.bat          # Windows启动脚本（推荐使用）
├── requirements.txt     # 依赖包列表
└── README.md           # 项目说明文档
```

## 依赖项

- Python 3.6+
- PyQt5 5.15.9

## 许可证

本项目仅供学习和研究使用。