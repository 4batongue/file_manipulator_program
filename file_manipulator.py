#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Manipulator
----------------
サブコマンドでファイル操作を提供するユーティリティ。
- reverse inputpath outputpath
- copy inputpath outputpath
- duplicate-contents inputpath n
- replace-string inputpath needle newstring
"""

from __future__ import annotations
import argparse
import sys
from pathlib import Path
import shutil
import os

ENCODING = "utf-8"

# ---------- 共通ユーティリティ ----------

def err(msg: str, code: int = 2) -> "NoReturn":  # type: ignore[name-defined]
    print(f"[ERROR] {msg}", file=sys.stderr)
    sys.exit(code)

def ensure_readable_file(p: Path) -> None:
    if not p.exists():
        err(f"ファイルが存在しません: {p}")
    if p.is_dir():
        err(f"ファイルではなくディレクトリです: {p}")
    if not p.is_file():
        err(f"通常ファイルではありません: {p}")

def ensure_writable_destination(dst: Path) -> None:
    parent = dst.parent
    if not parent.exists():
        err(f"出力先ディレクトリが存在しません: {parent}")
    if parent.is_file():
        err(f"出力先の親がファイルです: {parent}")
    if not os.access(str(parent), os.W_OK):
        err(f"出力先ディレクトリに書き込みできません: {parent}")

# ---------- 操作実装 ----------

def reverse(inputpath: Path, outputpath: Path) -> None:
    """inputpath の内容を逆にして outputpath に保存"""
    ensure_readable_file(inputpath)
    if inputpath.resolve() == outputpath.resolve():
        err("入力と出力のパスが同一です。別の出力先を指定してください。")
    ensure_writable_destination(outputpath)
    try:
        text = inputpath.read_text(encoding=ENCODING)
    except UnicodeDecodeError:
        err(f"テキストとして読み込めませんでした（{ENCODING}）。: {inputpath}")
    rev = text[::-1]
    outputpath.write_text(rev, encoding=ENCODING)

def copy(inputpath: Path, outputpath: Path) -> None:
    """inputpath を outputpath にコピー"""
    ensure_readable_file(inputpath)
    if inputpath.resolve() == outputpath.resolve():
        err("入力と出力のパスが同一です。コピーできません。")
    ensure_writable_destination(outputpath)
    shutil.copyfile(str(inputpath), str(outputpath))

def duplicate_contents(inputpath: Path, n: int) -> None:
    """inputpath の内容を読み込み、元の内容に n 回ぶん追記"""
    ensure_readable_file(inputpath)
    if n <= 0:
        err("n は 1 以上の整数で指定してください。")
    try:
        text = inputpath.read_text(encoding=ENCODING)
    except UnicodeDecodeError:
        err(f"テキストとして読み込めませんでした（{ENCODING}）。: {inputpath}")
    multiplied = text * (n + 1)  # 元の内容 + n回ぶん
    inputpath.write_text(multiplied, encoding=ENCODING)

def replace_string(inputpath: Path, needle: str, newstring: str) -> None:
    """inputpath の内容から needle を newstring に置換"""
    ensure_readable_file(inputpath)
    try:
        text = inputpath.read_text(encoding=ENCODING)
    except UnicodeDecodeError:
        err(f"テキストとして読み込めませんでした（{ENCODING}）。: {inputpath}")
    if needle == "":
        err("needle が空文字です。空文字の一括置換は許可されていません。")
    replaced = text.replace(needle, newstring)
    inputpath.write_text(replaced, encoding=ENCODING)

# ---------- CLI ----------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="File Manipulator")
    sub = p.add_subparsers(dest="command", required=True)

    # reverse
    pr = sub.add_parser("reverse", help="ファイル内容を反転して別ファイルに保存")
    pr.add_argument("inputpath", type=Path)
    pr.add_argument("outputpath", type=Path)
    pr.set_defaults(func=lambda args: reverse(args.inputpath, args.outputpath))

    # copy
    pc = sub.add_parser("copy", help="ファイルをコピー")
    pc.add_argument("inputpath", type=Path)
    pc.add_argument("outputpath", type=Path)
    pc.set_defaults(func=lambda args: copy(args.inputpath, args.outputpath))

    # duplicate-contents
    pd = sub.add_parser("duplicate-contents", help="内容を n 回複製して追記")
    pd.add_argument("inputpath", type=Path)
    pd.add_argument("n", type=int, help="1以上の整数")
    pd.set_defaults(func=lambda args: duplicate_contents(args.inputpath, args.n))

    # replace-string
    prp = sub.add_parser("replace-string", help="文字列を一括置換（同じファイルに上書き）")
    prp.add_argument("inputpath", type=Path)
    prp.add_argument("needle", type=str)
    prp.add_argument("newstring", type=str)
    prp.set_defaults(func=lambda args: replace_string(args.inputpath, args.needle, args.newstring))

    return p

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)  # type: ignore[attr-defined]
        return 0
    except SystemExit as e:
        raise e
    except Exception as e:
        err(f"実行中に予期せぬエラー: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
