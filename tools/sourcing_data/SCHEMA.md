# Supplier sourcing data schema

## English

These repository-owned files are written by the sourcing-data maintainers and
frame-verification tools. The library generators read both files before emitting
RFC-034 supplier bindings; `tests/library/supplier.rs` independently validates
both files against every checked library package. CI and generators must not
silently repair malformed rows.

### `lcsc_map.json`

The top level contains `schema_version: 1`, `supplier: "lcsc"`, and `rows`.
Every row has:

- `mfr`, `mpn`, `pn`: non-empty manufacturer, manufacturer part number, and
  LCSC part number strings. Together they identify one purchasing identity.
- `rule`: `exact`, `alias`, or `manual`.
- `category`: `basic`, `preferred`, or `extended`. The partdetail page decides
  Basic against Extended; an Extended part is `preferred` when the jlcparts
  candidate list says so, since the page does not show it.
- `snapshot_sha256`: exactly 64 lowercase hexadecimal characters.
- `date`: a real calendar date in `YYYY-MM-DD` form.

A binding's `(mfr, mpn, pn)` must match a row. Across all library packages,
one `(supplier, pn)` must always identify the same `(mfr, mpn)`. Within the
file, an `(mfr, mpn)` names one `pn` and a `pn` names one `(mfr, mpn)`.

Rows reach the file only through `tools/promote_lcsc_map.py RUN_DIR`, which
re-checks a reviewed `lcsc_backfill.py` run against its provenance hashes, the
current reviewed `mfr_aliases.json` and its confirmed pages before merging it.

### `jlc_frames.json`

The top level contains `schema_version: 1` and `rows`. Every row has:

- `id`: a non-empty string unique within this file.
- `package`: the full name of the package that **declares the resolved
  effective footprint**, including any scope. This is not necessarily the
  package containing the part binding: a binding may reference a dependency's
  footprint. The full resolved footprint path determines ownership, so a
  same-named footprint in another package cannot satisfy the row.
- `package_version`: the footprint-declaring package's current version from the
  checked world's `package_versions` table. A row for any other version is
  stale and does not satisfy a binding; a version change in the binding's own
  package alone does not invalidate it.
- `footprint`: the footprint name within that package.
- `supplier` and `pn`: non-empty supplier and supplier part-number strings.
- `mapping`: the binding's required `dx_mm`, `dy_mm`, and `rotate_deg` numeric
  values. Omitted source `at`/`rotate` values mean zero. Rotation is an integer
  in the RFC-034 range `0..360` (0 inclusive, 360 exclusive).
- `measured`: an object with the same three numeric fields, or `null`. It is
  the mapping read on the cited preview, before any footprint alignment. For a
  footprint since moved onto the supplier's frame, `package_version` names the
  moved version and `mapping` is zero while `measured` keeps the earlier
  reading; the cited record explains the move.
- `exception`: a non-empty reason string exactly when `mapping` is non-zero;
  it must be `null` for an all-zero mapping.
- `evidence` and `evidence_ref`: exactly one must be non-null. `evidence` has
  `method` (`preview` or `product_page`), a real `YYYY-MM-DD` `date`, a
  `record` path to an existing file inside the repository, and optionally a
  non-empty `note` on how the reading was made; it has no other field.
  `evidence_ref` has
  `row`, `reason` (`same_supplier_footprint` or `same_preview_board`), and a
  non-empty `note`. The referenced row must exist and carry its own evidence;
  chained references are invalid.
- `sampled` (W3 inference; `docs/library-supplier-w3-sampling.md`) and
  `carried` are optional fields; across `evidence`, `evidence_ref`, `sampled`
  and `carried` exactly one is non-null. `carried` is `{row, rule, record,
  note}`: a row carried to a new land by the RFC-035 carry-over rule (a)
  (`tools/sourcing/carry_rule.py`, rule `rfc035-carry-a`, decided on #149).
  `row` names its source row, which must exist, not itself be carried, and
  carry its own evidence; the two rows share `package`, `supplier`, `pn` and
  `mapping`. `record` is `tools/sourcing_data/carry_rule.json`, which must list
  the source row as `carried` from its own footprint onto exactly this row's
  footprint; the rule writes it only when the new land keeps pad order, pad
  axis and origin (read from both `footprints.cohdl` files) and every recorded
  reading holds under the offset limit re-derived from the new pad spacing.
  `note` states the old land, the new land, the invariants and that limit. A
  sampled source on passive 0.2.12 is checked against its W3 land hashes as
  they are in the pinned 0.2.12 tree, the land it was measured on.

Each LCSC binding needs a frame row exactly matching `(package,
package_version, footprint, supplier, pn)` and its mapping. Validation covers
all rows, including rows not currently selected by a binding.

A preview record may keep rows in the same format in its own
`jlc_previews/*/frames.json`. Those are archived evidence, not bindings: no
generator or check reads them, and none of them may also be in
`jlc_frames.json`. Moving one in for a published package version would
rewrite that version's sources, so it waits for a new version.

## 中文

这两个文件由 sourcing 数据维护者和封装验证工具写入；库生成器读取它们以
生成 RFC-034 supplier 绑定，`tests/library/supplier.rs` 则对全部已检查库包
独立复验。CI 与生成器不得静默修复格式错误的行。

`lcsc_map.json` 顶层为 `schema_version: 1`、`supplier: "lcsc"` 和 `rows`。
每行必须有非空的 `mfr`、`mpn`、`pn`；`rule` 为 `exact`、`alias`、`manual`
之一；`category` 为 `basic`、`preferred`、`extended` 之一（Basic 还是 Extended
由零件页决定；页面不显示 Preferred，Extended 零件在 jlcparts 候选表中为 Preferred
时记为 `preferred`）；
`snapshot_sha256` 为 64 位小写十六进制；`date` 为真实的 `YYYY-MM-DD` 日期。
绑定的 `(mfr, mpn, pn)` 必须匹配一行，且全库同一 `(supplier, pn)` 只能对应
一个 `(mfr, mpn)`。文件内一个 `(mfr, mpn)` 只对应一个 `pn`，一个 `pn` 也只对应
一个 `(mfr, mpn)`。行只能经 `tools/promote_lcsc_map.py RUN_DIR` 写入：它按来源
哈希、当前已审核的 `mfr_aliases.json` 和已确认零件页重新核对一次经过复核的
`lcsc_backfill.py` 运行结果，然后才合并。

`jlc_frames.json` 顶层为 `schema_version: 1` 和 `rows`。每行包含全文件唯一
的非空 `id`、声明解析后 effective footprint 的完整 `package`（含 scope，
不是绑定所在包；另一个包的同名封装不能匹配）、已检查世界
`package_versions` 中该封装所属包的当前版本 `package_version`、包内
`footprint`、非空 `supplier` 与 `pn`。仅绑定所在包自身升版不会使行失效。
`mapping` 的 `dx_mm`、`dy_mm`、
`rotate_deg` 均为数值，分别对应绑定的 `at` 和 `rotate`（未写即零）；角度
为 RFC-034 的 `0..360` 整数。`measured` 为同结构对象或 `null`，是在所引预览上读到的映射，即封装对齐之前的值。封装之后已移到供应商坐标系时，`package_version` 写移动后的版本、`mapping` 为零，`measured` 保留先前读数，由所引记录说明这次移动。非零映射
必须有非空 `exception` 理由，零映射的 `exception` 必须为 `null`。

`evidence` 与 `evidence_ref` 恰好一个非空。前者含 `method`
（`preview`/`product_page`）、真实日期和仓库内现存文件路径 `record`，可选非空
`note` 说明读数方式，不得有其他字段；后者
含目标 `row`、枚举 `reason`（`same_supplier_footprint`/
`same_preview_board`）及非空 `note`。目标行必须存在且自带证据，禁止链式
引用。每个 LCSC 绑定必须精确匹配当前包版本的 `(package, package_version,
footprint, supplier, pn)` 及映射；所有行（包括未使用行）都接受格式与证据
检查。

`sampled` 与 `carried` 为可选字段；`evidence`、`evidence_ref`、`sampled`、
`carried` 四者恰好一个非空。`carried` 为 `{row, rule, record, note}`：按 RFC-035
继承规则 (a)（`tools/sourcing/carry_rule.py`，规则 `rfc035-carry-a`，#149 决定）
继承到新焊盘的行。`row` 指向源行，源行必须存在、本身不是继承行且自带证据，两行的
`package`、`supplier`、`pn` 与 `mapping` 相同。`record` 为
`tools/sourcing_data/carry_rule.json`，其中须记录该源行从其自身封装被继承到本行的
封装；规则只在新焊盘保持焊盘顺序、焊盘轴向与原点（从两个 `footprints.cohdl` 读出），
且所有已记录读数在按新焊盘间距重新推导的偏移限值内时才写入。`note` 写明旧焊盘、
新焊盘、不变量与该限值。passive 0.2.12 上的抽样源行，其 W3 焊盘哈希按固定的 0.2.12
树（即测量时的焊盘）核对。

预览记录目录可在自己的 `jlc_previews/*/frames.json` 中以相同格式保留行。
这些是存档证据，不是绑定：没有生成器或检查读取它们，也不得同时出现在
`jlc_frames.json` 中。为已发布的包版本移入会改写该版本的源文件，所以须等新版本。
