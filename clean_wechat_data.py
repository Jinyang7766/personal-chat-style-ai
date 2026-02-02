#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
微信聊天记录数据清洗脚本
功能：将微信导出的聊天记录清洗并转换为大模型训练用的问答对格式
"""

import pandas as pd
import json
import re
from typing import List, Tuple, Dict
import os
import sys

# 设置输出编码为UTF-8，避免Windows控制台编码问题
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass  # 如果reconfigure不可用，忽略错误

# ==================== 配置参数 ====================
INPUT_FILE = '_我的小🐶_utf8.csv'  # 输入文件路径
OUTPUT_FILE = 'cleaned_conversations.jsonl'  # 输出文件路径（JSONL格式）
MY_NICKNAME = '不负'  # 你的昵称，用于识别"我"的发言

# 过滤参数
MIN_MESSAGE_LENGTH = 2  # 最小消息长度（字符数），过滤过短消息
INVALID_MESSAGES = [  # 需要过滤的无效消息关键词
    '你已添加了朋友',
    '现在可以开始聊天了',
    '撤回了一条消息',
    '撤回消息',
    '拍了拍',
    '拍了拍你',
]

# 系统消息类型（Type字段）
SYSTEM_MESSAGE_TYPES = [49, 10000]  # 49=系统消息，10000=其他系统通知

# 非文本消息类型（Type字段）
NON_TEXT_TYPES = [3, 34, 43, 47, 48, 49, 62, 64, 2000]  # 图片、视频、文件、表情等


def is_valid_text_message(row: pd.Series) -> bool:
    """
    判断是否为有效的文本消息
    
    Args:
        row: DataFrame的一行数据
        
    Returns:
        bool: 是否为有效文本消息
    """
    # 1. 检查消息类型：只保留文本消息（Type=1）
    if pd.isna(row.get('Type')) or row['Type'] != 1:
        return False
    
    # 2. 检查消息内容是否为空
    content = str(row.get('StrContent', '')).strip()
    if not content or content == 'nan':
        return False
    
    # 3. 检查是否为系统消息（通过内容关键词）
    for invalid_msg in INVALID_MESSAGES:
        if invalid_msg in content:
            return False
    
    # 4. 检查消息长度
    if len(content) < MIN_MESSAGE_LENGTH:
        return False
    
    # 5. 检查是否为XML格式（表情包、图片等通常包含<msg>标签）
    if content.startswith('<msg>') or '<emoji' in content:
        return False
    
    return True


def merge_consecutive_messages(df: pd.DataFrame) -> List[Dict]:
    """
    合并同一人的连续发言
    
    Args:
        df: 清洗后的DataFrame
        
    Returns:
        List[Dict]: 合并后的消息列表，每个元素包含 'sender' 和 'content'
    """
    merged_messages = []
    
    if df.empty:
        return merged_messages
    
    current_sender = None
    current_content = []
    
    for _, row in df.iterrows():
        # 判断发送者：IsSender=1表示"我"，IsSender=0表示"朋友"
        is_me = row['IsSender'] == 1
        sender = 'me' if is_me else 'friend'
        content = str(row['StrContent']).strip()
        
        # 如果是同一人，合并内容
        if sender == current_sender:
            current_content.append(content)
        else:
            # 如果切换了发送者，保存上一条合并后的消息
            if current_sender is not None and current_content:
                merged_messages.append({
                    'sender': current_sender,
                    'content': ' '.join(current_content)  # 用空格连接多条消息
                })
            
            # 开始新的消息
            current_sender = sender
            current_content = [content]
    
    # 保存最后一条消息
    if current_sender is not None and current_content:
        merged_messages.append({
            'sender': current_sender,
            'content': ' '.join(current_content)
        })
    
    return merged_messages


def build_conversation_pairs(messages: List[Dict]) -> List[Dict]:
    """
    构建对话对（context, response）格式，包含说话者信息
    
    Args:
        messages: 合并后的消息列表
        
    Returns:
        List[Dict]: 对话对列表，格式为 [{'context': '...', 'response': '...', 'context_sender': '...', 'response_sender': '...'}, ...]
    """
    conversation_pairs = []
    
    if len(messages) < 2:
        return conversation_pairs
    
    # 遍历消息，构建连续的对话对
    for i in range(len(messages) - 1):
        current_msg = messages[i]
        next_msg = messages[i + 1]
        
        # 只保留交替的对话（避免同一人连续发言）
        if current_msg['sender'] != next_msg['sender']:
            # 将 'me' 转换为 '我'，'friend' 转换为 '朋友'
            context_sender = '我' if current_msg['sender'] == 'me' else '朋友'
            response_sender = '我' if next_msg['sender'] == 'me' else '朋友'
            
            conversation_pairs.append({
                'context': current_msg['content'],
                'response': next_msg['content'],
                'context_sender': context_sender,
                'response_sender': response_sender
            })
    
    return conversation_pairs


def clean_wechat_data(input_file: str, output_file: str, my_nickname: str = '不负'):
    """
    主函数：清洗微信聊天记录
    
    Args:
        input_file: 输入CSV文件路径
        output_file: 输出JSONL文件路径
        my_nickname: 你的昵称（用于识别"我"的发言，虽然主要用IsSender字段）
    """
    print(f"开始读取数据文件: {input_file}")
    
    # 1. 读取CSV文件（使用utf-8-sig编码处理BOM）
    try:
        df = pd.read_csv(input_file, encoding='utf-8-sig')
        print(f"成功读取 {len(df)} 条原始记录")
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    # 2. 数据清洗：筛选有效文本消息
    print("\n开始数据清洗...")
    valid_mask = df.apply(is_valid_text_message, axis=1)
    df_clean = df[valid_mask].copy()
    print(f"清洗后剩余 {len(df_clean)} 条有效文本消息")
    print(f"过滤掉 {len(df) - len(df_clean)} 条无效消息")
    
    # 3. 按时间排序（确保对话顺序正确）
    df_clean = df_clean.sort_values('CreateTime').reset_index(drop=True)
    
    # 4. 合并同一人的连续发言
    print("\n合并连续发言...")
    merged_messages = merge_consecutive_messages(df_clean)
    print(f"合并后得到 {len(merged_messages)} 条消息")
    
    # 5. 构建对话对
    print("\n构建对话对...")
    conversation_pairs = build_conversation_pairs(merged_messages)
    print(f"生成 {len(conversation_pairs)} 个对话对")
    
    # 6. 保存为JSONL格式（每行一个JSON对象）
    print(f"\n保存结果到: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        for pair in conversation_pairs:
            json_line = json.dumps(pair, ensure_ascii=False)
            f.write(json_line + '\n')
    
    print(f"✅ 数据清洗完成！")
    print(f"   - 原始记录数: {len(df)}")
    print(f"   - 有效消息数: {len(df_clean)}")
    print(f"   - 合并后消息数: {len(merged_messages)}")
    print(f"   - 生成对话对数: {len(conversation_pairs)}")
    print(f"   - 输出文件: {output_file}")
    
    # 7. 显示前几个对话对示例
    if conversation_pairs:
        print("\n前3个对话对示例:")
        for i, pair in enumerate(conversation_pairs[:3], 1):
            print(f"\n对话对 {i}:")
            context_preview = pair['context'][:50] + '...' if len(pair['context']) > 50 else pair['context']
            response_preview = pair['response'][:50] + '...' if len(pair['response']) > 50 else pair['response']
            print(f"  [{pair['context_sender']}] Context: {context_preview}")
            print(f"  [{pair['response_sender']}] Response: {response_preview}")


if __name__ == '__main__':
    # 检查输入文件是否存在
    if not os.path.exists(INPUT_FILE):
        print(f"错误: 找不到输入文件 {INPUT_FILE}")
        print("请确保文件路径正确")
    else:
        clean_wechat_data(INPUT_FILE, OUTPUT_FILE, MY_NICKNAME)
