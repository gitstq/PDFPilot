<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/zero_core_dependencies-✓-success.svg" alt="Zero Dependencies" />
</p>

<h1 align="center">📄 PDFPilot</h1>

<p align="center">
  <strong>Lightweight PDF Intelligent Processing Engine CLI</strong><br/>
  轻量级 PDF 智能处理引擎命令行工具
</p>

<p align="center">
  <a href="#-简体中文">简体中文</a> •
  <a href="#-繁體中文">繁體中文</a> •
  <a href="#-english">English</a>
</p>

---

<a id="-简体中文"></a>

## 🎉 项目介绍

**PDFPilot** 是一款轻量级的 PDF 智能处理引擎，提供命令行（CLI）和 Web API 双模式操作。核心功能零外部依赖，可选安装 PyMuPDF 后端获得完整功能支持。

### 💡 灵感来源

受 GitHub Trending 上热门项目 [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF)（65K+ Stars）启发，我们发现其虽功能强大但存在 **内存占用高（765MB+）**、**启动慢（10-30秒）**、**依赖重（需要 Java + LibreOffice）** 等痛点。PDFPilot 旨在提供一个 **轻量、快速、零配置** 的替代方案，覆盖 80% 的高频 PDF 处理场景。

### 🌟 自研差异化亮点

| 特性 | Stirling-PDF | PDFPilot |
|------|-------------|----------|
| 内存占用 | 765MB - 1GB+ | **~50MB** |
| 启动时间 | 10-30秒 | **< 1秒** |
| 核心依赖 | Java + LibreOffice + Tesseract | **Python 3.8+（零核心依赖）** |
| 安装方式 | Docker 镜像 1.5GB+ | **pip install** |
| 使用模式 | Web UI | **CLI + Web API** |

---

## ✨ 核心特性

- 🔀 **PDF 合并** — 将多个 PDF 文件合并为一个
- ✂️ **PDF 拆分** — 按页码范围拆分 PDF
- 📦 **PDF 压缩** — 智能压缩减小文件体积
- 🔄 **页面旋转** — 批量旋转 PDF 页面（0°/90°/180°/270°）
- 📝 **文本提取** — 从 PDF 中提取文本内容
- 🖼️ **图片提取** — 从 PDF 中提取嵌入图片
- 💧 **添加水印** — 支持自定义文字水印
- 🔒 **PDF 加密** — AES-256 密码加密保护
- 🔓 **PDF 解密** — 解除密码保护
- 🗑️ **页面删除** — 删除指定页面
- 🖼️ **PDF 转图片** — 将页面转换为 PNG/JPG
- ℹ️ **信息查看** — 查看 PDF 元数据信息
- 🌐 **Web API 服务** — 提供 REST API 接口

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- （可选）PyMuPDF — 用于完整功能支持
- （可选）Flask — 用于 Web API 服务

### 安装

```bash
# 核心安装（零依赖）
pip install pdfpilot

# 完整安装（推荐，包含 PyMuPDF 和 Flask）
pip install pdfpilot[full]

# 仅安装 PyMuPDF 后端
pip install pdfpilot[pymupdf]

# 仅安装 Web API 支持
pip install pdfpilot[web]
```

### 从源码安装

```bash
git clone https://github.com/gitstq/PDFPilot.git
cd PDFPilot
pip install -e ".[full]"
```

### 快速使用

```bash
# 查看帮助
pdfpilot --help

# 合并 PDF
pdfpilot merge output.pdf file1.pdf file2.pdf

# 拆分 PDF
pdfpilot split input.pdf --pages 1-3,5,7-10

# 压缩 PDF
pdfpilot compress input.pdf -o compressed.pdf

# 提取文本
pdfpilot extract-text input.pdf

# 添加水印
pdfpilot watermark input.pdf --text "机密文件" -o watermarked.pdf

# 加密 PDF
pdfpilot encrypt input.pdf --password yourpassword

# 查看信息
pdfpilot info input.pdf

# 启动 Web API 服务
pdfpilot serve --port 8080
```

---

## 📖 详细使用指南

### 1. PDF 合并 🔀

```bash
# 合并多个 PDF 文件
pdfpilot merge merged.pdf doc1.pdf doc2.pdf doc3.pdf
```

### 2. PDF 拆分 ✂️

```bash
# 拆分所有页面为单独文件
pdfpilot split input.pdf --pages all --output-dir ./split_pages

# 按页码范围拆分
pdfpilot split input.pdf --pages 1-3,5,7-10
```

### 3. PDF 压缩 📦

```bash
# 中等质量压缩（推荐）
pdfpilot compress input.pdf -o compressed.pdf

# 高压缩率
pdfpilot compress input.pdf --quality low -o compressed.pdf

# 高质量（低压缩率）
pdfpilot compress input.pdf --quality high -o compressed.pdf
```

### 4. 页面旋转 🔄

```bash
# 旋转所有页面 90 度
pdfpilot rotate input.pdf --angle 90 -o rotated.pdf

# 旋转指定页面
pdfpilot rotate input.pdf --angle 180 --pages 1,3,5 -o rotated.pdf
```

### 5. 文本提取 📝

```bash
# 提取所有文本并输出到终端
pdfpilot extract-text input.pdf

# 提取指定页面并保存到文件
pdfpilot extract-text input.pdf --pages 1-5 -o output.txt
```

### 6. 添加水印 💧

```bash
# 添加文字水印
pdfpilot watermark input.pdf --text "机密" -o watermarked.pdf

# 自定义水印参数
pdfpilot watermark input.pdf --text "DRAFT" --font-size 60 --angle 0 -o watermarked.pdf
```

### 7. PDF 加密/解密 🔒🔓

```bash
# 加密 PDF
pdfpilot encrypt input.pdf --password mypassword -o encrypted.pdf

# 解密 PDF
pdfpilot decrypt encrypted.pdf --password mypassword -o decrypted.pdf
```

### 8. PDF 转图片 🖼️

```bash
# 转换为 PNG 图片（默认 150 DPI）
pdfpilot to-images input.pdf -d ./output_images

# 高清转换（300 DPI）
pdfpilot to-images input.pdf --dpi 300 --format jpg -d ./output_images
```

### 9. Web API 服务 🌐

```bash
# 启动 API 服务
pdfpilot serve --port 8080

# API 端点
# POST /api/merge        - 合并 PDF
# POST /api/split        - 拆分 PDF
# POST /api/compress     - 压缩 PDF
# POST /api/watermark    - 添加水印
# POST /api/encrypt      - 加密 PDF
# POST /api/extract-text - 提取文本
# POST /api/info         - 获取信息
# GET  /health           - 健康检查
# GET  /docs             - API 文档
```

**API 使用示例（curl）：**

```bash
# 压缩 PDF
curl -X POST http://localhost:8080/api/compress \
  -F "file=@input.pdf" \
  -F "quality=medium" \
  -o compressed.pdf

# 提取文本
curl -X POST http://localhost:8080/api/extract-text \
  -F "file=@input.pdf" \
  -F "pages=all"
```

---

## 💡 设计思路与迭代规划

### 设计理念

- **零核心依赖**：核心功能仅使用 Python 标准库，确保最大兼容性
- **渐进式增强**：可选安装 PyMuPDF 获得完整功能，不强制依赖
- **双模式运行**：CLI 适合脚本自动化，Web API 适合服务集成
- **简洁高效**：聚焦 80% 高频场景，避免功能膨胀

### 技术选型

- **核心引擎**：纯 Python PDF 结构解析 + PyMuPDF 加速后端
- **CLI 框架**：Python argparse（零依赖）
- **Web 框架**：Flask（轻量级，可选安装）
- **加密算法**：AES-256（通过 PyMuPDF）

### 后续迭代计划

- [ ] 📋 OCR 文字识别支持
- [ ] 📊 PDF 表格数据提取
- [ ] 🔄 批量处理模式
- [ ] 📐 PDF 页面重排序
- [ ] 🎨 图片水印支持
- [ ] 📑 PDF 页面插入
- [ ] 🔍 全文搜索功能
- [ ] 📊 处理进度条显示

---

## 🤝 贡献指南

欢迎参与 PDFPilot 的开发！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/your-feature`
3. 提交代码：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feature/your-feature`
5. 创建 Pull Request

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<a id="-繁體中文"></a>

## 🎉 專案介紹

**PDFPilot** 是一款輕量級的 PDF 智慧處理引擎，提供命令列（CLI）和 Web API 雙模式操作。核心功能零外部依賴，可選安裝 PyMuPDF 後端獲得完整功能支援。

### 💡 靈感來源

受 GitHub Trending 上熱門專案 [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF)（65K+ Stars）啟發，我們發現其雖功能強大但存在 **記憶體佔用高（765MB+）**、**啟動慢（10-30秒）**、**依賴重（需要 Java + LibreOffice）** 等痛點。PDFPilot 旨在提供一個 **輕量、快速、零配置** 的替代方案，覆蓋 80% 的高頻 PDF 處理場景。

### 🌟 自研差異化亮點

| 特性 | Stirling-PDF | PDFPilot |
|------|-------------|----------|
| 記憶體佔用 | 765MB - 1GB+ | **~50MB** |
| 啟動時間 | 10-30秒 | **< 1秒** |
| 核心依賴 | Java + LibreOffice + Tesseract | **Python 3.8+（零核心依賴）** |
| 安裝方式 | Docker 映像 1.5GB+ | **pip install** |
| 使用模式 | Web UI | **CLI + Web API** |

---

## ✨ 核心特性

- 🔀 **PDF 合併** — 將多個 PDF 檔案合併為一個
- ✂️ **PDF 拆分** — 按頁碼範圍拆分 PDF
- 📦 **PDF 壓縮** — 智慧壓縮減小檔案體積
- 🔄 **頁面旋轉** — 批次旋轉 PDF 頁面（0°/90°/180°/270°）
- 📝 **文字提取** — 從 PDF 中提取文字內容
- 🖼️ **圖片提取** — 從 PDF 中提取嵌入圖片
- 💧 **新增浮水印** — 支援自訂文字浮水印
- 🔒 **PDF 加密** — AES-256 密碼加密保護
- 🔓 **PDF 解密** — 解除密碼保護
- 🗑️ **頁面刪除** — 刪除指定頁面
- 🖼️ **PDF 轉圖片** — 將頁面轉換為 PNG/JPG
- ℹ️ **資訊檢視** — 檢視 PDF 元資料資訊
- 🌐 **Web API 服務** — 提供 REST API 介面

---

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- （可選）PyMuPDF — 用於完整功能支援
- （可選）Flask — 用於 Web API 服務

### 安裝

```bash
# 核心安裝（零依賴）
pip install pdfpilot

# 完整安裝（推薦，包含 PyMuPDF 和 Flask）
pip install pdfpilot[full]

# 從原始碼安裝
git clone https://github.com/gitstq/PDFPilot.git
cd PDFPilot
pip install -e ".[full]"
```

### 快速使用

```bash
# 查看幫助
pdfpilot --help

# 合併 PDF
pdfpilot merge output.pdf file1.pdf file2.pdf

# 壓縮 PDF
pdfpilot compress input.pdf -o compressed.pdf

# 提取文字
pdfpilot extract-text input.pdf

# 啟動 Web API 服務
pdfpilot serve --port 8080
```

---

## 📖 詳細使用指南

### 1. PDF 合併 🔀

```bash
pdfpilot merge merged.pdf doc1.pdf doc2.pdf doc3.pdf
```

### 2. PDF 拆分 ✂️

```bash
# 拆分所有頁面
pdfpilot split input.pdf --pages all --output-dir ./split_pages

# 按頁碼範圍拆分
pdfpilot split input.pdf --pages 1-3,5,7-10
```

### 3. PDF 壓縮 📦

```bash
pdfpilot compress input.pdf -o compressed.pdf
pdfpilot compress input.pdf --quality low -o compressed.pdf
```

### 4. 頁面旋轉 🔄

```bash
pdfpilot rotate input.pdf --angle 90 -o rotated.pdf
```

### 5. 文字提取 📝

```bash
pdfpilot extract-text input.pdf
pdfpilot extract-text input.pdf --pages 1-5 -o output.txt
```

### 6. 新增浮水印 💧

```bash
pdfpilot watermark input.pdf --text "機密" -o watermarked.pdf
```

### 7. PDF 加密/解密 🔒🔓

```bash
pdfpilot encrypt input.pdf --password mypassword -o encrypted.pdf
pdfpilot decrypt encrypted.pdf --password mypassword -o decrypted.pdf
```

### 8. PDF 轉圖片 🖼️

```bash
pdfpilot to-images input.pdf -d ./output_images
pdfpilot to-images input.pdf --dpi 300 --format jpg -d ./output_images
```

### 9. Web API 服務 🌐

```bash
pdfpilot serve --port 8080
```

**API 端點：** `POST /api/merge`、`POST /api/split`、`POST /api/compress`、`POST /api/watermark`、`POST /api/encrypt`、`POST /api/extract-text`、`POST /api/info`、`GET /health`、`GET /docs`

---

## 💡 設計思路與迭代規劃

### 設計理念

- **零核心依賴**：核心功能僅使用 Python 標準庫
- **漸進式增強**：可選安裝 PyMuPDF 獲得完整功能
- **雙模式運行**：CLI 適合腳本自動化，Web API 適合服務整合

### 後續迭代計劃

- [ ] 📋 OCR 文字辨識支援
- [ ] 📊 PDF 表格資料提取
- [ ] 🔄 批次處理模式
- [ ] 🎨 圖片浮水印支援

---

## 🤝 貢獻指南

歡迎參與 PDFPilot 的開發！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<a id="-english"></a>

## 🎉 Introduction

**PDFPilot** is a lightweight PDF intelligent processing engine with dual-mode operation: Command Line Interface (CLI) and Web API. Core features require zero external dependencies, with optional PyMuPDF backend for full functionality.

### 💡 Inspiration

Inspired by the trending GitHub project [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF) (65K+ Stars), we identified key pain points: **high memory usage (765MB+)**, **slow startup (10-30s)**, and **heavy dependencies (Java + LibreOffice)**. PDFPilot provides a **lightweight, fast, zero-config** alternative covering 80% of common PDF processing use cases.

### 🌟 Differentiation

| Feature | Stirling-PDF | PDFPilot |
|---------|-------------|----------|
| Memory Usage | 765MB - 1GB+ | **~50MB** |
| Startup Time | 10-30 seconds | **< 1 second** |
| Core Dependencies | Java + LibreOffice + Tesseract | **Python 3.8+ (zero core deps)** |
| Installation | Docker image 1.5GB+ | **pip install** |
| Usage Mode | Web UI | **CLI + Web API** |

---

## ✨ Core Features

- 🔀 **PDF Merge** — Combine multiple PDFs into one
- ✂️ **PDF Split** — Split PDF by page ranges
- 📦 **PDF Compress** — Smart compression to reduce file size
- 🔄 **Page Rotate** — Batch rotate pages (0°/90°/180°/270°)
- 📝 **Text Extraction** — Extract text content from PDFs
- 🖼️ **Image Extraction** — Extract embedded images from PDFs
- 💧 **Watermark** — Add custom text watermarks
- 🔒 **PDF Encrypt** — AES-256 password encryption
- 🔓 **PDF Decrypt** — Remove password protection
- 🗑️ **Delete Pages** — Remove specific pages
- 🖼️ **PDF to Images** — Convert pages to PNG/JPG
- ℹ️ **PDF Info** — View PDF metadata
- 🌐 **Web API Server** — REST API interface

---

## 🚀 Quick Start

### Requirements

- Python 3.8+
- (Optional) PyMuPDF — for full feature support
- (Optional) Flask — for Web API server

### Installation

```bash
# Core installation (zero dependencies)
pip install pdfpilot

# Full installation (recommended)
pip install pdfpilot[full]

# Install from source
git clone https://github.com/gitstq/PDFPilot.git
cd PDFPilot
pip install -e ".[full]"
```

### Quick Usage

```bash
# View help
pdfpilot --help

# Merge PDFs
pdfpilot merge output.pdf file1.pdf file2.pdf

# Split PDF
pdfpilot split input.pdf --pages 1-3,5,7-10

# Compress PDF
pdfpilot compress input.pdf -o compressed.pdf

# Extract text
pdfpilot extract-text input.pdf

# Add watermark
pdfpilot watermark input.pdf --text "CONFIDENTIAL" -o watermarked.pdf

# Encrypt PDF
pdfpilot encrypt input.pdf --password yourpassword

# View info
pdfpilot info input.pdf

# Start Web API server
pdfpilot serve --port 8080
```

---

## 📖 Detailed Usage Guide

### 1. PDF Merge 🔀

```bash
pdfpilot merge merged.pdf doc1.pdf doc2.pdf doc3.pdf
```

### 2. PDF Split ✂️

```bash
# Split all pages into separate files
pdfpilot split input.pdf --pages all --output-dir ./split_pages

# Split by page range
pdfpilot split input.pdf --pages 1-3,5,7-10
```

### 3. PDF Compress 📦

```bash
# Medium quality (recommended)
pdfpilot compress input.pdf -o compressed.pdf

# High compression
pdfpilot compress input.pdf --quality low -o compressed.pdf

# High quality (low compression)
pdfpilot compress input.pdf --quality high -o compressed.pdf
```

### 4. Page Rotate 🔄

```bash
# Rotate all pages 90 degrees
pdfpilot rotate input.pdf --angle 90 -o rotated.pdf

# Rotate specific pages
pdfpilot rotate input.pdf --angle 180 --pages 1,3,5 -o rotated.pdf
```

### 5. Text Extraction 📝

```bash
# Extract all text to terminal
pdfpilot extract-text input.pdf

# Extract specific pages and save to file
pdfpilot extract-text input.pdf --pages 1-5 -o output.txt
```

### 6. Watermark 💧

```bash
# Add text watermark
pdfpilot watermark input.pdf --text "CONFIDENTIAL" -o watermarked.pdf

# Custom watermark parameters
pdfpilot watermark input.pdf --text "DRAFT" --font-size 60 --angle 0 -o watermarked.pdf
```

### 7. PDF Encrypt/Decrypt 🔒🔓

```bash
# Encrypt PDF
pdfpilot encrypt input.pdf --password mypassword -o encrypted.pdf

# Decrypt PDF
pdfpilot decrypt encrypted.pdf --password mypassword -o decrypted.pdf
```

### 8. PDF to Images 🖼️

```bash
# Convert to PNG (default 150 DPI)
pdfpilot to-images input.pdf -d ./output_images

# High quality conversion (300 DPI)
pdfpilot to-images input.pdf --dpi 300 --format jpg -d ./output_images
```

### 9. Web API Server 🌐

```bash
# Start API server
pdfpilot serve --port 8080
```

**API Endpoints:**

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/merge` | Merge multiple PDFs |
| POST | `/api/split` | Split PDF by pages |
| POST | `/api/compress` | Compress PDF |
| POST | `/api/watermark` | Add watermark |
| POST | `/api/encrypt` | Encrypt PDF |
| POST | `/api/extract-text` | Extract text |
| POST | `/api/info` | Get PDF metadata |
| GET | `/health` | Health check |
| GET | `/docs` | API documentation |

**API Usage Example (curl):**

```bash
# Compress PDF
curl -X POST http://localhost:8080/api/compress \
  -F "file=@input.pdf" \
  -F "quality=medium" \
  -o compressed.pdf

# Extract text
curl -X POST http://localhost:8080/api/extract-text \
  -F "file=@input.pdf" \
  -F "pages=all"

# Merge PDFs
curl -X POST http://localhost:8080/api/merge \
  -F "files=@file1.pdf" \
  -F "files=@file2.pdf" \
  -o merged.pdf
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

- **Zero Core Dependencies**: Core features use only Python standard library
- **Progressive Enhancement**: Optional PyMuPDF for full functionality
- **Dual-Mode Operation**: CLI for scripting, Web API for service integration
- **Focused & Efficient**: Covers 80% of common use cases without bloat

### Tech Stack

- **Core Engine**: Pure Python PDF parsing + PyMuPDF acceleration backend
- **CLI Framework**: Python argparse (zero dependency)
- **Web Framework**: Flask (lightweight, optional)
- **Encryption**: AES-256 (via PyMuPDF)

### Roadmap

- [ ] 📋 OCR text recognition support
- [ ] 📊 PDF table data extraction
- [ ] 🔄 Batch processing mode
- [ ] 📐 PDF page reordering
- [ ] 🎨 Image watermark support
- [ ] 📑 PDF page insertion
- [ ] 🔍 Full-text search
- [ ] 📊 Progress bar display

---

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Create a Pull Request

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">PDFPilot Team</a>
</p>
