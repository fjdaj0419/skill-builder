---
name: pdf-rotate
description: "把 PDF 文件变成旋转后的 PDF。当用户要求旋转 PDF/扫描件转正/调整 PDF 页面方向时使用；不要用于合并多个 PDF、拆分 PDF、OCR 识别。仅当用户明确要求时使用。"
---

# PDF Rotate

## 目标

把 PDF 文件变成旋转后的 PDF。仅处理 PDF 文件，不处理 PDF 加密/解密。

## 前置检查

- `<SKILL_DIR>` = 本 SKILL.md 所在目录；脚本一律用 `<SKILL_DIR>/scripts/...` 调用。
- 环境：Python 3.9+；pypdf>=5.0；检测：`python3 -c "import importlib.metadata as m;print(m.version('pypdf'))"` 输出 ≥5.0；缺失或版本不足时：停止并报告缺失项。

## 输入

- PDF 文件路径（必需；仅单个文件、仅整文件全部页）
- 旋转角度 90/180/270，均为顺时针增量（必需；逆时针请用 270）
- 是否覆盖同名输出 yes/no（可选，默认 no）
- 输出位置：用户指定；缺省为输入同目录、文件名加 _rotated 后缀（目录须已存在）
- 必需项缺失时：停止并报告缺项；可选项缺失取默认值

## 工作流

1. 读取并校验输入（见「输入」），记录输入 sha256、确定输出绝对路径、检查同名与覆盖选项 → 产出：校验结果与输出路径；失败判定：缺项、输入不存在/非 PDF/损坏/0 页、输出=输入、输出已存在且 overwrite=no、目录不可写，任一命中即停止。
2. 调用 `python3 <SKILL_DIR>/scripts/rotate.py --input <in.pdf> --output <out.pdf> --degrees 90|180|270`；仅当覆盖=yes 追加 `--overwrite` → 产出：旋转后 PDF；失败判定：退出码≠0；脚本文件不存在按部署错误停止，不按参数错误重试。
3. 对照成功判据逐条校验（3 条）→ 产出：校验结果；失败判定：任一不满足即停止。

## 判断与分支

- 若请求命中「合并多个 PDF」→ 拒绝并说明边界。
- 若请求命中「拆分 PDF」→ 拒绝并说明边界。
- 若请求命中「OCR 识别」→ 拒绝并说明边界。
- 若涉及「PDF 加密/解密」→ 拒绝。

## 输出规范

格式：PDF
命名：<原名>_rotated.pdf
判定：页数不变：`python3 -c "from pypdf import PdfReader as R;print(len(R('<in.pdf>').pages),len(R('<out.pdf>').pages))"` 两数相等（manual）；每页 /Rotate 增量：`python3 -c "from pypdf import PdfReader as R;a=R('<in.pdf>');b=R('<out.pdf>');print([(p.rotation+90)%360 for p in a.pages]==[p.rotation for p in b.pages])"` 输出 True，角度按实际替换 90（manual）；原文件 sha256 不变：执行前记录、执行后比对，`shasum -a 256`（macOS）或 `sha256sum`（Linux）（manual）

## 失败处理

| 现象 | 处理 |
|---|---|
| 前置检查不通过 | 停止并报告缺失项 |
| 脚本退出码非 0 | 按退出码处理：2 参数错误、3 依赖缺失、1 执行失败 |
| 输出校验不通过 | 停止，保留产物并报告不合格项 |
| 输入不存在/非 PDF/损坏/0 页 | 停止并报告具体原因，不生成输出 |
| 输入为加密 PDF | 拒绝：需先解密，不在本 skill 范围 |
| 输出=输入，或已存在且 overwrite=no | 拒绝并要求换路径或显式覆盖 |
| 输出目录不存在或不可写 | 停止并报告路径 |
| 脚本文件缺失 | 按部署错误停止，检查安装 |

## 权限与安全

允许：用户指定路径，或按「输出位置」推导的默认路径
禁止：禁止联网、禁止调用付费接口、禁止推送、禁止修改原文件
密钥：无（只读环境变量）

## 资源索引

- `python3 <SKILL_DIR>/scripts/rotate.py --input <in.pdf> --output <out.pdf> --degrees 90|180|270 [--overwrite]` — 按工作流调用；`--overwrite` 仅当覆盖=yes
