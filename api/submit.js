// POST /api/submit — 保存用户排行记录
// 使用 @vercel/blob 持久化存储

import { put } from '@vercel/blob';

const BLOB_TOKEN = process.env.BLOB_READ_WRITE_TOKEN;

export default async function handler(req, res) {
  // 只允许 POST
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'method not allowed' });
  }

  try {
    const { user_id, records } = req.body;

    if (!user_id || !user_id.trim()) {
      return res.status(400).json({ error: 'missing user_id' });
    }
    if (!records || !Array.isArray(records) || records.length === 0) {
      return res.status(400).json({ error: 'no records' });
    }

    const safeId = user_id.trim().replace(/[^a-zA-Z0-9_\u4e00-\u9fa5-]/g, '_');
    const ts = Date.now();
    const filename = `${safeId}/${ts}.json`;

    const output = {
      user_id,
      timestamp: ts,
      time_str: new Date().toLocaleString('zh-CN', { timeZone: 'Asia/Shanghai' }),
      total: records.length,
      records,
    };

    // 写入 Vercel Blob
    const blob = await put(filename, JSON.stringify(output, null, 2), {
      access: 'public',
      token: BLOB_TOKEN,
      contentType: 'application/json',
      addRandomSuffix: false,
    });

    return res.status(200).json({
      ok: true,
      file: filename,
      url: blob.url,
    });

  } catch (err) {
    console.error('Submit error:', err);
    return res.status(500).json({ error: 'internal error: ' + err.message });
  }
}
