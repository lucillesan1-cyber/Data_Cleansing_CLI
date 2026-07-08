# CLAUDE.md

## 项目背景

这是一个 CSV 数据清洗与统计分析的 Python CLI 工具。

- **技术栈**：Python 3.10+, pandas, pytest, argparse

## 沟通与代码规范

- 默认用中文与我沟通；代码、变量名、命令保持英文。
- 结论先行，方案有缺陷直接指出，有更好的做法请主动说明。

### 测试规范

- 必须使用 pytest。
- 测试数据严禁要求用户手动提供，必须用 pytest 的 `tmp_path` 在代码中自动模拟。

## Git 与执行规范

- 在执行修改多个文件或复杂逻辑前，必须先生成计划让我确认。
- 不自动执行 git commit，除非我明确要求。
- Commit message 使用简洁的英文。

## 红线操作 (Red Lines)

以下操作即使在 auto-accept 模式下也必须先问我：

- 删除文件、目录或 git 历史。
- 修改敏感信息或强推 Git 分支 (`git push --force`)。
