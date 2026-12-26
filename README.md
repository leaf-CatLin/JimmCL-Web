# JimmCL Web端

---

## 项目信息

父级项目:[`J1mmyGu0/JimmCL`](https://github.com/J1mmyGu0/JimmCL)--`Jimm Craft Launcher`   
本项目为为[`JimmCL`](https://github.com/J1mmyGu0/JimmCL)提供的官网仓库喵

## 项目构建

本项目使用`Vue`构建
```bash
# 构建：
pnpm install
# 测试
pnpm dev
```

## 运行网站（Flask）

运行时由 Python Flask 同时托管网站和 `/api` 接口：`/api` 及其子路径由 Flask 的 API 蓝图处理，其余请求优先返回 `dist` 中的构建产物，Vue Router 的前端路由会回退到 `dist/index.html`。

```bash
# 1. 构建前端产物到 dist
pnpm install
pnpm build
```

### 使用 uv（推荐）

```bash
# 按 uv.lock 创建虚拟环境并安装依赖
uv sync --locked

# 启动服务
uv run python app.py

# 运行后端测试
uv run python -m unittest discover -s tests -v
```

### 使用 pip

```bash
python -m pip install -r requirements.txt
python app.py
```

默认访问 `http://127.0.0.1:5000`。可用环境变量 `HOST`、`PORT` 修改监听地址和端口，`JIMCL_DIST_DIR` 可指定其他 Vite 构建目录。`/api/health` 可用于健康检查，新增接口写在 `api/__init__.py` 的 `api_bp` 蓝图中。

## 贡献与反馈

欢迎提交 issue 与 PR。开始前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，并遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。安全漏洞请按 [SECURITY.md](SECURITY.md) 私密上报，不要开公开 I ssue。

| 角色                                                  | 联系方式                                                                         |
|-----------------------------------------------------|------------------------------------------------------------------------------|
| [Web](https://github.com/leaf-CatLin/JimmCL-Web)维护者 | [CatLin](https://github.com/leaf-CatLin) · QQ 3890320020 · 3890320020@qq.com |
| [JimmCL](https://github.com/J1mmyGu0/JimmCL)维护者     | [Jimmy](https://github.com/J1mmyGu0)                                         |
| [JimmCL](https://github.com/J1mmyGu0/JimmCL)维护者     | [CatLin](https://github.com/leaf-CatLin) · QQ 3890320020 · 3890320020@qq.com |
