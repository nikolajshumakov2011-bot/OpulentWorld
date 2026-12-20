export default async function handler(req, res) {
  const token = process.env.BOT_TOKEN;

  if (!token) {
    return res.status(500).json({ error: 'Токен не настроен в Vercel!' });
  }

  if (req.method === 'POST') {
    console.log('>>> Получен вебхук от Telegram:', JSON.stringify(req.body));
    return res.status(200).json({ ok: true });
  }

  if (req.method === 'GET') {
    try {
      const response = await fetch(`https://api.telegram.org/bot\${token}/getMe`);
      const data = await response.json();
      
      if (data.ok) {
        return res.status(200).json({
          status: 'success',
          message: 'Бот работает!',
          username: data.result.username
        });
      }
      return res.status(500).json({ error: 'Ошибка API Telegram', details: data });
    } catch (e) {
      return res.status(500).json({ error: 'Нет связи с Telegram', details: e.message });
    }
  }

  return res.status(405).json({ error: 'Method not allowed' });
}