# reconcile-kit

A declaration without a reconciler will drift. This kit is the smallest
useful application of that law: markdown registries as desired state, a
content-blind script reporting the drift, and a human deciding what to do.

**中文说明在下半部分。**

## The law this kit applies

Any hand-maintained declaration — a registry of research folders, an index of
rules, a "current state" section — decays the same way: people (and agents)
change the world and forget to change the declaration. Trying harder does not
fix it. What fixes it is pairing every declaration with a **reconciler**: a
dumb script that compares declared state against actual state on a recurring
pulse, *reports* the difference, and changes nothing.

This is observed, not theorized. In the personal system this kit was
extracted from, every declaration that had a reconciler stayed accurate for
months, and every declaration that lacked one drifted — including a rules
index that silently under-counted its own rules until a reconciler was
attached and caught it on the first run. Details and the sibling reconcilers
are in [patterns/reconciler-law.md](patterns/reconciler-law.md).

## What's here

**[tools/registry_reconcile.py](tools/registry_reconcile.py)** — stdlib-only.
Point it at a directory with a markdown registry (an `INDEX.md` whose table
rows name subdirectory slugs) and it reports three drift classes:

| class | meaning |
|---|---|
| `UNREGISTERED` | directory on disk, no row in the registry |
| `GHOST` | row in the registry, no directory on disk |
| `INCOMPLETE` | registered and present, but missing required marker files — a half-done item hiding as done |

Report-only; exit codes 0 (no drift) / 1 (drift) / 2 (bad arguments) /
3 (registry or I/O error) for CI. Slug extraction, required markers and
ignore globs are all flags, so it fits any "registry + folders" layout,
not just the bundled example. Name comparison is case-sensitive.

Try it:

```
python tools/registry_reconcile.py --root examples/research --require report.md
```

Expected: one of each drift class — `delta-experiment/` unregistered,
`gamma-archive` ghost, `beta-notes/` missing its `report.md`.

## Design positions

1. **Content-blind on purpose.** The reconciler compares names and file
   presence, never meaning. That keeps it trivially correct — and it is why
   the *judgment* (register it? archive it? finish it?) must stay human.
2. **Report, never repair.** A script that "fixes" the registry just moves
   the drift into the fix. Deletion and registration are decisions.
3. **INCOMPLETE is the class that pays rent.** Unregistered and ghost are
   obvious once you look; the half-done item with a plan and no report is the
   one that quietly poisons a registry's credibility.

Related: [agent-memory-governance](https://github.com/SYMlp/agent-memory-governance)
ships a sibling reconciler for working-memory density (same law, different
declaration); [claude-hooks-kit](https://github.com/SYMlp/claude-hooks-kit)
is the injection side of the same system.

---

# 中文说明

**一句话**：**没挂对账器的声明一定漂移。** 手工维护的登记表（调研目录索引、规则清单、"当前状态"段）都是同一种死法——世界变了、声明没跟上，而且靠自律治不好。治法是给每条声明配一个**对账器**：内容盲的笨脚本，按节律比对"声明的 vs 实际的"，只报告、不修改，修不修由人拍板。

这是实测结论不是理论：在本套件的来源系统里，挂了对账器的声明数月不漂，没挂的全漂了——包括一张规则索引，少登记了两条规则自己毫无察觉，挂上对账器首跑就被抓出来。

**registry_reconcile.py**（纯标准库）：指向一个带 markdown 登记表的目录，报三类 drift——**未登记**（目录在、表里没有）/ **幽灵**（表里有、目录没了）/ **半成品**（登记了、目录在，但缺必要产出文件，比如有 plan.md 没 report.md——最阴险的一类，看着像做完了）。slug 提取规则、必要文件、忽略目录全部可配，不绑死示例的目录形状。退出码 0（无漂移）/ 1（有漂移）/ 2（参数错误）/ 3（登记表或 I/O 错误），可进 CI；名字比对区分大小写。

**三条立场**：① 故意内容盲——只比名字和文件存在性，所以永远不会错判语义，也所以判断必须留给人；② 只报告不修复——会"自动修"的对账器只是把漂移搬进修复动作里；③ 半成品是最值钱的一类——前两类一眼可见，"有计划没报告"的假完成才是登记表公信力的慢性毒药。

MIT License.
