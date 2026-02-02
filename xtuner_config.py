# XTuner配置文件
# 用于微调大语言模型

from xtuner.configs import llama2_chat_7b_internlm2_chat_7b_map_fn
from xtuner.dataset.map_fns import oasst1_map_fn, template_map_fn_factory
from xtuner.engine.hooks import (DatasetInfoHook, EvaluateChatHook,
                                 VarlenAttnArgsToMessageHubHook)
from xtuner.model import SupervisedFinetune
from xtuner.utils import PROMPT_TEMPLATE

#######################################################################
#                          PART 1  Settings                           #
#######################################################################
# Model
pretrained_model_name_or_path = 'Qwen/Qwen2-7B-Instruct'  # 基础模型，可以替换为其他模型
# 可选模型：
# - 'Qwen/Qwen2-7B-Instruct'
# - 'internlm/internlm2-chat-7b'
# - 'meta-llama/Llama-2-7b-chat-hf'
# - 'THUDM/chatglm3-6b'

use_varlen_attn = True

# Data
data_path = './xtuner_train_data.jsonl'  # 训练数据路径
prompt_template = PROMPT_TEMPLATE.qwen2_chat  # 提示词模板，根据模型选择
max_length = 2048  # 最大序列长度

# Scheduler & Optimizer
batch_size = 4  # 批次大小，根据GPU内存调整
accumulative_counts = 4  # 梯度累积步数
dataloader_num_workers = 0  # 数据加载器工作进程数
max_epochs = 3  # 训练轮数
optim_type = 'AdamW'
lr = 2e-4  # 学习率

# Save
save_steps = 500  # 每多少步保存一次
save_total_limit = 2  # 最多保存多少个检查点
save_strategy = 'steps'  # 保存策略

# Evaluate
evaluation_inputs = [
    '你好',
    '今天天气怎么样？',
    '介绍一下你自己',
]  # 评估时的输入问题

#######################################################################
#                      PART 2  Model & Tokenizer                     #
#######################################################################
model = dict(
    type=SupervisedFinetune,
    use_varlen_attn=use_varlen_attn,
    llm=dict(
        type='AutoModelForCausalLM',
        trust_remote_code=True,
        path=pretrained_model_name_or_path,
        torch_dtype='torch.float16',
        device_map='auto'),
    lora=dict(
        type='LoRA',
        target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj'],
        r=64,  # LoRA rank
        lora_alpha=16,  # LoRA alpha
        lora_dropout=0.1,
        bias='none',
        task_type='CAUSAL_LM'))

#######################################################################
#                      PART 3  Dataset                                #
#######################################################################
train_dataset = dict(
    type=dict(
        type='process_hf_dataset',
        dataset=dict(type='load_dataset', path='json', data_files=dict(train=data_path)),
        tokenizer=dict(type='AutoTokenizer', path=pretrained_model_name_or_path, trust_remote_code=True),
        max_length=max_length,
        dataset_map_fn=template_map_fn_factory(prompt_template),
        template_map_fn_dict=dict(type=prompt_template.template_map_fn_dict),
        remove_unused_columns=True,
        shuffle_before_pack=True,
        pack_to_max_length=use_varlen_attn),
    sampler=dict(type='DefaultSampler', shuffle=True),
    batch_size=batch_size,
    num_workers=dataloader_num_workers,
    pin_memory=True,
    use_varlen_attn=use_varlen_attn)

#######################################################################
#                    PART 4  Scheduler & Optimizer                   #
#######################################################################
# optimizer
optim_wrapper = dict(
    type='AmpOptimWrapper',
    optimizer=dict(type=optim_type, lr=lr, betas=(0.9, 0.999), weight_decay=0.01),
    clip_grad=dict(max_norm=1.0),
    accumulative_counts=accumulative_counts,
    loss_scale='dynamic',
)

# learning policy
# More information: https://github.com/open-mmlab/mmengine/blob/main/docs/en/tutorials/param_scheduler.md  # noqa: E501
param_scheduler = [
    dict(
        type='LinearLR',
        start_factor=1e-5,
        by_epoch=True,
        begin=0,
        end=10,
        convert_to_iter_based=True),
    dict(
        type='CosineAnnealingLR',
        eta_min=0.0,
        by_epoch=True,
        begin=10,
        end=max_epochs,
        convert_to_iter_based=True)
]

# train, val, test setting
train_cfg = dict(by_epoch=True, max_epochs=max_epochs, val_interval=1)

#######################################################################
#                           PART 5  Runtime                           #
#######################################################################
# Log the dialogue periodically during the process
custom_hooks = [
    dict(type=DatasetInfoHook, tokenizer=dict(type='AutoTokenizer', path=pretrained_model_name_or_path, trust_remote_code=True)),
    dict(
        type=EvaluateChatHook,
        tokenizer=dict(type='AutoTokenizer', path=pretrained_model_name_or_path, trust_remote_code=True),
        evaluation_inputs=evaluation_inputs,
        every_n_iters=500,  # 每500步评估一次
        max_new_tokens=512,
        instruction=prompt_template.INSTRUCTION),
]

# configure default hooks
default_hooks = dict(
    # record the time of every iteration.
    timer=dict(type='IterTimerHook'),
    # print log every 10 iterations.
    logger=dict(type='LoggerHook', log_metric_by_epoch=False, interval=10),
    # enable the parameter scheduler.
    param_scheduler=dict(type='ParamSchedulerHook'),
    # save checkpoint per `save_steps` steps.
    checkpoint=dict(
        type='CheckpointHook',
        by_epoch=False,
        interval=save_steps,
        max_keep_ckpts=save_total_limit,
        save_optimizer=True,
        save_param_scheduler=True),
    # set sampler seed in distributed evrionment.
    sampler_seed=dict(type='DistSamplerSeedHook'),
)

# configure environment
env_cfg = dict(
    # whether to enable cudnn benchmark
    cudnn_benchmark=False,
    # set multi process parameters
    mp_cfg=dict(mp_start_method='fork', opencv_num_threads=0),
    # set distributed parameters
    dist_cfg=dict(backend='nccl'),
)

# set visualizer
visualizer = None

# set log level
log_level = 'INFO'

# load from which checkpoint
load_from = None  # 从预训练模型开始，如果要从检查点继续训练，设置路径

# whether to resume training from the loaded checkpoint
resume = False

# Defaults to use random seed and disable `deterministic`
randomness = dict(seed=None, deterministic=False)

# set output directory
work_dir = './work_dirs'  # 输出目录，训练后的模型会保存在这里
