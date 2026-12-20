export default async function handler(req, res) {
  const token = process.env.BOT_TOKEN;

  // 1. Проверка наличия токена
  if (!token) {
    return res.status(500).json({ error: 'Токен не настроен в Vercel!' });
  }

  // 2. Разрешаем только GET запросы
  if (req.method === 'GET') {
    try {
      // ВАЖНО: здесь нет лишних слэшей перед \${token}
      const response = await fetch(`https://api.telegram.org/bot\${token}/getMe`);
      const data = await response.json();

      // 3. Проверка ответа от Telegram
      if (data.ok) {
        return res.status(200).json({
          status: 'success',
          message: 'Бот работает!',
          username: data.result.username
        });
      }

      // Если ok: false (например, неверный токен)
      return res.status(500).json({ 
        error: 'Ошибка API Telegram', 
        details: data 
      });

    } catch (e) {
      // Если нет связи с Telegram
      return res.status(500).json({ 
        error: 'Нет связи с Telegram', 
        details: e.message 
      });
    }
  }

  // Если метод не GET
  return res.status(405).json({ error: 'Method not allowed' });
}