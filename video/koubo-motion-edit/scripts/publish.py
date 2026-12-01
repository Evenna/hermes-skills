#!/usr/bin/env python3
"""publish.py — 把工程发布成 GitHub Pages 上的一个子目录（成片 + 分镜页 + 可跑源码）

用法（工程根目录）：
  python3 publish.py                 # 打包 site/ → 推到 koubo.config.json 里的仓库
  python3 publish.py --dry-run       # 只打包，不推
  python3 publish.py --site-only     # 只打 site/，不碰 src/
环境变量：
  GITHUB_TOKEN   有 repo 权限的 token（或写进 ~/.config/koubo/token，或本机 git 凭据已存）
配置 koubo.config.json 里必须有：
  repo      "用户名/仓库"        sitePath  推到仓库里的子目录名（一般 = slug）
  branch    "main"               pagesUrl  可选，用来打印最终链接
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, urllib.request

CFG = json.load(open("koubo.config.json")) if os.path.exists("koubo.config.json") else {}
ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--site-only", action="store_true")
ap.add_argument("--message", default="")
ap.add_argument("--seq-frames", type=int, default=30)
A = ap.parse_args()

REPO = os.environ.get("KOUBO_REPO") or CFG.get("repo") or ""
BRANCH = CFG.get("branch") or "main"
SLUG = CFG.get("slug") or os.path.basename(os.getcwd())
SITE_PATH = CFG.get("sitePath") or SLUG
PAGES = CFG.get("pagesUrl") or ""
MP4 = CFG.get("mp4") or "out.mp4"


def token():
    for p in (os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_TOKEN")):
        if p:
            return p
    f = os.path.expanduser("~/.config/koubo/token")
    if os.path.exists(f):
        return open(f).read().strip()
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip() or None
    except Exception:
        return None


def run(*c, **kw):
    return subprocess.run(c, check=True, **kw)


def shrink_seq(dst):
    """seq/<key>/*.jpg → 均匀抽 --seq-frames 帧、缩到 480 宽 q45，体积从几十 MB 降到几 MB"""
    seq = "seq"
    if not os.path.isdir(seq):
        return 0
    try:
        from PIL import Image
    except ImportError:
        print("⚠ 没装 Pillow，seq 不压缩，体积可能很大")
        shutil.copytree(seq, dst + "/seq", dirs_exist_ok=True)
        return 0
    n = 0
    for key in sorted(os.listdir(seq)):
        src = os.path.join(seq, key)
        if not os.path.isdir(src):
            continue
        files = sorted(f for f in os.listdir(src) if f.lower().endswith(".jpg"))
        if not files:
            continue
        keep = max(1, min(A.seq_frames, len(files)))
        picks = [files[round(i * (len(files) - 1) / max(1, keep - 1))] for i in range(keep)]
        os.makedirs(f"{dst}/seq/{key}", exist_ok=True)
        for j, f in enumerate(picks, 1):
            im = Image.open(os.path.join(src, f)).convert("RGB")
            w = 480
            im.resize((w, max(1, round(im.height * w / im.width)))).save(f"{dst}/seq/{key}/{j:03d}.jpg", quality=45, optimize=True)
            n += 1
    return n


def build_src(dst):
    os.makedirs(dst, exist_ok=True)
    keep = ["engine.js", "engine.css", "icons.js", "stage.html", "player.html", "frames.js"]
    keep += [f for f in os.listdir(".") if f.startswith("shots") and f.endswith(".js")]
    for f in keep:
        if os.path.exists(f):
            shutil.copy2(f, dst + "/")
    for d in ("fonts", "fx"):
        if os.path.isdir(d):
            shutil.copytree(d, f"{dst}/{d}", symlinks=False, dirs_exist_ok=True)
    if os.path.isdir("talk"):
        os.makedirs(dst + "/talk", exist_ok=True)
        for f in os.listdir("talk"):
            if f.lower().endswith((".jpg", ".png")):
                shutil.copy2("talk/" + f, dst + "/talk/")
    if os.path.isdir("audio"):
        os.makedirs(dst + "/audio", exist_ok=True)
        if os.path.exists("audio/cue.tsv"):
            shutil.copy2("audio/cue.tsv", dst + "/audio/")
        for f in os.listdir("audio/raw"):
            if f.lower().endswith(".mp3"):
                shutil.copy2("audio/raw/" + f, dst + "/audio/")
    shrink_seq(dst)
    open(dst + "/README.md", "w").write(
        f"# {CFG.get('title') or SLUG} · 动画源码\n\n"
        f"- `player.html` 直接打开可实时预览（拖进度条）\n- `engine.js` / `shots*.js` 是全部动画代码\n"
        f"- `seq/` 是抽帧压缩后的实拍素材，`fonts/` `fx/` 是字体和颗粒层（真文件，不是软链接）\n\n"
        "改动画：编辑 `shots*.js` → `node qa.js` → `node render.js frames 0 1` 重渲。\n")


def main():
    if not os.path.exists("shots.json"):
        print("→ 先跑 node dumpshots.js 生成 shots.json")
        run("node", "dumpshots.js")
    site = "site"
    if not os.path.exists(site + "/index.html"):
        print("→ 生成分镜页 page.py")
        run("python3", "page.py")
    if not os.path.exists(MP4):
        print(f"⚠ 没有成片 {MP4}：分镜页里的播放器会是空的（先按 SKILL.md 第 6 节合成）")
    else:
        shutil.copy2(MP4, site + "/" + os.path.basename(MP4))
    if not A.site_only:
        print("→ 打包 src/")
        shutil.rmtree(site + "/src", ignore_errors=True)
        build_src(site + "/src")
    links = [f for f in subprocess.run(["find", site, "-type", "l"], capture_output=True, text=True).stdout.split() if f]
    if links:
        sys.exit("✗ site 里有软链接，Pages 打包会整站失败：" + " ".join(links[:5]))
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(site) for f in fs) / 1e6
    print(f"✓ site/ 打包完成 {size:.1f}MB")
    if A.dry_run:
        print("dry-run：不推送。")
        return
    if not REPO:
        sys.exit('✗ koubo.config.json 里的 repo 是空的。填 "你的用户名/仓库名"，例如 "Evenna/evans-home"。')
    tk = token()
    if not tk:
        sys.exit("✗ 没有 token：设 GITHUB_TOKEN=... 或写进 ~/.config/koubo/token，或先 gh auth login")
    url = f"https://x-access-token:{tk}@github.com/{REPO}.git"
    tmp = tempfile.mkdtemp(prefix="koubo-pub-")
    try:
        subprocess.run(["git", "clone", "--depth", "1", "--branch", BRANCH, url, tmp], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        dest = os.path.join(tmp, SITE_PATH)
        if os.path.isdir(dest):
            shutil.rmtree(dest)
        shutil.copytree(site, dest, symlinks=False)
        msg = A.message or f"{SLUG}: 动画成片 + 分镜页 + 源码"
        run("git", "-C", tmp, "-c", "user.name=koubo-motion-edit", "-c", "user.email=noreply@users.noreply.github.com",
            "add", "-A")
        st = subprocess.run(["git", "-C", tmp, "status", "--porcelain"], capture_output=True, text=True).stdout
        if not st.strip():
            print("✓ 线上已是最新，没有需要提交的改动")
        else:
            run("git", "-C", tmp, "-c", "user.name=koubo-motion-edit",
                "-c", "user.email=noreply@users.noreply.github.com", "commit", "-q", "-m", msg)
            run("git", "-C", tmp, "push", "-q", url, f"HEAD:{BRANCH}")
            print("✓ 已推送", REPO, BRANCH, SITE_PATH)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    base = PAGES.rstrip("/") or f"https://{REPO.split('/')[0].lower()}.github.io/{REPO.split('/')[1]}"
    print(f"→ {base}/{SITE_PATH}/   （Pages 构建要 1–3 分钟）")


if __name__ == "__main__":
    main()