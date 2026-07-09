# CSV Data Cleansing & Statistical Analysis CLI

<p align="center">
  <b>一行命令，完成 CSV 数据的清洗、探查与统计分析</b>
</p>

---

## 项目简介

一个轻量级的命令行工具，帮助数据分析师 / 数据工程师在不打开 Jupyter、Excel 或编写 Python 脚本的情况下，快速完成 CSV 文件的：

- **质量探查** — 一眼看清行数、列数、数据类型、缺失情况
- **数据清洗** — 缺失值填充 / 删除、去重、类型转换、异常值标记
- **统计分析** — 数值列的描述性统计，表格化输出

> 技术栈：Python 3.10+ · pandas · argparse · pytest  
> 测试覆盖：94 个用例，核心引擎 + CLI 命令全覆盖

---

## 环境安装

```bash
# 1. 克隆仓库
git clone <repo-url>
cd Data_Cleansing

# 2. 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 验证安装
python cli.py --help
```

依赖清单：

| 包 | 用途 |
|----|------|
| `pandas` | CSV 读写与数据处理 |
| `chardet` | 自动检测文件编码 (UTF-8 / GBK) |
| `tqdm` | 大文件处理进度条 |

---

## 命令总览

```
python cli.py [--encoding ENC] [-v] <command> [options]

commands:
  info        查看文件基本信息（行数/列数/数据类型/文件大小）
  missing     缺失值分析（每列缺失数和百分比）
  clean       缺失值处理（删除 / 均值 / 中位数 / 众数 / 常数填充）
  stats       描述性统计（count, mean, std, min, 25%/50%/75%, max）
  select      列筛选（保留或排除指定列）
  dedup       重复行检测与去重
  cast        数据类型转换（自动推断或手动指定）
  outliers    异常值检测（IQR 或 Z-score）
```

---

## 典型使用示例

### 1. 拿到一份 CSV，先看看它长什么样

```bash
python cli.py info sales_data.csv
```

输出：

```
File: sales_data.csv
Rows: 10,000   Columns: 15   Size: 2.3 MB   Memory: 1.5 MB

Column               Dtype           Non-Null
-----------------------------------------------
id                   int64           10000
customer_name        object          9980
order_date           object          9950
amount               float64         10000
category             object          9800
...
```

### 2. 检查哪些列有缺失值

```bash
# 只看有缺失的列
python cli.py missing sales_data.csv --nonzero
```

输出：

```
Column               Non-Null     Missing    Percent
-------------------------------------------------------
customer_name        9980         20         0.20%
order_date           9950         50         0.50%
category             9800         200        2.00%
```

### 3. 清洗缺失值后导出

```bash
# 删除含缺失值的行
python cli.py clean sales_data.csv --drop-na --output cleaned.csv

# 用均值填充 amount 列
python cli.py clean sales_data.csv --fill-mean amount --output cleaned.csv

# 用"Unknown" 填充 customer_name 列
python cli.py clean sales_data.csv --fill-value "Unknown" customer_name,category --output cleaned.csv
```

输出：

```
[clean] 完成
  删除行: 220 (2.20%)
  输出文件: cleaned.csv
  行数: 10000 → 9780
```

### 4. 数值列统计一览

```bash
python cli.py stats sales_data.csv --columns amount

# 转置输出，方便粘贴到报告
python cli.py stats sales_data.csv --transpose
```

输出：

```
         amount
count    10000.00
mean     452.30
std      221.50
min      5.00
25%      180.00
50%      420.00
75%      680.00
max      9999.00
```

### 5. 提取需要的列，丢掉不用的

```bash
# 只保留这三列
python cli.py select sales_data.csv --columns customer_name,order_date,amount --output subset.csv

# 排除 id 和 internal_code
python cli.py select sales_data.csv --exclude id,internal_code --output subset.csv
```

### 6. 检测并去重

```bash
# 先看看有没有重复（只读模式，不修改文件）
python cli.py dedup sales_data.csv --subset customer_name,order_date

# 确认后去重，保留首条
python cli.py dedup sales_data.csv --subset customer_name,order_date --keep first --output deduped.csv
```

输出：

```
[dedup] 检测结果 (只读模式)
  总行数: 10,000
  重复行: 350 (3.50%), 其中唯一重复组: 120
  唯一行: 9,650
  提示: 指定 --output 以保存去重后的文件
```

### 7. 自动转换数据类型

```bash
# 自动推断并转换（object → datetime / numeric / category）
python cli.py cast sales_data.csv --auto --output casted.csv

# 手动指定某列转换
python cli.py cast sales_data.csv --col order_date --to datetime --output casted.csv
```

输出：

```
[cast] 转换结果
  order_date: object → datetime64[ns] (3 个值无法转换)
  amount: object → float64 (全部成功)
  category: object → category (全部成功)
  警告: 3 行转换失败
```

### 8. 检测异常值

```bash
# IQR 方法（默认）
python cli.py outliers sales_data.csv --method iqr

# Z-score 方法，阈值设为 2.5
python cli.py outliers sales_data.csv --method zscore --threshold 2.5

# 导出带 _is_outlier 标记列的新文件
python cli.py outliers sales_data.csv --method iqr --export marked.csv
```

输出：

```
[outliers] 检测结果 (方法: iqr)
Column               异常值数    占比
----------------------------------------
amount               312        3.12%
discount             89         0.89%
```

---

## 项目结构

```
Data_Cleansing/
├── cli.py                     # CLI 入口脚本
├── requirements.txt           # 生产依赖
├── requirements-dev.txt       # 开发依赖
├── CLAUDE.md                  # Claude 入职手册
│
├── src/
│   ├── utils.py               # 工具函数（编码检测、错误格式化等）
│   ├── engine/                # 核心引擎层（纯逻辑，无 CLI 依赖）
│   │   ├── io.py              # CSV 读写
│   │   ├── profile.py         # 文件画像
│   │   ├── missing.py         # 缺失值分析与处理
│   │   ├── stats.py           # 描述性统计
│   │   ├── select.py          # 列筛选
│   │   ├── dedup.py           # 去重
│   │   ├── cast.py            # 类型转换
│   │   ├── outliers.py        # 异常值检测
│   │   └── report.py          # 清洗报告生成
│   └── commands/              # 命令处理层（参数解析 → 调用 engine → 输出）
│       ├── info.py
│       ├── missing.py
│       ├── clean.py
│       ├── stats.py
│       ├── select.py
│       ├── dedup.py
│       ├── cast.py
│       ├── outliers.py
│       └── report.py
│
├── tests/
│   ├── conftest.py            # 共享测试 fixture
│   ├── test_utils.py
│   ├── engine/                # Engine 单元测试（8 个文件）
│   └── commands/              # Commands 集成测试（8 个文件）
│
└── specs/
    ├── prd.md                 # 产品需求文档
    └── spec.md                # 技术规范文档
```

---

## 运行测试

```bash
# 安装开发依赖
pip install -r requirements-dev.txt

# 运行全部测试
pytest tests/ -v

# 只运行 engine 层测试
pytest tests/engine/ -v

# 查看覆盖率
pytest tests/ --cov=src --cov-report=term
```

---

## 设计原则

- **只读优先** — 所有写操作必须显式通过 `--output` 指定，防止误覆盖
- **编码无感** — 自动检测 UTF-8 / GBK，也支持 `--encoding` 手动指定
- **错误友好** — 报错格式统一为 `[错误类型] 原因 → 建议操作`
- **分层解耦** — engine 层可独立 import 使用，不依赖 CLI

---

## 许可证

MIT
