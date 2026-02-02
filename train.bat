@echo off
REM XTuner训练脚本（Windows）

echo ==========================================
echo XTuner 本地训练脚本
echo ==========================================

REM 检查数据文件
if not exist "xtuner_train_data.jsonl" (
    echo 错误: 训练数据文件不存在
    echo 请先运行: python convert_to_xtuner_format.py
    pause
    exit /b 1
)

REM 检查配置文件
if not exist "xtuner_config.py" (
    echo 错误: 配置文件不存在
    pause
    exit /b 1
)

REM 开始训练
echo 开始训练...
echo 配置文件: xtuner_config.py
echo 训练数据: xtuner_train_data.jsonl
echo.

REM 使用python模块方式训练
python -m xtuner.tools.train xtuner_config.py

echo.
echo 训练完成！模型保存在 ./work_dirs/ 目录
pause
