import sys
import os
import re
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QLabel, QPushButton, QTextEdit, 
                            QFileDialog, QMessageBox, QProgressBar)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QDragEnterEvent, QDropEvent


class DataProcessor(QThread):
    """数据处理线程"""
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, input_dir, output_dir):
        super().__init__()
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.is_running = True
    
    def run(self):
        """处理CSV文件"""
        try:
            self.status_updated.emit("Starting...")
            
            # 确保目标目录存在
            if not os.path.exists(self.output_dir):
                os.makedirs(self.output_dir)
            
            # 遍历源目录中的所有场景文件夹
            scenario_folders = []
            for item in os.listdir(self.input_dir):
                if not self.is_running:
                    self.finished.emit(False, "Canceled")
                    return
                    
                item_path = os.path.join(self.input_dir, item)
                if os.path.isdir(item_path):
                    # 检查是否为场景文件夹（如Scenario_1, s1等）
                    if re.match(r'(Scenario_|s)\d+', item):
                        scenario_folders.append(item)
            
            # 按场景编号排序
            def sort_key(folder):
                match = re.search(r'\d+', folder)
                return int(match.group()) if match else 0
            scenario_folders.sort(key=sort_key)
            
            total_files = 0
            processed_files = 0
            
            # 计算总文件数
            for scenario_folder in scenario_folders:
                scenario_path = os.path.join(self.input_dir, scenario_folder)
                for file_name in os.listdir(scenario_path):
                    if file_name.endswith('.csv'):
                        total_files += 1
            
            if total_files == 0:
                self.finished.emit(False, "NotFoundCSV")
                return
            
            # 处理每个场景文件夹
            for i, scenario_folder in enumerate(scenario_folders):
                if not self.is_running:
                    self.finished.emit(False, "Canceled")
                    return
                    
                scenario_path = os.path.join(self.input_dir, scenario_folder)
                target_scenario_path = os.path.join(self.output_dir, scenario_folder)
                if not os.path.exists(target_scenario_path):
                    os.makedirs(target_scenario_path)
                
                self.status_updated.emit(f"Processing: {scenario_folder}")
                
                # 处理场景文件夹中的CSV文件
                for file_name in os.listdir(scenario_path):
                    if not self.is_running:
                        self.finished.emit(False, "Canceled")
                        return
                        
                    if file_name.endswith('.csv'):
                        file_path = os.path.join(scenario_path, file_name)
                        target_file_path = os.path.join(target_scenario_path, file_name)
                        
                        # 读取并处理CSV文件内容
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # 处理CSV内容
                        processed_content = self.process_csv_content(content)
                        
                        # 写入处理后的文件
                        with open(target_file_path, 'w', encoding='utf-8') as f:
                            f.write(processed_content)
                        
                        processed_files += 1
                        progress = int((processed_files / total_files) * 100)
                        self.progress_updated.emit(progress)
                        self.status_updated.emit(f"Processed: {processed_files}/{total_files} - {file_name}")
            
            self.finished.emit(True, f"Processed {processed_files} files")
            
        except Exception as e:
            self.finished.emit(False, f"Error: {str(e)}")
    
    def stop(self):
        """停止处理"""
        self.is_running = False
    
    def process_csv_content(self, content):
        """处理CSV文件内容，包括修复标题行和数据格式"""
        lines = content.strip().split('\n')
        if not lines:
            return content
        
        # 修复标题行
        header_line = self.fix_header_line(lines[0])
        
        # 修复数据行
        data_lines = []
        for line in lines[1:]:
            fixed_line = self.fix_data_format(line)
            if fixed_line:
                data_lines.append(fixed_line)
        
        # 重新组合内容
        return '\n'.join([header_line] + data_lines)
    
    def fix_header_line(self, header_line):
        """修复标题行，处理可能的格式问题"""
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
    
    def fix_data_format(self, line):
        """修复数据行格式，确保数字格式正确"""
        # 替换分号为逗号
        line = line.replace(';', ',')
        
        # 清理数据项（去除多余空格）
        items = line.split(',')
        fixed_items = []
        
        for item in items:
            item = item.strip()
            fixed_items.append(item)
        
        return ','.join(fixed_items)


class MainWindow(QMainWindow):
    """主窗口"""
    def __init__(self):
        super().__init__()
        self.input_dir = ""
        self.output_dir = ""
        self.processor = None
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("ANSYS TwinBuilder CSV")
        self.setGeometry(300, 300, 600, 400)
        
        # 设置接受拖放
        self.setAcceptDrops(True)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建布局
        main_layout = QVBoxLayout()
        
        # 输入文件夹部分
        input_layout = QHBoxLayout()
        input_label = QLabel("Input Folder:")
        self.input_path_edit = QTextEdit()
        self.input_path_edit.setMaximumHeight(50)
        self.input_path_edit.setPlaceholderText("Input")
        browse_input_btn = QPushButton("...")
        browse_input_btn.clicked.connect(self.browse_input_folder)
        
        input_layout.addWidget(input_label)
        input_layout.addWidget(self.input_path_edit)
        input_layout.addWidget(browse_input_btn)
        
        # 输出文件夹部分
        output_layout = QHBoxLayout()
        output_label = QLabel("Output Folder:")
        self.output_path_edit = QTextEdit()
        self.output_path_edit.setMaximumHeight(50)
        self.output_path_edit.setPlaceholderText("Output")
        browse_output_btn = QPushButton("...")
        browse_output_btn.clicked.connect(self.browse_output_folder)
        
        output_layout.addWidget(output_label)
        output_layout.addWidget(self.output_path_edit)
        output_layout.addWidget(browse_output_btn)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        
        # 状态文本
        self.status_text = QTextEdit()
        self.status_text.setMaximumHeight(100)
        self.status_text.setReadOnly(True)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.process_btn = QPushButton("Process")
        self.process_btn.clicked.connect(self.start_processing)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.cancel_processing)
        self.cancel_btn.setEnabled(False)
        
        button_layout.addWidget(self.process_btn)
        button_layout.addWidget(self.cancel_btn)
        
        # 添加所有部件到主布局
        main_layout.addLayout(input_layout)
        main_layout.addLayout(output_layout)
        main_layout.addWidget(self.progress_bar)
        main_layout.addWidget(QLabel("Status:"))
        main_layout.addWidget(self.status_text)
        main_layout.addLayout(button_layout)
        
        central_widget.setLayout(main_layout)
    
    def dragEnterEvent(self, event):
        """拖动进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        """拖放事件"""
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if os.path.isdir(path):
                self.input_path_edit.setText(path)
                # 自动设置输出路径
                parent_dir = os.path.dirname(path)
                self.output_path_edit.setText(os.path.join(parent_dir, "PROCESS"))
    
    def browse_input_folder(self):
        """浏览输入文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "Select Input Folder")
        if folder:
            self.input_path_edit.setText(folder)
            # 自动设置输出路径
            parent_dir = os.path.dirname(folder)
            self.output_path_edit.setText(os.path.join(parent_dir, "PROCESS"))
    
    def browse_output_folder(self):
        """浏览输出文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.output_path_edit.setText(folder)
    
    def start_processing(self):
        """开始处理"""
        input_dir = self.input_path_edit.toPlainText().strip()
        output_dir = self.output_path_edit.toPlainText().strip()
        
        if not input_dir:
            QMessageBox.warning(self, "Warning", "Please select an input folder.")
            return
        
        if not os.path.isdir(input_dir):
            QMessageBox.warning(self, "Warning", "Input folder does not exist.")
            return
        
        if not output_dir:
            QMessageBox.warning(self, "Warning", "Please select an output folder.")
            return
        
        # 禁用按钮，显示进度条
        self.process_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_text.clear()
        
        # 创建并启动处理线程
        self.processor = DataProcessor(input_dir, output_dir)
        self.processor.progress_updated.connect(self.update_progress)
        self.processor.status_updated.connect(self.update_status)
        self.processor.finished.connect(self.processing_finished)
        self.processor.start()
    
    def cancel_processing(self):
        """取消处理"""
        if self.processor:
            self.processor.stop()
    
    def update_progress(self, value):
        """更新进度条"""
        self.progress_bar.setValue(value)
    
    def update_status(self, message):
        """更新状态文本"""
        self.status_text.append(message)
    
    def processing_finished(self, success, message):
        """处理完成"""
        self.process_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        
        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.warning(self, "Error", message)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())