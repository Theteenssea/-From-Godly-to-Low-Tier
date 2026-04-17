设计了最近爆火的从夯到拉排行榜的网页化展示平台，使用者需要下载后在images文件夹中存放需要排行的图片。本demo为足球明星颜值从夯到拉排行，使用者需要调整index.html中的文字显示以适配自己的主题。同时后端的统计分析函数也可以自定义。

使用时需要先运行generate_manifest.py扫描images文件夹生成manifest.json，再运行python server.py [port_id] 启动后端。此时你可以在http://localhost:{port_id}处打开排行网页。

增加了部署到vercel的功能。

2026.4.17