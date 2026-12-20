export default async function handler(req, res) {
  // 1. Получаем токен из переменных окружения Vercel
  const token = process.env.BOT_TOKEN;

  if (!token) {
    return res.status(500).json({
      error: "Ошибка конфигурации",
      message: "Переменная BOT_TOKEN не найдена в настройках Vercel. Добавь её в Settings -> Environment Variables."
    });
  }

  try {
    // 2. Делаем тестовый запрос к Telegram API (получаем данные о боте)
    // Это самый надежный способ проверить токен и связь
    const response = await fetch(`https://api.telegram.org/bot\${token}/getMe`);
    const data = await response.json();

    // 3. Возвращаем результат
    // Если токен верный, тут будет инфа про бота. Если нет - ошибка от Telegram
    return res.status(200).json({
      status: "success",
      telegram_response: data
    });

  } catch (error) {
    console.error("Ошибка при запросе к Telegram:", error);
    return res.status(500).json({
      status: "error",
      message: "Произошла ошибка при соединении с Telegram API",
      details: error.message
    });
  }
}