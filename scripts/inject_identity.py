#!/usr/bin/env python3
"""把 MFi 配件身份注入到 CI 产出的未签名 IPA（只在本机做，不经过 GitHub）。

仓库公开后，Actions 产物任何登录用户都能下载，所以 CI 只产出不带身份的包。
没有身份时「启动 CarPlay」按钮是灰的，用本脚本把三个文件放进 .app 根目录即可。

身份来源（二选一）：
  默认读取 App/BundledIdentity/（.gitignore 已忽略；可先用 stage_identity.py 从官方 IPA 提取）
  --identity-dir DIR      指定存放 certificate.p7b / leaf.cer / private.x963 的目录
  --from-ipa OFFICIAL.ipa 直接从官方未签名 IPA 里取

用法：
  python scripts/inject_identity.py CarWithin-1.0.11-23-unsigned.ipa
  python scripts/inject_identity.py <ipa> --from-ipa CarWithin-1.0.10-unsigned.ipa
  python scripts/inject_identity.py <ipa> -o out.ipa

默认输出 <原文件名>-mfi.ipa。只适用于未签名 IPA：给已签名的包加文件会破坏签名。
注入后的 IPA 含私钥，只用于自己设备，不要上传或分享。
"""
import argparse
import pathlib
import re
import sys
import zipfile

FILES = ("certificate.p7b", "leaf.cer", "private.x963")
APP_RE = re.compile(r"^Payload/[^/]+\.app/")


def app_prefix(names):
    prefixes = {m.group(0) for m in map(APP_RE.match, names) if m}
    if len(prefixes) != 1:
        raise SystemExit(f"IPA 里应只有一个 Payload/*.app，实际找到：{sorted(prefixes) or '无'}")
    return prefixes.pop()


def load_identity(args):
    if args.from_ipa:
        with zipfile.ZipFile(args.from_ipa) as z:
            prefix = app_prefix(z.namelist())
            try:
                return {f: z.read(prefix + f) for f in FILES}
            except KeyError as err:
                raise SystemExit(f"{args.from_ipa} 里没有身份文件：{err}")
    folder = pathlib.Path(args.identity_dir)
    missing = [f for f in FILES if not (folder / f).is_file()]
    if missing:
        raise SystemExit(f"{folder} 缺少：{', '.join(missing)}\n"
                         "可先运行 python scripts/stage_identity.py <官方未签名 IPA> 提取，"
                         "或用 --from-ipa 直接指定官方 IPA。")
    return {f: (folder / f).read_bytes() for f in FILES}


def validate(identity):
    key = identity["private.x963"]
    if len(key) != 97 or key[0] != 0x04:
        raise SystemExit(f"private.x963 格式不对（应为 97 字节、0x04 开头，实际 {len(key)} 字节）")
    for name in ("certificate.p7b", "leaf.cer"):
        if not identity[name] or identity[name][0] != 0x30:
            raise SystemExit(f"{name} 不是 DER 格式")


def main() -> int:
    parser = argparse.ArgumentParser(description="把 MFi 身份注入未签名 IPA")
    parser.add_argument("ipa", help="CI 下载的未签名 IPA")
    parser.add_argument("-o", "--out", help="输出路径，默认 <原名>-mfi.ipa")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--identity-dir", default="App/BundledIdentity", help="身份文件目录")
    source.add_argument("--from-ipa", help="从官方未签名 IPA 读取身份")
    args = parser.parse_args()

    src = pathlib.Path(args.ipa)
    if not src.is_file():
        print(f"找不到 IPA：{src}", file=sys.stderr)
        return 1
    out = pathlib.Path(args.out) if args.out else src.with_name(src.stem + "-mfi.ipa")
    if out.resolve() == src.resolve():
        print("输出不能覆盖输入文件", file=sys.stderr)
        return 1

    identity = load_identity(args)
    validate(identity)

    with zipfile.ZipFile(src) as zin:
        names = zin.namelist()
        prefix = app_prefix(names)
        if any(n.startswith(prefix + "_CodeSignature/") for n in names):
            print("警告：这个 IPA 带有代码签名，加文件后签名会失效，需要重新签名。", file=sys.stderr)
        targets = {prefix + f for f in FILES}
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                if info.filename in targets:
                    continue  # 用新身份替换旧的
                # 沿用原 ZipInfo，保留可执行权限等属性
                zout.writestr(info, zin.read(info.filename), compress_type=info.compress_type)
            for name in FILES:
                info = zipfile.ZipInfo(prefix + name, date_time=(2020, 1, 1, 0, 0, 0))
                info.external_attr = (0o100644 << 16)
                info.create_system = 3  # Unix，让权限位生效
                info.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(info, identity[name])

    print(f"已注入 {', '.join(FILES)} → {out}")
    print("该 IPA 含 MFi 私钥，只装自己手机，不要上传或分享。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
