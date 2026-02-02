# XTuner简化配置文件
# 这是一个更基础的配置，适用于大多数情况

# ==================== 基础设置 ====================
# 模型路径（从HuggingFace下载）
pretrained_model_name_or_path = 'Qwen/Qwen2-7B-Instruct'

# 训练数据路径
data_path = './xtuner_train_data.jsonl'

# 训练参数
max_epochs = 3  # 训练轮数
batch_size = 4  # 批次大小（根据GPU内存调整）
learning_rate = 2e-4  # 学习率
max_length = 2048  # 最大序列长度

# 输出目录
work_dir = './work_dirs'

# ==================== 模型配置 ====================
# 使用LoRA微调（节省内存）
use_lora = True
lora_r = 64  # LoRA rank
lora_alpha = 16  # LoRA alpha
lora_dropout = 0.1

# ==================== 训练配置 ====================
# 保存设置
save_steps = 500  # 每多少步保存一次
save_total_limit = 2  # 最多保存多少个检查点

# 评估设置
evaluation_inputs = [
    '你好',
    '今天天气怎么样？',
    '介绍一下你自己',
]

# ==================== 以下部分通常不需要修改 ====================
# 如果需要自定义，可以参考XTuner官方文档

# 注意：这个简化配置需要配合XTuner的标准配置使用
# 如果直接使用，可能需要根据实际XTuner版本调整
# 建议使用 xtuner copy-cfg 命令获取标准配置模板
