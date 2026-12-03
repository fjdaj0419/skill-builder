status: confirmed
identity:
  name: pdf-rotate
  one_liner: "把 PDF 文件变成旋转后的 PDF"
  type: process
purpose:
  io: "PDF 文件 → 旋转后的 PDF"
  examples: []
  success_criteria: [{text: "页数不变：`python3 -c \"from pypdf import PdfReader as R;print(len(R('OUT').pages))\"` 等于输入页数", check: manual}, {text: "每页 /Rotate 较原文件增加指定角度：逐页读取比对", check: manual}, {text: "原文件 sha256 与执行前一致：执行前记录、执行后 `shasum -a 256` 比对", check: manual}]
users: {who: self, frequency: weekly, evidence: ["手工旋转扫描件"]}
triggers:
  mode: [task_verb]
  include: ["旋转 PDF", "把扫描件转正", "调整 PDF 页面方向"]
  exclude: ["合并多个 PDF", "拆分 PDF", "OCR 识别"]
  file_extensions: []
  synonyms: []
  lang: zh
  bias: avoid_false_positive
boundaries:
  dont: ["PDF 加密/解密"]
  input: "PDF 文件路径（必需）；旋转角度 90/180/270，均为顺时针（必需）；是否覆盖同名输出 yes/no（可选，默认 no）"
  output: {spec: "PDF；<原名>_rotated.pdf；页面顺序不变", writes_files: true, path_rule: "用户指定；缺省为输入同目录、文件名加 _rotated 后缀"}
  permissions: {read: [], write: [], network: false, paid_api: false, git_push: false}
  failure: stop_and_report
  privacy: 无
deps:
  tools: []
  refs: []
  scripts: [{name: "rotate.py", args: "--input <pdf> --output <pdf> --degrees 90|180|270 --overwrite", out: "旋转后 PDF", idempotent: true, lang: python, author: agent, when: "按工作流调用"}]
  assets: []
  templates: []
  env: "Python 3.9+；pypdf"
  secrets: []
platforms: {list: [dsh], strategy: single_source_plus_adapter, fields: [], install: user, package: dir, pure_prompt: false}
dist: {github: none, repo: "", license: MIT, contents: [skill], release: false, scan: true}
notes: ["输出路径不得等于输入路径", "同名输出且 overwrite=no 时停止，不自动改名"]
