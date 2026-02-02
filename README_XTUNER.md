# XTuner 微调训练指南

本目录包含使用XTuner进行本地模型微调的完整脚本和配置。

## 文件说明

1. **convert_to_xtuner_format.py** - 数据格式转换脚本
   - 将清洗后的对话数据转换为XTuner训练格式
   - 输入: `cleaned_conversations.jsonl`
   - 输出: `xtuner_train_data.jsonl`

2. **xtuner_config.py** - XTuner训练配置文件
   - 包含模型、数据、训练参数等配置
   - 可根据需要修改模型路径、训练参数等

3. **train_xtuner.py** - 训练执行脚本
   - 检查依赖和数据
   - 执行XTuner训练
   - 输出微调后的模型

## 快速开始

### 一键设置（推荐）

```bash
# Linux/Mac
bash setup_xtuner.sh

# 或手动安装
pip install -r requirements.txt
```

### 一键准备和训练

```bash
# 运行快速开始脚本（会自动检查并执行所有步骤）
python quick_start.py
```

## 详细使用步骤

### 1. 安装依赖

```bash
# 方法1: 使用requirements.txt（推荐）
pip install -r requirements.txt

# 方法2: 手动安装
pip install xtuner torch transformers datasets accelerate
```

### 2. 数据准备

如果还没有清洗后的数据，先运行数据清洗脚本：

```bash
python clean_wechat_data.py
```

### 3. 转换数据格式

将清洗后的数据转换为XTuner格式：

```bash
python convert_to_xtuner_format.py
```

这会生成 `xtuner_train_data.jsonl` 文件。

### 4. 配置训练参数

编辑 `xtuner_config.py`，根据需要修改：

- **模型选择**: 修改 `pretrained_model_name_or_path`
  - 推荐: `Qwen/Qwen2-7B-Instruct` (需要从HuggingFace下载)
  - 其他选项: `internlm/internlm2-chat-7b`, `meta-llama/Llama-2-7b-chat-hf` 等

- **训练参数**:
  - `batch_size`: 批次大小（根据GPU内存调整，建议4-8）
  - `max_epochs`: 训练轮数（建议3-5）
  - `lr`: 学习率（建议2e-4）
  - `max_length`: 最大序列长度（建议2048）

- **输出路径**: `work_dir` 指定模型保存目录

### 5. 开始训练

运行训练脚本：

```bash
python train_xtuner.py
```

或者直接使用XTuner命令：

```bash
xtuner train xtuner_config.py
```

## 训练输出

训练完成后，模型文件会保存在 `./work_dirs/` 目录下，包括：

- 检查点文件（checkpoints）
- 最终模型文件
- 训练日志

## 使用微调后的模型

### 方法1: 使用transformers加载

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# 加载模型和tokenizer
model_path = './work_dirs/iter_xxx'  # 替换为实际的模型路径
model = AutoModelForCausalLM.from_pretrained(model_path)
tokenizer = AutoTokenizer.from_pretrained(model_path)

# 使用模型
inputs = tokenizer("你好", return_tensors="pt")
outputs = model.generate(**inputs, max_length=512)
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

### 方法2: 使用XTuner工具转换

```bash
# 将训练后的模型转换为HuggingFace格式
xtuner convert pth_to_hf xtuner_config.py ./work_dirs/iter_xxx ./hf_model_output
```

## 注意事项

1. **GPU内存**: 
   - 7B模型建议至少8GB GPU内存
   - 如果内存不足，可以减小 `batch_size` 或使用量化模型

2. **训练时间**:
   - 根据数据量和GPU性能，训练可能需要数小时到数天
   - 建议使用 `screen` 或 `tmux` 保持训练会话

3. **模型下载**:
   - 首次使用需要从HuggingFace下载基础模型
   - 确保网络连接正常，或使用镜像源

4. **数据质量**:
   - 确保训练数据质量良好
   - 建议至少1000条以上的对话对

## 常见问题

### Q: 训练时出现CUDA out of memory错误
A: 减小 `batch_size` 或 `max_length`，或使用梯度累积 (`accumulative_counts`)

### Q: 如何继续之前的训练？
A: 在 `xtuner_config.py` 中设置 `load_from = './work_dirs/iter_xxx'` 和 `resume = True`

### Q: 训练速度很慢
A: 检查是否使用了GPU，确保CUDA可用。如果使用CPU训练会非常慢。

### Q: 如何评估模型效果？
A: 训练过程中会自动进行评估（根据 `evaluation_inputs`），也可以手动测试对话效果。

## 参考资源

- [XTuner官方文档](https://github.com/InternLM/xtuner)
- [HuggingFace模型库](https://huggingface.co/models)
- [LoRA微调原理](https://arxiv.org/abs/2106.09685)
