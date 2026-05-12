# 安装Git并上传项目到GitHub

## 第一步：安装Git

在Windows系统上安装Git：

1. 访问Git官网：https://git-scm.com/download/win
2. 下载最新版本的Git for Windows
3. 运行下载的安装程序
4. 按照安装向导进行安装（通常接受默认设置即可）
5. 安装完成后，重新启动命令提示符或PowerShell

## 第二步：配置Git（首次使用时）

打开命令提示符或PowerShell，运行以下命令：

```bash
git config --global user.name "your-github-username"
git config --global user.email "your-email@example.com"
```

## 第三步：初始化仓库并上传项目

1. 打开命令提示符或PowerShell
2. 导航到项目目录：
   ```bash
   cd "d:\表情模仿2机器"
   ```

3. 初始化Git仓库：
   ```bash
   git init
   ```

4. 创建.gitignore文件：
   ```bash
   echo "__pycache__/" >> .gitignore
   echo "*.py[cod]" >> .gitignore
   echo "*$py.class" >> .gitignore
   echo "*.so" >> .gitignore
   echo ".Python" >> .gitignore
   echo "build/" >> .gitignore
   echo "develop-eggs/" >> .gitignore
   echo "dist/" >> .gitignore
   echo "downloads/" >> .gitignore
   echo "eggs/" >> .gitignore
   echo ".eggs/" >> .gitignore
   echo "lib/" >> .gitignore
   echo "lib64/" >> .gitignore
   echo "parts/" >> .gitignore
   echo "sdist/" >> .gitignore
   echo "var/" >> .gitignore
   echo "wheels/" >> .gitignore
   echo "*.egg-info/" >> .gitignore
   echo ".installed.cfg" >> .gitignore
   echo "*.egg" >> .gitignore
   echo "*.csv" >> .gitignore
   echo "*.xlsx" >> .gitignore
   echo "*.xls" >> .gitignore
   echo ".DS_Store" >> .gitignore
   echo "Thumbs.db" >> .gitignore
   ```

5. 添加所有文件：
   ```bash
   git add .
   ```

6. 提交更改：
   ```bash
   git commit -m "Initial commit: 表情模仿机器学习项目"
   ```

7. 添加远程仓库：
   ```bash
   git remote add origin https://github.com/a04012465/222.git
   ```

8. 推送代码到GitHub：
   ```bash
   git branch -M main
   git push -u origin main
   ```

## 注意事项

1. 由于项目包含大量数据文件（.xlsx, .csv），这些文件可能很大，不适合直接上传到GitHub。
2. 建议使用Git LFS（Large File Storage）来管理大文件：
   - 安装Git LFS：`git lfs install`
   - 跟踪大文件类型：`git lfs track "*.xlsx" "git lfs track "*.csv"`
   - 然后再进行add、commit、push操作

3. 如果不想上传大文件，可以在.gitignore中添加对应文件类型，如上面第4步所示。

## 替代方案

如果您不想安装Git，也可以通过GitHub Desktop图形界面工具上传项目：
1. 下载并安装GitHub Desktop（https://desktop.github.com/）
2. 登录您的GitHub账户
3. 将项目文件夹拖拽到GitHub Desktop中
4. 设置仓库信息并推送