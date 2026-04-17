#!/usr/bin/env python3
"""
足球颜值排行 后端服务
- 静态文件服务
- POST /api/submit  — 提交评分记录
- GET  /api/analysis?id=xxx  — 获取分析结果（各俱乐部平均分）
用法: python3 server.py [port]
默认端口 8765
"""

import os, json, time, re
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_DIR = os.path.join(BASE_DIR, 'users')

# 球员 → 俱乐部 映射表（根据名单）
PLAYER_CLUB = {
    # 曼城
    "哈兰德":"曼城","德布劳内":"曼城","福登":"曼城","罗德里":"曼城","B席":"曼城",
    "斯通斯":"曼城","鲁本·迪亚斯":"曼城","格瓦迪奥尔":"曼城","沃克":"曼城",
    "埃德森":"曼城","格拉利什":"曼城","多库":"曼城","萨维尼奥":"曼城",
    # 阿森纳
    "萨卡":"阿森纳","厄德高":"阿森纳","马丁内利":"阿森纳","加布里埃尔":"阿森纳",
    "萨利巴":"阿森纳","赖斯":"阿森纳","哈弗茨":"阿森纳","热苏斯":"阿森纳",
    "特罗萨德":"阿森纳","拉亚":"阿森纳","廷贝尔":"阿森纳",
    # 利物浦
    "萨拉赫":"利物浦","范戴克":"利物浦","阿诺德":"利物浦","迪亚斯":"利物浦",
    "阿利松":"利物浦","赫拉芬贝赫":"利物浦","索博斯洛伊":"利物浦","加克波":"利物浦",
    "若塔":"利物浦","努涅斯":"利物浦","麦卡利斯特":"利物浦","科纳特":"利物浦","罗伯逊":"利物浦",
    # 切尔西
    "帕尔默":"切尔西","恩佐":"切尔西","凯塞多":"切尔西","杰克逊":"切尔西",
    "恩昆库":"切尔西","内托":"切尔西","科尔维尔":"切尔西","桑乔":"切尔西",
    # 曼联
    "拉什福德":"曼联","B费":"曼联","霍伊伦":"曼联","奥纳纳":"曼联",
    "加纳乔":"曼联","梅努":"曼联","约罗":"曼联","德里赫特":"曼联",
    "齐尔克泽":"曼联","达洛特":"曼联","利马":"曼联","芒特":"曼联",
    # 热刺
    "孙兴慜":"热刺","麦迪逊":"热刺","维卡里奥":"热刺","范德文":"热刺",
    "约翰逊":"热刺","索兰克":"热刺","波罗":"热刺","理查利森":"热刺","库卢":"热刺",
    # 纽卡
    "伊萨克":"纽卡","戈登":"纽卡","吉马良斯":"纽卡",
    # 维拉
    "沃特金斯":"维拉","卡什":"维拉","奥纳纳(埃弗顿)":"埃弗顿",
    # 水晶宫
    "马塔塔":"水晶宫","埃泽":"水晶宫",
    # 其他英超
    "罗杰斯":"伯恩茅斯","鲁滨逊":"富勒姆",
    # 皇马
    "维尼修斯":"皇马","贝林厄姆":"皇马","姆巴佩":"皇马","罗德里戈":"皇马",
    "巴尔韦德":"皇马","楚阿梅尼":"皇马","亚马尔":"皇马","卡瓦哈尔":"皇马",
    "库尔图瓦":"皇马","吕迪格":"皇马","居莱尔":"皇马","恩德里克":"皇马",
    # 巴萨
    "莱万":"巴萨","佩德里":"巴萨","加维":"巴萨","拉菲尼亚":"巴萨",
    "费尔明":"巴萨","库巴尔西":"巴萨","奥尔莫":"巴萨","特尔施特根":"巴萨","孔德":"巴萨",
    # 拜仁
    "凯恩":"拜仁","穆西亚拉":"拜仁","维尔茨":"拜仁","萨内":"拜仁",
    "基米希":"拜仁","金玟哉":"拜仁","于帕梅卡诺":"拜仁","格纳布里":"拜仁",
    "穆勒":"拜仁","诺伊尔":"拜仁","戴维斯":"拜仁",
    # 多特/勒沃库森
    "科贝尔":"多特","布兰特":"多特","西蒙斯":"莱比锡",
    # 国米
    "劳塔罗":"国米","图拉姆":"国米","巴雷拉":"国米",
    "恰尔汗奥卢":"国米","巴斯托尼":"国米","迪马尔科":"国米",
    # AC米兰
    "普利西奇":"AC米兰","莱奥":"AC米兰","特奥":"AC米兰","迈尼昂":"AC米兰",
    # 那不勒斯/尤文
    "奥斯梅恩":"那不勒斯","K77":"那不勒斯",
    "弗拉霍维奇":"尤文","基耶萨":"尤文","伊尔迪兹":"尤文",
    # 巴黎
    "登贝莱":"巴黎","巴尔科拉":"巴黎","哈基米":"巴黎",
    "维蒂尼亚":"巴黎","扎伊尔-埃梅里":"巴黎","多纳鲁马":"巴黎",
    "马尔基尼奥斯":"巴黎","努诺·门德斯":"巴黎","拉莫斯":"巴黎",
    "李刚仁":"巴黎","若昂·内维斯":"巴黎",
    # 传奇现役
    "C罗":"利雅得胜利","梅西":"迈阿密国际","内马尔":"利雅得新月",
}

CLUB_IN_COUNT = ["曼城","阿森纳","利物浦","切尔西","曼联","热刺","皇马","巴萨","拜仁","国米","巴黎"]


TIER_SCORE = {"hang": 5, "dingji": 4, "renshangren": 3, "npc": 2, "la": 1}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith('/api/'):
            self.handle_api_get(parsed)
        else:
            return SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self):
        parsed = urlparse(self.path)
        content_len = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_len) if content_len else b'{}'
        if parsed.path.startswith('/api/'):
            self.handle_api_post(parsed, body)
        else:
            self.send_error(404)

    def handle_api_get(self, parsed):
        params = parse_qs(parsed.query)
        if parsed.path == '/api/analysis':
            user_id = params.get('id', [''])[0]
            if not user_id:
                self.json_resp({'error': 'missing id'}, 400)
                return
            result = analyze_user(user_id)
            self.json_resp(result)
        else:
            self.send_error(404)

    def handle_api_post(self, parsed, body):
        if parsed.path == '/api/submit':
            try:
                data = json.loads(body)
            except:
                self.json_resp({'error': 'invalid json'}, 400)
                return
            result = save_result(data)
            self.json_resp(result)
        else:
            self.send_error(404)

    def json_resp(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)


def save_result(data):
    """保存用户评分记录"""
    user_id = data.get('user_id', '').strip()
    if not user_id:
        return {'error': 'missing user_id'}, 400

    records = data.get('records', [])  # [{name, tier}, ...]
    if not records:
        return {'error': 'no records'}, 400

    user_dir = os.path.join(USERS_DIR, user_id)
    os.makedirs(user_dir, exist_ok=True)

    ts = int(time.time() * 1000)
    filename = f"{ts}.json"
    filepath = os.path.join(user_dir, filename)

    output = {
        'user_id': user_id,
        'timestamp': ts,
        'time_str': time.strftime('%Y-%m-%d %H:%M:%S'),
        'total': len(records),
        'records': records,
    }

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    return {'ok': True, 'file': filename, 'path': f'users/{user_id}/{filename}'}


def analyze_user(user_id):
    """分析用户的评分：各俱乐部成员的平均分"""
    user_dir = os.path.join(USERS_DIR, user_id)
    if not os.path.isdir(user_dir):
        return {'error': 'user not found'}, 404

    # 找最新的记录文件
    files = sorted(
        [f for f in os.listdir(user_dir) if f.endswith('.json')],
        reverse=True
    )
    if not files:
        return {'error': 'no records'}, 404

    latest = os.path.join(user_dir, files[0])
    with open(latest, 'r', encoding='utf-8') as f:
        data = json.load(f)

    records = data.get('records', [])

    # 按俱乐部聚合
    clubs = {}
    for r in records:
        name = r.get('name', '')
        tier = r.get('tier', '')
        score = TIER_SCORE.get(tier, 0)
        club = PLAYER_CLUB.get(name, '其他')

        if club not in CLUB_IN_COUNT:   
            club = '其他'

        if club not in clubs:
            clubs[club] = {'total': 0, 'count': 0, 'players': []}
        clubs[club]['total'] += score
        clubs[club]['count'] += 1
        clubs[club]['players'].append({'name': name, 'score': score, 'tier': tier})

    # 计算平均值，排序
    results = []
    for club, info in clubs.items():
        avg = info['total'] / info['count'] if info['count'] > 0 else 0
        results.append({
            'club': club,
            'avg_score': round(avg, 2),
            'player_count': info['count'],
            'players': sorted(info['players'], key=lambda x: -x['score']),
        })

    results.sort(key=lambda x: -x['avg_score'])

    return {
        'user_id': user_id,
        'file': files[0],
        'time_str': data.get('time_str', ''),
        'total_players': len(records),
        'clubs': results,
    }


if __name__ == '__main__':
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = HTTPServer(('127.0.0.1', port), Handler)
    print(f"🚀 服务启动: http://localhost:{port}")
    print(f"📁 数据目录: {USERS_DIR}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
