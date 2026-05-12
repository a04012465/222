# 如何将项目上传到GitHub

## 步骤1：准备本地Git仓库

1. 打开命令行工具（如Git Bash或PowerShell）
2. 导航到项目目录：
   ```bash
   cd "d:\表情模仿2机器"
   ```

## 步骤2：初始化Git仓库

```bash
git init
```

## 步骤3：创建.gitignore文件

在项目根目录下创建一个`.gitignore`文件，内容如下：
```
# Python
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

# Data files
*.csv
*.xlsx
*.xls

# System files
.DS_Store
Thumbs.db
```

## 步骤4：添加所有文件到仓库

```bash
git add .
```

## 步骤5：提交更改

```bash
git commit -m "Initial commit: 表情模仿机器学习项目"
```

## 步骤6：在GitHub上创建新仓库

1. 登录GitHub账户
2. 点击右上角的"+"号，选择"New repository"
3. 输入仓库名称（例如："facial-expression-empathy-analysis"）
4. 添加描述（可选）
5. 选择"Public"或"Private"
6. **不要勾选"Initialize this repository with a README"**
7. 点击"Create repository"

## 步骤7：连接本地仓库到远程仓库

在GitHub仓库页面，你会看到类似这样的命令：
```bash
git remote add origin https://github.com/你的用户名/仓库名.git
```

复制该命令并在命令行中执行。

## 步骤8：推送代码到GitHub

```bash
git branch -M main
git push -u origin main
```

## 注意事项

1. 由于项目包含大量数据文件（.xlsx, .csv），建议：
   - 考虑使用Git LFS管理大文件
   - 或者在上传前移除大型数据文件，只保留代码和小的示例数据

2. 如果数据文件过大，可以考虑：
   ```bash
   # 安装Git LFS
   git lfs install
   
   # 跟踪特定类型的文件
   git lfs track "*.xlsx"
   git lfs track "*.csv"
   
   # 更新.gitattributes文件
   git add .gitattributes
   ```

3. 保护敏感信息：确保没有包含任何敏感路径或个人信息在代码中。

## 推荐的改进

1. 在README.md中添加安装说明
2. 添加requirements.txt文件列出Python依赖
3. 创建LICENSE文件定义项目许可协议