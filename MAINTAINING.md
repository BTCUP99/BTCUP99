# 主页维护约定

这个仓库就是 GitHub 个人主页：`README.md` 会显示在 https://github.com/BTCUP99 上。这一页写给维护它的人和代理。

## 只放原创项目

主页只展示自己的原创项目，fork 来的仓库不放。

## 每个项目一张卡片

从上到下：

1. **名片条**：`assets/panel-<slug>.svg`，1000 × 100，深色。
   - 第一行是图标、项目名、状态标签，以及 Star、版本、CI。
   - 第二行是一句介绍和更新日期。
   - 由 `scripts/build_panel.py` 生成，`.github/workflows/panel.yml` 每天刷新数据，不要手改。
2. **GIF**：`assets/gif-<slug>.gif`，由 Codex 制作，规格见下文。
3. **按钮行**，同样由脚本生成：
   - 第一个是项目主色的「查看项目 →」：`btn-view-<slug>.svg`。
   - 后面是浅色按钮：上手入口或下载、更新记录、反馈：`btn-<name>.svg`。
4. **分割线**：两个项目之间放一行 `---`，最后一个项目后面不放。

名片条和 GIF 都深色，不随主题切换，这样在浅色和深色主题下都像一整张卡片。

## GIF 规格

- 尺寸 1000 × 240，循环播放，约 4 秒、24–40 帧，单张不超过 2 MB。
- 深色背景，从 `#0b0f17` 斜向过渡到 `#151b2b`，用项目主色点缀。
- 左边约 320px 宽，放一到两行大字标语和一行小字；右边放动画。不写项目名。
- 前 1 秒内就要动起来，末帧能接回首帧。
- 不用 X、Grok、xAI、OpenAI 等的官方 logo。

已用的主色：

| 项目 | slug | 主色 |
|---|---|---|
| Gagcha 笑抽 | `gagcha` | `#8b5cf6` |
| Postglow · 账号复盘 | `postglow` | `#5b6cff` |
| jax-stopwatch | `jax` | `#ff9a4d` |
| Grok Bot 头像工具 | `grok-avatar` | `#2dd4bf` |

## README 的写法

GitHub 会先隐藏 README 里的 GIF，再用脚本把它换成可暂停的播放器。如果某个链接里不止一个元素，脚本就会跳过它，GIF 会一直隐藏。所以：

- 每张图片单独放在一个 `<a>` 里，名片条和 GIF 不能共用一个链接。
- 一个项目的按钮写在同一行，每个按钮各自一个 `<a>`，用空格隔开。

每次推送，`.github/workflows/check.yml` 都会运行 `scripts/check_readme.py`，检查有没有一个链接放了多张图、有没有引用不存在的图片。本地也可以先跑一遍。

参照现有的项目块：

```html
<a href="https://github.com/BTCUP99/gagcha"><img alt="…" src="assets/panel-gagcha.svg" width="100%"></a>
<a href="https://github.com/BTCUP99/gagcha"><img alt="…" src="assets/gif-gagcha.gif" width="100%"></a>

<a href="…"><img alt="查看项目" src="assets/btn-view-gagcha.svg" height="36"></a> <a href="…"><img alt="快速开始" src="assets/btn-quickstart.svg" height="36"></a> …

---
```

## 新增一个项目

1. 在 `scripts/build_panel.py` 的 `PROJECTS` 里加一项，写好 `slug`、`repo`、`title`、`tag`、`badge`、`accent`、`art` 和 `image`，图标放进 `assets/`。需要新的次按钮，就加到 `BUTTONS`。
2. 让 Codex 按上面的规格做 GIF，放到 `assets/gif-<slug>.gif`。
3. 运行 `python3 scripts/build_panel.py`，再参照现有项目块在 `README.md` 里加一块。

## 上线前先在 GitHub 上看

本地 HTML 预览看不出 GitHub 自己做的处理，比如上面说的 GIF 被隐藏。所以每次都按这个流程：

1. 推一个临时分支。
2. 打开 `https://github.com/BTCUP99/BTCUP99/blob/<分支>/README.md`，在浅色和深色主题下各看一遍：GIF 在动，按钮横排。
3. 确认后用 squash 合进 `main`，删掉临时分支，再看一次主页。
