export async function GET() {
  const token = process.env.BOT_TOKEN;

  // 1. Проверка наличия токена
  if (!token) {
    return new Response(JSON.stringify({ error: 'Токен не настроен в Vercel!' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    });
  }

  try {
    // 2. Запрос к Telegram
    const response = await fetch(`https://api.telegram.org/bot\${token}/getMe`);
    const data = await response.json();

    // 3. Проверка ответа от Telegram
    if (data.ok) {
      return new Response(JSON.stringify({
        status: 'success',
        message: 'Бот работает!',
        username: data.result.username
      }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      });
    }

    // Если ok: false (например, неверный токен)
    return new Response(JSON.stringify({ error: 'Ошибка Telegram API', details: data }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    });

  } catch (error) {
    return new Response(JSON.stringify({ error: 'Ошибка сети', details: error.message }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    });
  }
}