// api/get-data.js
export default async function handler(req, res) {
  // 1. Берем токен из настроек Vercel (бесплатно и безопасно)
  const token = process.env.BOT_TOKEN;
  
  if (!token) {
    return res.status(500).json({ error: 'Токен не найден в настройках!' });
  }

  // 2. Получаем данные от Telegram (например, информацию о пользователе)
  // В Mini Apps данные о пользователе обычно приходят от Telegram в объекте initData
  // Но для теста давай просто проверим, жив ли бот
  const botInfoUrl = `https://api.telegram.org/bot\${token}/getMe`;
  
  try {
    const response = await fetch(botInfoUrl);
    const data = await response.json();

    if (data.ok) {
      // Если все хорошо, возвращаем данные фронтенду
      return res.status(200).json({ 
        status: 'success', 
        message: 'Бот работает!', 
        botName: data.result.first_name 
      });
    } else {
      return res.status(500).json({ error: 'Ошибка Telegram API', details: data });
    }
  } catch (error) {
    return res.status(500).json({ error: 'Ошибка соединения', details: error.message });
  }
}