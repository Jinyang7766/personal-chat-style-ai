#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
将清洗后的对话数据转换为XTuner训练格式
XTuner通常使用messages格式：包含role和content字段
"""

import json
import os
import sys

# 设置输出编码为UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

INPUT_FILE = 'cleaned_conversations.jsonl'
OUTPUT_FILE = 'xtuner_train_data.jsonl'  # XTuner训练数据格式


def convert_to_xtuner_format(input_file: str, output_file: str):
    """
    将对话对转换为XTuner格式
    
    XTuner格式示例：
    {
        "conversation": [
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "你好！有什么可以帮助你的吗？"}
        ]
    }
    """
    print(f"开始转换数据格式: {input_file} -> {output_file}")
    
    converted_data = []
    
    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            try:
                data = json.loads(line.strip())
                context = data.get('context', '').strip()
                response = data.get('response', '').strip()
                context_sender = data.get('context_sender', '')
                response_sender = data.get('response_sender', '')
                
                # 跳过空内容
                if not context or not response:
                    continue
                
                # 构建XTuner格式的对话
                # 训练目标：让模型学习"我"的回复风格
                # 只保留response是"我"说的对话对，这样模型会学习：
                # - 输入：朋友的话（user）
                # - 输出：我的回复（assistant，学习我的说话风格）
                
                if response_sender == '我':
                    # 如果response是"我"说的，那么context是"朋友"说的
                    # 训练模型根据"朋友"的话回复（学习"我"的回复风格）
                    xtuner_item = {
                        "conversation": [
                            {"role": "user", "content": context},
                            {"role": "assistant", "content": response}
                        ]
                    }
                    converted_data.append(xtuner_item)
                # 注意：如果response是"朋友"说的，我们跳过这些数据
                # 因为我们的目标是学习"我"的回复风格，而不是朋友的
                
            except json.JSONDecodeError as e:
                print(f"警告: 第 {line_num} 行JSON解析失败: {e}")
                continue
            except Exception as e:
                print(f"警告: 第 {line_num} 行处理失败: {e}")
                continue
    
    # 保存转换后的数据
    print(f"\n保存转换后的数据到: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        for item in converted_data:
            json_line = json.dumps(item, ensure_ascii=False)
            f.write(json_line + '\n')
    
    print(f"✅ 转换完成！")
    print(f"   - 原始对话对数: {line_num}")
    print(f"   - 转换后数据条数: {len(converted_data)}")
    print(f"   - 输出文件: {output_file}")
    
    # 显示前几个示例
    if converted_data:
        print("\n前3个转换后的数据示例:")
        for i, item in enumerate(converted_data[:3], 1):
            print(f"\n示例 {i}:")
            print(json.dumps(item, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if not os.path.exists(INPUT_FILE):
        print(f"错误: 找不到输入文件 {INPUT_FILE}")
        print("请先运行 clean_wechat_data.py 生成清洗后的数据")
    else:
        convert_to_xtuner_format(INPUT_FILE, OUTPUT_FILE)
