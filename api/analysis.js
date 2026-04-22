// GET /api/analysis?id=xxx — 获取用户分析结果
// 使用 @vercel/blob 读取数据 + 内置统计逻辑

import { list, head } from '@vercel/blob';

const BLOB_TOKEN = process.env.BLOB_READ_WRITE_TOKEN;

// ===== 球员 → 俱乐部 映射表（与 server.py 保持一致）=====
const PLAYER_CLUB = {
  // 曼城
  "哈兰德":"曼城","德布劳内":"曼城","福登":"曼城","罗德里":"曼城","B席":"曼城",
  "斯通斯":"曼城","鲁本·迪亚斯":"曼城","格瓦迪奥尔":"曼城","沃克":"曼城",
  "埃德森":"曼城","格拉利什":"曼城","多库":"曼城","萨维尼奥":"曼城",
  // 阿森纳
  "萨卡":"阿森纳","厄德高":"阿森纳","马丁内利":"阿森纳","加布里埃尔":"阿森纳",
  "萨利巴":"阿森纳","赖斯":"阿森纳","哈弗茨":"阿森纳","热苏斯":"阿森纳",
  "特罗萨德":"阿森纳","拉亚":"阿森纳","廷贝尔":"阿森纳",
  // 利物浦
  "萨拉赫":"利物浦","范戴克":"利物浦","阿诺德":"利物浦","迪亚斯":"利物浦",
  "阿利松":"利物浦","赫拉芬贝赫":"利物浦","索博斯洛伊":"利物浦","加克波":"利物浦",
  "若塔":"利物浦","努涅斯":"利物浦","麦卡利斯特":"利物浦","科纳特":"利物浦","罗伯逊":"利物浦",
  // 切尔西
  "帕尔默":"切尔西","恩佐":"切尔西","凯塞多":"切尔西","杰克逊":"切尔西",
  "恩昆库":"切尔西","内托":"切尔西","科尔维尔":"切尔西","桑乔":"切尔西",
  // 曼联
  "拉什福德":"曼联","B费":"曼联","霍伊伦":"曼联","奥纳纳":"曼联",
  "加纳乔":"曼联","梅努":"曼联","约罗":"曼联","德里赫特":"曼联",
  "齐尔克泽":"曼联","达洛特":"曼联","利马":"曼联","芒特":"曼联",
  // 热刺
  "孙兴慜":"热刺","麦迪逊":"热刺","维卡里奥":"热刺","范德文":"热刺",
  "约翰逊":"热刺","索兰克":"热刺","波罗":"热刺","理查利森":"热刺","库卢":"热刺",
  // 纽卡
  "伊萨克":"纽卡","戈登":"纽卡","吉马良斯":"纽卡",
  // 维拉
  "沃特金斯":"维拉","卡什":"维拉","奥纳纳(埃弗顿)":"埃弗顿",
  // 水晶宫
  "马塔塔":"水晶宫","埃泽":"水晶宫",
  // 其他英超
  "罗杰斯":"伯恩茅斯","鲁滨逊":"富勒姆",
  // 皇马
  "维尼修斯":"皇马","贝林厄姆":"皇马","姆巴佩":"皇马","罗德里戈":"皇马",
  "巴尔韦德":"皇马","楚阿梅尼":"皇马","亚马尔":"皇马","卡瓦哈尔":"皇马",
  "库尔图瓦":"皇马","吕迪格":"皇马","居莱尔":"皇马","恩德里克":"皇马",
  // 巴萨
  "莱万":"巴萨","佩德里":"巴萨","加维":"巴萨","拉菲尼亚":"巴萨",
  "费尔明":"巴萨","库巴尔西":"巴萨","奥尔莫":"巴萨","特尔施特根":"巴萨","孔德":"巴萨",
  // 拜仁
  "凯恩":"拜仁","穆西亚拉":"拜仁","维尔茨":"拜仁","萨内":"拜仁",
  "基米希":"拜仁","金玟哉":"拜仁","于帕梅卡诺":"拜仁","格纳布里":"拜仁",
  "穆勒":"拜仁","诺伊尔":"拜仁","戴维斯":"拜仁",
  // 多特/勒沃库森
  "科贝尔":"多特","布兰特":"多特","西蒙斯":"莱比锡",
  // 国米
  "劳塔罗":"国米","图拉姆":"国米","巴雷拉":"国米",
  "恰尔汗奥卢":"国米","巴斯托尼":"国米","迪马尔科":"国米",
  // AC米兰
  "普利西奇":"AC米兰","莱奥":"AC米兰","特奥":"AC米兰","迈尼昂":"AC米兰",
  // 那不勒斯/尤文
  "奥斯梅恩":"那不勒斯","K77":"那不勒斯",
  "弗拉霍维奇":"尤文","基耶萨":"尤文","伊尔迪兹":"尤文",
  // 巴黎
  "登贝莱":"巴黎","巴尔科拉":"巴黎","哈基米":"巴黎",
  "维蒂尼亚":"巴黎","扎伊尔-埃梅里":"巴黎","多纳鲁马":"巴黎",
  "马尔基尼奥斯":"巴黎","努诺·门德斯":"巴黎","拉莫斯":"巴黎",
  "李刚仁":"巴黎","若昂·内维斯":"巴黎",
  // 传奇现役
  "C罗":"利雅得胜利","梅西":"迈阿密国际","内马尔":"利雅得新月",
};

const CLUB_IN_COUNT = [
  "曼城","阿森纳","利物浦","切尔西","曼联","热刺",
  "皇马","巴萨","拜仁","国米","巴黎"
];

const TIER_SCORE = { hang:5, dingji:4, renshangren:3, npc:2, la:1 };

export default async function handler(req, res) {
  if (req.method === 'POST') {
    // POST 模式：直接接收 records，不需要读 blob
    const { user_id, records } = req.body;
    if (!user_id || !records || !Array.isArray(records) || records.length === 0) {
      return res.status(400).json({ error: 'missing user_id or records' });
    }
    return res.status(200).json({
      user_id,
      time_str: new Date().toLocaleString('zh-CN', { timeZone: 'Asia/Shanghai' }),
      total_players: records.length,
      clubs: analyzeClubs(records),
    });
  }

  if (req.method !== 'GET') {
    return res.status(405).json({ error: 'method not allowed' });
  }

  // GET 模式：从 blob 读取（保留兼容）
  const userId = (req.query.id || '').trim();
  if (!userId) {
    return res.status(400).json({ error: 'missing id' });
  }

  try {
    const safeId = userId.replace(/[^a-zA-Z0-9_\u4e00-\u9fa5-]/g, '_');
    const prefix = `${safeId}/`;

    const { blobs } = await list({ prefix, token: BLOB_TOKEN });

    if (!blobs || blobs.length === 0) {
      return res.status(404).json({ error: 'user not found' });
    }

    blobs.sort((a, b) => {
      const ta = parseInt(a.pathname.match(/(\d+)\.json$/)?.[1] || '0');
      const tb = parseInt(b.pathname.match(/(\d+)\.json$/)?.[1] || '0');
      return tb - ta;
    });

    const latest = blobs[0];
    const { url } = await head(latest.url, { token: BLOB_TOKEN });
    const resp = await fetch(url);
    const data = await resp.json();
    const records = data.records || [];

    return res.status(200).json({
      user_id: userId,
      file: latest.pathname,
      time_str: data.time_str || '',
      total_players: records.length,
      clubs: analyzeClubs(records),
    });

  } catch (err) {
    console.error('Analysis error:', err);
    return res.status(500).json({ error: 'analysis failed: ' + err.message });
  }
}

// 提取统计逻辑为独立函数
function analyzeClubs(records) {
  const clubs = {};
  for (const r of records) {
    const name = r.name || '';
    const tier = r.tier || '';
    const score = TIER_SCORE[tier] || 0;
    let club = PLAYER_CLUB[name] || '其他';
    if (!CLUB_IN_COUNT.includes(club)) club = '其他';

    if (!clubs[club]) {
      clubs[club] = { total: 0, count: 0, players: [] };
    }
    clubs[club].total += score;
    clubs[club].count += 1;
    clubs[club].players.push({ name, score, tier });
  }

  const results = [];
  for (const [club, info] of Object.entries(clubs)) {
    const avg = info.count > 0 ? info.total / info.count : 0;
    results.push({
      club,
      avg_score: Math.round(avg * 100) / 100,
      player_count: info.count,
      players: info.players.sort((a, b) => b.score - a.score),
    });
  }
  results.sort((a, b) => b.avg_score - a.avg_score);
  return results;
}
