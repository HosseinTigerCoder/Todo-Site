# Todo List Django 📝

یک اپلیکیشن **مدیریت کارهای روزانه (To-Do List)** ساخته شده با **Django** با امکانات ثبت نام، لاگین و مدیریت کارها.

## ویژگی‌ها ⭐

- ثبت نام و ورود کاربران
- ایجاد، ویرایش، حذف و تکمیل کارها
- تعیین تاریخ یادآوری برای هر کار
- محافظت از صفحات با **LoginRequiredMixin**
- تست‌های پایه برای فرم‌ها و ویوها

---

## نصب و اجرا ⚡

```bash
# کلون کردن پروژه
git clone <URL پروژه>
cd todo-list


# نصب پکیج‌ها
pip install pipenv
pipenv install
# یا با pip: pip install -r requirements.txt

# اعمال مهاجرت‌ها
python manage.py migrate

# اجرای سرور توسعه
python manage.py runserver


دسترسی: http://127.0.0.1:8000/

تست‌ها ✅
# اجرای تست‌های پروژه
python manage.py test
شامل بررسی فرم‌ها، ویوهای اصلی و دسترسی کاربران

ساختار پروژه 📁
todo_list/
├─ core/           # اپ اصلی Todo
├─ accounts/       # اپ کاربران
├─ templates/      # قالب‌ها
├─ todo_list/      # تنظیمات پروژه
└─ manage.py

نکته حرفه‌ای 💡
آماده برای توسعه بیشتر با REST API یا React فرانت‌اند

اجرای دستورات در محیط مجازی
pipenv run python manage.py runserver
```
