#!/usr/bin/env python3
"""从自己的 GitHub 仓库下载最近一次成功构建的 IPA 产物（Windows / macOS / Linux 通用，无需 gh CLI）。

用法：
  set GITHUB_TOKEN=ghp_xxx
  python scripts/fetch_ipa.py --repo 你的用户名/CarWithin
  python scripts/fetch_ipa.py --repo 你的用户名/CarWithin --kind signed --out D:\\ipa

Token 需要 repo 权限（Actions 产物下载必须带认证）。
"""
import argparse
import io
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request
import zipfile

API = "https://api.github.com"


def request(url: str, token: str, accept: str = "application/vnd.github+json") -> bytes:
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": accept,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "carwithin-fetch-ipa",
    })
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def download_artifact(repo: str, artifact_id: int, token: str) -> bytes:
    """产物下载会 302 到 blob 存储，Authorization 头不能带过去。"""
    url = f"{API}/repos/{repo}/actions/artifacts/{artifact_id}/zip"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "carwithin-fetch-ipa",
    })

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(req, timeout=60) as resp:
            return resp.read()
    except urllib.error.HTTPError as err:
        if err.code not in (301, 302, 303, 307, 308):
            raise
        location = err.headers.get("Location")
        if not location:
            raise
    with urllib.request.urlopen(urllib.request.Request(location), timeout=300) as resp:
        return resp.read()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="owner/repo，例如 zhangsan/CarWithin")
    parser.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""), help="GitHub PAT（默认读 GITHUB_TOKEN）")
    parser.add_argument("--kind", choices=["unsigned", "signed", "any"], default="unsigned")
    parser.add_argument("--workflow", default="build-ipa.yml", help="工作流文件名")
    parser.add_argument("--out", default="dist", help="输出目录")
    args = parser.parse_args()

    if not args.token:
        print("缺少 GitHub Token：--token 或环境变量 GITHUB_TOKEN", file=sys.stderr)
        return 1

    runs_url = f"{API}/repos/{args.repo}/actions/workflows/{args.workflow}/runs?status=success&per_page=1"
    runs = json.loads(request(runs_url, args.token)).get("workflow_runs", [])
    if not runs:
        print("没有找到成功的构建记录", file=sys.stderr)
        return 2
    run = runs[0]
    print(f"最近成功构建：#{run['run_number']} {run['created_at']} {run['html_url']}")

    artifacts = json.loads(request(f"{API}/repos/{args.repo}/actions/runs/{run['id']}/artifacts", args.token)).get("artifacts", [])
    picked = [a for a in artifacts if args.kind == "any" or a["name"].endswith(args.kind)]
    if not picked:
        print(f"该次构建没有 {args.kind} 产物（现有：{[a['name'] for a in artifacts]}）", file=sys.stderr)
        return 3

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for art in picked:
        print(f"下载 {art['name']}（{art['size_in_bytes'] / 1048576:.1f} MB）…")
        blob = download_artifact(args.repo, art["id"], args.token)
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            for name in z.namelist():
                if not name.lower().endswith(".ipa"):
                    continue
                target = out / pathlib.Path(name).name
                target.write_bytes(z.read(name))
                print(f"  已保存 {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
