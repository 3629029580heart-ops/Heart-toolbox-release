# 个人工具箱 · 更新源（GitHub Pages）

本仓库只放两样东西，供 App 启动时检查更新：

- `update.json`：最新版本信息（versionCode / versionName / notes / apk）
- `toolbox-v*.apk`：对应安装包

## 首次启用 Pages（只需一次）

1. 仓库 → Settings → Pages
2. Build and deployment：Source 选 **Deploy from a branch**
3. Branch 选 **main**，目录选 **/(root)**，点 Save
4. 等 1~3 分钟，访问 `https://<用户名>.github.io/<仓库名>/update.json` 能看到内容即成功

## 以后每次发布

1. 运行 `python tools/build.py --version 0.3.0 --notes "更新说明" --release`
2. 把 `release-repo/` 里**新出现的 apk** 和更新后的 `update.json` 上传到本仓库根目录（覆盖旧的 update.json）
3. 等 Pages 发布（约 1~10 分钟），打开 App 或点首页底部版本号检查，弹出更新提示

> 说明：`apk` 用的是相对路径，App 会以 `update.json` 所在地址为基准拼接，所以换域名不用改 json。
