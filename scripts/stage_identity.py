#!/usr/bin/env python3
"""从官方未签名 IPA 中提取 MFi 配件身份文件，供 scripts/inject_identity.py 在本机注入。

没有这三个文件，CarWithin 启动后「启动 CarPlay」按钮是灰的（App/AccessoryIdentityStore.swift
里 loadFromBundle 失败会直接禁用按钮），所以自编译包必须带上它们。CI 不再注入身份（公开仓库的产物任何人可下载），
下载 CI 的 IPA 后用 scripts/inject_identity.py 在本机注入。

用法：
  python scripts/stage_identity.py .local/CarWithin-1.0.10-unsigned.ipa
  python scripts/stage_identity.py <ipa> --secrets      # 额外打印 base64（工作流已不再使用）
  python scripts/stage_identity.py <ipa> --out some/dir # 指定输出目录

默认输出到 App/BundledIdentity/（已被 .gitignore 忽略，不会被提交）。
"""
import argparse
import base64
import pathlib
import sys
import zipfile

FILES = ("certificate.p7b", "leaf.cer", "private.x963")
BUNDLE_PREFIX = "Payload/TDSCarKit.app/"


# 旧工作流用过的 Secret 名；现在 CI 不再读取，仅保留 --secrets 输出。
SECRET_NAMES = {
    "certificate.p7b": "IDENTITY_P7B_B64",
    "leaf.cer": "IDENTITY_LEAF_B64",
    "private.x963": "IDENTITY_KEY_B64",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("ipa", help="官方未签名 IPA 路径")
    parser.add_argument("--out", default="App/BundledIdentity", help="输出目录")
    parser.add_argument("--secrets", action="store_true", help="打印 base64，供填 GitHub Secrets")
    args = parser.parse_args()

    ipa = pathlib.Path(args.ipa)
    if not ipa.is_file():
        print(f"找不到 IPA：{ipa}", file=sys.stderr)
        return 1

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(ipa) as z:
        names = set(z.namelist())
        missing = [f for f in FILES if BUNDLE_PREFIX + f not in names]
        if missing:
            print("IPA 里缺少身份文件：" + ", ".join(missing), file=sys.stderr)
            return 2
        for name in FILES:
            data = z.read(BUNDLE_PREFIX + name)
            (out / name).write_bytes(data)
            print(f"已写入 {out / name}（{len(data)} 字节）")

    if args.secrets:
        print("\n=== 复制到 GitHub Secrets（Settings → Secrets and variables → Actions）===")
        for name in FILES:
            secret = SECRET_NAMES[name]
            encoded = base64.b64encode((out / name).read_bytes()).decode()
            print(f"\n{secret}=\n{encoded}")
        print("\n注意：工作流已不再读取这些 Secret，身份请用 scripts/inject_identity.py 在本机注入。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
