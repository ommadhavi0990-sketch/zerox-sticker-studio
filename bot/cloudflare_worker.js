// Optional 100% Free 24/7 Cloudflare Worker Telegram Webhook
// Set Worker Environment Variables:
//   BOT_TOKEN   = your Telegram bot token
//   ADMIN_IDS   = 7175040031,1969067694
//   OWNER_DM    = @ONExZEROXX
//   STUDIO_URL  = https://ommadhavi0990-sketch.github.io/zerox-sticker-studio/

export default {
  async fetch(request, env) {
    if (request.method !== "POST") return new Response("OK");
    const upd = await request.json().catch(() => ({}));
    const msg = upd.message;
    if (!msg || !msg.chat || !msg.chat.id) return new Response("OK");

    const chatId = String(msg.chat.id);
    const admins = new Set((env.ADMIN_IDS || "7175040031,1969067694").split(",").map(s => s.trim()));
    const owner = env.OWNER_DM || "@ONExZEROXX";
    const handle = owner.replace(/^@/, "");
    const studio = env.STUDIO_URL || "https://ommadhavi0990-sketch.github.io/zerox-sticker-studio/";

    const body = admins.has(chatId)
      ? {
          chat_id: chatId,
          text: "ZEROX Sticker Studio (Admin)\n\nTap below to open the studio and generate stickers.",
          reply_markup: { inline_keyboard: [[{ text: "Open Sticker Studio", web_app: { url: studio } }]] },
        }
      : {
          chat_id: chatId,
          text: `Access to this bot is restricted.\n\nTo get custom animated Telegram stickers or packs made, please contact ${owner} directly in DM.`,
          reply_markup: { inline_keyboard: [[{ text: `Contact ${owner} in DM`, url: `https://t.me/${handle}` }]] },
        };

    await fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/sendMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return new Response("OK");
  },
};
