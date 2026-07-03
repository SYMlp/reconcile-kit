# The reconciler law, and the four reconcilers it grew

> **中文摘要**：对账脚本定律——声明的鲜活度不靠自律，靠有没有挂对账器。同一体系内的最小对照组：调研登记表挂了对账脚本 → 数月零漂移；规则索引没挂 → 漏登 2 条常驻规则无人察觉，挂上对账器首跑即抓。由此长出四个对账器（引用完整性 / 登记表 / 新鲜度 / 工作记忆密度），各自对账一种声明。共同纪律：内容盲、只报告、人拍板。

## The law

**A declaration's freshness is a function of whether it has a reconciler —
not of anyone's discipline.**

The cleanest evidence came from a natural A/B inside one system:

- A research registry paired with a drift-scan script from day one stayed
  accurate across months of activity — zero drift on every run.
- A rules index maintained "carefully by hand" in the same system silently
  missed two always-on rules. Nobody noticed for weeks. A reconciler was
  attached; it caught the gap **on its first run**.

Same maintainer, same period, same care. The only variable was the script.

## The pattern

1. **Declare** desired state in a boring, diffable file (markdown table,
   yaml list) that sits next to the thing it describes.
2. **Reconcile** on a pulse (weekly check, pre-commit, CI) with a
   content-blind script: compare names, counts, file presence, dates — never
   meaning.
3. **Report** the drift classes; **a human resolves them**. The script has no
   write access to either side.

## The four reconcilers this law grew (in the source system)

| declaration | reconciler | drift it catches |
|---|---|---|
| path references inside knowledge files | refs-integrity scan | broken links after moves/renames |
| registry of research/project folders | `registry_reconcile.py` (this kit) | unregistered / ghost / half-done |
| "which projects are alive" manifest | freshness scan over git/mtime signals | active / dim / dormant / dead misclassification, dead stubs |
| working-memory density boundary | metabolism check ([sibling repo](https://github.com/SYMlp/agent-memory-governance)) | focus-section bloat, oversized/stale entries |

Only the registry reconciler ships **in this kit**; the density reconciler
ships generalized in its sibling repo. The other two stay described-only —
they are coupled to their source system's file shapes, and a half-generalized
tool is worse than an honestly described pattern. If your declarations
differ, the pattern ports in an afternoon; the law is the part worth taking.

## Failure modes to avoid

- **The reconciler that fixes.** Auto-repair converts visible drift into
  silent wrong decisions. Keep it read-only.
- **The reconciler nobody runs.** Attach it to an existing pulse (a weekly
  health check, CI) instead of inventing a new ritual to forget.
- **Declaring too much.** Every declared field is future drift surface;
  declare the minimum you actually reconcile. (The source system had to learn
  this too — its own manifest spec says "declarations must be minimal".)
