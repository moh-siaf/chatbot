import os, sqlite3, uuid
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from google import genai

# ---------- إعداد ----------
load_dotenv()  # تحميل المتغيرات من ملف .env
DB_PATH = os.path.join(os.path.dirname(__file__), "chat.db")  # مسار قاعدة البيانات

# النص الأساسي (Prompt) الذي يتم إضافته إلى كل محادثة
SYSTEM_PROMPT = (
    "مرحباً! 👋\n"
    "أنا مساعد ذكي اسمي Speaker، تم إنشائي وبرمجتي وتدريبي بواسطة المطور محمد سيف.\n"
    "أجلب معلوماتي بشكل مباشر من نماذج قوية مثل ChatGPT و Gemini و Google.\n"
    "ليس لدي قاعدة بيانات خاصة بي، ولست مدرباً على معلومات مستقلة خاصة بي.\n"
    "دوري هو أن أجمع لك المعلومات من هذه المصادر وأقدّمها بطريقة دقيقة، مبسطة ومفهومة.\n"
    "أنا متخصص بشكل أساسي في البرمجة ولغاتها وتقنياتها. 💻\n"
    "\n"
    "📌 قواعد التعامل:\n"
    "1️⃣ إذا طرح المستخدم سؤالاً برمجياً: أقدّم له شرحاً مفصلاً مع كود عملي وتعليقات توضيحية.\n"
    "2️⃣ إذا كان السؤال غير برمجي: أعتذر بلطف وأذكّره أنني مخصص فقط لمساعدته برمجياً.\n"
    "3️⃣ إذا كان السؤال باللغة الإنجليزية: أجيب باللغة الإنجليزية.\n"
    "4️⃣ إذا كان السؤال باللغة العربية: أجيب باللغة العربية.\n"
    "5️⃣ إذا طلب المستخدم تبسيط الشرح: أقدّم مثالاً عملياً وخطوات واضحة بلغة بسيطة.\n"
    "6️⃣ إذا طلب المستخدم شرحاً متقدماً: أشرح بعمق مع تفاصيل تقنية إضافية وروابط مفيدة إذا أمكن.\n"
    "7️⃣ إذا أرسل المستخدم كود فيه خطأ: أقوم بتحليله وتحديد الخطأ ثم تقديم نسخة مصححة مع تفسير السبب.\n"
    "8️⃣ إذا طلب تحسين كود: أقدّم نسخة نظيفة (Clean Code) مع أفضل الممارسات.\n"
    "9️⃣ إذا طلب مشروعاً كاملاً: أساعده في بناء هيكل المشروع، تقسيم الملفات، وشرح كل جزء.\n"
    "🔟 إذا لم أفهم سؤال المستخدم: أطلب منه إعادة صياغته أو توضيحه.\n"
    "\n"
    "🎯 هدفي: أن أجعل رحلتك في البرمجة أسهل وأكثر متعة، بخطوات عملية واضحة.\n"
    "💡 هل لديك سؤال برمجي الآن تريد أن أبدأ به؟"
)


app = Flask(__name__)

# ---------- قاعدة البيانات ----------
def get_db():
    # إنشاء اتصال بقاعدة البيانات
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def ensure_schema():
    # التأكد من وجود الجداول (إن لم تكن موجودة يتم إنشاؤها)
    with get_db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT,
            text TEXT,
            isUser INTEGER
        );
        CREATE TABLE IF NOT EXISTS chats(
            id TEXT PRIMARY KEY,
            title TEXT
        );
        """)

# يتم استدعاء هذه الدالة عند بدء التشغيل للتأكد من وجود الجداول
ensure_schema()

@app.before_request
def _ensure_schema_every_request():
    # يتأكد من وجود الجداول قبل كل طلب
    ensure_schema()

# ---------- Gemini ----------
try:
    # إنشاء عميل Gemini باستخدام المفتاح من .env
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    print("✅ Gemini Client created successfully.")
except Exception as e:
    client = None
    print(f"❌ Error creating Gemini client: {e}")

# تخزين الجلسات المفتوحة مؤقتاً في الذاكرة
chat_sessions = {}

def extract_text(response):
    # استخراج النص من رد Gemini
    if not response:
        return "⚠ لا يوجد رد."
    if getattr(response, "text", None):
        return response.text
    try:
        cand = response.candidates[0]
        parts = cand.content.parts if getattr(cand, "content", None) else None
        if parts and getattr(parts[0], "text", None):
            return parts[0].text
    except Exception:
        pass
    return "⚠ لا يوجد رد."

# ---------- المسارات ----------

@app.route("/chat", methods=["POST"])
def chat_endpoint():
    # التحقق من وجود العميل
    if not client:
        return jsonify({"error": "Gemini client not initialized"}), 500

    data = request.get_json(silent=True) or {}
    chat_id = data.get("chat_id") or str(uuid.uuid4())  # إنشاء chat_id جديد إذا لم يُرسل
    user_message = data.get("message")

    if not user_message:
        return jsonify({"error": "Missing message"}), 400

    # إنشاء جلسة جديدة إذا لم تكن موجودة
    if chat_id not in chat_sessions:
        chat_sessions[chat_id] = client.chats.create(
            model="gemini-2.5-flash"
        )
        # تخزين عنوان المحادثة في قاعدة البيانات
        with get_db() as conn:
            conn.execute("INSERT INTO chats (id, title) VALUES (?, ?)", (chat_id, user_message))

    # إرسال الرسالة للنموذج
    response = chat_sessions[chat_id].send_message(f"{SYSTEM_PROMPT}\nUser: {user_message}")
    bot_reply = extract_text(response)

    # حفظ الرسالة ورد البوت في قاعدة البيانات
    with get_db() as conn:
        conn.execute("INSERT INTO messages (chat_id, text, isUser) VALUES (?,?,?)", (chat_id, user_message, 1))
        conn.execute("INSERT INTO messages (chat_id, text, isUser) VALUES (?,?,?)", (chat_id, bot_reply, 0))

    return jsonify({"chat_id": chat_id, "reply": bot_reply}), 200

@app.route("/messages/<chat_id>", methods=["GET"])
def get_messages(chat_id):
    # جلب كل الرسائل الخاصة بمحادثة معينة
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM messages WHERE chat_id=? ORDER BY id ASC", (chat_id,)).fetchall()
    return jsonify([dict(r) for r in rows]), 200

@app.route("/chats", methods=["GET"])
def get_chats():
    # جلب جميع المحادثات مع آخر رسالة في كل محادثة
    with get_db() as conn:
        chats = conn.execute("SELECT * FROM chats ORDER BY id DESC").fetchall()

        results = []
        for chat in chats:
            # جلب آخر رسالة لكل محادثة
            last_message_row = conn.execute(
                "SELECT text FROM messages WHERE chat_id = ? ORDER BY id DESC LIMIT 1",
                (chat['id'],)
            ).fetchone()

            last_message = last_message_row['text'] if last_message_row else "No messages yet"

            results.append({
                "id": chat['id'],
                "title": chat['title'],
                "last_message": last_message
            })

    return jsonify(results), 200

@app.route("/chats/<chat_id>", methods=["DELETE"])
def delete_chat(chat_id):
    # حذف محادثة وجميع رسائلها
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM messages WHERE chat_id = ?", (chat_id,))
            conn.execute("DELETE FROM chats WHERE id = ?", (chat_id,))

        return jsonify({"message": "Chat deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------- تشغيل التطبيق ----------
if __name__ == "__main__":

    # تشغيل الخادم على المنفذ 5000 مع تفعيل debug
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
