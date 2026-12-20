export default async function handler(req, res) {
  const token = process.env.BOT_TOKEN;

  if (!token) {
    return res.status(500).json({
      status: "error",
      message: "Переменная BOT_TOKEN не найдена!"
    });
  }

  // Формируем URL вручную, чтобы видеть его целиком
  const url = `https://api.telegram.org/bot\${token}/getMe`;
  
  // ЭТО ВАЖНО: Эта строка запишет точный адрес в логи Vercel.
  // Мы увидим, есть ли там лишние пробелы.
  console.log("DEBUG: Запрос к Telegram:", url); 

  try {
    const response = await fetch(url);
    const data = await response.json();

    return res.status(200).json({
      status: "success",
      telegram_response: data
    });
  } catch (error) {
    console.error("Полная ошибка:", error);
    return res.status(500).json({
      status: "error",
      message: "Ошибка сети или токена",
      details: error.message
    });
  }
}