import json
from collections import defaultdict

def convert_to_sharegpt(input_file, output_file):
    """
    将交替的对话行合并为完整的多轮对话（ShareGPT格式）。
    假设：一个连续的对话中，`context_sender` 和 `response_sender` 交替出现。
    """
    # 暂存对话，键为对话序列标识（这里简单用行索引模拟，理想情况应有对话ID）
    dialog_buffer = []
    all_conversations = []
    prev_sender = None

    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for i, line in enumerate(lines):
        try:
            record = json.loads(line.strip())
            human = record.get("context", "").strip()
            assistant = record.get("response", "").strip()
            human_sender = record.get("context_sender", "")
            assistant_sender = record.get("response_sender", "")

            if not human or not assistant:
                continue

            # 判断是否为新对话的开始（简单启发式：如果发送者不连贯或第一条）
            if prev_sender is None or prev_sender == assistant_sender:
                # 如果缓冲区有内容，先保存上一段对话
                if dialog_buffer:
                    all_conversations.append({"conversations": dialog_buffer.copy()})
                    dialog_buffer = []
                # 开始新的对话
                dialog_buffer.append({"from": _map_sender(human_sender), "value": human})
                dialog_buffer.append({"from": _map_sender(assistant_sender), "value": assistant})
            else:
                # 继续当前对话
                dialog_buffer.append({"from": _map_sender(human_sender), "value": human})
                dialog_buffer.append({"from": _map_sender(assistant_sender), "value": assistant})

            prev_sender = assistant_sender

        except json.JSONDecodeError:
            continue

    # 保存最后一段对话
    if dialog_buffer:
        all_conversations.append({"conversations": dialog_buffer.copy()})

    # 保存转换后的数据
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_conversations, f, ensure_ascii=False, indent=2)
    print(f"转换完成！共生成 {len(all_conversations)} 段完整对话，已保存至 {output_file}")
    # 打印第一段作为示例
    if all_conversations:
        print("\n第一段对话示例:")
        print(json.dumps(all_conversations[0], ensure_ascii=False, indent=2))

def _map_sender(sender):
    """将你的发送者映射到标准角色。"""
    if sender == "我":
        return "human"  # 或 "user"
    else:
        return "gpt"    # 代表你希望AI模仿的角色（朋友）

# 执行转换
if __name__ == "__main__":
    input_file = "F:/AI/cursor/data/data.jsonl"  # 你的原始数据路径
    output_file = "./data/wechat_sharegpt.json"  # ShareGPT格式输出路径
    convert_to_sharegpt(input_file, output_file)