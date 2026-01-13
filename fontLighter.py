#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字体文件缩减工具 - 精简版
"""

import os
import sys
from fontTools import subset
from fontTools.ttLib import TTFont

def load_common_chinese(txt_file="common_chinese.txt"):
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

def create_character_set():
    """创建要保留的字符集合"""
    # 1. 加载常用汉字
    chinese_chars = load_common_chinese("common_chinese.txt")
    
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

def subset_font(input_font="input.ttf", output_font="output_subset.ttf"):
    """缩减字体文件"""
    
    # 检查输入文件是否存在
    if not os.path.exists(input_font):
        print(f"✗ 错误: 输入字体文件不存在: {input_font}")
        print(f"请将字体文件命名为 {input_font} 并放在同一目录")
        return False
    
    # 检查汉字文件是否存在
    if not os.path.exists("common_chinese.txt"):
        print("✗ 错误: 常用汉字表文件不存在: common_chinese.txt")
        return False
    
    # 获取要保留的字符
    print("=" * 60)
    print("开始创建字符集...")
    text = create_character_set()
    
    if not text:
        print("✗ 错误: 字符集为空")
        return False
    
    print("\n" + "=" * 60)
    print(f"开始缩减字体: {input_font}")
    
    try:
        # 准备参数 - 简化参数避免错误
        args = [
            input_font,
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
            original_size = os.path.getsize(input_font)
            new_size = os.path.getsize(output_font)
            reduction = (1 - new_size / original_size) * 100
            
            # 检查实际包含的字形数
            font = TTFont(output_font)
            num_glyphs = len(font.getGlyphOrder())
            font.close()
            
            print(f"\n✓ 字体缩减完成!")
            print(f"原始文件: {input_font} ({original_size:,} 字节)")
            print(f"新文件: {output_font} ({new_size:,} 字节)")
            print(f"缩减比例: {reduction:.1f}%")
            print(f"包含字形数: {num_glyphs}")
            
            # 测试字体是否有效
            print("\n测试新字体...")
            try:
                test_font = TTFont(output_font)
                if len(test_font.getGlyphOrder()) > 1:
                    print("✓ 新字体测试成功，可以使用")
                else:
                    print("⚠ 警告: 新字体可能为空")
                test_font.close()
            except:
                print("⚠ 警告: 新字体读取测试失败")
            
            return True
        else:
            print("✗ 错误: 输出文件未生成")
            return False
            
    except Exception as e:
        print(f"✗ 字体处理失败: {e}")
        
        # 尝试更简单的参数
        print("\n尝试使用更简单的参数重新处理...")
        try:
            simple_args = [
                input_font,
                f'--text={text}',
                f'--output-file={output_font}',
                '--ignore-missing-unicodes',
            ]
            
            subset.main(simple_args)
            
            if os.path.exists(output_font):
                original_size = os.path.getsize(input_font)
                new_size = os.path.getsize(output_font)
                reduction = (1 - new_size / original_size) * 100
                
                print(f"\n✓ 字体缩减完成 (使用简化参数)!")
                print(f"原始文件: {input_font} ({original_size:,} 字节)")
                print(f"新文件: {output_font} ({new_size:,} 字节)")
                print(f"缩减比例: {reduction:.1f}%")
                return True
        except Exception as e2:
            print(f"✗ 简化处理也失败: {e2}")
        
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("字体文件缩减工具 - 精简版")
    print("=" * 60)
    print("说明:")
    print("1. 请确保同目录下有: input.ttf (原始字体)")
    print("2. 请确保同目录下有: common_chinese.txt (常用汉字表)")
    print("3. 输出文件为: output_subset.ttf")
    print("=" * 60)
    
    # 执行字体缩减
    success = subset_font()
    
    if success:
        print("\n" + "=" * 60)
        print("✓ 处理完成! 新字体已保存为: output_subset.ttf")
        print("\n使用建议:")
        print("1. 可以在网页中使用，提高加载速度")
        print("2. 如需更多字符，可修改 common_chinese.txt 文件")
        print("=" * 60)
        return 0
    else:
        return 1

def check_fonttools():
    """检查fonttools是否安装"""
    try:
        import fontTools
        return True
    except ImportError:
        print("✗ 错误: 需要安装 fonttools 库")
        print("请运行: pip install fonttools")
        return False

def create_sample_files():
    """创建必要的示例文件"""
    # 创建示例汉字表文件（如果需要）
    if not os.path.exists("common_chinese.txt"):
        print("创建示例汉字表文件...")
        sample_content = """0001	一	yī
0002	乙	yǐ
0003	二	èr
0004	十	shí
0005	丁	dīng
0006	厂	chǎng
0007	七	qī
0008	卜	bo, bǔ
0009	八	bā
0010	人	rén
0011	入	rù
0012	儿	ér
0013	几	jǐ, jī
0014	了	le, liǎo
0015	乃	nǎi
0016	刀	dāo
0017	力	lì
0018	又	yòu
0019	三	sān
0020	千	qiān"""
        
        with open("common_chinese.txt", 'w', encoding='utf-8') as f:
            f.write(sample_content)
        print("✓ 已创建示例汉字表文件: common_chinese.txt")
        print("注意: 这仅包含少量示例汉字，请替换为完整的汉字表")
    
    # 检查输入字体文件是否存在
    if not os.path.exists("input.ttf"):
        print("\n✗ 错误: 输入字体文件不存在: input.ttf")
        print("请将您的字体文件重命名为 input.ttf 并放在同一目录")
        return False
    
    return True

if __name__ == "__main__":
    # 检查fonttools是否安装
    if not check_fonttools():
        sys.exit(1)
    
    # 创建必要的文件
    if not create_sample_files():
        sys.exit(1)
    
    sys.exit(main())