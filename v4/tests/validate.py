#!/usr/bin/env python3
"""Validate the X Neighbours v4 tree.

Checks every YAML resource against the conventions and the schema.md next to it,
the manifest and routines against the tree, and every relative Markdown link.

    python3 tests/validate.py              validate the tree this script sits in
    python3 tests/validate.py --self-test  prove each rule catches its bad fixture
    python3 tests/validate.py --strict     warnings fail the run too

Needs python3 and either PyYAML or ruby (stdlib psych) to parse YAML. Read-only.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

API_VERSION = "neighbours.sky/v1"
TOP_KEYS = ["apiVersion", "kind", "metadata", "spec"]
LABEL_VALUE = re.compile(r"^([A-Za-z0-9]([-A-Za-z0-9_.]*[A-Za-z0-9])?)?$")
LABEL_NAME = re.compile(r"^[A-Za-z0-9]([-A-Za-z0-9_.]*[A-Za-z0-9])?$")
DNS_LABEL = re.compile(r"^[a-z0-9]([-a-z0-9.]*[a-z0-9])?$")
TIME_FMT = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}$")
DAY_FMT = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_LABELS = ["neighbours/time", "neighbours/start-time", "neighbours/period-start", "neighbours/period-end"]
SKIP_DIRS = {"__pycache__", "node_modules"}
SKIP_RELATIVE = {os.path.join("tests", "invalid")}


class DateValue(str):
    """A YAML date or timestamp that was written without quotes."""


# ---------------------------------------------------------------- YAML loading

try:
    import yaml  # PyYAML

    class _Loader(yaml.SafeLoader):
        pass

    def _mapping(loader, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = loader.construct_object(key_node, deep=True)
            if key in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, "duplicate key %r" % (key,), key_node.start_mark)
            seen.add(key)
        return yaml.SafeLoader.construct_mapping(loader, node, deep)

    _Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)
    HAVE_PYYAML = True
except ImportError:  # pragma: no cover
    HAVE_PYYAML = False

RUBY = (
    "require 'yaml'; require 'json'; require 'date'\n"
    "def conv(o)\n"
    "  case o\n"
    "  when Hash then o.each_with_object({}) { |(k, v), h| h[k.to_s] = conv(v) }\n"
    "  when Array then o.map { |x| conv(x) }\n"
    "  when Date, Time then { '__date__' => o.to_s }\n"
    "  when Symbol then o.to_s\n"
    "  else o end\n"
    "end\n"
    "begin\n"
    "  d = YAML.safe_load(File.read(ARGV[0]), permitted_classes: [Date, Time, Symbol], aliases: true)\n"
    "  puts JSON.generate(conv(d))\n"
    "rescue Exception => e\n"
    "  STDERR.puts e.message; exit 1\n"
    "end\n"
)


def _revive(obj):
    if isinstance(obj, dict):
        if list(obj) == ["__date__"]:
            return DateValue(obj["__date__"])
        return dict((k, _revive(v)) for k, v in obj.items())
    if isinstance(obj, list):
        return [_revive(v) for v in obj]
    return obj


def load_yaml(path):
    """Return (data, error). Uses PyYAML, or ruby when PyYAML is missing."""
    if HAVE_PYYAML and not os.environ.get("XN_FORCE_RUBY"):
        try:
            with open(path, encoding="utf-8") as fh:
                data = yaml.load(fh, Loader=_Loader)
        except Exception as exc:  # noqa: BLE001
            return None, str(exc).replace("\n", " ")
        return _mark_dates(data), None
    try:
        out = subprocess.run(["ruby", "-e", RUBY, path], capture_output=True, text=True)
    except OSError:
        return None, "neither PyYAML nor ruby is available"
    if out.returncode != 0:
        return None, out.stderr.strip().replace("\n", " ")
    return _revive(json.loads(out.stdout)), None


def _mark_dates(obj):
    if isinstance(obj, (datetime.date, datetime.datetime)):
        return DateValue(obj.isoformat())
    if isinstance(obj, dict):
        return dict((k, _mark_dates(v)) for k, v in obj.items())
    if isinstance(obj, list):
        return [_mark_dates(v) for v in obj]
    return obj


# --------------------------------------------------------------------- results

class Report(object):
    def __init__(self):
        self.items = []  # (level, code, path, message)

    def error(self, code, path, msg):
        self.items.append(("ERROR", code, path, msg))

    def warn(self, code, path, msg):
        self.items.append(("WARN", code, path, msg))

    def count(self, level):
        return sum(1 for i in self.items if i[0] == level)

    def codes(self):
        return set(i[1] for i in self.items if i[0] == "ERROR")


# ------------------------------------------------------------------ file walks

def walk(root, exts):
    found = []
    for base, dirs, files in os.walk(root):
        rel = os.path.relpath(base, root)
        dirs[:] = sorted(d for d in dirs
                         if not d.startswith(".") and d not in SKIP_DIRS
                         and os.path.normpath(os.path.join(rel, d)) not in SKIP_RELATIVE)
        for name in sorted(files):
            if name.startswith(".") or name.startswith("._"):
                continue
            if name.endswith(exts):
                found.append(os.path.join(base, name))
    return found


def nearest_schema(path, root):
    folder = os.path.dirname(path)
    root = os.path.abspath(root)
    while True:
        cand = os.path.join(folder, "schema.md")
        if os.path.isfile(cand):
            return cand
        if os.path.abspath(folder) == root or os.path.dirname(folder) == folder:
            return None
        folder = os.path.dirname(folder)


def documented(text, word):
    """True when `word` appears in backticks (optionally followed by . [ ) in the text."""
    return re.search("`" + re.escape(word) + r"(?=[`\[\.\]])", text) is not None


# ------------------------------------------------------------------- YAML rules

def check_yaml(path, root, rep, schema_cache, index):
    rel = os.path.relpath(path, root)
    raw = open(path, "rb").read()
    text = raw.decode("utf-8", "replace")
    if b"\r" in raw:
        rep.warn("W-STYLE", rel, "CRLF line endings; use LF")
    if b"\t" in raw:
        rep.warn("W-STYLE", rel, "tab character; indent with 2 spaces")
    if raw and not raw.endswith(b"\n"):
        rep.warn("W-STYLE", rel, "file does not end with a newline")

    data, err = load_yaml(path)
    if err:
        rep.error("E0", rel, "cannot parse YAML: " + err)
        return
    if not isinstance(data, dict):
        rep.error("E1", rel, "top level is not a mapping")
        return

    # E1: only apiVersion, kind, metadata, spec
    extra = [k for k in data if k not in TOP_KEYS]
    missing = [k for k in TOP_KEYS if k not in data]
    if extra:
        rep.error("E1", rel, "extra top-level key(s): %s" % ", ".join(str(k) for k in extra))
    if missing:
        rep.error("E1", rel, "missing top-level key(s): %s" % ", ".join(missing))

    if data.get("apiVersion") != API_VERSION:
        rep.error("E5", rel, "apiVersion is %r, expected %r" % (data.get("apiVersion"), API_VERSION))

    meta = data.get("metadata")
    kind = data.get("kind")
    if not isinstance(kind, str) or not re.match(r"^[A-Z][A-Za-z0-9]*$", str(kind)):
        rep.error("E7", rel, "kind must be a PascalCase string, got %r" % (kind,))

    # E2: metadata.name equals the file name
    stem = os.path.splitext(os.path.basename(path))[0]
    if not isinstance(meta, dict):
        rep.error("E2", rel, "metadata is not a mapping")
        meta = {}
    else:
        name = meta.get("name")
        if name != stem:
            rep.error("E2", rel, "metadata.name %r does not equal the file name %r" % (name, stem))
        elif not DNS_LABEL.match(stem) or len(stem) > 253:
            rep.warn("W-NAME", rel, "name %r is not a DNS-1123 name" % stem)

    # E3: labels
    labels = meta.get("labels", {}) if isinstance(meta, dict) else {}
    if labels is None:
        labels = {}
    if not isinstance(labels, dict):
        rep.error("E3", rel, "metadata.labels is not a mapping")
        labels = {}
    for key, val in labels.items():
        prefix, _, lname = str(key).rpartition("/")
        if not LABEL_NAME.match(lname) or len(lname) > 63:
            rep.error("E3", rel, "label key %r is not valid" % key)
        if not isinstance(val, str) or isinstance(val, DateValue):
            rep.error("E3", rel, "label %s value %r is not a quoted string" % (key, val))
            continue
        if "/" in val or ":" in val:
            rep.error("E3", rel, "label %s value %r contains / or :" % (key, val))
        elif not LABEL_VALUE.match(val) or len(val) > 63:
            rep.error("E3", rel, "label %s value %r breaks the label value rules" % (key, val))
    for key in TIME_LABELS:
        if key in labels and isinstance(labels[key], str) and not TIME_FMT.match(labels[key]):
            rep.warn("W-TIME", rel, "label %s is %r, expected yyyy-mm-dd-hh-mm-ss" % (key, labels[key]))

    # E4: spec is an object
    spec = data.get("spec")
    if not isinstance(spec, dict):
        rep.error("E4", rel, "spec is not an object (mapping)")
        spec = {}

    # E6 / W-DATE: ids are strings; dates are quoted
    _walk_values(spec, rel, rep, "spec")

    # request files: time label equals the time in the name
    m = re.search(r"-(\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})$", stem)
    if m and "neighbours/time" in labels and labels["neighbours/time"] != m.group(1):
        rep.warn("W-TIME", rel, "label neighbours/time %r differs from the time in the file name" % labels["neighbours/time"])
    if isinstance(kind, str) and kind == "XPosts":
        day = labels.get("neighbours/date")
        if day != stem.replace("x-posts-", ""):
            rep.error("E8", rel, "label neighbours/date %r does not match the file name" % day)

    # S1-S3: documented in the nearest schema.md
    schema_path = nearest_schema(path, root)
    if schema_path is None:
        rep.error("S0", rel, "no schema.md found next to or above this file")
    else:
        if schema_path not in schema_cache:
            schema_cache[schema_path] = open(schema_path, encoding="utf-8").read()
        stext = schema_cache[schema_path]
        srel = os.path.relpath(schema_path, root)
        if isinstance(kind, str) and not re.search(r"\b" + re.escape(kind) + r"\b", stext):
            rep.error("S1", rel, "kind %s is not documented in %s" % (kind, srel))
        for key in labels:
            if not documented(stext, key):
                rep.error("S2", rel, "label %s is not documented in %s" % (key, srel))
        for key in spec:
            if not documented(stext, str(key)):
                rep.error("S3", rel, "spec field %s is not documented in %s" % (key, srel))
        # S4: fields inside list entries (accounts[].name, routines[].cron, ...)
        for key in sorted(nested_list_keys(spec)):
            if ("[]." + key) not in stext and not documented(stext, key):
                rep.error("S4", rel, "list entry field %s is not documented in %s (as `...[].%s`)" % (key, srel, key))

    index.append((path, data))


def nested_list_keys(obj, inside_list=False):
    """Keys of the mappings that sit inside lists anywhere under spec."""
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            if inside_list:
                keys.add(str(k))
            keys |= nested_list_keys(v, inside_list)
    elif isinstance(obj, list):
        for v in obj:
            keys |= nested_list_keys(v, True)
    return keys


def _walk_values(obj, rel, rep, where):
    if isinstance(obj, dict):
        for k, v in obj.items():
            here = "%s.%s" % (where, k)
            if k in ("id", "postId") and not (isinstance(v, str) and not isinstance(v, DateValue)):
                rep.error("E6", rel, "%s is %r; ids must be quoted strings" % (here, v))
            elif isinstance(v, DateValue):
                rep.warn("W-DATE", rel, "%s is an unquoted date; quote it" % here)
            else:
                _walk_values(v, rel, rep, here)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, DateValue):
                rep.warn("W-DATE", rel, "%s[%d] is an unquoted date; quote it" % (where, i))
            else:
                _walk_values(v, rel, rep, "%s[%d]" % (where, i))


# ---------------------------------------------------- parents and their requests

def check_parents(index, root, rep):
    by_dir = {}
    for path, data in index:
        by_dir.setdefault(os.path.dirname(path), []).append((path, data))
    for folder, items in by_dir.items():
        names = set(os.path.splitext(os.path.basename(p))[0] for p, _ in items)
        listed = set()
        has_parent = False
        for path, data in items:
            spec = data.get("spec") if isinstance(data, dict) else None
            if not isinstance(spec, dict) or not str(data.get("kind", "")).startswith("XNeighbours"):
                continue
            for key, val in spec.items():
                if not (key.endswith("Requests") and isinstance(val, list)):
                    continue
                has_parent = True
                for entry in val:
                    ref = entry.get("name") if isinstance(entry, dict) else entry
                    listed.add(ref)
                    if ref not in names:
                        rep.error("E9", os.path.relpath(path, root),
                                  "spec.%s lists %r, but there is no such file in this folder" % (key, ref))
                    if isinstance(entry, dict):
                        for ck in entry.get("checklist", []):
                            if ck not in names and ck not in listed:
                                rep.error("E9", os.path.relpath(path, root),
                                          "checklist names %r, but there is no such file in this folder" % ck)
        if has_parent:
            for path, data in items:
                kind = str(data.get("kind", ""))
                stem = os.path.splitext(os.path.basename(path))[0]
                if kind.endswith("Request") and stem not in listed:
                    rep.warn("W-PARENT", os.path.relpath(path, root), "request is not listed in the parent")


# ------------------------------------------------------- manifest and routines

def check_manifest(root, index, rep):
    manifest = None
    routines = None
    for path, data in index:
        if os.path.abspath(path) == os.path.abspath(os.path.join(root, "bot.yaml")):
            manifest = data
        if os.path.abspath(path) == os.path.abspath(os.path.join(root, "routines.yaml")):
            routines = data
    if manifest is None:
        rep.error("M0", "bot.yaml", "the bot manifest bot.yaml is missing or did not parse")
        return
    spec = manifest.get("spec") or {}

    def exists(rel, what):
        if not rel or not os.path.exists(os.path.join(root, rel)):
            rep.error("M1", "bot.yaml", "%s path %r does not exist" % (what, rel))
            return False
        return True

    for key in ("entryPoint", "migration"):
        block = spec.get(key) or {}
        if exists(block.get("path"), key):
            _check_skill_name(root, block["path"], block.get("skill"), rep)
    exists((spec.get("settings") or {}).get("path"), "settings")
    exists((spec.get("routines") or {}).get("path"), "routines")
    exists((spec.get("tests") or {}).get("path"), "tests")

    skills = set()
    kinds_declared = set()
    blocks = [spec.get("core") or {}] + list(spec.get("functions") or [])
    for block in blocks:
        label = block.get("name", "?")
        if not exists(block.get("folder"), label + " folder"):
            continue
        exists(block.get("schema"), label + " schema")
        if block.get("dataFlow"):
            exists(block.get("dataFlow"), label + " dataFlow")
        if exists(block.get("skillPath"), label + " skillPath"):
            _check_skill_name(root, block["skillPath"], block.get("skill"), rep)
        skills.add(block.get("skill"))
        schema = os.path.join(root, block.get("schema", ""))
        stext = open(schema, encoding="utf-8").read() if os.path.isfile(schema) else ""
        for kind in block.get("kinds") or []:
            kinds_declared.add(kind)
            if not re.search(r"\b" + re.escape(kind) + r"\b", stext):
                rep.error("M2", "bot.yaml", "kind %s of %s is not documented in %s" % (kind, label, block.get("schema")))

    for path, data in index:
        kind = data.get("kind")
        if kind not in kinds_declared and kind not in ("XNeighboursBot", "XNeighboursRoutines"):
            rep.error("M3", os.path.relpath(path, root), "kind %s is not listed in bot.yaml" % kind)

    check_home_menu(spec, skills, rep)
    check_scripts(root, spec, rep)

    names = [f.get("name") for f in spec.get("functions") or []]
    for fixed in ("24h Report", "Portal", "Picture Day", "Honor Roll"):
        if fixed not in names:
            rep.error("M4", "bot.yaml", "fixed feature name %r is missing from functions" % fixed)
    rule_names = [r.get("name") for r in spec.get("rules") or []]
    for need in ("read-only-on-x", "single-writer-core", "fixed-feature-names", "no-official-x-logo"):
        if need not in rule_names:
            rep.error("M5", "bot.yaml", "hard rule %r is missing" % need)
    if "X" not in [c.get("name") for c in spec.get("connectors") or []]:
        rep.error("M6", "bot.yaml", "the X connector is not listed")

    if routines is None:
        rep.error("M0", "routines.yaml", "routines.yaml is missing or did not parse")
        return
    for r in (routines.get("spec") or {}).get("routines") or []:
        if r.get("skill") not in skills:
            rep.error("M7", "routines.yaml", "routine %s names skill %r, which bot.yaml does not list" % (r.get("name"), r.get("skill")))
        if not os.path.isdir(os.path.join(root, r.get("writes", "-"))):
            rep.error("M7", "routines.yaml", "routine %s writes %r, which is not a folder" % (r.get("name"), r.get("writes")))
        if r.get("skill") and r["skill"] not in r.get("prompt", ""):
            rep.error("M7", "routines.yaml", "routine %s: the prompt does not name the skill %s" % (r.get("name"), r.get("skill")))
        if len(str(r.get("cron", "")).split()) != 5:
            rep.error("M7", "routines.yaml", "routine %s: cron %r is not five fields" % (r.get("name"), r.get("cron")))


HOME_BUTTONS = ["24h Report", "Portal", "Picture Day", "Find Following", "More…"]
MORE_BUTTONS = ["Good Neighbours", "Follower Audit", "Ghost Neighbours", "Shout-outs", "Setup & Feedback", "Back to Main Menu"]
MORE_CHOICES = {"shout-outs": ["Honor Roll", "Special Badge", "Back to Main Menu"], "setup-feedback": ["Refresh Setup", "Feedback", "Back to Main Menu"]}


def check_home_menu(spec, skills, rep):
    """The 5-button Home menu and the 6-button More… card (with its follow-up cards) must match the design and open real skills."""
    menu = ((spec.get("home") or {}).get("menu")) or {}
    main = [str(b.get("label", "")).split(" — ")[0].strip() for b in menu.get("buttons") or []]
    more = [str(b.get("label", "")).split(" — ")[0].strip() for b in (menu.get("more") or {}).get("buttons") or []]
    if main != HOME_BUTTONS:
        rep.error("M9", "bot.yaml", "Home menu buttons are %r, expected %r" % (main, HOME_BUTTONS))
    if more != MORE_BUTTONS:
        rep.error("M9", "bot.yaml", "More… buttons are %r, expected %r" % (more, MORE_BUTTONS))
    more_buttons = (menu.get("more") or {}).get("buttons") or []
    if len(more_buttons) > 6:
        rep.error("M9", "bot.yaml", "the More… card has %d buttons; a choice card holds at most 6" % len(more_buttons))
    follow = []
    for b in more_buttons:
        if b.get("opens") in MORE_CHOICES:
            ch = b.get("choices") or []
            names = [str(c.get("label", "")).split(" — ")[0].strip() for c in ch]
            if names != MORE_CHOICES[b["opens"]]:
                rep.error("M9", "bot.yaml", "follow-up card %r has %r, expected %r" % (b.get("opens"), names, MORE_CHOICES[b["opens"]]))
            if len(ch) > 6:
                rep.error("M9", "bot.yaml", "follow-up card %r has more than 6 options" % b.get("opens"))
            follow += ch
    for b in list(menu.get("buttons") or []) + more_buttons + follow:
        target = b.get("opens")
        if target not in skills and target not in ("home", "more", "shout-outs", "setup-feedback"):
            rep.error("M9", "bot.yaml", "button %r opens %r, which is not a skill in bot.yaml" % (b.get("label"), target))
    last = ((menu.get("more") or {}).get("buttons") or [{}])[-1]
    if last.get("opens") != "home":
        rep.error("M9", "bot.yaml", "the last More… button must open home (Back to Main Menu)")


def check_scripts(root, spec, rep):
    """Bundled scripts listed in bot.yaml exist, compile, and are named in their skill."""
    for block in spec.get("functions") or []:
        for rel in block.get("scripts") or []:
            full = os.path.join(root, rel)
            if not os.path.isfile(full):
                rep.error("M8", "bot.yaml", "script %r of %s does not exist" % (rel, block.get("name")))
                continue
            try:
                compile(open(full, encoding="utf-8").read(), full, "exec")
            except SyntaxError as exc:
                rep.error("M8", rel, "does not compile: %s" % exc)
            skill = os.path.join(root, block.get("skillPath", ""))
            if os.path.isfile(skill) and os.path.basename(rel) not in open(skill, encoding="utf-8").read():
                rep.error("M8", rel, "the skill %s never mentions %s" % (block.get("skillPath"), os.path.basename(rel)))


STALE = [
    "warm cream", "cream canvas", "numbered rank badges", "up to **6", "6 tappable", "6-button", "top fans",
    "Keep my history", "Start fresh", "Welcome Tour", "Welcome tour", "Skill Init gate before",
]
STALE_SKIP = {"CHANGELOG.md"}


def check_stale(root, rep):
    """W-STALE: wording that earlier drafts used and the latest design replaced."""
    for path in walk(root, (".md", ".yaml")):
        rel = os.path.relpath(path, root)
        if os.path.basename(path) in STALE_SKIP or rel.startswith("tests"):
            continue
        text = open(path, encoding="utf-8").read()
        for phrase in STALE:
            if phrase in text:
                rep.warn("W-STALE", rel, "outdated wording %r" % phrase)


def _check_skill_name(root, rel, expect, rep):
    fm = frontmatter(os.path.join(root, rel))
    if fm.get("name") != expect:
        rep.error("M1", "bot.yaml", "%s has name %r, bot.yaml says %r" % (rel, fm.get("name"), expect))


def frontmatter(path):
    out = {}
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return out
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        out[k.strip()] = v.strip().strip('"')
    return out


# ------------------------------------------------------------- skills and links

def check_skills(root, rep):
    for path in walk(root, ("SKILL.md",)):
        rel = os.path.relpath(path, root)
        fm = frontmatter(path)
        if not fm.get("name") or not fm.get("description"):
            rep.error("K1", rel, "SKILL.md needs frontmatter name and description")
        elif fm["name"] != os.path.basename(os.path.dirname(path)):
            rep.error("K1", rel, "frontmatter name %r differs from the folder name" % fm["name"])


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def check_links(root, rep):
    count = 0
    for path in walk(root, (".md",)):
        text = open(path, encoding="utf-8").read()
        text = re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)
        text = re.sub(r"`[^`\n]*`", "", text)
        for target in LINK.findall(text):
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                continue
            count += 1
            clean = target.split("#")[0].split("?")[0]
            if not clean:
                continue
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), clean))):
                rep.error("L1", os.path.relpath(path, root), "link %s does not resolve" % target)
    return count


# ------------------------------------------------------------------------ main

def run(root, links=True):
    rep = Report()
    index = []
    cache = {}
    files = walk(root, (".yaml", ".yml"))
    for path in files:
        check_yaml(path, root, rep, cache, index)
    check_parents(index, root, rep)
    check_manifest(root, index, rep)
    check_skills(root, rep)
    check_stale(root, rep)
    nlinks = check_links(root, rep) if links else 0
    return rep, len(files), nlinks


def self_test(here):
    """Each tests/invalid/<name>.yaml starts with '# expect: <CODE>' and must raise that code."""
    folder = os.path.join(here, "invalid")
    root = os.path.dirname(here)
    bad = 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".yaml"):
            continue
        path = os.path.join(folder, name)
        body = open(path, encoding="utf-8").read()
        expect = re.match(r"# expect: (\S+)", body).group(1)
        if "# needs: pyyaml" in body and not (HAVE_PYYAML and not os.environ.get("XN_FORCE_RUBY")):
            print("skip %-34s needs PyYAML (the ruby parser keeps the last duplicate key)" % name)
            continue
        rep = Report()
        check_yaml(path, root, rep, {}, [])
        ok = expect in rep.codes()
        print("%s %-34s expect %-3s got %s" % ("ok  " if ok else "FAIL", name, expect, ",".join(sorted(rep.codes())) or "-"))
        bad += 0 if ok else 1
    return bad


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(here), help="the bot folder (default: the folder above tests/)")
    ap.add_argument("--no-links", action="store_true", help="skip the Markdown link check")
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    ap.add_argument("--self-test", action="store_true", help="check the rules against tests/invalid")
    args = ap.parse_args()

    if args.self_test:
        failed = self_test(here)
        print("self-test: %s" % ("all rules catch their fixture" if not failed else "%d rule(s) failed" % failed))
        return 1 if failed else 0

    root = os.path.abspath(args.root)
    rep, nfiles, nlinks = run(root, links=not args.no_links)
    for level, code, path, msg in rep.items:
        print("%-5s [%s] %s: %s" % (level, code, path, msg))
    parser = "PyYAML" if HAVE_PYYAML and not os.environ.get("XN_FORCE_RUBY") else "ruby"
    print("checked %d YAML files and %d relative links (parser: %s)" % (nfiles, nlinks, parser))
    print("%d error(s), %d warning(s)" % (rep.count("ERROR"), rep.count("WARN")))
    if rep.count("ERROR") or (args.strict and rep.count("WARN")):
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
