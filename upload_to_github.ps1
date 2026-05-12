# PowerShell脚本：将项目上传到GitHub
# 请在PowerShell中运行此脚本

# 检查是否已安装Git
if (!(Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "错误: 未找到Git命令。请确保Git已正确安装并添加到PATH环境变量中。" -ForegroundColor Red
    Write-Host "提示: 安装Git后，请重启PowerShell或重新登录系统以使PATH变更生效。"
    exit 1
}

# 设置工作目录
$projectDir = "d:\表情模仿2机器"
Set-Location $projectDir

# 初始化Git仓库
Write-Host "正在初始化Git仓库..." -ForegroundColor Green
git init

# 创建.gitignore文件
Write-Host "正在创建.gitignore文件..." -ForegroundColor Green
@"
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
*.csv
*.xlsx
*.xls
.DS_Store
Thumbs.db
"@ | Out-File -FilePath .\.gitignore -Encoding ASCII

# 添加所有文件
Write-Host "正在添加所有文件到暂存区..." -ForegroundColor Green
git add .

# 提交更改
Write-Host "正在提交更改..." -ForegroundColor Green
git commit -m "Initial commit: 表情模仿机器学习项目"

# 添加远程仓库
Write-Host "正在添加远程仓库..." -ForegroundColor Green
git remote add origin https://github.com/a04012465/222.git

# 推送代码到GitHub
Write-Host "正在推送代码到GitHub..." -ForegroundColor Green
git branch -M main
git push -u origin main

Write-Host "项目已成功上传到GitHub!" -ForegroundColor Green
Write-Host "仓库地址: https://github.com/a04012465/222" -ForegroundColor Cyan