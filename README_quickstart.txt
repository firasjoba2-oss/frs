# Dental WebApp - دليل التثبيت السريع

## Windows
1) فكّ الضغط عن مجلد المشروع `dental_webapp`.
2) انقر مرتين على `start_windows.bat`.
3) أول مرة سيقوم بإنشاء بيئة افتراضية وتثبيت المتطلبات وتشغيل التطبيق.
4) افتح المتصفح على: http://localhost:5000

إذا ظهرت رسالة PowerShell حول التنفيذ:
- افتح PowerShell كمسؤول واكتب:
  `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned`
ثم أعد تشغيل السكربت.

## macOS / Linux
```bash
cd dental_webapp
chmod +x start.sh
./start.sh
```
ثم افتح المتصفح على: http://localhost:5000

## بيانات الدخول
- البريد: admin@clinic.local
- كلمة المرور: admin123  (غيّرها من ملف .env)

## حلول مشاكل شائعة
- **pip غير معروف**: افتح نافذة جديدة بعد تثبيت Python، أو أعد تثبيت Python مع خيار "Add Python to PATH".
- **فشل بناء باكج**: جرّب `python -m pip install --upgrade pip wheel setuptools` ثم `pip install -r requirements.txt`.
- **المنفذ 5000 مستخدم**: شغّل `python app.py` بعد تعيين متغير `PORT=5050` في `.env`، ثم افتح http://localhost:5050
- **خطأ في الترميز**: تأكد أن أسماء الملفات بقيت كما هي وأنك شغّلت من داخل مجلد `dental_webapp`.
