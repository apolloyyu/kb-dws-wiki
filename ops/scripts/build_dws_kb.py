#!/usr/bin/env python3
"""确定性重建 kb-dws-wiki 的镜像层与实体索引(零 LLM,对齐 kb-dingtalk-open-platform 范式)。

用法: build_dws_kb.py <dws源码目录> [--repo <wiki仓库根,默认脚本上两级>]

产出(全部机器生成,内容通路无 LLM):
  docs/                镜像层(逐字):command-index.md、CHANGELOG.md、products/**(来自
                       skills/multi/*/references/**/*.md,上游人写的产品线使用文档)、
                       skills/<产品>.md(skills/multi/*/SKILL.md)、upstream/*.md(仓库 docs/ 白名单设计文档)、
                       external/<库>/<slug>.md(其他知识库原文,如开放平台 dws 更新日志)
  graph/commands.jsonl 主命令树:命令+描述+适用场景(来自 command-index)+flags(源码静态提取,带 文件:行号)
  graph/shortcuts.jsonl +xxx 短命令:声明式 Flag 结构直接解析(带 文件:行号)
  cards/cmd/*.md       主命令与 shortcut 的确定性答案卡(full/partial 自判)
  cards/index.jsonl    命令 key → 卡片路径/完整度
  meta/documents.jsonl docs/+notes/ 逐篇索引
  meta/BUILD_REPORT.md 对账报告(命令数/归属率/卡片覆盖率/未归属清单)

lint(不过即退出非零):
  - commands.jsonl 条数 == command-index + CLIPath + cobra 树去重后的并集
  - shortcuts.jsonl 条数 == 源码 `Command: "+..."` 声明数
  - 卡片数 == commands + shortcuts、总数 >=900、full 完整率 >=70%
行为语义(notes/)不归本脚本管——那层走 LLM 生成+候选审阅(dws_regen.py --deepen)。


【bin 工具数据契约】bin/dwsdoc(含 ctx)依赖本构建器产物的以下字段,改动前先同步 bin 并跑冒烟:
  graph/commands.jsonl: cmd/usage/usage_verified/example/flags_verified/desc/when/defs[{file,line}]/flags[{name,short,type,required,hidden,help,line,file?}](file 仅跨文件 helper 的 flag 才有)
  graph/shortcuts.jsonl: product/cmd/desc/file/line/flags[{name,type,desc}]
  meta/documents.jsonl: path/layer/headings
冒烟由 ECS det_build 在 push 前执行(dwsdoc cmd chat + dwsdoc ctx chat)。"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))


def rel(p, base):
    return os.path.relpath(p, base)


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def git_head(src):
    r = subprocess.run(["git", "-C", src, "rev-parse", "--short", "HEAD"],
                       capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


# ---------- 镜像层 ----------

def frontmatter(source_path, commit):
    return ("---\n"
            f"source_path: \"{source_path}\"\n"
            f"source_commit: \"{commit}\"\n"
            "layer: mirror   # 逐字镜像,正文与上游一致,勿手工修改\n"
            "---\n\n")


# 上游人写文档里 notes 会引用的两类原文(notes 的 {{quote:}} 依据必须落在镜像层,
# 否则沙箱只能看到 note 转述,上游改了也无从发现——实录 2026-10-15)。
# 设计文档按白名单镜像:仓库 docs/ 里多数是 RFC/CI/发布/评测报告,和答疑无关,全量镜像会污染 find 排序。
UPSTREAM_DOCS = (
    "architecture.md", "agent-code.md", "auth-exchange.md", "reference.md", "runtime-context.md",
    "connect-daemon-service.md", "event-subprocess-contract.md", "robot-quickstart.md",
    "devapp-agent-install-guide.md", "international-region-guide.zh-CN.md", "upgrading.md",
    "deap-agent-skill-mcp.md", "deap-digital-employee-detail.md", "digital-employee-adapters.md",
    "digital-employee-server-binding.md", "dingtalk-tag-mcp-mapping.md",
)
# 外部来源:其他知识库里的原文(按 slug 定位,不依赖对方路径)。读不到时保留上一版镜像并报警,
# 不删文件——外部库缺失不能让 dws 库丢掉 notes 的依据。
OPEN_PLATFORM_KB = os.environ.get("OPEN_PLATFORM_KB") or os.path.expanduser("~/knowledge-git/kb-dingtalk-open-platform")
EXTERNAL = (("open-platform", "dws-cli-log"),)
# 按分类整节镜像(不逐篇点名):CLI 开通、组织权限管控、渠道开关这类事实只写在开放平台文档站「钉钉 CLI」
# 分类里,dws 源码与上游文档都没有;这几节新增的篇目随开放平台库自动进来。OpenClaw/Agent 案例等
# 第三方集成节不镜像,免得挤占命令题的检索。
EXTERNAL_SECTIONS = (("open-platform", "钉钉 CLI", ("新手入门", "进阶实战", "常见问题")),)


def external_targets(rows, prev):
    """(库, slug) 清单:固定篇 + 分类节。外部库读不到、或该节一篇都选不出(索引字段改名等)时沿用上一版
    已镜像的篇目,不因此丢文件;这些篇由 mirror_external 按「读不到,沿用上一版镜像」告警。"""
    out = list(EXTERNAL)
    for kb, tab, sections in EXTERNAL_SECTIONS:
        sel = [(kb, r["slug"]) for r in rows
               if r.get("tab") == tab and r.get("slug") and (r.get("breadcrumb") or [""])[0] in sections]
        if not sel and os.path.isdir(os.path.join(prev, kb)):
            sel = [(kb, fn[:-3]) for fn in sorted(os.listdir(os.path.join(prev, kb))) if fn.endswith(".md")]
        out += sel
    return list(dict.fromkeys(out))


def mirror_external(docs, prev):
    """docs: 新镜像目录;prev: 上一版 external/ 的备份(读不到外部源时回填)。"""
    out, warns = [], []
    rows = []
    mp = os.path.join(OPEN_PLATFORM_KB, "meta", "documents.jsonl")
    if os.path.exists(mp):
        rows = load_jsonl(mp)
    for kb, slug in external_targets(rows, prev):
        dp_rel = os.path.join("external", kb, slug + ".md")
        dp = os.path.join(docs, dp_rel)
        os.makedirs(os.path.dirname(dp), exist_ok=True)
        d = next((r for r in rows if r.get("slug") == slug), None)
        sp = os.path.join(OPEN_PLATFORM_KB, d["local_path"]) if d else ""
        if d and os.path.exists(sp):
            body = open(sp, encoding="utf-8", errors="replace").read()
            open(dp, "w", encoding="utf-8").write(
                "---\n"
                f"source_kb: \"kb-dingtalk-open-platform\"\n"
                f"source_path: \"{d['local_path']}\"\n"
                f"source_url: \"{d.get('source_url', '')}\"\n"
                f"updated_at: \"{d.get('updated_at', '')}\"\n"
                "layer: mirror   # 外部来源逐字镜像,勿手工修改\n"
                "---\n\n" + body)
            out.append(dp_rel)
        elif os.path.exists(os.path.join(prev, kb, slug + ".md")):
            shutil.copy(os.path.join(prev, kb, slug + ".md"), dp)
            out.append(dp_rel)
            warns.append(f"外部来源 {kb}/{slug} 读不到,沿用上一版镜像")
        else:
            warns.append(f"外部来源 {kb}/{slug} 读不到且无上一版")
    return out, warns


# 跨 skill 均会出现的通用指南文件名,在 dingtalk-misc 下单独加 misc/ 命名空间以免与具体产品根文档混淆。
MULTI_GENERIC_REFS = ("url-patterns.md", "intent-guide.md", "lite-recipes.md", "contracts.md")


def multi_ref_dest(skill, sub_rel):
    """将 skills/multi/<skill>/references/<sub_rel> 映射为 docs/ 下相对路径(POSIX)。
    兼容既有 docs/products/<产品>.md 与 docs/products/<产品>/<子篇>.md 契约,零碰撞。"""
    sub = sub_rel.replace(os.sep, "/")
    if skill == "dingtalk-misc":
        if sub in MULTI_GENERIC_REFS or sub.startswith("recipes/"):
            return f"products/misc/{sub}"
        return f"products/{sub}"
    prod = skill if skill == "dingtalk-tag" else skill.removeprefix("dingtalk-")
    if prod not in ("dingtalk-tag", "event") and (
        sub == f"{prod}.md" or sub.startswith(f"{prod}/") or sub.startswith(f"{prod}-")
    ):
        return f"products/{sub}"
    return f"products/{prod}/{sub}"


def mirror(src, commit):
    docs = os.path.join(REPO, "docs")
    prev = os.path.join(REPO, ".external-prev")
    shutil.rmtree(prev, ignore_errors=True)
    if os.path.isdir(os.path.join(docs, "external")):
        shutil.copytree(os.path.join(docs, "external"), prev)
    shutil.rmtree(docs, ignore_errors=True)
    os.makedirs(docs)
    copied = []
    plan = [("docs/command-index.md", "command-index.md"),
            ("CHANGELOG.md", "CHANGELOG.md")]
    multi = os.path.join(src, "skills", "multi")
    seen_dest = {}
    for name in sorted(os.listdir(multi)) if os.path.isdir(multi) else []:
        if os.path.exists(os.path.join(multi, name, "SKILL.md")):
            plan.append((f"skills/multi/{name}/SKILL.md", f"skills/{name}.md"))
        ref_root = os.path.join(multi, name, "references")
        if os.path.isdir(ref_root):
            for root, dirs, files in os.walk(ref_root):
                dirs.sort()
                for fn in sorted(files):
                    if not fn.endswith(".md"):
                        continue
                    sp = os.path.join(root, fn)
                    dp_rel = multi_ref_dest(name, rel(sp, ref_root))
                    sp_rel = rel(sp, src).replace(os.sep, "/")
                    if dp_rel in seen_dest:
                        raise ValueError(f"mirror dest collision: {dp_rel} ({seen_dest[dp_rel]} vs {sp_rel})")
                    seen_dest[dp_rel] = sp_rel
                    plan.append((sp_rel, dp_rel))
    plan += [(f"docs/{fn}", f"upstream/{fn}") for fn in UPSTREAM_DOCS]
    for sp_rel, dp_rel in plan:
        sp = os.path.join(src, sp_rel)
        if not os.path.exists(sp):
            continue
        dp = os.path.join(docs, dp_rel)
        os.makedirs(os.path.dirname(dp), exist_ok=True)
        body = open(sp, encoding="utf-8", errors="replace").read()
        if dp.endswith(".md"):
            open(dp, "w", encoding="utf-8").write(frontmatter(sp_rel, commit) + body)
        else:
            shutil.copy(sp, dp)
        copied.append(dp_rel)
    ext, warns = mirror_external(docs, prev)
    shutil.rmtree(prev, ignore_errors=True)
    for w in warns:
        print("WARN " + w)
    return copied + ext


# ---------- 主命令树:command-index 表格 ----------

ROW = re.compile(r"^\|\s*`dws ([^`]+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")


def parse_index(src):
    cmds = {}
    for line in open(os.path.join(src, "docs", "command-index.md"), encoding="utf-8"):
        m = ROW.match(line.strip())
        if m and m.group(1).strip() != "…":
            cmds[m.group(1).strip()] = {"desc": m.group(2), "when": m.group(3)}
    return cmds


# ---------- flags 静态提取 ----------

USE = re.compile(r'Use:\s*"([^"]+)"')
FLAG = re.compile(r'\.Flags\(\)\.(String|Bool|Int|Int64|Float64|Duration|StringSlice|StringArray|Count)'
                  r'(Var)?(P)?\s*\(')
HIDDEN = re.compile(r'MarkHidden\("([\w-]+)"\)')
STR = re.compile(r'"((?:[^"\\]|\\.)*)"')


def parse_call_args(text):
    """取调用括号内的字符串字面量(跨行,粗粒度但够用)。"""
    depth, buf = 0, []
    for ch in text:
        if ch == "(":
            depth += 1
            if depth == 1:
                continue
        elif ch == ")":
            depth -= 1
            if depth == 0:
                break
        if depth >= 1:
            buf.append(ch)
    return STR.findall("".join(buf))


def extract_flags(src):
    """变量名追踪归属:cmdVar := &cobra.Command{Use:...} ↔ cmdVar.Flags().Xxx(...)。
    flag 调用挂到同名变量在其之前最近一次的 cobra.Command 赋值上(处理 cmd 复用与命名变量远距注册)。"""
    ASSIGN = re.compile(r'(\w+)\s*:?=\s*(?:\w+\()*&cobra\.Command\{')
    FCALL = re.compile(r'(\w+)\.Flags\(\)\.(String|Bool|Int|Int64|Float64|Duration|StringSlice|StringArray|Count)(Var)?(P)?\s*\(')
    REQ = re.compile(r'(\w+)\.MarkFlagRequired\("([\w-]+)"\)')
    HID = re.compile(r'(\w+)\.Flags\(\)\.MarkHidden\("([\w-]+)"\)')
    defs = []
    root = os.path.join(src, "internal")
    for dirpath, _, files in os.walk(root):
        if os.sep + "shortcut" in dirpath:
            continue
        for fn in files:
            if not fn.endswith(".go") or fn.endswith("_test.go"):
                continue
            path = os.path.join(dirpath, fn)
            text = open(path, encoding="utf-8", errors="replace").read()
            # 变量名 cmd/f 在不同函数反复使用；完整性检测必须限制在所属函数体。
            func_spans = []
            starts = list(re.finditer(r'(?m)^func\b', text))
            for i, fm in enumerate(starts):
                limit = starts[i + 1].start() if i + 1 < len(starts) else len(text)
                brace = text.find("{", fm.start(), limit)
                if brace >= 0:
                    body = _scan_block(text, brace)
                    func_spans.append((fm.start(), brace + len(body) + 2))

            def function_scope(pos):
                for a, z in func_spans:
                    if a <= pos < z:
                        return text[a:z]
                return text

            # 严格的一参数 flag helper 可安全递归展开；带额外行为参数的 helper 不解析。
            helper_defs = {}
            for a, z in func_spans:
                scope = text[a:z]
                hm = re.match(r'func\s+(\w+)\s*\(([^)]*)\)', scope)
                if not hm or not hm.group(1).endswith(("Flag", "Flags")):
                    continue
                pm = re.fullmatch(r'\s*(\w+)\s+\*cobra\.Command\s*', hm.group(2))
                if not pm:
                    continue
                name, param = hm.group(1), pm.group(1)
                call_re = re.compile(
                    r'\b' + re.escape(param)
                    + r'\.Flags\(\)\.(String|Bool|Int|Int64|Float64|Duration|StringSlice|StringArray|Count)(Var)?(P)?\s*\(')
                flags = []
                for cm in call_re.finditer(scope):
                    args = STR.findall(scope[cm.end() - 1:cm.end() + 400].split(")\n")[0])
                    if not args:
                        continue
                    typ, is_p = cm.group(1), cm.group(3)
                    fname = args[0]
                    short = args[1] if is_p and len(args) > 1 and len(args[1]) <= 1 else ""
                    help_ = args[-1] if len(args) >= 2 and args[-1] not in (fname, short) else ""
                    flags.append({"name": fname, "short": short, "type": typ,
                                  "help": help_[:160],
                                  "line": text[:a + cm.start()].count("\n") + 1,
                                  "required": False, "hidden": False})
                for mm in re.finditer(r'\b' + re.escape(param) + r'\.Flags\(\)\.MarkHidden\("([\w-]+)"\)', scope):
                    for f in flags:
                        if f["name"] == mm.group(1):
                            f["hidden"] = True
                for mm in re.finditer(r'\b' + re.escape(param) + r'\.MarkFlagRequired\("([\w-]+)"\)', scope):
                    for f in flags:
                        if f["name"] == mm.group(1):
                            f["required"] = True
                nested = re.findall(r'\b(\w*Flags?)\s*\(\s*' + re.escape(param) + r'\s*\)', scope)
                helper_defs[name] = {"flags": flags, "nested": [x for x in nested if x != name]}

            def resolve_helper(name, stack=()):
                if name in stack or name not in helper_defs:
                    return None
                out_flags = [dict(f) for f in helper_defs[name]["flags"]]
                for child in helper_defs[name]["nested"]:
                    sub = resolve_helper(child, stack + (name,))
                    if sub is None:
                        return None
                    out_flags.extend(sub)
                merged = {}
                for f in out_flags:
                    merged.setdefault(f["name"], f)
                return list(merged.values())

            # 变量赋值点 → Use 叶名
            assigns = {}   # var -> [(pos, def_dict)]
            for m in ASSIGN.finditer(text):
                seg = text[m.end():m.end() + 500]
                um = USE.search(seg)
                if not um:
                    continue
                sm = re.search(r'Short:\s*"((?:[^"\\]|\\.)*)"', seg)
                line = text[:m.start()].count("\n") + 1
                d = {"file": rel(path, src), "line": line, "pos": m.start(), "var": m.group(1),
                     "use": um.group(1).split()[0], "use_raw": um.group(1).strip(),
                     "short_desc": (sm.group(1) if sm else ""), "flags": [],
                     "flags_verified": True}
                assigns.setdefault(m.group(1), []).append((m.start(), d))
                defs.append(d)

            def owner(var, pos):
                cands = [d for p0, d in assigns.get(var, []) if p0 < pos]
                return cands[-1] if cands else None

            for m in FCALL.finditer(text):
                d = owner(m.group(1), m.start())
                if d is None:
                    continue
                typ, is_p = m.group(2), m.group(4)
                args = STR.findall(text[m.end() - 1:m.end() + 400].split(")\n")[0])
                if not args:
                    continue
                name = args[0]
                short = args[1] if is_p and len(args) > 1 and len(args[1]) <= 1 else ""
                help_ = args[-1] if len(args) >= 2 and args[-1] not in (name, short) else ""
                d["flags"].append({"name": name, "short": short, "type": typ,
                                   "help": help_[:160],
                                   "line": text[:m.start()].count("\n") + 1,
                                   "required": False, "hidden": False})
            for m in REQ.finditer(text):
                d = owner(m.group(1), m.start())
                if d:
                    for f in d["flags"]:
                        if f["name"] == m.group(2):
                            f["required"] = True
            for m in HID.finditer(text):
                d = owner(m.group(1), m.start())
                if d:
                    for f in d["flags"]:
                        if f["name"] == m.group(2):
                            f["hidden"] = True
            # helper 注入/PersistentFlags/动态变量名无法由上面的直接调用解析完整；
            # 明确标不完整，让答案卡回落正文，不能把“没抽到”误写成“没有 flag”。
            for entries in assigns.values():
                for _, d in entries:
                    var = re.escape(d["var"])
                    scope = function_scope(d["pos"])
                    helper_names = re.findall(
                        r'(?i)(?:\w+\.)?(\w*Flags?)\s*\(\s*' + var + r'\b', scope)
                    unresolved_helper = False
                    for helper_name in helper_names:
                        extra = resolve_helper(helper_name)
                        if extra is None:
                            unresolved_helper = True
                            continue
                        known = {f["name"] for f in d["flags"]}
                        d["flags"].extend(f for f in extra if f["name"] not in known)
                    persistent = re.search(r'\b' + var + r'\.PersistentFlags\(\)', scope)
                    # 只把 `f := cmd.Flags()` 这类真实别名算未解析；`_ = cmd.Flags().MarkHidden(...)`
                    # 不是别名，不能误伤所有带隐藏 flag 的命令。
                    alias_flags = re.search(r'\b[A-Za-z]\w*\s*:?=\s*' + var + r'\.Flags\(\)', scope)
                    dynamic_name = any(not f.get("name") for f in d["flags"])
                    if unresolved_helper or persistent or alias_flags or dynamic_name:
                        d["flags_verified"] = False
    return defs


# ---------- 声明式 LeafSpec 命令:NewLeafCommand(LeafSpec{Use, Short, Flags: []LeafFlag{...}}) ----------
# 这类命令没有 &cobra.Command 字面量与 cmd.Flags() 调用,extract_flags 抽不到,实体表 flags 为空。
# 实录(2026-10-10):dingtalk-tag connect 的 --allowed-users/--allowed-groups 不在实体表,
# 「群里谁能和数字员工对话」检索不到白名单证据,模型改用 add-bot 拼出错误答案并在群内复读。
LEAF_KIND = {"LeafString": "String", "LeafBool": "Bool", "LeafInt": "Int",
             "LeafStringSlice": "StringSlice", "KindString": "String", "KindBool": "Bool",
             "KindInt": "Int", "KindStringSlice": "StringSlice"}
LEAF_CALL_SKIP = {"append", "make", "len", "string", "int", "bool"}


def _top_fields(block):
    """返回结构体字面量块内第 0 层的 {字段名: (值起点, 值终点)};字符串/注释感知。"""
    fields, depth, j, n = {}, 0, 0, len(block)
    key, start = None, None
    while j < n:
        c = block[j]
        if c == '"':
            j += 1
            while j < n and block[j] != '"':
                j += 2 if block[j] == "\\" else 1
        elif c == "`":
            j += 1
            while j < n and block[j] != "`":
                j += 1
        elif c == "/" and j + 1 < n and block[j + 1] == "/":
            while j < n and block[j] != "\n":
                j += 1
            continue
        elif c in "({[":
            depth += 1
        elif c in ")}]":
            depth -= 1
        elif depth == 0:
            if c == ",":
                if key:
                    fields[key] = (start, j)
                key = None
            elif key is None:
                km = re.match(r'\s*(\w+)\s*:(?!=)', block[j:])
                if km:
                    key, start = km.group(1), j + km.end()
                    j += km.end()
                    continue
        j += 1
    if key:
        fields[key] = (start, n)
    return fields


def _leaf_entry(name, body, line):
    def s(k):
        m = re.search(r'\b' + k + r':\s*"((?:[^"\\]|\\.)*)"', body)
        return m.group(1) if m else ""
    km = re.search(r'\bKind:\s*(?:\w+\.)?(\w+)', body)
    help_ = s("Usage")
    em = re.search(r'\bEnum:\s*\[\]string\{([^}]*)\}', body)
    if em and STR.findall(em.group(1)):
        help_ += f"(可选: {'|'.join(STR.findall(em.group(1)))})"
    if s("EnvVar"):
        help_ += f"; env: {s('EnvVar')}"
    return {"name": name, "short": s("Shorthand"),
            "type": LEAF_KIND.get(km.group(1), km.group(1)) if km else "String",
            "help": help_[:160], "line": line,
            "required": bool(re.search(r'\b(?:Required|MarkRequired):\s*true\b', body)),
            "hidden": bool(re.search(r'\bHidden:\s*true\b', body))}


def extract_leaf_defs(src):
    """LeafSpec 命令 → 与 extract_flags 同构的 def(额外带 clipath 供 attach 精确挂载)。
    Flags 表达式里的同包函数(返回 []LeafFlag)递归展开;出现动态 Name 或展开不了的调用
    就标 flags_verified=False,让卡片回落正文——不把"没抽到"写成"没有"。"""
    defs = []
    root = os.path.join(src, "internal")
    for dirpath, _, files in os.walk(root):
        texts = {}
        for fn in files:
            if fn.endswith(".go") and not fn.endswith("_test.go"):
                texts[fn] = open(os.path.join(dirpath, fn), encoding="utf-8", errors="replace").read()
        if not any("NewLeafCommand(" in t for t in texts.values()):
            continue
        funcs = {}   # 同包返回 []LeafFlag 的函数 → (文件, 全文, 函数体起点, 函数体)
        for fn, text in texts.items():
            for m in re.finditer(r'(?m)^func\s+(\w+)\s*\([^)]*\)\s*\[\]LeafFlag\s*\{', text):
                funcs[m.group(1)] = (fn, text, m.end(), _scan_block(text, m.end() - 1))

        def parse_expr(expr, base, text, fname, stack):
            flags, ok, spans = [], True, []
            for m in re.finditer(r'\{\s*Name:\s*', expr):
                body = _scan_block(expr, m.start())
                spans.append((m.start(), m.start() + len(body) + 2))
                nm = re.match(r'"([\w-]+)"', expr[m.end():])
                if not nm:
                    ok = False   # Name 是变量:动态拼出的 flag 抽不全
                    continue
                f = _leaf_entry(nm.group(1), body, text[:base + m.start()].count("\n") + 1)
                f["file"] = rel(os.path.join(dirpath, fname), src)
                flags.append(f)
            for m in re.finditer(r'\b([A-Za-z_]\w*)\s*\(', expr):
                if any(a <= m.start() < z for a, z in spans) or m.group(1) in LEAF_CALL_SKIP:
                    continue
                name = m.group(1)
                if name in stack or name not in funcs:
                    ok = False
                    continue
                ffile, ftext, fstart, fbody = funcs[name]
                sub, sub_ok = parse_expr(fbody, fstart, ftext, ffile, stack + (name,))
                flags.extend(sub)
                ok = ok and sub_ok
            return flags, ok

        for fn, text in texts.items():
            for m in re.finditer(r'NewLeafCommand\(\s*LeafSpec\{', text):
                bstart = m.end() - 1
                block = _scan_block(text, bstart)
                fields = _top_fields(block)

                def lit(k):
                    if k not in fields:
                        return None
                    return re.match(r'\s*"((?:[^"\\]|\\.)*)"', block[fields[k][0]:fields[k][1]])
                use_m, sm = lit("Use"), lit("Short")
                if not use_m:
                    continue
                cp = re.search(r'CLIPath:\s*"([^"]+)"', block)
                flags, ok = [], True
                if "Flags" in fields:
                    a, z = fields["Flags"]
                    flags, ok = parse_expr(block[a:z], bstart + 1 + a, text, fn, ())
                merged = {}
                here = rel(os.path.join(dirpath, fn), src)
                for f in flags:
                    if f["file"] == here:
                        del f["file"]   # 跨文件 helper 的 flag 才带 file,行号按其所在文件
                    merged.setdefault(f["name"], f)
                defs.append({"file": rel(os.path.join(dirpath, fn), src),
                             "line": text[:m.start()].count("\n") + 1, "pos": m.start(), "var": "",
                             "use": use_m.group(1).split()[0], "use_raw": use_m.group(1).strip(),
                             # Short 暂不并入 desc:desc 进 ctx 的 IDF 检索,补齐 ~80 条描述会改动约 1/6
                             # 真实问句的首卡(2026-10-10 477 题回归),须单独评测后再开;flags 不参与排序,先上。
                             "short_desc": "", "leaf_short": sm.group(1) if sm else "",
                             "flags": list(merged.values()), "flags_verified": ok,
                             "clipath": cp.group(1).strip() if cp else ""})
    return defs


def extract_clipaths(src):
    """源码里的 CLIPath 标注 = 命令全路径权威来源,用于补 command-index 滞后缺漏。"""
    CP = re.compile(r'CLIPath:\s*"([^"]+)"')
    out = {}
    root = os.path.join(src, "internal")
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".go") or fn.endswith("_test.go"):
                continue
            path = os.path.join(dirpath, fn)
            text = open(path, encoding="utf-8", errors="replace").read()
            for m in CP.finditer(text):
                # 源码个别 CLIPath 带尾空格；不 strip 会与 index/cobra 的同名路径并存，
                # 生成 aisearch 与 "aisearch " 两条实体，卡片文件名归一后发生覆盖。
                cp = m.group(1).strip()
                if cp:
                    out.setdefault(cp, {"file": rel(path, src),
                                        "line": text[:m.start()].count("\n") + 1})
    return out


# ---------- 源码 Usage/Example:恢复规范全路径与位置参数 ----------
_TEXT_FIELD_RE = re.compile(r'(?:Example|Long):\s*(?:`([^`]*)`|"((?:[^"\\]|\\.)*)")', re.S)


def extract_usage_paths(src):
    """从每个 Cobra 字面量自己的 Long/Example 中恢复规范路径与完整 Usage。

    这比仅按 leaf 名猜父树可靠:同一个 publish 同时存在于 dev app version 与
    dev mcp tool。Example 明写 `dws dev mcp tool publish`,并且与该字面量的
    Use/Short/源码行天然同源。路径截到本命令 leaf 为止,不会把示例位置参数误当子命令。
    """
    out = {}
    root = os.path.join(src, "internal")
    for dirpath, _, files in os.walk(root):
        if os.sep + "shortcut" in dirpath:
            continue
        for fn in files:
            if not fn.endswith(".go") or fn.endswith("_test.go"):
                continue
            path = os.path.join(dirpath, fn)
            text = open(path, encoding="utf-8", errors="replace").read()
            for m in re.finditer(r'&cobra\.Command\{', text):
                block = _scan_block(text, m.end() - 1)
                um = _FIELD_RE["Use"].search(block)
                if not um:
                    continue
                use_raw = um.group(1).strip()
                leaf = use_raw.split()[0].lower()
                sm = _FIELD_RE["Short"].search(block)
                short = sm.group(1) if sm else ""
                strings = []
                for tm in _TEXT_FIELD_RE.finditer(block):
                    s = tm.group(1)
                    if s is None:
                        try:
                            s = json.loads('"' + tm.group(2) + '"')
                        except ValueError:
                            s = tm.group(2)
                    strings.append(s)
                for s in strings:
                    for dm in re.finditer(r'(?:^|[\n;])\s*(?:\$\s*)?dws\s+([^\n;#]+)', s):
                        toks = []
                        for tok in dm.group(1).strip().split():
                            tok = tok.strip("\\").lower()
                            if not re.fullmatch(r'[+_a-z][+_a-z0-9-]*', tok):
                                break
                            toks.append(tok)
                            if tok == leaf:
                                cp = " ".join(toks)
                                meta = {"file": rel(path, src),
                                        "line": text[:m.start()].count("\n") + 1,
                                        "usage": " ".join(toks[:-1] + [use_raw]),
                                        "example": "dws " + " ".join(dm.group(1).strip().rstrip("\\").split()),
                                        "desc": short}
                                old = out.get(cp)
                                # 同一字面量通常列多条示例；保留第一条（一般是最小规范用法），
                                # 只在旧记录无描述而新记录有描述时替换。
                                if old is None or (not old["desc"] and short):
                                    out[cp] = meta
                                break
    return out


# ---------- cobra 命令树:补 command-index/CLIPath/Usage 都没有的整族命令 ----------
# 上游 docs/command-index.md 只收产品命令,CLI 自身的 auth/profile/config/connect/
# skill/mcp 等整族一条不收(实录:`grep -c "dws auth" command-index.md` = 0)。
# 后果是 KB 里查不到 `auth login`/`auth status`,而这是最高频的登录态问题 ——
# 助理查不到就可能答"不支持"(同类实录 Q238)。故从 cobra 源码把命令树整棵推出来补漏。
_FUNC_RE = re.compile(r'^func\s+(\w+)\s*\([^)]*\)\s*\*cobra\.Command\s*\{', re.M)
_CALL_RE = re.compile(r'\b(\w+)\s*\(')
_FIELD_RE = {k: re.compile(r'(?:^|\n)\s*%s:\s*"((?:[^"\\]|\\.)*)"' % k)
             for k in ("Use", "Short")}


def _scan_block(text, i, op="{", cl="}"):
    """从 text[i]==op 起配平到闭合,跳过 "…"、`…`、// 注释;返回块内文本。
    必须字符串感知:朴素正则会被 `Aliases: []string{"im"}` 里的 } 截断,回溯到
    下一个命令字面量,把 chat 的 Short 抓成 chat chmod 的(v1 实录)。"""
    depth, j, n = 0, i, len(text)
    while j < n:
        c = text[j]
        if c == '"':
            j += 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
        elif c == "`":
            j += 1
            while j < n and text[j] != "`":
                j += 1
        elif c == "/" and j + 1 < n and text[j + 1] == "/":
            while j < n and text[j] != "\n":
                j += 1
        elif c == op:
            depth += 1
        elif c == cl:
            depth -= 1
            if depth == 0:
                return text[i + 1:j]
        j += 1
    return text[i + 1:]


def extract_cobra_tree(src):
    """返回 {命令全路径: (Short, 文件, 行号)};函数体内第一个字面量 = 该函数返回的命令。"""
    nodes = {}
    for dirpath, _, files in os.walk(os.path.join(src, "internal")):
        if os.sep + "shortcut" in dirpath:
            continue
        for fn in files:
            if not fn.endswith(".go") or fn.endswith("_test.go"):
                continue
            path = os.path.join(dirpath, fn)
            text = open(path, encoding="utf-8", errors="replace").read()
            for m in _FUNC_RE.finditer(text):
                body = _scan_block(text, text.index("{", m.end() - 1))
                lit = None
                for lm in re.finditer(r'&cobra\.Command\{', body):
                    blk = _scan_block(body, lm.end() - 1)
                    um = _FIELD_RE["Use"].search(blk)
                    if um:
                        sm = _FIELD_RE["Short"].search(blk)
                        lit = (um.group(1).split()[0], sm.group(1) if sm else "", um.group(1).strip())
                        break
                if not lit:
                    continue
                kids = []
                for am in re.finditer(r'AddCommand\s*\(', body):
                    kids += _CALL_RE.findall(_scan_block(body, am.end() - 1, "(", ")"))
                nodes[m.group(1)] = {"use": lit[0], "short": lit[1], "use_raw": lit[2],
                                     "kids": kids, "file": rel(path, src),
                                     "line": text[:m.start()].count("\n") + 1}
    referenced = {k for n in nodes.values() for k in n["kids"]}
    paths = {}

    def walk(fn, prefix, seen):
        n = nodes.get(fn)
        if not n or fn in seen:
            return
        path = (prefix + [n["use"]]) if n["use"] != "dws" else []
        if path:
            paths[" ".join(path)] = n
        for k in n["kids"]:
            walk(k, path, seen | {fn})

    for r in (f for f, n in nodes.items() if f not in referenced and n["kids"]):
        walk(r, [], set())
    return paths


def attach(cmds, defs):
    """把源码定义挂到规范全路径；有 source hint 时以同文件+最近行强消歧。

    仅按 leaf 猜会把两个 publish 串线：`dev app version publish` 曾错误挂到
    dev_mcp.go，而真正定义在 devapp.go。Usage/CLIPath 的同源文件行优先级最高。
    """
    by_leaf = {}
    for d in defs:
        by_leaf.setdefault(d["use"], []).append(d)
    out, unresolved = [], []
    for path, meta in sorted(cmds.items()):
        parts = path.split()
        leaf, product = parts[-1], parts[0]
        cand = [] if meta.get("no_attach") else by_leaf.get(leaf, [])
        hint_file, hint_line = meta.get("source_file", ""), meta.get("source_line", 0)
        scored = []
        for d in cand:
            # LeafSpec 自带 CLIPath:只挂到同一全路径,不按叶名猜到别的命令上
            if d.get("clipath") and d["clipath"] != path:
                continue
            score = 5000 if d.get("clipath") == path else 0
            same_file = bool(hint_file and d["file"] == hint_file)
            if hint_file:
                score += 1000 if same_file else -1000
            f = d["file"].lower().replace("-", "").replace("_", "")
            if product.replace("-", "") in f:
                score += 2
            if len(parts) >= 2 and parts[-2].replace("-", "") in f:
                score += 1
            distance = abs(d["line"] - hint_line) if same_file and hint_line else 10**9
            scored.append((-score, distance, d["file"], d["line"], d))
        scored.sort()
        if scored and (not hint_file or -scored[0][0] >= 1000):
            if hint_file:
                best = [scored[0][-1]]
            else:
                top_score = scored[0][0]
                best = [x[-1] for x in scored if x[0] == top_score][:3]
        else:
            best = []

        desc = (meta.get("desc") or (best[0].get("short_desc", "") if best else ""))
        defs_out = ([{"file": d["file"], "line": d["line"]} for d in best]
                    or ([{"file": hint_file, "line": hint_line}] if hint_file else []))
        if meta.get("usage"):
            usage, usage_verified = meta["usage"], True
        elif best and best[0].get("use_raw"):
            usage = " ".join(parts[:-1] + [best[0]["use_raw"]])
            usage_verified = True
        else:
            usage, usage_verified = path, False
        row = {"cmd": path, "usage": usage, "usage_verified": usage_verified,
               "example": meta.get("example", ""),
               "flags_verified": bool(best and best[0].get("flags_verified")),
               "product": product, "desc": desc, "when": meta.get("when", ""),
               "defs": defs_out, "flags": (best[0]["flags"] if best else [])}
        if not defs_out:
            unresolved.append(path)
        out.append(row)
    return out, unresolved


# ---------- shortcuts ----------

SC_CMD = re.compile(r'Command:\s*"(\+[\w-]+)"')
SC_FLAG = re.compile(r'\{\s*Name:\s*"([\w-]+)"\s*,\s*Type:\s*shortcut\.Flag(\w+)'
                     r'(?:\s*,\s*Desc:\s*"((?:[^"\\]|\\.)*)")?')
SC_DESC = re.compile(r'(?:Short|Summary|Desc(?:ription)?):\s*"((?:[^"\\]|\\.)*)"')


def shortcut_identity(text, spec):
    """Resolve declared service, never infer the CLI namespace from its folder."""
    fields = _top_fields(spec)
    def literal(name):
        a, z = fields.get(name, (0, 0))
        expr = spec[a:z].strip()
        match = re.fullmatch(r'"([^"\n]+)"', expr)
        if match:
            return match[1]
        if re.fullmatch(r'\w+', expr):
            constant = re.search(r'(?m)^\s*(?:const\s+)?' + re.escape(expr)
                                 + r'\s*(?:string\s*)?=\s*"([^"\n]+)"', text)
            if constant:
                return constant[1]
        return ''
    a, z = fields.get('Command', (0, 0))
    command_match = re.fullmatch(r'\s*"([^"\n]+)"\s*', spec[a:z])
    command = command_match[1] if command_match else ''
    service = literal('Service')
    if not command.startswith('+'):
        return None
    if not service:
        raise ValueError('Unresolved shortcut Service: ' + command)
    declared = service + ' ' + command
    for match in re.finditer(r'\b(?:PrimaryCLIPath|CLIPath):\s*"([^"\n]+)"', spec):
        if match[1].strip() != declared:
            raise ValueError('Shortcut identity mismatch: ' + declared + ' / ' + match[1])
    return service, command


def extract_shortcuts(src):
    out = []
    root = os.path.join(src, "internal", "shortcut")
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".go") or fn.endswith("_test.go"):
                continue
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8", errors="replace") as stream:
                text = stream.read()
            for match in re.finditer(r'shortcut\.Shortcut\{', text):
                spec = _scan_block(text, match.end() - 1)
                identity = shortcut_identity(text, spec)
                if identity is None:
                    continue
                service, command = identity
                fields = _top_fields(spec)
                a, z = fields.get('Flags', (0, 0))
                flags = [{"name": f[0], "type": f[1], "desc": (f[2] or "")[:120]}
                         for f in SC_FLAG.findall(spec[a:z])]
                a, z = fields.get('Description', (0, 0))
                desc = re.match(r'\s*"((?:[^"\\]|\\.)*)"', spec[a:z])
                out.append({"cmd": command, "product": service,
                            "desc": (desc[1] if desc else "")[:160],
                            "flags": flags, "file": rel(path, src),
                            "line": text[:match.end()].count("\n") + spec[:fields["Command"][0]].count("\n") + 1})
    return out


# ---------- meta ----------

def headings(path):
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
        if lines and lines[0] == "---" and "---" in lines[1:]:   # frontmatter 的 contract/triggers 不是标题
            lines = lines[lines.index("---", 1) + 1:]
        return [l.lstrip("# ").strip() for l in lines if l.startswith("#")][:12]
    except OSError:
        return []


def build_documents_jsonl():
    rows = []
    for layer in ("docs", "notes"):
        base = os.path.join(REPO, layer)
        if not os.path.isdir(base):
            continue
        for dirpath, _, files in os.walk(base):
            for fn in sorted(files):
                if not fn.endswith(".md"):
                    continue
                p = os.path.join(dirpath, fn)
                rows.append({"doc_id": os.path.splitext(fn)[0],
                             "path": rel(p, REPO), "layer": layer,
                             "headings": headings(p)})
    with open(os.path.join(REPO, "meta", "documents.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(rows)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = os.path.abspath(sys.argv[1])
    commit = git_head(src)
    print(f"== build_dws_kb: 源码 {src} @ {commit}")

    copied = mirror(src, commit)
    print(f"镜像层 {len(copied)} 个文件")

    cmds = parse_index(src)
    n_index = len(cmds)
    for cp, hint in extract_clipaths(src).items():
        if "+" in cp:      # shortcut 路径归 shortcuts.jsonl,不重复计
            continue
        meta = cmds.setdefault(cp, {"desc": "", "when": "(source-only: CLIPath,以源码为准)"})
        meta.setdefault("source_file", hint["file"])
        meta.setdefault("source_line", hint["line"])
    n_clipath = len(cmds) - n_index

    usage_paths = extract_usage_paths(src)
    before_usage = len(cmds)
    for cp, hint in usage_paths.items():
        if "+" in cp:
            continue
        meta = cmds.setdefault(cp, {"desc": hint["desc"],
                                    "when": "(source-only: Cobra Usage/Example,以源码为准)"})
        if not meta.get("desc") and hint["desc"]:
            meta["desc"] = hint["desc"]
        # Usage 与命令字面量同源且带精确行,比生成式 CLIPath 的远端 metadata 更适合挂 flags。
        meta.update({"source_file": hint["file"], "source_line": hint["line"],
                     "usage": hint["usage"], "example": hint.get("example", "")})
    n_usage = len(cmds) - before_usage

    # 规范叶路径必然证明其全部父分组存在；先补父路径，但不猜描述/源码，不允许它标 full。
    canonical = dict(cmds)
    before_parents = len(cmds)
    for cp in list(canonical):
        parts = cp.split()
        for i in range(1, len(parts)):
            parent = " ".join(parts[:i])
            cmds.setdefault(parent, {"desc": "", "when": "(derived parent:由规范子命令路径证明)",
                                     "usage": parent, "no_attach": True})
    n_parents = len(cmds) - before_parents

    # 简化 Cobra 树只用于补无 Example 的 utility 叶(如 auth reset)。它可能因方法父级/
    # 局部分组丢失产生假短路径，采用三道通用约束:
    # ①同源附近已有 Usage 规范路径且不同 → 丢弃;
    # ②同首尾存在更长规范路径(oa attachment vs oa approval attachment) → 丢弃;
    # ③只有父路径已被同源规范子路径验证后，才递归接纳其孩子。
    source_paths = {}
    for p, meta in canonical.items():
        if meta.get("source_file"):
            source_paths.setdefault(meta["source_file"], set()).add(p)
    usage_near = list(usage_paths.items())
    verified_tree = set(canonical)
    before_cobra = len(cmds)
    for cp, node in sorted(extract_cobra_tree(src).items(), key=lambda x: len(x[0].split())):
        if "+" in cp:
            continue
        near = [p for p, h in usage_near
                if h["file"] == node["file"] and abs(h["line"] - node["line"]) <= 3]
        if near and cp not in near:
            continue
        parts = cp.split()
        longer_same_ends = any(
            p != cp and len(p.split()) > len(parts)
            and p.split()[0] == parts[0] and p.split()[-1] == parts[-1]
            for p in cmds)
        if longer_same_ends:
            continue
        parent = " ".join(parts[:-1])
        same_source_prefix = any(
            p == cp or p.startswith(cp + " ") for p in source_paths.get(node["file"], set()))
        existing = cmds.get(cp)
        allowed = same_source_prefix or (bool(parent) and parent in verified_tree)
        if not allowed:
            continue
        usage = " ".join(parts[:-1] + [node.get("use_raw") or node["use"]])
        data = {"desc": node["short"], "when": "(source-only: 由可达 cobra 命令树推出,以源码为准)",
                "source_file": node["file"], "source_line": node["line"], "usage": usage}
        if existing and existing.get("no_attach"):
            existing.clear()
            existing.update(data)
        elif not existing:
            cmds[cp] = data
        verified_tree.add(cp)
    n_cobra = len(cmds) - before_cobra
    defs = extract_flags(src) + extract_leaf_defs(src)
    rows, unresolved = attach(cmds, defs)
    print(f"命令: index {n_index} + CLIPath {n_clipath} + Usage {n_usage} + "
          f"父分组 {n_parents} + cobra 叶 {n_cobra}")
    shortcuts = extract_shortcuts(src)

    # lint
    sc_grep = int(subprocess.run(
        ["bash", "-c",
         f"grep -ro 'Command:\\s*\"+' {src}/internal/shortcut --include='*.go' "
         f"| grep -v _test.go | wc -l"],
        capture_output=True, text=True).stdout.strip() or 0)
    errs = []
    if len(rows) != len(cmds):
        errs.append(f"commands 条数不符 {len(rows)} != {len(cmds)}")
    if abs(len(shortcuts) - sc_grep) > 0:
        errs.append(f"shortcuts 条数不符 解析{len(shortcuts)} != grep{sc_grep}")
    if errs:
        print("LINT FAIL:", "; ".join(errs))
        return 1

    os.makedirs(os.path.join(REPO, "graph"), exist_ok=True)
    with open(os.path.join(REPO, "graph", "commands.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(REPO, "graph", "shortcuts.jsonl"), "w", encoding="utf-8") as f:
        for r in shortcuts:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # 图谱落盘后立即生成答案卡；build_cards 自带原子替换与三道地板，失败则本构建失败，
    # 不允许每日流水线把半套/低覆盖率卡片 push 出去。
    card_script = os.path.join(HERE, "build_cards.py")
    card_run = subprocess.run([sys.executable, card_script, "--repo", REPO],
                              capture_output=True, text=True)
    if card_run.returncode:
        print(card_run.stdout + card_run.stderr, end="")
        return 1
    print(card_run.stdout.strip())
    card_index = load_jsonl(os.path.join(REPO, "cards", "index.jsonl"))
    card_full = sum(r.get("completeness") == "full" for r in card_index)

    os.makedirs(os.path.join(REPO, "meta"), exist_ok=True)
    ndocs = build_documents_jsonl()

    # notes 依据核对:quote 查镜像原文、code/absent 查源码。失效只记录+告警,不让构建失败——
    # 一处上游改动不能卡住整库的每日更新;ctx 读这份结果在对应条目输出 ⚠ 警告。
    sys.path.insert(0, os.path.join(REPO, "bin"))
    import notes_refs
    checks = notes_refs.check_all(REPO, src)
    with open(os.path.join(REPO, "meta", "notes-check.jsonl"), "w", encoding="utf-8") as f:
        for r in checks:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    stale = [r for r in checks if not r["ok"]]
    for r in stale:
        print(f"NOTES_STALE {r['note']} {r['kind']}: {r['detail']}")
    print(f"notes 依据核对: {len(checks)} 处,失效 {len(stale)} 处")
    # graph/cards/meta 全部落盘后跑 ctx 契约回归；候选排序、复杂问法回退或证据边界
    # 任一漂移都必须让每日确定性构建失败，不能只靠单独手工执行测试发现。
    ctx_test = subprocess.run([sys.executable, os.path.join(HERE, "test_dwsdoc_ctx.py")],
                              capture_output=True, text=True, cwd=REPO)
    if ctx_test.returncode:
        print(ctx_test.stdout + ctx_test.stderr, end="")
        return 1
    print(ctx_test.stdout.strip() or "dwsdoc ctx contract: OK")

    flagged = sum(1 for r in rows if r["flags"])
    report = (f"# 构建对账\n\n"
              f"- 源码 commit:{commit}\n- 镜像文件:{len(copied)}\n"
              f"- 主命令:{len(rows)}(带 flags:{flagged},归属未定:{len(unresolved)})\n"
              f"- shortcuts:{len(shortcuts)}\n"
              f"- 答案卡:{len(card_index)}(full:{card_full},"
              f"{card_full/len(card_index):.1%};partial:{len(card_index)-card_full})\n"
              f"- 文档索引:{ndocs} 篇\n\n"
              "## 归属未定(退回源码 grep,不影响存在性判断)\n"
              + "\n".join(f"- {u}" for u in unresolved) + "\n")
    open(os.path.join(REPO, "meta", "BUILD_REPORT.md"), "w", encoding="utf-8").write(report)

    mfp = os.path.join(REPO, "meta", "MANIFEST.json")
    try:
        mf = json.load(open(mfp))
    except (OSError, ValueError):
        mf = {}
    mf.update({"build_time": time.strftime("%FT%T+08:00"), "source_commit": commit,
               "layers": {"docs": "mirror", "graph": "extracted", "cards": "deterministic",
                          "notes": "generated+reviewed"},
               "commands": len(rows), "shortcuts": len(shortcuts), "pages": ndocs,
               "cards": len(card_index), "cards_full": card_full})
    json.dump(mf, open(mfp, "w"), ensure_ascii=False, indent=2)
    print(f"OK: 命令 {len(rows)}(flags {flagged}) · shortcuts {len(shortcuts)} · "
          f"cards {len(card_index)}(full {card_full/len(card_index):.1%}) · "
          f"未归属 {len(unresolved)} · 文档 {ndocs}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
