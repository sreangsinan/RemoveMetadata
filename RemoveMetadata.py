
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from PIL import Image, ExifTags
import io, os

TOKEN = "8164487760:AAHC2Fl-7pPXgOR81-znwqV9KCzVjNC54_M"  # ដាក់ Token របស់អ្នកនៅទីនេះ

# 📌 ព័ត៌មានណែនាំនៅពេលចាប់ផ្ដើម
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "👋 សួស្តី! ខ្ញុំអាចជួយអ្នក:\n\n"
        "📷 1. ពិនិត្យ Metadata (EXIF) របស់រូបភាព\n"
        "🗑 2. លុប Metadata ដើម្បីការពារទីតាំង និងព័ត៌មានផ្ទាល់ខ្លួន\n\n"
        "➡ សូមផ្ញើរូបភាពមក ខ្ញុំនឹងដំណើរការ!"
    )
    await update.message.reply_text(msg)

# 📌 ទាញ Metadata
def get_metadata(path):
    try:
        img = Image.open(path)
        exif = img.getexif()
        if not exif:
            return None

        data = {}
        for tag_id, value in exif.items():
            tag = ExifTags.TAGS.get(tag_id, tag_id)
            data[tag] = value
        return data
    except:
        return None

# 📌 លុប Metadata
async def remove_metadata(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = await update.message.photo[-1].get_file()
    await photo.download_to_drive("input.jpg")

    meta = get_metadata("input.jpg")

    # បង្ហាញ Metadata មុនលុប
    if meta:
        info_text = "📄 Metadata រកឃើញ៖\n"
        for k, v in meta.items():
            info_text += f"• {k}: {v}\n"
    else:
        info_text = "✅ គ្មាន Metadata នៅក្នុងរូបភាពនេះ។"

    await update.message.reply_text(info_text)

    # បើករូប និងបង្កើតរូបភាពថ្មីដោយមិនមាន Metadata
    img = Image.open("input.jpg")
    img_no_exif = Image.new(img.mode, img.size)
    img_no_exif.putdata(list(img.getdata()))

    buffer = io.BytesIO()
    img_no_exif.save(buffer, format="JPEG")
    buffer.seek(0)

    await update.message.reply_document(buffer, filename="no_exif.jpg")
    os.remove("input.jpg")

# 📌 ចាប់ផ្ដើម Bot
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.PHOTO, remove_metadata))

print("🤖 Bot កំពុងដំណើរការ...")
app.run_polling()
