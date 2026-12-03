# Skill Brief — <skill-name>

> 本文件是生成阶段的**唯一输入**。改需求先改这里，再改产物。
> 字段后的 `[默认]` 表示用户未明确决定、由 Skill Builder 推荐并待复测确认。

```yaml
status: draft        # draft | confirmed（confirmed 才允许生成）
updated: YYYY-MM-DD
source: 自由描述 / 第 N 组访谈

identity:
  name: <小写连字符>          # 与目录名一致
  one_liner: <一句话：把 X 变成 Y>
  type: <process|generate|analyze|integrate|knowledge|hybrid>
  main_type: <hybrid 时填主类型>

purpose:
  io: <输入 → 输出，各一句>
  examples:                   # 建议至少 1 个真实例子；为空时按 S8 规则处理（generate 会由 io 推导）
    - input: <真实输入>
      output: <期望输出>
  success_criteria:           # 1–3 条可验证判据
    - text: <例：页数不变 / 字段齐全 / 退出码 0>
      check: manual           # manual | script（script 会生成 scripts/verify.py 骨架）

users:
  who: <self|team|client|public>
  frequency: <daily|weekly|occasional|one-off>
  evidence:                   # 取证来源
    - <现有 SOP / 脚本 / 提示词 / 对话记录>

triggers:
  mode: [<task_verb|file_type|role|keyword|tool_present|explicit_only>]
  include:                    # 用户原话，别润色
    - "<真实会说的话 1>"
  exclude:                    # 默认至少 3 条；bias=avoid_false_negative 时至少 2 条
    - "<长得像但不该触发的请求>"
  file_extensions: []         # mode 含 file_type 时必填，写 pdf/docx（不带点）
  synonyms: []                # bias=avoid_false_negative 时至少 5 条
  lang: <zh|en|both>
  bias: <avoid_false_positive|avoid_false_negative>

boundaries:
  dont:                       # 明确不做的三件事
    - <...>
  input: <最小输入；缺什么就停下来问>
  output:
    spec: <格式、命名、必填字段、语言；能否改原文件>
    path_rule: <输出路径规则；留空则用"用户指定；缺省为输入同目录、另存新文件名加处理后缀">
    writes_files: true        # 是否写盘；true 且 write 留空 = 用户指定路径或按输出位置推导的默认路径
  permissions:                # 全部默认 false
    read: []
    write: []                 # 留空 = 用户指定路径或按输出位置推导的默认路径
    network: false
    paid_api: false
    git_push: false
  failure: <retry_n|degrade|stop_and_report>
  privacy: <有/无不能外传的数据；有则禁止联网与上传>

deps:
  tools:                      # 外部工具：CLI / API / MCP / DB
    - name: <命令或接口>
      check_cmd: <检测命令，如 `foo --version`；留空则由工具名推导>
      out: <该工具产出什么；留空写"执行结果">
      network: false          # 是否联网
      paid: false             # 是否产生费用
  refs:                       # 参考资料：必须给来源，引擎只从来源提炼
    - file: <references/xxx.md>
      source: <本地路径 / 粘贴正文；不支持 URL>
      when: <什么情况下读它>
      title: <索引里的标题；留空取文件名 slug（去扩展名、小写连字符）>
      max_words: 10000        # 去空白字符数上限，超出触发拆分
  scripts:                    # 反复手写的代码
    - name: <scripts/xxx.py>
      args: <入参>
      out: <输出去向>
      idempotent: true
      lang: python            # python | bash | node
      author: agent           # agent（生成骨架）| user（只生成契约占位）
      when: <何时运行；留空写"按工作流调用">
  assets:                     # 产出物用的素材（直接引用）
    - file: <assets/xxx>
      source: <本地路径 / 粘贴正文；无则生成占位>
      purpose: <用途；留空写"按输出规范使用">
  templates:                  # 可复用产出模板（供复制后修改）
    - file: <templates/xxx>
      source: <本地路径 / 粘贴正文；无则生成占位>
      when: <什么情况下用它；留空写"按需复制使用">
  env: <OS、运行时版本、依赖；缺依赖时自装还是报错>
  secrets: []                 # 环境变量名；绝不写入 skill 本体

platforms:
  list: [<dsh|claude-code|generic|prompt>]   # prompt = 只出 prompt.md，不生成 skill
  strategy: single_source_plus_adapter # 不复制多份正文
  fields: [<allowed-tools|argument-hint|version|license|metadata|user-invocable>]
  install: <user|project>
  package: <dir|skill-zip|both>
  pure_prompt: false          # true 时只出 prompt.md，不生成 skill 包

dist:
  github: <none|private|public>
  repo: <owner/name>
  license: <MIT|Apache-2.0|private>
  contents: [<skill|readme|examples|ci>]
  release: <true|false>
  scan: true                  # true|false；false 只允许私有仓库（K-18）

notes:                        # 用户补充：坑、偏好、禁忌、历史事故
  - <...>
```

## 回读清单（Step 8 逐条念）

- [ ] 一句话能力与用户原话一致
- [ ] 正例 ≥3、负例 ≥3（负向 bias ≥2）
- [ ] 若勾了 file_type / 负向 bias，扩展名与同义词已填
- [ ] 成功判据可验证（不是"效果好"）
- [ ] 权限逐项确认过，没有默认开启的写/删/发布/付费
- [ ] 每份 reference 都写了来源（source）与"何时读"
- [ ] 平台勾选与字段在 [host-matrix.md](references/host-matrix.md) 里有对应行
- [ ] 若选"纯 prompt"，确认 `platforms.pure_prompt=true` 且不上传 GitHub
- [ ] GitHub 选项与敏感信息扫描结论明确
- [ ] 无未决项，或未决项已标 `[默认]`

## 变更记录

| 日期 | 改了什么 | 触发原因（哪组/哪次复测） |
|---|---|---|
| | | |
