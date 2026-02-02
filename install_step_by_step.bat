@echo off
REM 分步安装脚本，每步之间暂停，方便查看进度

echo ==========================================
echo XTuner训练依赖分步安装
echo ==========================================
echo.
echo 这个脚本会分步安装，每步完成后暂停
echo 按任意键继续下一步
echo.

REM 步骤1: PyTorch
echo ==========================================
echo [步骤 1/6] 安装PyTorch (CUDA版本)
echo ==========================================
echo 这可能需要5-15分钟...
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
if errorlevel 1 (
    echo.
    echo PyTorch CUDA版本安装失败，尝试CPU版本...
    python -m pip install torch torchvision torchaudio
)
echo.
pause

REM 步骤2: XTuner
echo ==========================================
echo [步骤 2/6] 安装XTuner
echo ==========================================
python -m pip install xtuner
echo.
pause

REM 步骤3: Transformers
echo ==========================================
echo [步骤 3/6] 安装Transformers
echo ==========================================
python -m pip install transformers
echo.
pause

REM 步骤4: Datasets
echo ==========================================
echo [步骤 4/6] 安装Datasets
echo ==========================================
python -m pip install datasets
echo.
pause

REM 步骤5: Accelerate
echo ==========================================
echo [步骤 5/6] 安装Accelerate
echo ==========================================
python -m pip install accelerate
echo.
pause

REM 步骤6: 其他依赖
echo ==========================================
echo [步骤 6/6] 安装其他依赖
echo ==========================================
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
