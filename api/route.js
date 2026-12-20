module.exports = async (req, res) => {
  const token = process.env.BOT_TOKEN;

  // 1. Проверка токена
  if (!token) {
    return res.status(500).json({ 
      error: 'Токен не настроен в Vercel!',
      message: 'Зайди в Settings -> Environment Variables и добавь BOT_TOKEN' 
    });
  }

  try {
    // 2. Запрос к Telegram
    const response = await fetch(`https://api.telegram.org/bot\${token}/getMe`);
    const data = await response.json();

    // 3. Проверка ответа
    if (data.ok) {
      return res.status(200).json({
        status: 'success',
        message: 'Бот работает!',
        username: data.result.username,
        id: data.result.id
      });
    }

    return res.status(500).json({ 
      error: 'Ошибка Telegram API', 
      details: data 
    });
  } catch (error) {
    return res.status(500).json({ 
      error: 'Ошибка сети', 
      details: error.message 
    });
  }
};