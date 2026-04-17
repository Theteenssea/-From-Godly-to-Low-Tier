# ⚽ 从夯到拉 — 排行榜生成器

> 网页化的「从夯到拉」排行榜平台。拖拽分类，自动统计，一键出报告。

![preview](preview.jpg)

## ✨ 功能亮点

- **拖拽排行** — 把卡片拖入对应等级，松手即完成分类，流畅高效
- **撤回机制** — 拖错了吗？点撤回退回上一张，重新选择
- **实时进度** — 顶部进度条 + 计数，随时知道排到哪了
- **统计分析** — 排完后自动生成分析报告（按俱乐部/分组聚合平均分）
- **折叠面板** — 球员明细默认折叠，点击展开，再多数据也不乱
- **触屏兼容** — 支持手机/平板触摸拖拽
- **零依赖前端** — 纯 HTML + CSS + JS，打开即用
- **轻量后端** — Python 内置 `http.server`，无需安装任何第三方库

## 📁 项目结构

```
football-rank/
├── index.html              # 前端页面（排行交互 + 分析弹窗）
├── server.py               # 后端服务（数据提交 + 统计分析）
├── download_players.py     # 批量下载球员图片工具（可选）
├── images/                 # 👈 放图片的地方
│   ├── manifest.json       # 图片清单（自动生成）
│   ├── C罗.jpeg
│   ├── 梅西.jpg
│   └── ...
├── users/                  # 用户数据（运行后自动创建）
│   └── {用户ID}/
│       └── {时间戳}.json   # 该用户的排行记录
├── preview.jpg             # 预览图
└── report.json             # 下载脚本执行报告
```

## 🚀 快速开始

### 1. 准备图片

将需要排行的图片放入 `images/` 文件夹：

```bash
cd football-rank/images/
# 放入你的图片文件（支持 jpg / png / webp / jpeg / gif）
```

> 图片文件名会自动作为显示名称（去掉扩展名）。例如 `C罗.jpeg` 显示为「C罗」。

### 2. 生成图片清单

确保 `images/` 目录下存在 `manifest.json`：

```bash
# 方式一：手动创建
cd images && ls *.jpg *.png *.jpeg *.webp *.gif 2>/dev/null | python3 -c "
import sys, json; print(json.dumps([l.strip() for l in sys.stdin if l.strip()], indent=2))
" > manifest.json

# 方式二：如果使用了 download_players.py，它会自动生成
python3 download_players.py
```

`manifest.json` 格式示例：

```json
[
  "C罗.jpeg",
  "梅西.jpg",
  "贝林厄姆.jpg"
]
```

### 3. 启动后端服务

```bash
python3 server.py          # 默认端口 8765
# 或指定端口：
python3 server.py 3000
```

然后打开浏览器访问：**http://localhost:8765**

### 4. 开始排行！

1. 输入你的 ID（昵称/代号）
2. 把球员卡片拖入对应等级：
   - 🔥 **夯** — 最顶
   - 👑 **顶级** — 很强
   - 🌟 **人上人** — 不错
   - 👤 **NPC** — 一般
   - 💀 **拉** — 最底
3. 拖完自动进入下一张，点 **↩️ 撤回** 可退回重选
4. 全部排完（或点停止）后自动弹出 **📊 分析报告**

## 🎨 自定义指南

本项目 Demo 为**足球明星颜值排行**，你可以轻松改成任何主题：

### 修改等级名称

编辑 `index.html`，搜索 tier 相关的 HTML 块，修改标签文字和 emoji：

```html
<!-- 示例：改为动漫角色排行 -->
<div class="tier-row tier-hang" data-tier="hang">
  <div class="tier-label">🔥 天花板</div>
  ...
</div>
<div class="tier-row tier-dingji" data-tier="dingji">
  <div class="tier-label">👑 强角</div>
  ...
</div>
<!-- 以此类推 ... -->
```

同时修改 JS 中的 `tierLabel()` 函数以保持一致。

### 修改标题和提示语

在 `index.html` 的 `<header>` 区域：

```html
<h1>⚽ 从夯到拉 · 足球颜值排行</h1>  <!-- 改成你的标题 -->
<p>把球员拖进对应等级...</p>           <!-- 改成你的提示语 -->
```

登录区域的标题同理可改。

### 自定义统计分析逻辑

编辑 `server.py`，核心是两个部分：

#### ① 分组映射表 `PLAYER_CLUB`

将每个项目映射到所属分组（Demo 中是「球员 → 俱乐部」，你可以改成任意维度）：

```python
PLAYER_CLUB = {
    # 示例：动漫角色 → 作品
    "鸣人": "火影忍者",
    "路飞": "海贼王",
    "柯南": "名侦探柯南",
    # ...
}
```

#### ② 参与排名的分组列表 `CLUB_IN_COUNT`

只有出现在这个列表中的分组才会独立显示，其余归为「其他」：

```python
CLUB_IN_COUNT = ["火影忍者", "海贼王", "名侦探柯南"]
```

#### ③ 分数权重 `TIER_SCORE`

每个等级对应的分数值，影响最终的平均分计算：

```python
TIER_SCORE = {"hang": 5, "dingji": 4, "renshangren": 3, "npc": 2, "la": 1}
```

#### ④ 分析函数 `analyze_user()`

当前逻辑：按分组聚合 → 计算平均分 → 排序返回。你可以自由修改为更复杂的统计逻辑（标准差、分布图表数据等）。

### 修改配色方案

在 `index.html` 的 `<style>` 中找到 `:root` 变量：

```css
:root{
  --accent: #ff3d5a;   /* 主强调色 */
  --gold: #ffd700;      /* 金色 */
  /* ... 修改变量值即可全局换色 */
}
```

## 📊 数据说明

- 所有用户数据存储在 `users/{用户ID}/` 目录下，每条记录一个 JSON 文件
- 分析 API：`GET /api/analysis?id={用户ID}` 返回按分组聚合的统计数据
- 提交 API：`POST /api/submit` 接收 `{user_id, records: [{name, tier}]}`

## 🔧 批量下载图片（可选）

项目附带 `download_players.py`，用于批量下载足球球员头像：

```bash
python3 download_players.py
```

> 该脚本仅适用于本 Demo 的足球主题。自定义主题时请自行准备图片。

## ⚠️ 注意事项

- 后端默认绑定 `127.0.0.1`，如需局域网访问请修改 `server.py` 中的地址
- 图片建议使用正方形比例（1:1），效果最佳
- 单次排行建议控制在 **200 张以内**，保证流畅体验
- 浏览器需支持现代 ES6+ 语法（Chrome / Firefox / Safari / Edge 近两年版本均可）

## 📜 License

MIT
