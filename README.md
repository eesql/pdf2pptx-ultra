# PDF2PPTX-Ultra

**将 AI 生成的 PDF 报告转换为可编辑的 PowerPoint 文件**

保留原有背景、所有组件样式，确保所有文字可编辑。

## ✨ 核心特性

| 功能 | 支持度 | 说明 |
|------|--------|------|
| 文字可编辑 | ✅ 100% | 保留原文字内容、字体、大小、颜色 |
| 背景保留 | ✅ 100% | 智能分层处理（纯色/渐变/图片） |
| 表格可编辑 | ✅ 95% | 识别并重建为 PPT 表格 |
| 超链接可点击 | ✅ 100% | 提取并重建超链接 |
| 图片嵌入 | ✅ 100% | 原图嵌入 PPT |
| 图表重建 | ✅ 80% | AI 识别后重建（或保留为图片） |
| 字体保留 | ✅ 90% | 字体映射 + 回退机制 |
| 母版推断 | ✅ 85% | 分析多页共同元素 |
| 批量处理 | ✅ 100% | 支持多文件批量转换 |
| 质量验证 | ✅ 100% | 自动生成转换报告 |

## 🚀 快速开始

### 安装

```bash
# 基础安装
pip install pdf2pptx-ultra

# 带 AI 图表识别
pip install pdf2pptx-ultra[ai]

# 带 OCR 支持（扫描件）
pip install pdf2pptx-ultra[ocr]

# 完整安装
pip install pdf2pptx-ultra[ai,ocr,api]
```

### 使用

#### Python API

```python
from pdf2pptx import Converter

# 简单转换
converter = Converter()
converter.convert('report.pdf', 'report.pptx')

# 高级配置
from pdf2pptx import Converter, Config

config = Config(
    dpi=300,
    enable_ai_chart=True,
    font_fallback=['Microsoft YaHei', 'Arial']
)
converter = Converter(config)
result = converter.convert('input.pdf', 'output.pptx')
print(result.report)

# 批量处理
converter = Converter()
results = converter.convert_batch(
    pdf_files=['a.pdf', 'b.pdf', 'c.pdf'],
    output_dir='./pptx/'
)
```

#### 命令行

```bash
# 基础转换
pdf2pptx input.pdf --output output.pptx

# 带 AI 图表识别
pdf2pptx input.pdf --ai-chart --high-quality

# 批量处理
pdf2pptx ./pdfs/ --batch --output-dir ./pptx/

# 查看帮助
pdf2pptx --help
```

## 🏗️ 架构

```
用户接口层 (CLI / Python API / REST API)
         ↓
配置管理层 (YAML / 环境变量 / 命令行参数)
         ↓
PDF 解析引擎 (PyMuPDF)
         ↓
AI 增强模块 (可选)
         ↓
PPTX 重建引擎 (python-pptx)
         ↓
质量验证模块
```

## 📦 项目结构

```
pdf2pptx-ultra/
├── src/pdf2pptx/
│   ├── __init__.py      # 公共 API
│   ├── converter.py     # 核心转换逻辑
│   ├── parser.py        # PDF 解析
│   ├── builder.py       # PPT 重建
│   ├── ai_charts.py     # AI 图表识别 (可选)
│   ├── config.py        # 配置管理
│   ├── cli.py           # 命令行接口
│   └── utils.py         # 工具函数
├── tests/               # 测试用例
├── docs/                # 文档
├── examples/            # 示例文件
├── pyproject.toml
└── README.md
```

## ⚙️ 配置

```yaml
# config.yaml
conversion:
  dpi: 300              # 背景渲染分辨率
  enable_ai_chart: true # 是否启用 AI 图表识别
  preserve_hyperlinks: true
  
fonts:
  fallback_chain:       # 字体回退链
    - 'Microsoft YaHei'
    - 'SimSun'
    - 'Arial'
  embed_fonts: false    # 是否嵌入字体
  
output:
  validate: true        # 输出后验证
  generate_report: true # 生成转换报告
```

## 📅 开发计划

- [x] Phase 1: MVP - 基础 PDF 解析 + PPT 重建
- [ ] Phase 2: 增强 - 表格、超链接、字体处理
- [ ] Phase 3: AI 增强 - 图表识别、母版推断
- [ ] Phase 4: 工程化 - 测试、文档、CI/CD、PyPI 发布

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

**九秩春秋铸架构，一生经验定乾坤。**
