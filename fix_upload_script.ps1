# 修复后的上传脚本

# 配置Git用户信息（请替换为您的实际信息）
git config --global user.email "your-email@example.com"
git config --global user.name "Your Name"

# 设置工作目录（使用相对路径避免编码问题）
Set-Location .

# 检查是否已有提交
$hasCommits = git rev-parse --verify HEAD 2>$null
if (-not $hasCommits) {
    # 如果没有提交，则添加文件并提交
    Write-Host "正在添加所有文件到暂存区..." -ForegroundColor Green
    git add .

    # 提交更改
    Write-Host "正在提交更改..." -ForegroundColor Green
    git commit -m "Initial commit: 表情模仿机器学习项目"
}

# 删除已存在的远程仓库链接（如果有）
git remote remove origin 2>$null

# 添加远程仓库
Write-Host "正在添加远程仓库..." -ForegroundColor Green
git remote add origin https://github.com/a04012465/222.git

# 推送代码到GitHub
Write-Host "正在推送代码到GitHub..." -ForegroundColor Green
git branch -M main
git push -u origin main

Write-Host "项目已成功上传到GitHub!" -ForegroundColor Green
Write-Host "仓库地址: https://github.com/a04012465/222" -ForegroundColor Cyan