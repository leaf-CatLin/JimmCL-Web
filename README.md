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

### 更新日志接口

网页的 `/download/log` 页面（可用 `?channel=github` 或 `?channel=gitcode` 直达）通过以下仅支持 `POST` 的接口获取发布信息：

```text
POST /api/download/log?channel=github
POST /api/download/log?channel=gitcode
```

- GitHub 数据来自官方 Releases API；GitCode 数据来自其发布页使用的 `web-api.gitcode.com` 接口。
- 两个渠道分别缓存，默认有效期 600 秒，可用 `JIMCL_RELEASE_TTL` 调整；发布日志与下载文件的缓存统一存放在 `/tmp/JimmCLWEB`。
- 上游暂时失败时会回退到最近一次成功缓存并返回 `stale: true`；缓存刷新只由服务端按有效期或后台任务触发，前端不能强制刷新。
- 可选设置 `GITHUB_TOKEN`（或 `GH_TOKEN`）提高 GitHub API 的限流配额。

### 最新版下载接口

网页 `/download` 必须携带 `os` 参数（`Windows`、`macOS` 或 `Linux`）；缺少或无效时前端会按当前系统规范化地址。页面从后端获取 GitHub 最新正式版并根据系统、架构和格式选择安装包：

```text
POST /api/download?os=windows
POST /api/download?os=macos
POST /api/download?os=linux
GET  /api/download/file?os=windows&name=<asset-name>
```

- `os` 为必填参数，支持 `windows`、`macos`、`linux` 及常见大小写/别名；缺失返回 `400 missing_os`，无效返回 `400 unsupported_os`。
- 只保留 GitHub 最新正式版，不缓存历史版本、草稿或源码归档；安装包和对应校验文件在首次下载时懒加载并缓存到本地。
- 元数据和已下载文件有效期为 **30 分钟（1800 秒）**；后台守护线程每 **20 秒**请求一次 GitHub `releases/latest`（使用 ETag），检测到 `tag_name` 变化会立即刷新元数据并清理旧版本文件。客户端传入的 `refresh` 参数会被忽略，不能触发强制刷新。
- 缓存目录固定为 `/tmp/JimmCLWEB`，不受环境变量或客户端参数影响。
- GitHub 暂时不可用时优先返回仍然有效的或已过期的最近缓存并标记 `stale: true`；没有缓存时返回 JSON 502。
- 文件接口仅允许当前最新版元数据中列出的非源码安装包及其校验文件，支持浏览器直接下载。

### 多语言

网页提供 **English / 繁體中文 / 简体中文** 三种语言，默认跟随浏览器语言并记住手动选择。顶部栏的地球按钮可随时切换；导航、首页、卡片、资源、社交、下载面板、关于、使用指南及更新日志界面都会同步更新。

更新日志会按当前语言自动拆分并显示对应段落：带 `简体：` / `繁體：` 标记的发布说明会去掉标记后按语言提取；早期没有标记的多语言说明会按文字脚本自动识别。切换语言后发布日期、界面文案和版本说明一起更新。

## 贡献与反馈

欢迎提交 issue 与 PR。开始前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，并遵守 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。安全漏洞请按 [SECURITY.md](SECURITY.md) 私密上报，不要开公开 I ssue。

| 角色                                                  | 联系方式                                                                         |
|-----------------------------------------------------|------------------------------------------------------------------------------|
| [Web](https://github.com/leaf-CatLin/JimmCL-Web)维护者 | [CatLin](https://github.com/leaf-CatLin) · QQ 3890320020 · 3890320020@qq.com |
| [JimmCL](https://github.com/J1mmyGu0/JimmCL)维护者     | [Jimmy](https://github.com/J1mmyGu0)                                         |
| [JimmCL](https://github.com/J1mmyGu0/JimmCL)维护者     | [CatLin](https://github.com/leaf-CatLin) · QQ 3890320020 · 3890320020@qq.com |
