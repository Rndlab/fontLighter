#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字体文件子集化工具 - 增强版
弹出文件选择器选择TTF文件，在原目录生成_lighter后缀的子集字体
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog
from fontTools import subset
from fontTools.ttLib import TTFont

def load_common_chinese(txt_file):
    """从TXT文件加载常用汉字"""
    chars = set()
    try:
        with open(txt_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                # 解析格式：0001	一	yī
                parts = line.split('\t')
                if len(parts) >= 2:
                    chinese_char = parts[1].strip()
                    if chinese_char:
                        chars.add(chinese_char)
        
        print(f"✓ 从 {txt_file} 加载了 {len(chars)} 个汉字")
        return chars
    except Exception as e:
        print(f"✗ 读取TXT文件失败: {e}")
        return set()

def get_common_symbols():
    """返回常用符号 - 简化为最常用符号"""
    # 基本ASCII符号
    basic_symbols = set("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")
    
    # 中文常用标点符号
    chinese_punctuation = set("，。、；：？！「」『』（）【】《》〈〉．·―～")
    
    # 基本数学符号（只保留最常见）
    math_symbols = set("+-×÷=<>±%‰°√∞≈≠≤≥")
    
    # 货币符号
    currency_symbols = set("¥€$")
    
    # 其他常用符号（简化）
    other_symbols = set("•…—·※©®™☆★○●◎◇◆□■△▲▽▼→←↑↓♂♀")
    
    # 合并所有符号
    all_symbols = (basic_symbols | chinese_punctuation | 
                   math_symbols | currency_symbols | other_symbols)
    
    return all_symbols

def get_alphanumeric():
    """返回英文字母和数字"""
    # 英文字母（大小写）
    letters = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    
    # 数字
    digits = set("0123456789")
    
    # 只保留空格
    whitespace = set(" ")
    
    return letters | digits | whitespace

def create_character_set(chinese_file_path):
    """创建要保留的字符集合"""
    # 1. 加载常用汉字
    chinese_chars = load_common_chinese(chinese_file_path)
    
    # 2. 添加英文字母和数字
    alphanumeric = get_alphanumeric()
    
    # 3. 添加常用符号
    symbols = get_common_symbols()
    
    # 合并所有字符
    all_chars = chinese_chars | alphanumeric | symbols
    
    # 转换为字符串
    chars_str = ''.join(all_chars)
    
    print(f"✓ 总计要保留的字符数: {len(chars_str)}")
    print(f"  汉字: {len(chinese_chars)}")
    print(f"  字母和数字: {len(alphanumeric)}")
    print(f"  符号: {len(symbols)}")
    
    return chars_str

def get_chinese_file_path(script_dir, font_file_path):
    """获取汉字表文件路径"""
    # 优先在字体文件所在目录查找
    font_dir = os.path.dirname(font_file_path)
    possible_paths = [
        os.path.join(font_dir, "common_chinese.txt"),
        os.path.join(script_dir, "common_chinese.txt"),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    
    # 如果都没找到，返回None
    return None

def generate_output_filename(input_file):
    """生成输出文件名，添加_lighter后缀"""
    directory = os.path.dirname(input_file)
    filename = os.path.basename(input_file)
    name, ext = os.path.splitext(filename)
    
    # 如果已经有_lighter后缀，避免重复添加
    if name.endswith('_lighter'):
        new_name = f"{name}{ext}"
    else:
        new_name = f"{name}_lighter{ext}"
    
    output_file = os.path.join(directory, new_name)
    
    # 避免覆盖，如果文件已存在则添加数字后缀
    counter = 1
    original_output = output_file
    while os.path.exists(output_file):
        if name.endswith('_lighter'):
            base_name = name[:-8]  # 移除_lighter
        else:
            base_name = name
        new_name = f"{base_name}_lighter({counter}){ext}"
        output_file = os.path.join(directory, new_name)
        counter += 1
    
    return output_file

def subset_font(font_file_path, chinese_file_path):
    """缩减字体文件"""
    
    # 检查输入文件是否存在
    if not os.path.exists(font_file_path):
        print(f"✗ 错误: 字体文件不存在: {font_file_path}")
        return False
    
    if not os.path.exists(chinese_file_path):
        print(f"✗ 错误: 汉字表文件不存在: {chinese_file_path}")
        return False
    
    # 获取要保留的字符
    print("=" * 60)
    print("开始创建字符集...")
    text = create_character_set(chinese_file_path)
    
    if not text:
        print("✗ 错误: 字符集为空")
        return False
    
    # 生成输出文件名
    output_font = generate_output_filename(font_file_path)
    
    print("\n" + "=" * 60)
    print(f"开始缩减字体: {os.path.basename(font_file_path)}")
    print(f"输出文件: {os.path.basename(output_font)}")
    
    try:
        # 准备参数 - 简化参数避免错误
        args = [
            font_file_path,
            f'--text={text}',
            f'--output-file={output_font}',
            '--no-hinting',
            '--desubroutinize',
            '--layout-features=*',
            '--glyph-names',
            '--symbol-cmap',
            '--legacy-cmap',
            '--notdef-glyph',
            '--notdef-outline',
            '--ignore-missing-unicodes',  # 忽略缺失的Unicode字符
        ]
        
        print("正在处理字体，请稍候...")
        
        # 执行子集化
        subset.main(args)
        
        # 验证输出文件
        if os.path.exists(output_font):
            original_size = os.path.getsize(font_file_path)
            new_size = os.path.getsize(output_font)
            reduction = (1 - new_size / original_size) * 100
            
            # 检查实际包含的字形数
            font = TTFont(output_font)
            num_glyphs = len(font.getGlyphOrder())
            font.close()
            
            print(f"\n✓ 字体缩减完成!")
            print(f"原始文件: {os.path.basename(font_file_path)} ({original_size:,} 字节)")
            print(f"新文件: {os.path.basename(output_font)} ({new_size:,} 字节)")
            print(f"缩减比例: {reduction:.1f}%")
            print(f"包含字形数: {num_glyphs}")
            
            return True, output_font
        else:
            print("✗ 错误: 输出文件未生成")
            return False, None
            
    except Exception as e:
        print(f"✗ 字体处理失败: {e}")
        
        # 尝试更简单的参数
        print("\n尝试使用更简单的参数重新处理...")
        try:
            simple_args = [
                font_file_path,
                f'--text={text}',
                f'--output-file={output_font}',
                '--ignore-missing-unicodes',
            ]
            
            subset.main(simple_args)
            
            if os.path.exists(output_font):
                original_size = os.path.getsize(font_file_path)
                new_size = os.path.getsize(output_font)
                reduction = (1 - new_size / original_size) * 100
                
                print(f"\n✓ 字体缩减完成 (使用简化参数)!")
                print(f"原始文件: {os.path.basename(font_file_path)} ({original_size:,} 字节)")
                print(f"新文件: {os.path.basename(output_font)} ({new_size:,} 字节)")
                print(f"缩减比例: {reduction:.1f}%")
                return True, output_font
        except Exception as e2:
            print(f"✗ 简化处理也失败: {e2}")
        
        return False, None

def select_font_file():
    """弹出文件选择器选择字体文件"""
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口
    
    filetypes = [
        ("TrueType字体文件", "*.ttf"),
        ("所有文件", "*.*")
    ]
    
    font_file = filedialog.askopenfilename(
        title="选择要处理的字体文件",
        filetypes=filetypes,
        initialdir=os.path.expanduser("~")
    )
    
    root.destroy()
    
    if not font_file:
        print("未选择字体文件，程序退出")
        return None
    
    return font_file

def main():
    """主函数"""
    # 检查fonttools是否安装
    try:
        import fontTools
    except ImportError:
        print("✗ 错误: 需要安装 fonttools 库")
        print("请运行: pip install fonttools")
        return 1
    
    print("=" * 60)
    print("字体文件子集化工具")
    print("=" * 60)
    print("说明:")
    print("1. 请选择要处理的字体文件")
    print("2. 需要common_chinese.txt文件（在字体文件目录或脚本目录）")
    print("3. 输出文件在原目录，文件名添加_lighter后缀")
    print("=" * 60)
    
    # 获取脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 选择字体文件
    font_file = select_font_file()
    if not font_file:
        return 1
    
    # 查找汉字表文件
    chinese_file = get_chinese_file_path(script_dir, font_file)
    if not chinese_file:
        print("✗ 错误: 未找到common_chinese.txt文件")
        print("请将common_chinese.txt文件放在以下位置之一:")
        print(f"1. 字体文件目录: {os.path.dirname(font_file)}")
        print(f"2. 脚本目录: {script_dir}")
        return 1
    
    print(f"✓ 找到汉字表文件: {chinese_file}")
    print(f"✓ 选择的字体文件: {font_file}")
    
    # 执行字体缩减
    success, output_file = subset_font(font_file, chinese_file)
    
    if success:
        print("\n" + "=" * 60)
        print("✓ 处理完成!")
        print(f"新字体已保存为: {output_file}")
        print("\n使用建议:")
        print("1. 可以在网页中使用，提高加载速度")
        print("2. 如需更多字符，可修改 common_chinese.txt 文件")
        print("=" * 60)
        return 0
    else:
        print("\n" + "=" * 60)
        print("✗ 处理失败")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    # 检查tkinter是否可用
    try:
        import tkinter
    except ImportError:
        print("✗ 错误: tkinter 不可用")
        print("在Windows上，请重新安装Python并选择安装tkinter")
        sys.exit(1)
    
    sys.exit(main())