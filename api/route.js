export default async function handler(req, res) {
  // Это заглушка, чтобы проверить, работает ли связь
  return res.status(200).json({ 
    status: "ok", 
    message: "Функция работает! Проверь логи бота." 
  });
}