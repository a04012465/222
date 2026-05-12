# 解决PowerShell执行策略问题及上传指南

## 第一步：解决PowerShell执行策略问题

打开PowerShell作为管理员运行，然后执行以下命令之一：

### 选项1：临时允许当前用户运行脚本
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 选项2：仅在当前会话中允许运行脚本
```powershell
powershell -ExecutionPolicy Bypass -File "D:\表情模仿2机器\upload_to_github.ps1"
```

## 第二步：如果Git仍未识别，请手动添加到PATH

如果Git命令仍不可用，请按以下步骤操作：

1. 找到Git安装目录（通常是 `C:\Program Files\Git\bin\git.exe` 或 `C:\Program Files\Git\cmd\git.exe`）
2. 手动将Git添加到PATH环境变量：
   - 按 Win+R，输入 `sysdm.cpl`，按回车
   - 点击"高级"选项卡
   - 点击"环境变量"
   - 在"系统变量"中找到"Path"，点击"编辑"
   - 点击"新建"，添加Git的bin目录路径（如 `C:\Program Files\Git\bin`）
   - 点击"确定"保存更改
   - 重启PowerShell

## 第三步：使用命令行直接执行上传步骤

如果上述方法仍有问题，可以直接在命令行中逐个执行以下命令：

1. 导航到项目目录：
   ```cmd
   cd /d "d:\表情模仿2机器"
   ```

2. 初始化Git仓库：
   ```cmd
   git init
   ```

3. 创建.gitignore文件（使用echo命令）：
   ```cmd
   echo __pycache__/ > .gitignore
   echo *.py[cod] >> .gitignore
   echo *$py.class >> .gitignore
   echo *.so >> .gitignore
   echo .Python >> .gitignore
   echo build/ >> .gitignore
   echo develop-eggs/ >> .gitignore
   echo dist/ >> .gitignore
   echo downloads/ >> .gitignore
   echo eggs/ >> .gitignore
   echo .eggs/ >> .gitignore
   echo lib/ >> .gitignore
   echo lib64/ >> .gitignore
   echo parts/ >> .gitignore
   echo sdist/ >> .gitignore
   echo var/ >> .gitignore
   echo wheels/ >> .gitignore
   echo *.egg-info/ >> .gitignore
   echo .installed.cfg >> .gitignore
   echo *.egg >> .gitignore
   echo *.csv >> .gitignore
   echo *.xlsx >> .gitignore
   echo *.xls >> .gitignore
   echo .DS_Store >> .gitignore
   echo Thumbs.db >> .gitignore
   ```

4. 添加所有文件：
   ```cmd
   git add .
   ```

5. 提交更改：
   ```cmd
   git commit -m "Initial commit: 表情模仿机器学习项目"
   ```

6. 添加远程仓库：
   ```cmd
   git remote add origin https://github.com/a04012465/222.git
   ```

7. 推送代码到GitHub：
   ```cmd
   git branch -M main
   git push -u origin main
   ```

## 第四步：使用GitHub Desktop（推荐给新手）

如果您仍然遇到困难，强烈建议使用GitHub Desktop图形界面工具：

1. 下载并安装GitHub Desktop：https://desktop.github.com/
2. 打开GitHub Desktop并登录您的GitHub账户
3. 点击"File" -> "Add Local Repository"
4. 选择您的项目文件夹 `d:\表情模仿2机器`
5. 点击"Publish repository to GitHub"
6. 在仓库名称字段中输入 `222`
7. 确保仓库是公开的或私有的（根据您的偏好）
8. 点击"Publish"

GitHub Desktop会处理所有Git命令和认证过程，是最简单可靠的方法。