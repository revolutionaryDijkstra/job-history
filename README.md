# 秋招投递记录

一个本地运行的秋招投递管理工具，用来集中记录已经投递的公司、岗位、批次、投递入口、笔试、面试进度、终止原因和面经。

项目采用 Vue 3 + Vite 构建前端，FastAPI 提供本地后端 API，SQLite 负责持久化数据。所有数据默认保存在本机，不依赖云服务。

## 功能特性

- 新增、查看、编辑、删除秋招投递记录
- 标记岗位批次：正式批、提前批、其他
- 记录投递地址或微信公众号名称
- 投递地址为 `http://` 或 `https://` 链接时，可在页面中直接打开
- 自定义当前进度，例如已投递、笔试、一面、二面、三面、HR 面、Offer、已终止等
- 记录笔试内容、面试轮次、最近面试日期、面经、终止/拒绝原因和备注
- 按关键词、状态、批次、进度筛选
- 记录列表分页展示，每页最多 10 条
- 记录按状态优先级和投递时间排序：已通过、进行中优先，最新投递排在前面
- 查看投递统计：总投递、进行中、面试中、终止/拒绝
- 导出 CSV 备份
- 一键启动前后端
- 旧版浏览器 `localStorage` 数据可在首次启动时自动迁移到 SQLite

## 技术栈

- 前端：Vue 3、Vite、Lucide Vue
- 后端：FastAPI、Pydantic、Uvicorn
- 数据库：SQLite
- 测试：Python `unittest`、Vite production build

## 目录结构

```text
.
├── backend.py              # FastAPI API 服务
├── storage.py              # SQLite 数据访问层
├── start.sh                # 一键启动前后端
├── src/
│   ├── App.vue             # 前端主界面和交互逻辑
│   ├── main.js             # Vue 入口和图标注册
│   └── styles.css          # 页面样式
├── tests/
│   ├── test_backend.py     # 后端接口逻辑测试
│   └── test_storage.py     # SQLite 增删改查测试
├── package.json            # 前端依赖和脚本
├── requirements.txt        # 后端依赖
└── README.md
```

## 环境要求

- Node.js 和 npm
- Conda 环境 `my_agent`
- `my_agent` 环境中需要包含：
  - `fastapi`
  - `uvicorn`
  - `pydantic`

可以用下面的命令快速检查：

```bash
conda run -n my_agent python -c "import fastapi, uvicorn, pydantic; print('ok')"
node --version
npm --version
```

## 安装依赖

首次运行前安装前端依赖：

```bash
npm install
```

后端依赖记录在 `requirements.txt` 中。如果 `my_agent` 环境缺少依赖，可以安装：

```bash
conda run -n my_agent pip install -r requirements.txt
```

## 一键启动

推荐使用一键启动脚本：

```bash
./start.sh
```

也可以使用 npm 脚本：

```bash
npm start
```

启动后打开：

```text
http://127.0.0.1:5173
```

一键脚本会同时启动：

- 后端 API：`http://127.0.0.1:8000`
- 前端页面：`http://127.0.0.1:5173`

按 `Ctrl+C` 可以停止前端，同时脚本会清理后端进程。

## 手动启动

如果希望分别启动前后端，可以开两个终端。

后端：

```bash
conda run -n my_agent uvicorn backend:app --reload --host 127.0.0.1 --port 8000
```

前端：

```bash
npm run dev
```

## 数据存储

数据保存在本地 SQLite 数据库：

```text
data/applications.db
```

数据库会在首次启动后端时自动创建。项目的 `.gitignore` 已忽略本地数据库文件，避免把个人投递记录提交到仓库。

当前记录字段包括：

- 公司名称
- 岗位名称
- 秋招批次
- 投递日期
- 投递地址/公众号
- 状态
- 当前进度
- 笔试记录
- 面试轮次
- 最近面试日期
- 面经
- 终止/拒绝原因
- 备注
- 创建时间
- 更新时间

## API 简介

后端提供以下本地 API：

```text
GET    /api/health
GET    /api/applications
POST   /api/applications
PUT    /api/applications/{application_id}
DELETE /api/applications/{application_id}
```

前端默认连接：

```text
http://127.0.0.1:8000
```

如需修改 API 地址，可以设置 Vite 环境变量：

```bash
VITE_API_BASE=http://127.0.0.1:8000 npm run dev
```

## 数据迁移说明

早期 Vue 版本曾使用浏览器 `localStorage` 存储数据。新版启动时，如果后端 SQLite 数据库为空，并且浏览器中存在旧数据，会自动迁移到 SQLite。

迁移完成后，旧的 `localStorage` 数据会被清理。

## 测试

运行后端和数据层测试：

```bash
conda run -n my_agent python -m unittest discover -s tests
```

检查 Python 文件语法：

```bash
conda run -n my_agent python -m py_compile backend.py storage.py tests/test_backend.py tests/test_storage.py
```

构建前端：

```bash
npm run build
```

## 隐私与安全

- 数据默认只保存在本机 SQLite 数据库中
- `data/*.db` 已被 `.gitignore` 忽略
- `node_modules/`、`dist/`、Python 缓存文件也已被忽略
- 仓库中只应提交源码、测试、配置和文档，不应提交真实投递数据

## 常见问题

### 启动后页面提示无法连接后端

请确认后端正在运行：

```bash
conda run -n my_agent uvicorn backend:app --reload --host 127.0.0.1 --port 8000
```

也可以直接用一键脚本重新启动：

```bash
./start.sh
```

### 端口被占用

默认端口是：

- 后端：`8000`
- 前端：`5173`

如果端口被占用，可以先停止旧进程，或手动调整启动命令中的端口。

### 如何备份数据

可以在页面中点击“导出 CSV”备份当前筛选结果。完整数据库文件位于：

```text
data/applications.db
```

## 开发备注

这个项目偏向个人本地工具，设计目标是：

- 启动简单
- 数据留在本机
- 表单字段贴近秋招实际流程
- 后续可以继续扩展统计、标签、提醒、导入等功能
