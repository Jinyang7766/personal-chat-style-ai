@echo off
REM XTuner依赖安装脚本（Windows）

echo ==========================================
echo 安装XTuner训练依赖
echo ==========================================
echo.
echo 这将安装以下包:
echo   1. PyTorch (CUDA版本)
echo   2. XTuner
echo   3. Transformers, Datasets, Accelerate
echo.
echo 注意: 安装可能需要较长时间，请耐心等待...
echo.

REM 安装PyTorch (CUDA 11.8版本)
echo [1/6] 安装PyTorch (CUDA版本)...
echo 注意: 这可能需要5-15分钟，请耐心等待...
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
if errorlevel 1 (
    echo PyTorch安装失败，尝试使用默认源...
    python -m pip install torch torchvision torchaudio
)

REM 安装XTuner
echo.
echo [2/6] 安装XTuner...
python -m pip install xtuner

REM 安装Transformers
echo.
echo [3/6] 安装Transformers...
python -m pip install transformers

REM 安装Datasets
echo.
echo [4/6] 安装Datasets...
python -m pip install datasets

REM 安装Accelerate
echo.
echo [5/6] 安装Accelerate...
python -m pip install accelerate

REM 安装其他依赖
echo.
echo [6/6] 安装其他依赖...
python -m pip install pandas sentencepiece protobuf

echo.
echo ==========================================
echo 安装完成！
echo ==========================================
echo.
echo 下一步:
echo   1. 运行 python check_cuda.py 验证安装
echo   2. 运行 python train_xtuner.py 开始训练
echo.
pause
