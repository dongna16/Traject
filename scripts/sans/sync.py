"""Traject(Sans) 경로 범위 동기화: 비공개 파이프라인의 릴리스 스테이징 트리를 저장소에 반영합니다(전체 미러 대체).

  python scripts/sans/sync.py --source-dir <릴리스 스테이징 트리> [--repo <저장소 루트>] [--dry-run] [--json <보고서>]

규칙
- 갱신 대상은 traject_common.SANS_SYNC_PATHS뿐입니다(fonts/, web/, docs/images/, docs/features.md, docs/usage.md,
  package.json, LICENSE, CHANGELOG.md). 디렉터리 경로 안에서만 추가, 교체, 삭제를 허용하고, 입력에 없는 경로는 건드리지 않습니다.
- mono/, .github/, scripts/, tests/, README.md, README.en.md, .gitignore와 그 밖의 모든 경로는 읽기만 하고 절대 삭제하거나 바꾸지 않습니다.
- 반영 뒤 git diff --name-only와 추적되지 않는 새 파일 목록이 모두 허용 경로 안에 있는지, 보호 경로의 SHA-256이 그대로인지
  확인합니다. 하나라도 어긋나면 exit 1입니다(이때는 git checkout으로 되돌린 뒤 원인을 확인합니다).
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sans_lib as S  # noqa: E402

C = S.C


def outside_scope_files(repo: Path) -> list[str]:
    out = []
    for p in repo.rglob("*"):
        rel = p.relative_to(repo).as_posix()
        if rel.startswith(".git/") or rel == ".git":
            continue
        if p.is_file() and not C.in_paths(rel, C.SANS_SYNC_PATHS):
            out.append(rel)
    return sorted(out)


def plan(source: Path, repo: Path) -> dict:
    ops = {"add": [], "replace": [], "delete": [], "unchanged": 0}
    for sp in C.SANS_SYNC_PATHS:
        if sp.endswith("/"):
            if not (source / sp).is_dir():
                continue          # 입력에 없는 디렉터리는 그대로 둔다(삭제 금지)
            src = set(C.list_files(source, [sp]))
            dst = set(C.list_files(repo, [sp]))
            for r in sorted(src):
                if r not in dst:
                    ops["add"].append(r)
                elif C.sha256_file(source / r) != C.sha256_file(repo / r):
                    ops["replace"].append(r)
                else:
                    ops["unchanged"] += 1
            ops["delete"] += sorted(dst - src)
        else:
            if not (source / sp).is_file():
                continue          # 입력에 없는 단일 파일(예: CHANGELOG.md)은 그대로 둔다
            if not (repo / sp).is_file():
                ops["add"].append(sp)
            elif C.sha256_file(source / sp) != C.sha256_file(repo / sp):
                ops["replace"].append(sp)
            else:
                ops["unchanged"] += 1
    for k in ("add", "replace", "delete"):
        for r in ops[k]:
            if not C.in_paths(r, C.SANS_SYNC_PATHS) or C.in_paths(r, C.PROTECTED_SHARED):
                raise C.FailClosed(f"동기화 계획이 허용 경로를 벗어났습니다: {k} {r}")
    return ops


def changed_paths(repo: Path) -> list[str]:
    tracked = C.git("diff", "--name-only", "HEAD", cwd=repo).splitlines()
    untracked = C.git("ls-files", "--others", "--exclude-standard", cwd=repo).splitlines()
    return sorted({x for x in tracked + untracked if x})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-dir", required=True)
    ap.add_argument("--repo", default=str(C.REPO))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    source = S.require_inputs(Path(a.source_dir).resolve())
    if source == repo or repo in source.parents:
        raise C.FailClosed("입력 트리가 저장소 안에 있습니다")
    before_dirty = changed_paths(repo)
    if before_dirty and not a.dry_run:
        raise C.FailClosed(f"작업 트리가 깨끗하지 않습니다(먼저 커밋하거나 되돌리기): {before_dirty[:10]}")
    protected_before = C.hash_tree(repo, outside_scope_files(repo))
    ops = plan(source, repo)
    rep = {"source": str(source), "repo": str(repo), "dry_run": a.dry_run,
           "plan": {k: v for k, v in ops.items()}, "protected_files": len(protected_before)}
    if not a.dry_run:
        for r in ops["delete"]:
            (repo / r).unlink()
        for r in ops["add"] + ops["replace"]:
            dst = repo / r
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / r, dst)
        # 비게 된 디렉터리 정리(허용 경로 안에서만)
        for sp in C.SANS_SYNC_PATHS:
            if sp.endswith("/") and (repo / sp).is_dir():
                for d in sorted((repo / sp).rglob("*"), key=lambda p: -len(p.parts)):
                    if d.is_dir() and not any(d.iterdir()):
                        d.rmdir()
    protected_after = C.hash_tree(repo, [r for r in protected_before if (repo / r).is_file()])
    lost = sorted(set(protected_before) - set(protected_after))
    changed = sorted(r for r in protected_before if r in protected_after and protected_before[r] != protected_after[r])
    diff = changed_paths(repo)
    out_of_scope = [r for r in diff if not C.in_paths(r, C.SANS_SYNC_PATHS)]
    rep["after"] = {"git_changed": diff, "out_of_scope": out_of_scope, "protected_deleted": lost, "protected_changed": changed}
    rep["ok"] = not (out_of_scope or lost or changed)
    if a.json:
        C.dump_json(Path(a.json), rep)
    print(f"추가 {len(ops['add'])}, 교체 {len(ops['replace'])}, 삭제 {len(ops['delete'])}, 그대로 {ops['unchanged']}"
          f"{' (dry-run)' if a.dry_run else ''}; 보호 파일 {len(protected_before)}개 중 삭제 {len(lost)}, 변경 {len(changed)}, 경계 밖 변경 {len(out_of_scope)}")
    if not rep["ok"]:
        raise C.FailClosed("경로 범위 동기화 경계 위반")


if __name__ == "__main__":
    main()
