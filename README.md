# AI学习助手

基于DeepSeek大模型的智能学习助手，提供智能问答、文档解析、学习计划生成和知识库管理功能。

## 功能特性

- **智能问答**：基于DeepSeek大模型，回答学习相关问题
- **文档解析**：支持PDF、图片等格式文档的解析和提取
- **学习计划生成**：根据课程和时间自动生成学习计划
- **知识库管理**：使用Qdrant向量数据库存储和检索知识
- **用户认证**：支持用户注册、登录和JWT认证

## 技术栈

### 后端
- Python 3.9+
- FastAPI
- DeepSeek API
- Qdrant Client
- JWT认证

### 前端
- React 18
- Axios
- Vite

## 快速开始

### 1. 环境准备

确保已安装：
- Python 3.9+
- Node.js 16+
- Tesseract OCR（用于文档解析）
- Qdrant（可选，用于知识库管理）

### 2. 配置环境变量

在 `backend/.env` 文件中配置：

```
DEEPSEEK_API_KEY=your_deepseek_api_key_here
QDRANT_URL=http://localhost:6333
SECRET_KEY=your-secret-key-for-jwt-tokens
```

### 3. 启动后端服务

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

或使用PowerShell脚本：
```powershell
cd backend
.\start.ps1
```

### 4. 启动前端服务

```bash
cd frontend
npm install
npm run dev
```

或使用PowerShell脚本：
```powershell
cd frontend
.\start.ps1
```

### 5. 访问应用

- 前端地址：http://localhost:5173
- 后端API文档：http://localhost:8000/docs

## 项目结构

```
AI学习助手项目/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   └── main.py
│   ├── requirements.txt
│   └── .env
└── frontend/
    ├── src/
    ├── public/
    └── package.json
```

## API接口

### 认证
- POST `/api/auth/register` - 用户注册
- POST `/api/auth/login` - 用户登录

### 文档
- POST `/api/documents/upload` - 上传文档

### 聊天
- POST `/api/chat/ask` - 智能问答

### 学习计划
- POST `/api/learning-plan/generate` - 生成学习计划

### 知识库
- POST `/api/knowledge/add` - 添加知识
- POST `/api/knowledge/search` - 搜索知识

## 注意事项

1. 请确保在 `.env` 文件中填写正确的 DeepSeek API Key
2. 文档解析功能需要安装 Tesseract OCR
3. 知识库管理功能需要启动 Qdrant 服务
4. 前端应用默认代理到 http://localhost:8000 的后端服务

## 许可证

MIT License
