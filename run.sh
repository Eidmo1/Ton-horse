#!/bin/bash

echo "🛒 تشغيل Ton Work Bot..."
echo "========================"

# التحقق من Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 غير مثبت"
    exit 1
fi

# تثبيت المكتبات
echo "📦 تثبيت المكتبات..."
pip3 install -r requirements.txt

# تشغيل البوت
echo "🚀 تشغيل البوت..."
python3 bot.py
