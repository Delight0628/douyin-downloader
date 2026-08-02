<div align="center">

# 🎬 Douyin Downloader

**一键下载抖音无水印视频，简单、快速、免费！**

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-自动化浏览器-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)
[![Stars](https://img.shields.io/github/stars/Delight0628/douyin-downloader?style=for-the-badge&color=gold)](https://github.com/Delight0628/douyin-downloader/stargazers)
[![Forks](https://img.shields.io/github/forks/Delight0628/douyin-downloader?style=for-the-badge&color=purple)](https://github.com/Delight0628/douyin-downloader/network/members)
[![Issues](https://img.shields.io/github/issues/Delight0628/douyin-downloader?style=for-the-badge&color=red)](https://github.com/Delight0628/douyin-downloader/issues)

<br/>

```
  _____          _           _     ____                            _    
 |  _  |___  __| | _____  _| |   / ___|___  _ __  _ __   __ _ ___| | __
 | |_| / _ \/ _` |/ _ \ \/ / |  | |   / _ \| '_ \| '_ \ / _` / __| |/ /
 |  _ |  __/ (_| |  __/>  <| |__| |__| (_) | | | | | | | (_| \__ \   < 
 |_| |_|\___|\__,_|\___/_/\_\_____\____/|_| |_|_| |_|\__, |___/_|\_\
                                                       |___/             
```

**[English](#english) | 中文**

</div>

---

## 📖 项目简介

Douyin Downloader 是一款基于 Playwright 的抖音视频下载工具，支持**无水印**下载抖音（TikTok 中国版）视频。通过自动化浏览器拦截 API 请求，智能提取视频真实地址，实现一键高速下载。

> 🔒 **安全可靠**：纯本地运行，不上传任何数据，不收集用户信息。

---

## ✨ 功能特色

| 功能 | 说明 |
|:---:|:---|
| 🎯 **无水印下载** | 直接获取抖音 CDN 原始视频，无任何水印 |
| 🔗 **多种链接格式** | 支持分享短链、直接链接、文本中的链接 |
| 🖥️ **零配置使用** | 只需 Python + Playwright，无需注册账号 |
| 🐛 **调试模式** | `--debug` 参数查看 API 响应和页面截图 |
| 📁 **智能命名** | 自动生成 `{作者}_{标题}_{ID}.mp4` 格式文件名 |
| ⚡ **高速稳定** | 继承浏览器会话认证，避免反爬机制 |
| 🌐 **跨平台** | 支持 Windows / macOS / Linux |

---

## 🚀 快速开始

### 环境要求

- **Python 3.8+**
- **Microsoft Edge 浏览器**（Windows 自带，其他系统自动兼容）
- **Playwright**

### 安装步骤

**第一步：克隆仓库**

```bash
git clone https://github.com/Delight0628/douyin-downloader.git
cd douyin-downloader
```

**第二步：安装依赖**

```bash
pip install playwright
```

**第三步：安装浏览器驱动**

```bash
playwright install chromium
```

> 💡 如果你的系统有 Edge 浏览器，脚本会自动检测使用，无需额外安装 Chromium。

---

## 📖 使用指南

### 基本用法

```bash
# 下载视频（自动保存到当前目录）
python douyin_download.py "https://v.douyin.com/lY-FLSvVfCY/"

# 指定输出目录
python douyin_download.py "https://www.douyin.com/video/7629152534262844681" ./videos

# 调试模式（保存 API 响应和截图，便于排错）
python douyin_download.py "https://v.douyin.com/xxx/" ./output --debug
```

### 支持的链接格式

| 格式 | 示例 |
|:---|:---|
| 📱 分享短链 | `https://v.douyin.com/lY-FLSvVfCY/` |
| 🌐 完整链接 | `https://www.douyin.com/video/7629152534262844681` |
| 📋 文本链接 | 包含 `douyin.com/video/` 或 `v.douyin.com/` 的任意链接 |

### 文件命名规则

下载的视频将按照以下格式自动命名：

```
{作者}_{标题}_{抖音ID}.mp4
```

**示例**：`龙虾噜噜_为什么中转站能有50的净利润_7629152534262844681.mp4`

---

## 🔧 工作原理

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌──────────┐
│  用户输入URL  │───▶│ Playwright    │───▶│  拦截XHR请求  │───▶│  提取视频  │
│  (分享/直接)  │    │  打开无头浏览器 │    │  /aweme/v1/ │    │  CDN地址  │
└─────────────┘    └──────────────┘    └─────────────┘    └────┬─────┘
                                                              │
                                                              ▼
                              ┌──────────────┐    ┌─────────────────────┐
                              │  保存本地文件   │◀───│  浏览器fetch下载     │
                              │  .mp4 视频    │    │ (自动继承会话认证)    │
                              └──────────────┘    └─────────────────────┘
```

**核心流程**：
1. 通过 Playwright 无头 Edge 浏览器打开抖音视频页面
2. 拦截 `/aweme/v1/web/aweme/detail/` 的 XHR API 响应
3. 从 JSON 数据中提取 `playAddr → urlList` 的 CDN 视频地址
4. 使用浏览器 fetch 直接下载（自动继承会话认证，绕过反爬）

---

## ❓ 常见问题 (FAQ)

### Q1: 下载失败或无 API 数据？

**原因**：可能触发了登录墙或验证码。

**解决方案**：
- 使用 `--debug` 参数运行，检查 debug 输出的截图
- 确保使用的是分享链接而非直接链接
- 尝试更换网络环境

### Q2: 下载的文件太小（< 100KB）？

**原因**：可能拦截到了错误的 API 响应。

**解决方案**：
- 查看 debug 目录下的 API JSON 文件
- 确认链接指向的是视频页面而非直播/图文

### Q3: 出现 `msedge` 通道错误？

**原因**：系统未安装 Microsoft Edge 浏览器。

**解决方案**：
- Windows 用户：通常自带 Edge，无需操作
- macOS/Linux 用户：运行 `playwright install chromium` 安装替代浏览器

### Q4: 下载速度很慢？

**原因**：CDN 服务器响应慢或视频文件过大。

**解决方案**：
- 检查网络连接
- 如有 VPN/代理，尝试切换节点
- 在脚本中增加超时时间设置

### Q5: 如何批量下载？

当前版本暂不支持批量下载，但你可以：
- 使用 shell 脚本循环调用
- 等待后续版本更新

---

## 📂 项目结构

```
douyin-downloader/
├── README.md                  # 📄 项目说明文档
├── LICENSE                    # 📋 MIT 开源协议
├── SKILL.md                   # 🤖 WorkBuddy 技能描述
├── douyin_download.py         # ⬇️  核心下载脚本
├── github_upload.py           # 📤 GitHub 上传工具
└── github_upload_files.py     # 📤 批量文件上传工具
```

---

## 🤝 贡献指南

欢迎所有形式的贡献！无论是提交 Bug 报告、功能建议还是代码贡献。

### 如何贡献

1. **Fork** 本仓库
2. 创建你的特性分支：`git checkout -b feature/AmazingFeature`
3. 提交你的更改：`git commit -m 'feat: Add some AmazingFeature'`
4. 推送到分支：`git push origin feature/AmazingFeature`
5. 创建一个 **Pull Request**

### 提交规范

- `feat:` ✨ 新功能
- `fix:` 🐛 Bug 修复
- `docs:` 📝 文档更新
- `style:` 💄 代码格式调整
- `refactor:` ♻️ 代码重构
- `test:` ✅ 添加测试
- `chore:` 🔧 构建/工具变动

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

<div align="center">

**如果觉得有用，请给个 ⭐ Star 支持一下！**

Made with ❤️ by [Delight0628](https://github.com/Delight0628)

---

## 🌐 English

### Douyin Downloader

A Python tool for downloading Douyin (TikTok China) videos **without watermark**.

#### Features
- 🎯 Download videos without watermark
- 🔗 Support share links & direct URLs
- 🖥️ Zero configuration required
- 🐛 Debug mode for troubleshooting
- ⚡ Fast & stable with session auth

#### Quick Start

```bash
git clone https://github.com/Delight0628/douyin-downloader.git
cd douyin-downloader
pip install playwright
python douyin_download.py "https://v.douyin.com/lY-FLSvVfCY/"
```

#### License
[MIT](LICENSE)

</div>
