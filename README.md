# 个人工具箱 · 更新源（GitHub Pages）

本仓库放三类东西：

- `update.json`：最新版本信息（versionCode / versionName / notes / apk），供 App 启动时检查更新
- `toolbox-v*.apk`：对应安装包
- `oil.json`：全国各省成品油零售价（92#/95#/98#/0#，元/升），由 GitHub Actions 每天自动抓取，供 App 油价模块读取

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

## 油价数据 oil.json（自动更新）

- 数据来源：汽车之家油价页 `https://www.autohome.com.cn/oil/` 内嵌数据（各省当日最高零售价，发改委每 10 个工作日调一次）
- 更新方式：`.github/workflows/oil.yml` 每天北京时间 09:17 / 17:17 自动运行 `scripts/fetch_oil.py`，抓取并写入 `oil.json` 提交；也可在 Actions 页手动触发（workflow_dispatch）
- **首次启用**：若仓库里还没有 `.github/workflows/oil.yml`，在网页上 Add file → Create new file，文件名填 `.github/workflows/oil.yml`，内容直接复制 `scripts/oil.workflow.yml`（或用带 Workflows 写权限的令牌推送该文件）；提交后会自动跑一次
- 结构：`{ updatedAt, source, sourceUrl, date, unit, note, prices: [{ province, p92, p95, p98, p0 }] }`
- 安全策略：页面改版或省份数 < 28 时脚本失败退出，不覆盖旧 `oil.json`；日期与价格都没变时不重写文件、不产生空提交
- 访问：`https://3629029580heart-ops.github.io/Heart-toolbox-release/oil.json`（Pages 带 CORS `*`，App 可直接 fetch）；镜像 `https://cdn.jsdelivr.net/gh/3629029580heart-ops/Heart-toolbox-release@main/oil.json`
