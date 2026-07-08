# SPEC: CSV Data Cleansing & Statistical Analysis CLI

> 对应 PRD: `specs/prd.md`

---

## 1. 技术选型

| 层级 | 选型 | 理由 |
|------|------|------|
| 语言 | **Python 3.10+** | 数据生态最成熟；pandas 原生支持；用户群体匹配目标用户 |
| 数据处理 | **pandas** | CSV 读取、清洗、统计的核心引擎，API 直观，性能足够（C 底层） |
| CLI 框架 | **argparse**（标准库） | 零依赖；子命令支持完善；不需要 click/typer 的装饰器魔法，显式注册更易调试 |
| 测试 | **pytest** | fixture 机制优秀（`tmp_path` 天然适合 CSV 测试）；参数化测试减少重复用例 |
| 编码检测 | **chardet** 或 **charset-normalizer** | 自动判断 UTF-8 / GBK 等编码，满足 PRD F1 的编码检测需求 |
| 进度条 | **tqdm** | 大文件分块处理时显示进度，满足 PRD 5.5 要求 |
| 报告生成 | 标准库 `json` + 字符串模板 | Markdown 报告直接用字符串拼接，JSON 用标准库，无需引入 Jinja2 |

**不引入的依赖及原因：**
- **click/typer**：argparse 足够，减少学习成本和依赖数
- **SQLAlchemy / DuckDB**：v1.2 的 SQL 功能按需再加
- **matplotlib / plotille**：终端可视化留到 Nice to Have

---

## 2. 核心模块设计与职责

### 2.1 分层架构

```
┌─────────────────────────────────┐
│  cli.py           (CLI 入口)     │  ← argparse 子命令注册
├─────────────────────────────────┤
│  commands/*.py    (命令处理)     │  ← 解析参数 → 调用 engine → 格式化输出
├─────────────────────────────────┤
│  engine/*.py      (核心引擎)     │  ← 纯逻辑，不依赖 argparse，可独立 import
├─────────────────────────────────┤
│  utils.py         (工具函数)     │  ← 文件读/写、编码检测、错误格式化
└─────────────────────────────────┘
```

### 2.2 模块职责

#### `cli.py` — 入口

- 创建顶层 `ArgumentParser`
- 注册 9 个子命令（MVP: `info` `missing` `clean` `stats` `select`；v1.1: `dedup` `cast` `outliers` `report`）
- 每个子命令绑定到 `commands/<name>.py` 的 `run(args)` 函数
- 所有未捕获异常在此处统一格式化为 `[错误类型] 原因 → 建议`

#### `commands/` — 命令处理层（每个文件一个子命令）

| 文件 | 职责 | 对应 PRD |
|------|------|----------|
| `commands/info.py` | 调用 `engine.profile()`，格式化输出文件概览 | F1 |
| `commands/missing.py` | 调用 `engine.missing_analysis()`，输出缺失值表格 | F2 |
| `commands/clean.py` | 组合 `engine.drop_na()` / `engine.fill_na()`，处理缺失值 | F3 |
| `commands/stats.py` | 调用 `engine.describe()`，格式化输出统计表 | F4 |
| `commands/select.py` | 调用 `engine.select_columns()` / `engine.exclude_columns()` | F5 |
| `commands/dedup.py` | 调用 `engine.detect_duplicates()` / `engine.drop_duplicates()` | F6 |
| `commands/cast.py` | 调用 `engine.auto_cast()` / `engine.cast_column()` | F7 |
| `commands/outliers.py` | 调用 `engine.detect_outliers_iqr()` / `engine.detect_outliers_zscore()` | F8 |
| `commands/report.py` | 聚合多次操作记录，生成 Markdown / JSON 报告 | F9 |

每个 `commands/*.py` 遵循统一接口：
```python
def add_subparser(subparsers) -> None:
    """注册子命令及参数到 argparse subparsers"""

def run(args: argparse.Namespace) -> int:
    """执行命令，返回 0=成功，非0=失败"""
```

#### `engine/` — 核心引擎层

| 文件 | 公开函数 | 职责 |
|------|----------|------|
| `engine/io.py` | `load_csv(path, encoding?, chunk_size?) → DataFrame` | 读取 CSV，自动检测编码 |
| | `save_csv(df, path, force=False) → None` | 写入 CSV，存在检查 |
| `engine/profile.py` | `profile(df) → dict` | 返回行数/列数/dtypes/内存/文件大小的 dict |
| `engine/missing.py` | `missing_analysis(df, columns?) → DataFrame` | 返回每列缺失统计 |
| | `drop_na(df, columns?) → (DataFrame, int)` | 删除缺失行，返回 (新df, 删除行数) |
| | `fill_na(df, strategy, value, columns) → (DataFrame, dict)` | 填充缺失，返回 (新df, {列: 填充数}) |
| `engine/stats.py` | `describe(df) → DataFrame` | 包装 `df.describe()`，自动跳过非数值列 |
| `engine/select.py` | `select_columns(df, columns) → DataFrame` | 保留指定列 |
| | `exclude_columns(df, columns) → DataFrame` | 排除指定列 |
| | `suggest_similar(name, candidates) → list[str]` | Levenshtein 相似列名推荐 |
| `engine/dedup.py` | `detect_duplicates(df, subset?) → int` | 返回重复行数 |
| | `drop_duplicates(df, subset?, keep) → (DataFrame, int)` | 去重 |
| `engine/cast.py` | `auto_cast(df) → (DataFrame, list[dict])` | 自动推断并转换类型，返回变更记录 |
| | `cast_column(df, col, dtype) → (DataFrame, dict)` | 单列转换 |
| `engine/outliers.py` | `detect_outliers_iqr(df) → DataFrame` | IQR 法异常值标记 |
| | `detect_outliers_zscore(df, threshold) → DataFrame` | Z-score 法 |
| `engine/report.py` | `generate_report(operations: list[dict], output_path) → None` | 生成 Markdown/JSON 报告 |

#### `utils.py` — 工具函数

```python
def detect_encoding(path: str) -> str:
    """自动检测文件编码，返回如 'utf-8' 或 'gbk'"""

def format_error(error_type: str, detail: str, suggestion: str) -> str:
    """格式化为 [error_type] detail → suggestion"""

def validate_columns(df: pd.DataFrame, columns: list[str]) -> list[str]:
    """校验列名存在性，返回不存在的列名列表。同时通过 Levenshtein 推荐"""

def confirm_overwrite(path: str, force: bool) -> None:
    """如果文件存在且 force=False，抛出 FileExistsError"""

def human_size(bytes: int) -> str:
    """字节数 → 可读字符串，如 '2.3 MB'"""
```

---

## 3. CLI 命令行参数设计

### 3.1 全局参数（所有子命令通用）

```
python cli.py [GLOBAL] <command> [COMMAND_ARGS]
```

| 全局参数 | 说明 | 默认值 |
|----------|------|--------|
| `--encoding` | 文件编码 | auto-detect |
| `--verbose`, `-v` | 详细输出 | false |

### 3.2 子命令详设

#### `info` — 文件基本信息

```
python cli.py info <file> [--encoding ENC]
```

**输出示例：**
```
File: data.csv
Rows: 10,000   Columns: 15   Size: 2.3 MB   Encoding: utf-8

Column          Dtype     Non-Null
------          -----     --------
id              int64     10000
name            object    9980
age             float64   9950
score           float64   10000
...
```

---

#### `missing` — 缺失值分析

```
python cli.py missing <file> [--columns col1,col2] [--nonzero] [--encoding ENC]
```

| 参数 | 说明 |
|------|------|
| `--columns` | 限定检查的列（逗号分隔） |
| `--nonzero` | 只显示有缺失值的列 |

**输出示例：**
```
Column     Non-Null    Missing    Percent
------     --------    -------    -------
name       9980        20         0.20%
age        9950        50         0.50%
income     8700        1300       13.00%
```

---

#### `clean` — 缺失值处理

```
python cli.py clean <file> --output <path> [策略参数] [--force] [--encoding ENC]
```

| 参数 | 说明 | 互斥组 |
|------|------|--------|
| `--drop-na` | 删除含缺失值的行 | A |
| `--fill-mean col1,col2` | 均值填充指定列 | A |
| `--fill-median col1,col2` | 中位数填充指定列 | A |
| `--fill-mode col1,col2` | 众数填充指定列 | A |
| `--fill-value VALUE col1` | 常数填充 | A |
| `--columns col1,col2` | 限定操作的列范围 | 配合以上任一 |
| `--output PATH` | **必填**，输出文件路径 | — |
| `--force` | 覆盖已存在的输出文件 | — |

> 策略参数（A 组）必须指定恰好一个，否则报错。

**输出示例：**
```
[clean] 完成
  删除行: 1300 (13.00%)
  均值填充: age (50 cells), score (12 cells)
  中位数填充: income (200 cells)
  输出文件: data_cleaned.csv
```

---

#### `stats` — 描述性统计

```
python cli.py stats <file> [--columns col1,col2] [--transpose] [--encoding ENC]
```

| 参数 | 说明 |
|------|------|
| `--columns` | 限定统计的数值列 |
| `--transpose` | 转置输出（统计指标为列，原始列为行） |

**输出示例：**
```
         age        score      income
count    9950.00    10000.00   8700.00
mean     34.20      72.50      45200.00
std      12.80      15.30      22100.00
min      18.00      0.00       5000.00
25%      24.00      62.00      28000.00
50%      32.00      74.00      42000.00
75%      43.00      85.00      60000.00
max      65.00      100.00     120000.00
```

---

#### `select` — 列筛选

```
python cli.py select <file> [--columns col1,col2 | --exclude col1,col2] --output <path> [--force] [--encoding ENC]
```

| 参数 | 说明 | 互斥组 |
|------|------|--------|
| `--columns` | 保留这些列 | A |
| `--exclude` | 排除这些列 | A |
| `--output` | 输出文件路径 | — |

> A 组必须指定恰好一个。

---

#### `dedup` — 去重

```
python cli.py dedup <file> [--subset col1,col2] [--keep first|last|false] [--output PATH] [--force] [--encoding ENC]
```

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--subset` | 按这些列判断重复（逗号分隔） | 所有列 |
| `--keep` | 保留 first / last / false（全删） | first |
| `--output` | 输出路径。**不指定则只报告不写文件** | — |

**输出示例（不指定 --output）：**
```
[dedup] 检测结果 (只读模式)
  总行数: 10000
  重复行: 350 (3.50%), 其中唯一重复组: 120
  唯一行: 9650
  提示: 指定 --output 以保存去重后的文件
```

---

#### `cast` — 类型转换

```
python cli.py cast <file> [--auto] [--col NAME --to TYPE] [--output PATH] [--force] [--encoding ENC]
```

| 参数 | 说明 |
|------|------|
| `--auto` | 自动推断并转换所有列 |
| `--col NAME --to TYPE` | 手动转换（可重复多次） |
| `--output` | 输出路径。**不指定则只报告不写文件** |

TYPE 支持：`int` `float` `str` `datetime` `category` `bool`

**输出示例：**
```
[cast] 转换结果
  birth_date: object → datetime  (2 个值无法转换，已置为 NaT)
  score: object → float          (全部成功)
  gender: object → category      (全部成功)
  警告: 2 行转换失败
```

---

#### `outliers` — 异常值检测

```
python cli.py outliers <file> [--method iqr|zscore] [--threshold N] [--columns col1,col2] [--export PATH] [--encoding ENC]
```

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--method` | iqr 或 zscore | iqr |
| `--threshold` | Z-score 阈值（仅 zscore 法有效） | 3 |
| `--columns` | 限定检测的数值列 | 所有数值列 |
| `--export` | 导出带 `_is_outlier` 标记列的文件 | — |

---

#### `report` — 清洗报告

`report` 不作为独立子命令，而是作为 `clean` 等写操作的附加参数：

```
python cli.py clean data.csv ... --report report.md
python cli.py clean data.csv ... --report report.json
```

| 参数 | 说明 |
|------|------|
| `--report PATH` | 报告路径（`.md` → Markdown，`.json` → JSON） |

---

### 3.3 完整帮助信息结构

```
$ python cli.py --help
usage: cli.py [-h] [--encoding ENC] [-v] {info,missing,clean,stats,select,dedup,cast,outliers} ...

CSV Data Cleansing & Statistical Analysis CLI

commands:
  info        Show basic file info (rows, columns, dtypes)
  missing     Analyze missing values per column
  clean       Handle missing values (drop or fill)
  stats       Descriptive statistics for numeric columns
  select      Select or exclude columns
  dedup       Detect or remove duplicate rows
  cast        Convert column data types
  outliers    Detect outliers using IQR or Z-score

$ python cli.py clean --help
usage: cli.py clean <file> --output PATH [--drop-na | --fill-mean COLS | ...] [--force]

...
```

---

## 4. 项目目录结构

```
Data_Cleansing/
├── cli.py                     # 入口脚本：argparse 注册 + 命令分发
├── CLAUDE.md                  # Claude 入职手册
├── README.md                  # 项目说明（面向用户）
├── requirements.txt           # 生产依赖：pandas, chardet, tqdm
├── requirements-dev.txt       # 开发依赖：pytest, pytest-cov
│
├── src/
│   ├── __init__.py
│   ├── utils.py               # 工具函数：编码检测、错误格式化、文件校验
│   │
│   ├── engine/                # 核心引擎层（零 CLI 依赖）
│   │   ├── __init__.py
│   │   ├── io.py              # load_csv(), save_csv()
│   │   ├── profile.py         # profile()
│   │   ├── missing.py         # missing_analysis(), drop_na(), fill_na()
│   │   ├── stats.py           # describe()
│   │   ├── select.py          # select_columns(), exclude_columns(), suggest_similar()
│   │   ├── dedup.py           # detect_duplicates(), drop_duplicates()
│   │   ├── cast.py            # auto_cast(), cast_column()
│   │   ├── outliers.py        # detect_outliers_iqr(), detect_outliers_zscore()
│   │   └── report.py          # generate_report()
│   │
│   └── commands/              # 命令处理层（每个子命令一个文件）
│       ├── __init__.py
│       ├── info.py            # add_subparser() + run()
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
│   ├── __init__.py
│   ├── conftest.py            # 共享 fixture：sample_df, csv_file
│   ├── test_utils.py
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── test_io.py
│   │   ├── test_profile.py
│   │   ├── test_missing.py
│   │   ├── test_stats.py
│   │   ├── test_select.py
│   │   ├── test_dedup.py
│   │   ├── test_cast.py
│   │   └── test_outliers.py
│   └── commands/
│       ├── __init__.py
│       ├── test_info.py
│       ├── test_missing.py
│       ├── test_clean.py
│       ├── test_stats.py
│       ├── test_select.py
│       ├── test_dedup.py
│       ├── test_cast.py
│       └── test_outliers.py
│
├── specs/
│   ├── prd.md                 # 产品需求文档
│   └── spec.md                # 本文件：技术规范
│
└── data/                      # 仅用于手动测试的示例数据（.gitignore 可选）
    └── sample.csv
```

### 测试目录说明

```
tests/
├── conftest.py
│   # 共享 fixture:
│   #   @pytest.fixture
│   #   def sample_df() → pd.DataFrame    # 含 mixed types / missing / outliers 的测试用 DataFrame
│   #   @pytest.fixture
│   #   def csv_file(tmp_path, sample_df) → Path   # 将 sample_df 写入 tmp_path 返回文件路径
│   #
│   # 测试数据全部在 fixture 中构造，严禁从 data/ 加载真实文件。
│
├── engine/                     # 单元测试：直接测 engine 函数，mock 文件 IO
└── commands/                   # 集成测试：通过 argparse + run() 端到端测试整条命令
```

### 测试原则（来自 CLAUDE.md）

- 必须使用 `pytest`
- 测试数据用 `tmp_path` 在代码中构造，禁止依赖外部文件
- 每个 engine 函数至少覆盖：正常路径、边界值（空 df、全缺失列）、异常输入

---

## 5. 开发阶段规划

| 阶段 | 内容 | 预计产出 |
|------|------|----------|
| **Phase 1 (MVP)** | `info` `missing` `clean` `stats` `select` | 可用的基础 CLI，覆盖 Must Have 全部功能 |
| **Phase 2 (v1.1)** | `dedup` `cast` `outliers` `report` | 覆盖 Should Have |
| **Phase 3 (v1.2)** | 交互模式、批量处理、终端可视化、SQL | Nice to Have |

---

## 6. 数据流示意

```
用户输入命令
    │
    ▼
cli.py  ──解析参数──▶  commands/<cmd>.run(args)
                              │
                       ┌──────┴──────┐
                       │   engine/   │
                       │  io.load()  │  ← 自动检测编码
                       └──────┬──────┘
                              │ DataFrame
                       ┌──────┴──────┐
                       │   engine/   │
                       │  <logic>    │  ← 核心逻辑，返回结果
                       └──────┬──────┘
                              │ 结果 (dict / DataFrame / int)
                              ▼
                      commands/<cmd>.run()
                              │
                       ┌──────┴──────┐
                       │  格式化输出  │  ← print 到终端
                       │  或写入文件  │  ← save_csv / report
                       └─────────────┘
```

---

## 7. 错误码约定

| 退出码 | 含义 |
|--------|------|
| 0 | 成功 |
| 1 | 参数错误（格式不对、缺少必填参数、互斥参数冲突） |
| 2 | 文件错误（不存在、无法读取、编码识别失败） |
| 3 | 数据错误（列名不存在、类型转换失败、空 DataFrame） |
| 4 | 写入错误（输出路径已存在且未 --force、磁盘满） |
| 5 | 未知错误（未捕获异常兜底） |
