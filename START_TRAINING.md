# 开始XTuner训练 - 完整指南

## ✅ 当前状态检查

### 已完成的工作
1. ✅ **数据清洗** - `cleaned_conversations.jsonl` (5656条对话对)
2. ✅ **数据格式转换** - `xtuner_train_data.jsonl` (2828条训练数据)
   - 只保留了"我"的回复，用于学习你的说话风格
3. ✅ **训练配置** - `xtuner_config.py` 已准备好

### 训练数据说明
- **训练目标**: 学习"我"的回复风格和语气
- **数据格式**: 
  - user: 朋友的话
  - assistant: 你的回复（模型要学习的内容）
- **数据量**: 2828条对话对（足够进行微调）

## 🚀 开始训练步骤

### 步骤1: 安装依赖

```bash
# 安装XTuner和相关依赖
pip install xtuner torch transformers datasets accelerate

# 如果使用CUDA，安装支持CUDA的PyTorch
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

### 步骤2: 检查GPU（可选但推荐）

```bash
python -c "import torch; print('CUDA可用:', torch.cuda.is_available())"
```

如果有GPU，训练速度会快很多。如果没有GPU，也可以使用CPU训练，但速度会很慢。

### 步骤3: 开始训练

**方法1: 使用Python脚本（推荐）**
```bash
python train_xtuner.py
```

**方法2: 直接使用XTuner命令**
```bash
xtuner train xtuner_config.py
```

**方法3: 使用Windows批处理文件**
```bash
train.bat
```

## 📊 训练过程说明

训练开始后，你会看到：
- 模型下载（首次运行需要从HuggingFace下载Qwen2-7B模型，约14GB）
- 数据加载和处理
- 训练进度（loss值会逐渐下降）
- 定期保存检查点（每500步）
- 定期评估（每500步测试对话效果）

## ⚙️ 训练参数说明

当前配置（可在`xtuner_config.py`中修改）：
- **模型**: Qwen/Qwen2-7B-Instruct
- **训练轮数**: 3 epochs
- **批次大小**: 4（如果GPU内存不足，可改为2或1）
- **学习率**: 2e-4
- **保存频率**: 每500步保存一次
- **输出目录**: `./work_dirs/`

## 💡 重要提示

1. **首次训练需要下载模型**（约14GB），确保网络畅通
2. **训练时间**: 
   - GPU: 约2-6小时（取决于GPU性能）
   - CPU: 可能需要数天
3. **GPU内存**: 建议至少8GB，如果不足可减小batch_size
4. **训练过程不要中断**: 建议使用screen或tmux保持会话

## 📁 训练输出

训练完成后，模型文件保存在：
```
./work_dirs/
├── iter_500.pth          # 第500步的检查点
├── iter_1000.pth         # 第1000步的检查点
└── ...
```

## 🎯 使用训练后的模型

训练完成后，可以使用以下代码加载和使用模型：

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# 加载基础模型和LoRA权重
# 注意：需要先使用xtuner convert命令转换模型格式
# xtuner convert pth_to_hf xtuner_config.py ./work_dirs/iter_xxx ./hf_model_output

model_path = './hf_model_output'  # 转换后的模型路径
model = AutoModelForCausalLM.from_pretrained(model_path)
tokenizer = AutoTokenizer.from_pretrained(model_path)

# 使用模型
input_text = "你好"
inputs = tokenizer(input_text, return_tensors="pt")
outputs = model.generate(**inputs, max_length=512, temperature=0.7)
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

## ❓ 常见问题

**Q: 训练时出现CUDA out of memory错误**
A: 在`xtuner_config.py`中减小`batch_size`（改为2或1）

**Q: 训练速度很慢**
A: 确保使用了GPU，检查CUDA是否可用

**Q: 如何继续之前的训练**
A: 在`xtuner_config.py`中设置`load_from = './work_dirs/iter_xxx'`和`resume = True`

**Q: 模型效果不好**
A: 可以尝试增加训练轮数（max_epochs）或调整学习率

## 🎉 开始训练

现在你可以运行以下命令开始训练：

```bash
# 1. 安装依赖（如果还没安装）
pip install xtuner torch transformers datasets accelerate

# 2. 开始训练
python train_xtuner.py
```

祝训练顺利！🎊
