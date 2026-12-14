# Tests

One script, [validate.py](validate.py), checks the whole folder. It only reads. It needs `python3` and either PyYAML (`pip install pyyaml`) or `ruby` (its built-in YAML is used when PyYAML is missing). Run it from this folder's parent:

```bash
python3 tests/validate.py              # check everything
python3 tests/validate.py --self-test  # prove each rule catches its bad fixture
python3 tests/validate.py --strict     # warnings fail too
```

It exits 0 when there are no errors. Warnings do not fail the run unless `--strict` is given.

## What it checks

| Code | Rule |
| --- | --- |
| E0 | The file parses as YAML, and has no duplicate keys (duplicate keys are caught only with PyYAML) |
| E1 | The top level is exactly `apiVersion`, `kind`, `metadata`, `spec` |
| E2 | `metadata.name` equals the file name without `.yaml` |
| E3 | Every label value is a quoted string with no `/` or `:`, and fits the label rules |
| E4 | `spec` is an object |
| E5 | `apiVersion` is `neighbours.sky/v1` |
| E6 | `id` and `postId` values are quoted strings |
| E7 | `kind` is PascalCase |
| E8 | An `XPosts` file's `neighbours/date` matches its name |
| E9 | A parent's request lists name files that exist |
| S0 to S3 | A `schema.md` is found, and it documents the kind (S1), every label (S2) and every top-level `spec` field (S3) |
| S4 | Every field inside a list entry (for example `accounts[].name`, `routines[].cron`) is documented in the schema as `...[].field` or in backticks |
| M0 to M9 | `bot.yaml` and `routines.yaml` match the tree: paths exist, skill names match, kinds are documented, the four fixed feature names and the hard rules are present, routine prompts name their skill; the Home menu is exactly the 5 buttons and the 6-button More… card and its follow-up cards (last one Back to Main Menu) and every button opens a listed skill (M9); every bundled script in `bot.yaml` `functions[].scripts` exists, compiles and is named in its skill (M8) |
| K1 | Every `SKILL.md` has a name equal to its folder, and a description |
| L1 | Every relative Markdown link resolves (code blocks and code spans are skipped) |

Warnings: `W-STALE` (wording the latest design replaced, such as "warm cream", "6-button" or "Keep my history"; `CHANGELOG.md` is skipped), `W-STYLE` (tabs, CRLF, no final newline), `W-NAME` (not a DNS-1123 name), `W-TIME` (a time label not `yyyy-mm-dd-hh-mm-ss`, or `neighbours/time` differing from the time in a request's name), `W-DATE` (an unquoted date), `W-PARENT` (a request not listed in its parent).

The schema check looks for a field name in backticks in the nearest `schema.md` above the file. It does not check types.

## Fixtures

- `features/new-neighbours-candidate/test-data/` holds the candidate test runs, with the same shapes as `data/`. The validator checks them like any other file.
- [invalid/](invalid/) holds one deliberately bad file per rule. Each starts with `# expect: <code>`. The normal run skips this folder, and `--self-test` proves each file raises its code.

Add a rule by adding a check in `validate.py` and a bad file in `invalid/`.
