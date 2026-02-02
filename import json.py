import json

def convert_data(input_file, output_file, target_format="alpaca"):
    """
    将自定义格式的JSONL聊天数据转换为Llama Factory支持的格式。

    Args:
        input_file (str): 输入文件路径，例如 "F:/AI/cursor/data/data.jsonl"
        output_file (str): 输出文件路径，例如 "./data/wechat_alpaca.json"
        target_format (str): 目标格式，可选 'alpaca' 或 'sharegpt'
    """
    converted_data = []

    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            try:
                record = json.loads(line.strip())
                # 根据你的数据，提取关键字段（请根据实际情况调整键名）
                # 你的数据键：context, response, context_sender, response_sender
                human = record.get("context", "").strip()  # 用户说的话
                assistant = record.get("response", "").strip()  # AI/朋友的回复
                human_sender = record.get("context_sender", "user")
                assistant_sender = record.get("response_sender", "assistant")

                if not human or not assistant:
                    print(f"警告: 第{line_num}行数据不完整，已跳过。")
                    continue

                if target_format.lower() == "alpaca":
                    # 转换为Alpaca格式 (单轮指令)
                    new_record = {
                        # instruction可以结合上下文，也可固定提示
                        "instruction": f"请根据对话进行回复。对话内容：{human}",
                        "input": "",  # 如果没有额外输入，可以留空
                        "output": assistant
                    }
                    converted_data.append(new_record)

                elif target_format.lower() == "sharegpt":
                    # 转换为ShareGPT格式 (多轮对话)
                    # 注意：这里假设你的一条记录是一个对话轮次。
                    # 如果你的单条JSONL包含多轮，需要先按对话ID分组，这里展示单轮情况。
                    new_record = {
                        "conversations": [
                            {"from": human_sender, "value": human},
                            {"from": assistant_sender, "value": assistant}
                        ]
                    }
                    converted_data.append(new_record)
                else:
                    raise ValueError(f"不支持的格式: {target_format}")

            except json.JSONDecodeError as e:
                print(f"错误: 第{line_num}行JSON解析失败 - {e}")
                continue

    # 保存转换后的数据
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(converted_data, f, ensure_ascii=False, indent=2)
    print(f"转换完成！共处理 {len(converted_data)} 条数据，已保存至 {output_file}")

# === 使用示例 ===
if __name__ == "__main__":
    # 请根据你的实际情况修改以下路径和格式
    input_file = "F:/AI/cursor/data/data.jsonl"  # 你的原始数据路径
    output_file_alpaca = "./data/wechat_alpaca.json"  # Alpaca格式输出路径
    output_file_sharegpt = "./data/wechat_sharegpt.json"  # ShareGPT格式输出路径