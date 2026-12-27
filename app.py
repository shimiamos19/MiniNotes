import sys
import os
import json
import random
import uuid

from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QApplication, QWidget, QDialog, QLabel, QLineEdit, QTextEdit,
    QPushButton, QListWidget, QListWidgetItem, QVBoxLayout, QHBoxLayout,
    QMessageBox, QFrame, QCheckBox, QCalendarWidget, QToolButton,
    QComboBox, QStackedWidget, QFileDialog, QSystemTrayIcon,
    QMenu, QStyle, QSizeGrip
)

from PySide6.QtCore import (
    Qt, QDate, QTime, QUrl, QTimer, QLocale, QPoint, QThread, Signal
)

from PySide6.QtGui import QIcon, QDesktopServices, QTextCharFormat, QColor

from updater import check_for_update


APP_VERSION = "1.6.0"
RELEASE_DATE = "01/12/2026"


class UpdateCheckWorker(QThread):
    result_ready = Signal(object)

    def run(self):
        try:
            self.result_ready.emit(check_for_update(APP_VERSION))
        except Exception:
            # Update checks must never prevent the app from starting.
            self.result_ready.emit({"check_error": True})


def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)

    return os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        relative_path
    )


DATA_DIR = os.path.join(
    os.path.expanduser("~"),
    ".local",
    "share",
    "MiniNotes"
)

os.makedirs(DATA_DIR, exist_ok=True)

NOTES_FILE = os.path.join(DATA_DIR, "notes.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")


COLORS = {
    "pink": "#F8DCE5",
    "yellow": "#FFF0B8",
    "green": "#DCEFD9",
    "blue": "#DCEBFA",
    "white": "#FFFFFF"
}


TEXT = {
    "he": {
        "app_subtitle": "המקום הפשוט שלך למחשבות",
        "notes": "הפתקים שלי",
        "welcome": "ברוכים הבאים ל-MiniNotes\n\nבחרו פתק מהרשימה כדי לפתוח אותו.",
        "new_note": "+ יצירת פתק חדש",
        "saved_count": "{n} פתקים שמורים",
        "menu": "תפריט",
        "settings": "הגדרות",
        "about": "מידע על MiniNotes",
        "exit": "יציאה",
        "new": "פתק חדש",
        "edit": "עריכת פתק",
        "title": "כותרת הפתק",
        "title_ph": "כתוב כותרת...",
        "content": "תוכן הפתק",
        "content_ph": "כתוב כאן את המחשבות שלך...",
        "add_due": "להגדיר תאריך ושעה למשימה",
        "date": "תאריך:",
        "time": "שעה:",
        "save": "שמירה",
        "cancel": "ביטול",
        "missing_title": "יש להזין כותרת לפתק.",
        "missing_content": "יש להזין תוכן לפתק.",
        "past_due": "אי אפשר לקבוע משימה למועד שכבר עבר.",
        "edit_note": "עריכת פתק",
        "delete_note": "מחיקת פתק",
        "close": "סגירה",
        "add_calendar": "הוספה ליומן",
        "due": "מועד המשימה",
        "confirm_delete": "האם אתה בטוח שברצונך למחוק את הפתק?",
        "info_text": "אפליקציה לניהול פתקים ומשימות.",
        "settings_title": "הגדרות MiniNotes",
        "language": "שפה",
        "language_help": "בחר את שפת הממשק.",
        "notifications": "התראות",
        "notifications_help": "הצג הודעה במחשב כאשר מגיע מועד של משימה.",
        "enable_notifications": "הפעל התראות על מועדי משימות",
        "appearance": "מראה",
        "theme": "ערכת צבעים",
        "light": "בהירה",
        "dark": "כהה",
        "system": "לפי המערכת",
        "font_size": "גודל גופן",
        "normal": "רגיל",
        "large": "גדול",
        "backup": "גיבוי ושחזור",
        "backup_help": "ייצוא ושחזור של הפתקים שלך.",
        "export_backup": "ייצוא גיבוי",
        "import_backup": "ייבוא גיבוי",
        "information": "מידע ועדכונים",
        "version": "גרסה",
        "last_update": "תאריך עדכון",
        "apply": "החל",
        "ok": "אישור",
        "settings_saved": "ההגדרות נשמרו והוחלו.",
        "save_error": "לא ניתן לשמור את ההגדרות: {error}",
        "backup_exported": "הגיבוי יוצא בהצלחה.",
        "backup_imported": "הגיבוי יובא בהצלחה.",
        "backup_error": "פעולת הגיבוי נכשלה: {error}",
        "choose_backup": "בחר קובץ גיבוי",
        "backup_file": "קובצי JSON (*.json)",
        "calendar_missing": "לפתק הזה לא הוגדרו תאריך ושעה.",
        "calendar_created": "אירוע היומן נוצר ונפתח באפליקציית היומן.",
        "calendar_error": "לא ניתן ליצור אירוע ביומן: {error}",
        "calendar_open_error": "קובץ היומן נוצר, אך לא ניתן לפתוח אותו: {path}",
        "notification_title": "הגיע מועד המשימה",
        "notification_text": "{title}",
        "notification_fallback": "הגיע מועד המשימה: {title}",
        "about_title": "מידע על MiniNotes",
        "no_tray": "התראות שולחן העבודה אינן זמינות במחשב זה.",
        "search_ph": "חיפוש לפי כותרת או תוכן...",
        "sort": "מיון לפי",
        "sort_created": "פתקים חדשים",
        "sort_updated": "עודכנו לאחרונה",
        "sort_due": "מועד המשימה הקרוב",
        "sort_title": "סדר אלפביתי",
        "pin": "נעיצת פתק",
        "unpin": "ביטול נעיצה",
        "summary_notes": "פתקים",
        "summary_upcoming": "משימות קרובות",
        "summary_overdue": "משימות באיחור",
        "empty_title": "עדיין אין לך פתקים",
        "empty_text": "זה הזמן ליצור את הפתק הראשון שלך!",
        "no_results": "לא נמצאו פתקים מתאימים לחיפוש.",
        "show_floating": "הצג על שולחן העבודה",
        "remove_floating": "הסר משולחן העבודה",
        "floating_edit": "עריכה",
        "floating_minimize": "מזעור",
        "floating_restore": "הרחבה",
        "floating_close": "סגירה",
        "floating_notes": "פתקים צפים",
        "no_floating": "אין כרגע פתקים צפים.",
        "floating_minimized": "ממוזער",
        "restore_all": "החזר את כל הפתקים",
        "floating_help": "אפשר להציג פתקים על שולחן העבודה ולהחזיר אותם לכאן.",
        "update_available_title": "עדכון חדש זמין",
        "update_available_text": "גרסה {version} של MiniNotes זמינה להורדה. לחץ על הכפתור כדי לפתוח את קובץ העדכון להורדה ידנית.",
        "update_install": "הורד עדכון",
        "update_later": "מאוחר יותר",
        "update_downloading": "מוריד את העדכון...",
        "update_ready": "העדכון הורד. MiniNotes תיסגר, והמתקין יציג אם ההתקנה הסתיימה בהצלחה.",
        "update_download_error": "הורדת העדכון נכשלה: {error}",
        "update_install_error": "התקנת העדכון נכשלה: {error}",
        "check_updates": "בדוק עדכונים",
        "checking_updates": "בודק אם קיימים עדכונים...",
        "up_to_date": "האפליקציה מעודכנת לגרסה האחרונה.",
        "update_check_error": "לא ניתן לבדוק עדכונים כרגע. בדוק את חיבור האינטרנט ונסה שוב.",
        "calendar_view": "לוח שנה",
        "notes_view": "חזרה לפתקים",
        "calendar_day": "פתקים ומשימות בתאריך",
        "calendar_add": "יצירת פתק לתאריך זה",
        "calendar_empty": "אין פתקים או משימות בתאריך הזה.",
        "calendar_task": "משימה",
        "calendar_note": "פתק",
        "finished_tasks": "מטלות שבוצעו / עבר זמנן",
        "mark_done": "סימון כבוצע",
        "mark_undone": "ביטול סימון ביצוע",
        "task_done": "בוצע",
        "task_overdue": "עבר הזמן",
    },

    "en": {
        "app_subtitle": "A simple place for your thoughts",
        "notes": "My Notes",
        "welcome": "Welcome to MiniNotes\n\nSelect a note from the list to open it.",
        "new_note": "+ Create a new note",
        "saved_count": "{n} notes saved",
        "menu": "Menu",
        "settings": "Settings",
        "about": "About MiniNotes",
        "exit": "Exit",
        "new": "New note",
        "edit": "Edit note",
        "title": "Note title",
        "title_ph": "Enter a title...",
        "content": "Note content",
        "content_ph": "Write your thoughts here...",
        "add_due": "Set a date and time for this task",
        "date": "Date:",
        "time": "Time:",
        "save": "Save",
        "cancel": "Cancel",
        "missing_title": "Please enter a note title.",
        "missing_content": "Please enter note content.",
        "past_due": "A task cannot be scheduled in the past.",
        "edit_note": "Edit note",
        "delete_note": "Delete note",
        "close": "Close",
        "add_calendar": "Add to calendar",
        "due": "Task due",
        "confirm_delete": "Are you sure you want to delete this note?",
        "info_text": "An application for managing notes and tasks.",
        "settings_title": "MiniNotes Settings",
        "language": "Language",
        "language_help": "Choose the interface language.",
        "notifications": "Notifications",
        "notifications_help": "Show a desktop notification when a task is due.",
        "enable_notifications": "Enable task deadline notifications",
        "appearance": "Appearance",
        "theme": "Color theme",
        "light": "Light",
        "dark": "Dark",
        "system": "System default",
        "font_size": "Font size",
        "normal": "Normal",
        "large": "Large",
        "backup": "Backup & Restore",
        "backup_help": "Export and restore your notes.",
        "export_backup": "Export backup",
        "import_backup": "Import backup",
        "information": "Information & Updates",
        "version": "Version",
        "last_update": "Last updated",
        "apply": "Apply",
        "ok": "OK",
        "settings_saved": "Settings saved and applied.",
        "save_error": "Could not save settings: {error}",
        "backup_exported": "Backup exported successfully.",
        "backup_imported": "Backup imported successfully.",
        "backup_error": "Backup operation failed: {error}",
        "choose_backup": "Choose backup file",
        "backup_file": "JSON files (*.json)",
        "calendar_missing": "No date and time were set for this note.",
        "calendar_created": "The calendar event was created and opened.",
        "calendar_error": "Could not create calendar event: {error}",
        "calendar_open_error": "The calendar file was created but could not be opened: {path}",
        "notification_title": "Task is due",
        "notification_text": "{title}",
        "notification_fallback": "Task is due: {title}",
        "about_title": "About MiniNotes",
        "no_tray": "Desktop notifications are not available on this computer.",
        "search_ph": "Search by title or content...",
        "sort": "Sort by",
        "sort_created": "Newest notes",
        "sort_updated": "Recently updated",
        "sort_due": "Upcoming deadline",
        "sort_title": "Alphabetical",
        "pin": "Pin note",
        "unpin": "Unpin note",
        "summary_notes": "Notes",
        "summary_upcoming": "Upcoming tasks",
        "summary_overdue": "Overdue tasks",
        "empty_title": "You don't have any notes yet",
        "empty_text": "Create your first note to get started!",
        "no_results": "No notes match your search.",
        "show_floating": "Show on desktop",
        "remove_floating": "Remove from desktop",
        "floating_edit": "Edit",
        "floating_minimize": "Minimize",
        "floating_restore": "Restore",
        "floating_close": "Close",
        "floating_notes": "Floating notes",
        "no_floating": "There are no floating notes.",
        "floating_minimized": "Minimized",
        "restore_all": "Restore all notes",
        "floating_help": "Show notes on your desktop and restore them here.",
        "update_available_title": "A new update is available",
        "update_available_text": "MiniNotes version {version} is available. Select the button to open the update file for manual download.",
        "update_install": "Download update",
        "update_later": "Later",
        "update_downloading": "Downloading the update...",
        "update_ready": "The update has been downloaded. MiniNotes will close and the installer will report whether installation succeeded.",
        "update_download_error": "The update download failed: {error}",
        "update_install_error": "The update could not be installed: {error}",
        "check_updates": "Check for updates",
        "checking_updates": "Checking for updates...",
        "up_to_date": "MiniNotes is up to date.",
        "update_check_error": "Could not check for updates. Check your internet connection and try again.",
        "calendar_view": "Calendar",
        "notes_view": "Back to notes",
        "calendar_day": "Notes and tasks on",
        "calendar_add": "Create a note for this date",
        "calendar_empty": "No notes or tasks on this date.",
        "calendar_task": "Task",
        "calendar_note": "Note",
        "finished_tasks": "Completed / overdue",
        "mark_done": "Mark as done",
        "mark_undone": "Mark as not done",
        "task_done": "Completed",
        "task_overdue": "Overdue",
    },

    "ru": {
        "app_subtitle": "Простое место для ваших мыслей",
        "notes": "Мои заметки",
        "welcome": "Добро пожаловать в MiniNotes\n\nВыберите заметку из списка.",
        "new_note": "+ Создать заметку",
        "saved_count": "Сохранено заметок: {n}",
        "menu": "Меню",
        "settings": "Настройки",
        "about": "О программе MiniNotes",
        "exit": "Выход",
        "new": "Новая заметка",
        "edit": "Изменить заметку",
        "title": "Заголовок заметки",
        "title_ph": "Введите заголовок...",
        "content": "Текст заметки",
        "content_ph": "Введите текст заметки...",
        "add_due": "Указать дату и время задачи",
        "date": "Дата:",
        "time": "Время:",
        "save": "Сохранить",
        "cancel": "Отмена",
        "missing_title": "Введите заголовок заметки.",
        "missing_content": "Введите текст заметки.",
        "past_due": "Нельзя назначить задачу на прошедшее время.",
        "edit_note": "Изменить заметку",
        "delete_note": "Удалить заметку",
        "close": "Закрыть",
        "add_calendar": "Добавить в календарь",
        "due": "Срок задачи",
        "confirm_delete": "Вы действительно хотите удалить эту заметку?",
        "info_text": "Приложение для управления заметками и задачами.",
        "settings_title": "Настройки MiniNotes",
        "language": "Язык",
        "language_help": "Выберите язык интерфейса.",
        "notifications": "Уведомления",
        "notifications_help": "Показывать уведомление, когда наступает срок задачи.",
        "enable_notifications": "Включить уведомления о сроках задач",
        "appearance": "Внешний вид",
        "theme": "Цветовая тема",
        "light": "Светлая",
        "dark": "Тёмная",
        "system": "Системная",
        "font_size": "Размер шрифта",
        "normal": "Обычный",
        "large": "Большой",
        "backup": "Резервное копирование",
        "backup_help": "Экспорт и восстановление заметок.",
        "export_backup": "Экспортировать копию",
        "import_backup": "Импортировать копию",
        "information": "Информация и обновления",
        "version": "Версия",
        "last_update": "Дата обновления",
        "apply": "Применить",
        "ok": "ОК",
        "settings_saved": "Настройки сохранены и применены.",
        "save_error": "Не удалось сохранить настройки: {error}",
        "backup_exported": "Резервная копия успешно экспортирована.",
        "backup_imported": "Резервная копия успешно импортирована.",
        "backup_error": "Ошибка резервного копирования: {error}",
        "choose_backup": "Выберите файл копии",
        "backup_file": "Файлы JSON (*.json)",
        "calendar_missing": "Для этой заметки не указаны дата и время.",
        "calendar_created": "Событие создано и открыто в календаре.",
        "calendar_error": "Не удалось создать событие: {error}",
        "calendar_open_error": "Файл календаря создан, но не может быть открыт: {path}",
        "notification_title": "Наступил срок задачи",
        "notification_text": "{title}",
        "notification_fallback": "Наступил срок задачи: {title}",
        "about_title": "О программе MiniNotes",
        "no_tray": "Уведомления рабочего стола недоступны на этом компьютере.",
        "search_ph": "Поиск по заголовку или содержанию...",
        "sort": "Сортировка",
        "sort_created": "Сначала новые",
        "sort_updated": "Недавно изменённые",
        "sort_due": "Ближайший срок",
        "sort_title": "По алфавиту",
        "pin": "Закрепить заметку",
        "unpin": "Открепить заметку",
        "summary_notes": "Заметки",
        "summary_upcoming": "Предстоящие задачи",
        "summary_overdue": "Просроченные задачи",
        "empty_title": "У вас пока нет заметок",
        "empty_text": "Создайте свою первую заметку!",
        "no_results": "Заметки не найдены.",
        "show_floating": "Показать на рабочем столе",
        "remove_floating": "Убрать с рабочего стола",
        "floating_edit": "Изменить",
        "floating_minimize": "Свернуть",
        "floating_restore": "Развернуть",
        "floating_close": "Закрыть",
        "floating_notes": "Плавающие заметки",
        "no_floating": "Нет плавающих заметок.",
        "floating_minimized": "Свернуто",
        "restore_all": "Восстановить все заметки",
        "floating_help": "Показывайте заметки на рабочем столе.",
        "update_available_title": "Доступно новое обновление",
        "update_available_text": "Доступна версия MiniNotes {version}. Нажмите кнопку, чтобы открыть файл обновления для ручной загрузки.",
        "update_install": "Скачать обновление",
        "update_later": "Позже",
        "update_downloading": "Загрузка обновления...",
        "update_ready": "Обновление загружено. MiniNotes закроется, а установщик сообщит об успешной или неудачной установке.",
        "update_download_error": "Не удалось загрузить обновление: {error}",
        "update_install_error": "Не удалось установить обновление: {error}",
        "check_updates": "Проверить обновления",
        "checking_updates": "Проверка обновлений...",
        "up_to_date": "У вас установлена последняя версия MiniNotes.",
        "update_check_error": "Не удалось проверить обновления. Проверьте подключение к интернету и повторите попытку.",
        "calendar_view": "Календарь",
        "notes_view": "Назад к заметкам",
        "calendar_day": "Заметки и задачи на",
        "calendar_add": "Создать заметку на эту дату",
        "calendar_empty": "На эту дату нет заметок или задач.",
        "calendar_task": "Задача",
        "calendar_note": "Заметка",
        "finished_tasks": "Выполненные / просроченные",
        "mark_done": "Отметить выполненной",
        "mark_undone": "Отменить выполнение",
        "task_done": "Выполнено",
        "task_overdue": "Просрочено",
    },

    "ar": {
        "app_subtitle": "مكان بسيط لأفكارك",
        "notes": "ملاحظاتي",
        "welcome": "مرحبًا بك في MiniNotes\n\nاختر ملاحظة من القائمة لفتحها.",
        "new_note": "+ إنشاء ملاحظة جديدة",
        "saved_count": "تم حفظ {n} ملاحظات",
        "menu": "القائمة",
        "settings": "الإعدادات",
        "about": "حول MiniNotes",
        "exit": "خروج",
        "new": "ملاحظة جديدة",
        "edit": "تعديل الملاحظة",
        "title": "عنوان الملاحظة",
        "title_ph": "أدخل العنوان...",
        "content": "محتوى الملاحظة",
        "content_ph": "اكتب أفكارك هنا...",
        "add_due": "تحديد تاريخ ووقت للمهمة",
        "date": "التاريخ:",
        "time": "الوقت:",
        "save": "حفظ",
        "cancel": "إلغاء",
        "missing_title": "يرجى إدخال عنوان للملاحظة.",
        "missing_content": "يرجى إدخال محتوى الملاحظة.",
        "past_due": "لا يمكن تحديد موعد في الماضي.",
        "edit_note": "تعديل الملاحظة",
        "delete_note": "حذف الملاحظة",
        "close": "إغلاق",
        "add_calendar": "إضافة إلى التقويم",
        "due": "موعد المهمة",
        "confirm_delete": "هل أنت متأكد أنك تريد حذف هذه الملاحظة؟",
        "info_text": "تطبيق لإدارة الملاحظات والمهام.",
        "settings_title": "إعدادات MiniNotes",
        "language": "اللغة",
        "language_help": "اختر لغة الواجهة.",
        "notifications": "الإشعارات",
        "notifications_help": "اعرض إشعارًا على الكمبيوتر عند حلول موعد المهمة.",
        "enable_notifications": "تفعيل إشعارات مواعيد المهام",
        "appearance": "المظهر",
        "theme": "نمط الألوان",
        "light": "فاتح",
        "dark": "داكن",
        "system": "حسب النظام",
        "font_size": "حجم الخط",
        "normal": "عادي",
        "large": "كبير",
        "backup": "النسخ الاحتياطي والاستعادة",
        "backup_help": "تصدير ملاحظاتك واستعادتها.",
        "export_backup": "تصدير نسخة احتياطية",
        "import_backup": "استيراد نسخة احتياطية",
        "information": "المعلومات والتحديثات",
        "version": "الإصدار",
        "last_update": "تاريخ آخر تحديث",
        "apply": "تطبيق",
        "ok": "موافق",
        "settings_saved": "تم حفظ الإعدادات وتطبيقها.",
        "save_error": "تعذر حفظ الإعدادات: {error}",
        "backup_exported": "تم تصدير النسخة الاحتياطية بنجاح.",
        "backup_imported": "تم استيراد النسخة الاحتياطية بنجاح.",
        "backup_error": "فشلت عملية النسخ الاحتياطي: {error}",
        "choose_backup": "اختر ملف النسخة الاحتياطية",
        "backup_file": "ملفات JSON (*.json)",
        "calendar_missing": "لم يتم تحديد تاريخ ووقت لهذه الملاحظة.",
        "calendar_created": "تم إنشاء حدث التقويم وفتحه.",
        "calendar_error": "تعذر إنشاء حدث في التقويم: {error}",
        "calendar_open_error": "تم إنشاء ملف التقويم، لكن تعذر فتحه: {path}",
        "notification_title": "حان موعد المهمة",
        "notification_text": "{title}",
        "notification_fallback": "حان موعد المهمة: {title}",
        "about_title": "حول MiniNotes",
        "no_tray": "إشعارات سطح المكتب غير متاحة على هذا الكمبيوتر.",
        "search_ph": "البحث حسب العنوان أو المحتوى...",
        "sort": "ترتيب حسب",
        "sort_created": "الأحدث أولاً",
        "sort_updated": "آخر تحديث",
        "sort_due": "أقرب موعد للمهمة",
        "sort_title": "ترتيب أبجدي",
        "pin": "تثبيت الملاحظة",
        "unpin": "إلغاء تثبيت الملاحظة",
        "summary_notes": "ملاحظات",
        "summary_upcoming": "المهام القادمة",
        "summary_overdue": "المهام المتأخرة",
        "empty_title": "ليس لديك ملاحظات بعد",
        "empty_text": "حان الوقت لإنشاء ملاحظتك الأولى!",
        "no_results": "لم يتم العثور على ملاحظات مطابقة.",
        "show_floating": "إظهار على سطح المكتب",
        "remove_floating": "إزالة من سطح المكتب",
        "floating_edit": "تعديل",
        "floating_minimize": "تصغير",
        "floating_restore": "استعادة",
        "floating_close": "إغلاق",
        "floating_notes": "ملاحظات عائمة",
        "no_floating": "لا توجد ملاحظات عائمة حاليًا.",
        "floating_minimized": "مصغّرة",
        "restore_all": "استعادة جميع الملاحظات",
        "floating_help": "اعرض الملاحظات على سطح المكتب وأعدها إلى هنا.",
        "update_available_title": "يتوفر تحديث جديد",
        "update_available_text": "يتوفر الإصدار {version} من MiniNotes. اضغط على الزر لفتح ملف التحديث وتنزيله يدويًا.",
        "update_install": "تنزيل التحديث",
        "update_later": "لاحقًا",
        "update_downloading": "جارٍ تنزيل التحديث...",
        "update_ready": "تم تنزيل التحديث. سيُغلق MiniNotes وسيعرض برنامج التثبيت ما إذا كان التثبيت قد نجح.",
        "update_download_error": "فشل تنزيل التحديث: {error}",
        "update_install_error": "تعذر تثبيت التحديث: {error}",
        "check_updates": "التحقق من وجود تحديثات",
        "checking_updates": "جارٍ التحقق من التحديثات...",
        "up_to_date": "لديك أحدث إصدار من MiniNotes.",
        "update_check_error": "تعذر التحقق من التحديثات. تحقق من اتصال الإنترنت وحاول مرة أخرى.",
        "calendar_view": "التقويم",
        "notes_view": "العودة إلى الملاحظات",
        "calendar_day": "الملاحظات والمهام في",
        "calendar_add": "إنشاء ملاحظة لهذا التاريخ",
        "calendar_empty": "لا توجد ملاحظات أو مهام في هذا التاريخ.",
        "calendar_task": "مهمة",
        "calendar_note": "ملاحظة",
        "finished_tasks": "المكتملة / المتأخرة",
        "mark_done": "تحديد كمكتملة",
        "mark_undone": "إلغاء الإكمال",
        "task_done": "مكتملة",
        "task_overdue": "متأخرة",
    },

    "es": {
        "app_subtitle": "Un lugar sencillo para tus ideas",
        "notes": "Mis notas",
        "welcome": "Te damos la bienvenida a MiniNotes\n\nSelecciona una nota de la lista para abrirla.",
        "new_note": "+ Crear una nota nueva",
        "saved_count": "{n} notas guardadas",
        "menu": "Menú",
        "settings": "Configuración",
        "about": "Acerca de MiniNotes",
        "exit": "Salir",
        "new": "Nueva nota",
        "edit": "Editar nota",
        "title": "Título de la nota",
        "title_ph": "Escribe un título...",
        "content": "Contenido de la nota",
        "content_ph": "Escribe tus ideas aquí...",
        "add_due": "Establecer fecha y hora para esta tarea",
        "date": "Fecha:",
        "time": "Hora:",
        "save": "Guardar",
        "cancel": "Cancelar",
        "missing_title": "Introduce un título para la nota.",
        "missing_content": "Introduce el contenido de la nota.",
        "past_due": "No se puede programar una tarea en el pasado.",
        "edit_note": "Editar nota",
        "delete_note": "Eliminar nota",
        "close": "Cerrar",
        "add_calendar": "Añadir al calendario",
        "due": "Fecha límite",
        "confirm_delete": "¿Seguro que quieres eliminar esta nota?",
        "info_text": "Una aplicación para gestionar notas y tareas.",
        "settings_title": "Configuración de MiniNotes",
        "language": "Idioma",
        "language_help": "Elige el idioma de la interfaz.",
        "notifications": "Notificaciones",
        "notifications_help": "Muestra una notificación cuando llegue la fecha límite de una tarea.",
        "enable_notifications": "Activar notificaciones de tareas",
        "appearance": "Apariencia",
        "theme": "Tema de color",
        "light": "Claro",
        "dark": "Oscuro",
        "system": "Predeterminado del sistema",
        "font_size": "Tamaño de fuente",
        "normal": "Normal",
        "large": "Grande",
        "backup": "Copia de seguridad y restauración",
        "backup_help": "Exporta y restaura tus notas.",
        "export_backup": "Exportar copia de seguridad",
        "import_backup": "Importar copia de seguridad",
        "information": "Información y actualizaciones",
        "version": "Versión",
        "last_update": "Fecha de actualización",
        "apply": "Aplicar",
        "ok": "Aceptar",
        "settings_saved": "La configuración se ha guardado y aplicado.",
        "save_error": "No se pudo guardar la configuración: {error}",
        "backup_exported": "La copia de seguridad se exportó correctamente.",
        "backup_imported": "La copia de seguridad se importó correctamente.",
        "backup_error": "La operación de copia de seguridad falló: {error}",
        "choose_backup": "Selecciona el archivo de copia de seguridad",
        "backup_file": "Archivos JSON (*.json)",
        "calendar_missing": "Esta nota no tiene fecha ni hora.",
        "calendar_created": "El evento del calendario se creó y se abrió.",
        "calendar_error": "No se pudo crear el evento del calendario: {error}",
        "calendar_open_error": "El archivo del calendario se creó, pero no se pudo abrir: {path}",
        "notification_title": "La tarea vence ahora",
        "notification_text": "{title}",
        "notification_fallback": "La tarea vence ahora: {title}",
        "about_title": "Acerca de MiniNotes",
        "no_tray": "Las notificaciones de escritorio no están disponibles en este equipo.",
        "search_ph": "Buscar por título o contenido...",
        "sort": "Ordenar por",
        "sort_created": "Notas más recientes",
        "sort_updated": "Actualizadas recientemente",
        "sort_due": "Próxima fecha límite",
        "sort_title": "Orden alfabético",
        "pin": "Fijar nota",
        "unpin": "Desfijar nota",
        "summary_notes": "Notas",
        "summary_upcoming": "Tareas próximas",
        "summary_overdue": "Tareas vencidas",
        "empty_title": "Todavía no tienes notas",
        "empty_text": "¡Es hora de crear tu primera nota!",
        "no_results": "No se encontraron notas.",
        "show_floating": "Mostrar en el escritorio",
        "remove_floating": "Quitar del escritorio",
        "floating_edit": "Editar",
        "floating_minimize": "Minimizar",
        "floating_restore": "Restaurar",
        "floating_close": "Cerrar",
        "floating_notes": "Notas flotantes",
        "no_floating": "No hay notas flotantes.",
        "floating_minimized": "Minimizada",
        "restore_all": "Restaurar todas las notas",
        "floating_help": "Muestra notas en el escritorio y restáuralas aquí.",
        "update_available_title": "Hay una nueva actualización",
        "update_available_text": "La versión {version} de MiniNotes está disponible. Pulsa el botón para abrir el archivo y descargar la actualización manualmente.",
        "update_install": "Descargar actualización",
        "update_later": "Más tarde",
        "update_downloading": "Descargando la actualización...",
        "update_ready": "La actualización se ha descargado. MiniNotes se cerrará y el instalador indicará si se completó correctamente.",
        "update_download_error": "No se pudo descargar la actualización: {error}",
        "update_install_error": "No se pudo instalar la actualización: {error}",
        "check_updates": "Buscar actualizaciones",
        "checking_updates": "Buscando actualizaciones...",
        "up_to_date": "MiniNotes está actualizado.",
        "update_check_error": "No se pudieron comprobar las actualizaciones. Comprueba tu conexión a Internet e inténtalo de nuevo.",
        "calendar_view": "Calendario",
        "notes_view": "Volver a las notas",
        "calendar_day": "Notas y tareas del",
        "calendar_add": "Crear una nota para esta fecha",
        "calendar_empty": "No hay notas ni tareas en esta fecha.",
        "calendar_task": "Tarea",
        "calendar_note": "Nota",
        "finished_tasks": "Completadas / vencidas",
        "mark_done": "Marcar como hecha",
        "mark_undone": "Marcar como pendiente",
        "task_done": "Completada",
        "task_overdue": "Vencida",
    }
}


DEFAULT_SETTINGS = {
    "language": "he",
    "notifications_enabled": True,
    "theme": "light",
    "font_size": "normal",
    "backup_folder": "",
    "sort_order": "updated"
}

CURRENT_SETTINGS = dict(DEFAULT_SETTINGS)


def tr(key, **kwargs):
    lang = CURRENT_SETTINGS.get("language", "he")

    template = TEXT.get(
        lang,
        TEXT["he"]
    ).get(
        key,
        TEXT["he"].get(key, key)
    )

    return template.format(**kwargs) if kwargs else template


def load_settings():
    result = dict(DEFAULT_SETTINGS)

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)

        if isinstance(saved, dict):
            result.update(saved)

    except (OSError, json.JSONDecodeError):
        pass

    if result.get("language") not in TEXT:
        result["language"] = "he"

    if result.get("sort_order") not in (
        "created", "updated", "due", "title"
    ):
        result["sort_order"] = "updated"

    return result


def save_settings(settings):
    temporary_file = SETTINGS_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            settings,
            file,
            ensure_ascii=False,
            indent=4
        )

    os.replace(temporary_file, SETTINGS_FILE)



LANGUAGE_NAMES = {
    "he": "עברית", "en": "English", "ru": "Русский",
    "ar": "العربية", "es": "Español"
}


def system_language_code():
    code = QLocale.system().name().split("_")[0].lower()
    return code if code in LANGUAGE_NAMES else "en"


def read_installer_language():
    if sys.platform != "win32":
        return None
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\MiniNotes") as key:
            language, _ = winreg.QueryValueEx(key, "Language")
        return language if language in LANGUAGE_NAMES else None
    except (OSError, ImportError):
        return None


def has_saved_language():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)
        return isinstance(saved, dict) and saved.get("language") in LANGUAGE_NAMES
    except (OSError, json.JSONDecodeError):
        return False


class FirstRunLanguageDialog(QDialog):
    UI_TEXT = {
        "he": ("בחירת שפה", "בחרו את שפת הממשק של MiniNotes", "המשך"),
        "en": ("Choose your language", "Choose the MiniNotes interface language", "Continue"),
        "ru": ("Выбор языка", "Выберите язык интерфейса MiniNotes", "Продолжить"),
        "ar": ("اختيار اللغة", "اختر لغة واجهة MiniNotes", "متابعة"),
        "es": ("Elegir idioma", "Elige el idioma de MiniNotes", "Continuar")
    }

    def __init__(self, initial_language="en", parent=None):
        super().__init__(parent)
        self.selected_language = initial_language if initial_language in LANGUAGE_NAMES else "en"
        self.setMinimumWidth(390)
        self.setWindowTitle("MiniNotes")
        layout = QVBoxLayout(self)
        self.title_label = QLabel()
        self.title_label.setStyleSheet("font-size: 21px; font-weight: bold;")
        self.description_label = QLabel()
        self.language_combo = QComboBox()
        for code in ("he", "en", "ru", "ar", "es"):
            self.language_combo.addItem(LANGUAGE_NAMES[code], code)
        index = self.language_combo.findData(self.selected_language)
        self.language_combo.setCurrentIndex(max(0, index))
        self.continue_button = QPushButton()
        self.continue_button.setDefault(True)
        self.continue_button.clicked.connect(self.accept)
        self.language_combo.currentIndexChanged.connect(self.update_language)
        layout.addWidget(self.title_label)
        layout.addWidget(self.description_label)
        layout.addWidget(self.language_combo)
        layout.addWidget(self.continue_button)
        self.update_language()

    def update_language(self):
        self.selected_language = self.language_combo.currentData() or "en"
        title, description, continue_text = self.UI_TEXT[self.selected_language]
        self.title_label.setText(title)
        self.description_label.setText(description)
        self.continue_button.setText(continue_text)
        layout_direction = (
            Qt.LayoutDirection.RightToLeft
            if self.selected_language in ("he", "ar")
            else Qt.LayoutDirection.LeftToRight
        )
        self.setLayoutDirection(layout_direction)

def now_in_app_timezone():
    return datetime.now().replace(
        second=0,
        microsecond=0
    )


def parse_due(value):
    if not value:
        return None

    try:
        return datetime.fromisoformat(value)

    except (ValueError, TypeError):
        return None


def format_due(value):
    due = parse_due(value)

    if due is None:
        return None

    return due.strftime("%d/%m/%Y %H:%M")


def task_status(note, now=None):
    """A note without a due date is not a task."""
    due = parse_due(note.get("due_datetime"))
    if due is None:
        return "note"
    if note.get("completed") is True:
        return "completed"
    if due <= (now if now is not None else now_in_app_timezone()):
        return "overdue"
    return "pending"


def task_status_label(note):
    status = task_status(note)
    if status == "completed":
        return tr("task_done")
    if status == "overdue":
        return tr("task_overdue")
    return ""


def normalize_note(note, used_ids=None):
    if not isinstance(note, dict):
        return None

    if used_ids is None:
        used_ids = set()

    note.setdefault("title", "")
    note.setdefault("content", "")
    note.setdefault("color", "white")
    note.setdefault("due_datetime", None)
    note["completed"] = note.get("completed") is True and parse_due(note["due_datetime"]) is not None
    note.setdefault("pinned", False)

    note.setdefault("floating", False)
    note.setdefault("floating_minimized", False)
    note.setdefault("floating_geometry", None)

    note_id = note.get("id")

    if not note_id or note_id in used_ids:
        note_id = str(uuid.uuid4())
        note["id"] = note_id

    used_ids.add(note_id)

    migration_time = now_in_app_timezone().isoformat(
        timespec="minutes"
    )

    if not note.get("created_at"):
        note["created_at"] = migration_time

    if not note.get("updated_at"):
        note["updated_at"] = note["created_at"]

    if note.get("color") not in COLORS:
        note["color"] = "white"

    if not isinstance(note.get("floating_geometry"), list):
        note["floating_geometry"] = None

    return note


def load_notes():
    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            used_ids = set()
            notes = []

            for note in data:
                normalized = normalize_note(
                    note,
                    used_ids
                )

                if normalized is not None:
                    notes.append(normalized)

            return notes

    except (OSError, json.JSONDecodeError):
        pass

    old_file = os.path.join(DATA_DIR, "notes.txt")
    notes = []

    if os.path.exists(old_file):
        try:
            with open(old_file, "r", encoding="utf-8") as file:
                for line in file:
                    value = line.strip()

                    if value:
                        created = now_in_app_timezone().isoformat(
                            timespec="minutes"
                        )

                        notes.append({
                            "id": str(uuid.uuid4()),
                            "title": value[:35],
                            "content": value,
                            "color": random.choice(list(COLORS)),
                            "due_datetime": None,
                            "completed": False,
                            "pinned": False,
                            "created_at": created,
                            "updated_at": created,
                            "floating": False,
                            "floating_minimized": False,
                            "floating_geometry": None
                        })

        except OSError:
            pass

    return notes


def save_notes(notes):
    temporary_file = NOTES_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            notes,
            file,
            ensure_ascii=False,
            indent=4
        )

    os.replace(temporary_file, NOTES_FILE)


def direction():
    if CURRENT_SETTINGS.get("language") in ("he", "ar"):
        return Qt.LayoutDirection.RightToLeft

    return Qt.LayoutDirection.LeftToRight


def now_qdate():
    current = now_in_app_timezone()

    return QDate(
        current.year,
        current.month,
        current.day
    )


def apply_app_style(app):
    theme = CURRENT_SETTINGS.get("theme", "light")
    size = 16 if CURRENT_SETTINGS.get("font_size") == "large" else 14

    if theme == "system":
        app.setStyleSheet(
            f"QWidget {{ font-family: Arial; font-size: {size}px; }}"
        )
        return

    if theme == "dark":
        bg = "#202938"
        panel = "#2B3748"
        fg = "#F1F5F9"
        accent = "#4389E5"

    else:
        bg = "#F5F8FC"
        panel = "#FFFFFF"
        fg = "#243247"
        accent = "#3478D4"

    app.setStyleSheet(f"""
        QWidget {{
            background-color: {bg};
            color: {fg};
            font-family: Arial;
            font-size: {size}px;
        }}

        QLineEdit, QTextEdit, QTimeEdit,
        QComboBox, QListWidget, QStackedWidget {{
            background-color: {panel};
            border: 1px solid #8798AA;
            border-radius: 8px;
            padding: 7px;
        }}

        QPushButton {{
            background-color: {accent};
            color: white;
            border: none;
            border-radius: 8px;
            padding: 9px 15px;
            font-weight: bold;
        }}

        QPushButton:hover {{
            background-color: #2865B8;
        }}

        QToolButton {{
            background-color: {panel};
            border: 1px solid #8798AA;
            border-radius: 8px;
            padding: 7px 12px;
        }}

        QListWidget::item {{
            padding: 10px;
        }}

        QListWidget::item:selected {{
            background-color: #D7E8FC;
            color: #173B65;
        }}
    """)


def export_ics(note, parent):
    due = parse_due(note.get("due_datetime"))

    if due is None:
        QMessageBox.warning(
            parent,
            tr("add_calendar"),
            tr("calendar_missing")
        )
        return

    end = due + timedelta(hours=1)

    def escape_ics(value):
        return (
            str(value)
            .replace("\\", "\\\\")
            .replace(";", "\\;")
            .replace(",", "\\,")
            .replace("\n", "\\n")
        )

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//MiniNotes//EN",
        "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT",
        f"UID:mininotes-{note.get('id', uuid.uuid4())}@mininotes",
        f"DTSTAMP:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}",
        f"DTSTART:{due.strftime('%Y%m%dT%H%M%S')}",
        f"DTEND:{end.strftime('%Y%m%dT%H%M%S')}",
        f"SUMMARY:{escape_ics(note.get('title', ''))}",
        f"DESCRIPTION:{escape_ics(note.get('content', ''))}",
        "END:VEVENT",
        "END:VCALENDAR",
        ""
    ]

    folder = os.path.join(DATA_DIR, "calendar")
    os.makedirs(folder, exist_ok=True)

    path = os.path.join(
        folder,
        f"MiniNotes_{due.strftime('%Y%m%d_%H%M')}.ics"
    )

    try:
        with open(path, "w", encoding="utf-8", newline="") as file:
            file.write("\r\n".join(lines))

        opened = QDesktopServices.openUrl(
            QUrl.fromLocalFile(path)
        )

        if opened:
            QMessageBox.information(
                parent,
                tr("add_calendar"),
                tr("calendar_created")
            )

        else:
            QMessageBox.warning(
                parent,
                tr("add_calendar"),
                tr("calendar_open_error", path=path)
            )

    except OSError as error:
        QMessageBox.warning(
            parent,
            tr("add_calendar"),
            tr("calendar_error", error=error)
        )
class NoteEditor(QDialog):

    def __init__(self, parent=None, note=None):
        super().__init__(parent)

        self.setLayoutDirection(direction())
        self.setWindowTitle(
            tr("new") if note is None else tr("edit")
        )
        self.setMinimumSize(460, 500)
        self.original_due = parse_due(note.get("due_datetime")) if note else None

        layout = QVBoxLayout(self)

        self.title_label = QLabel(tr("title"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText(tr("title_ph"))

        self.content_label = QLabel(tr("content"))
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText(tr("content_ph"))

        self.due_check = QCheckBox(tr("add_due"))

        self.date_label = QLabel(tr("date"))

        self.date_input = QLineEdit()
        self.date_input.setInputMask("00/00/0000;_")
        self.date_input.setText(
            now_qdate().toString("dd/MM/yyyy")
        )
        self.date_input.setLayoutDirection(
            Qt.LayoutDirection.LeftToRight
        )
        self.date_input.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )
        self.date_input.setMinimumWidth(110)

        self.calendar_button = QPushButton("📅")
        self.calendar_button.setFixedWidth(45)
        self.calendar_button.clicked.connect(
            self.open_calendar
        )

        self.time_label = QLabel(tr("time"))

        self.time_input = QLineEdit()
        self.time_input.setInputMask("00:00;_")
        self.time_input.setLayoutDirection(
            Qt.LayoutDirection.LeftToRight
        )
        self.time_input.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )
        self.time_input.setMinimumWidth(75)
        self.time_input.setMaximumWidth(90)

        current_clock = now_in_app_timezone()

        self.time_input.setText(
            f"{current_clock.hour:02d}:{current_clock.minute:02d}"
        )

        date_time_row = QHBoxLayout()
        date_time_row.setDirection(
            QHBoxLayout.Direction.LeftToRight
        )

        date_time_row.addWidget(self.date_label)
        date_time_row.addWidget(self.date_input)
        date_time_row.addWidget(self.calendar_button)
        date_time_row.addWidget(self.time_label)
        date_time_row.addWidget(self.time_input)

        layout.addWidget(self.title_label)
        layout.addWidget(self.title_input)
        layout.addWidget(self.content_label)
        layout.addWidget(self.content_input, 1)
        layout.addWidget(self.due_check)
        layout.addLayout(date_time_row)

        self.date_input.setEnabled(False)
        self.calendar_button.setEnabled(False)
        self.time_input.setEnabled(False)
        self.date_label.setEnabled(False)
        self.time_label.setEnabled(False)

        self.due_check.toggled.connect(
            self.toggle_due
        )

        if note:
            self.title_input.setText(
                note.get("title", "")
            )

            self.content_input.setPlainText(
                note.get("content", "")
            )

            due = parse_due(
                note.get("due_datetime")
            )

            if due:
                self.due_check.setChecked(True)

                self.date_input.setText(
                    f"{due.day:02d}/{due.month:02d}/{due.year:04d}"
                )

                self.time_input.setText(
                    f"{due.hour:02d}:{due.minute:02d}"
                )

        buttons = QHBoxLayout()

        save_button = QPushButton(tr("save"))
        cancel_button = QPushButton(tr("cancel"))

        save_button.clicked.connect(self.validate)
        cancel_button.clicked.connect(self.reject)

        buttons.addWidget(save_button)
        buttons.addWidget(cancel_button)

        layout.addLayout(buttons)

    def get_selected_date(self):
        return QDate.fromString(
            self.date_input.text(),
            "dd/MM/yyyy"
        )

    def get_selected_time(self):
        return QTime.fromString(
            self.time_input.text(),
            "HH:mm"
        )

    def open_calendar(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("date"))
        dialog.setLayoutDirection(direction())
        dialog.setMinimumWidth(320)

        layout = QVBoxLayout(dialog)

        calendar = QCalendarWidget()
        calendar.setMinimumDate(now_qdate())
        calendar.setLayoutDirection(direction())

        if CURRENT_SETTINGS.get("language") == "he":
            calendar_locale = QLocale(
                QLocale.Language.Hebrew,
                QLocale.Country.Israel
            )

        elif CURRENT_SETTINGS.get("language") == "en":
            calendar_locale = QLocale(
                QLocale.Language.English
            )

        elif CURRENT_SETTINGS.get("language") == "ar":
            calendar_locale = QLocale(
                QLocale.Language.Arabic
            )

        elif CURRENT_SETTINGS.get("language") == "es":
            calendar_locale = QLocale(
                QLocale.Language.Spanish
            )

        else:
            calendar_locale = QLocale(
                QLocale.Language.Russian
            )

        calendar.setLocale(calendar_locale)

        current_date = self.get_selected_date()

        if current_date.isValid():
            calendar.setSelectedDate(current_date)
        else:
            calendar.setSelectedDate(now_qdate())

        calendar.setStyleSheet("""
            QCalendarWidget QWidget {
                background: #FFFFFF;
                color: #243247;
            }

            QCalendarWidget QWidget#qt_calendar_navigationbar {
                background: #1E3A5F;
            }

            QCalendarWidget QToolButton {
                color: white;
                background: transparent;
                padding: 5px;
            }

            QCalendarWidget QAbstractItemView {
                selection-background-color: #3478D4;
                selection-color: white;
            }
        """)

        layout.addWidget(calendar)

        buttons = QHBoxLayout()

        choose_button = QPushButton(tr("ok"))
        cancel_button = QPushButton(tr("cancel"))

        buttons.addWidget(choose_button)
        buttons.addWidget(cancel_button)

        layout.addLayout(buttons)

        choose_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            selected = calendar.selectedDate()

            self.date_input.setText(
                selected.toString("dd/MM/yyyy")
            )

    def toggle_due(self, enabled):
        for widget in (
            self.date_input,
            self.calendar_button,
            self.time_input,
            self.date_label,
            self.time_label
        ):
            widget.setEnabled(enabled)

    def validate(self):
        if not self.title_input.text().strip():
            QMessageBox.warning(
                self,
                tr("title"),
                tr("missing_title")
            )
            return

        if not self.content_input.toPlainText().strip():
            QMessageBox.warning(
                self,
                tr("content"),
                tr("missing_content")
            )
            return

        if self.due_check.isChecked():
            date = self.get_selected_date()
            time = self.get_selected_time()

            if not date.isValid() or not time.isValid():
                QMessageBox.warning(
                    self,
                    tr("date_time"),
                    tr("past_due")
                )
                return

            chosen = datetime(
                date.year(),
                date.month(),
                date.day(),
                time.hour(),
                time.minute()
            )

            if chosen < now_in_app_timezone() and chosen != self.original_due:
                QMessageBox.warning(
                    self,
                    tr("date_time"),
                    tr("past_due")
                )
                return

        self.accept()

    def get_note(self):
        due_value = None
        if self.due_check.isChecked():
            date = self.get_selected_date()
            time = self.get_selected_time()
            due_value = datetime(
                date.year(),
                date.month(),
                date.day(),
                time.hour(),
                time.minute()
            ).isoformat(timespec="minutes")

        return {
            "title": self.title_input.text().strip(),
            "content": self.content_input.toPlainText().strip(),
            "due_datetime": due_value,
            "completed": False
        }


class NoteView(QDialog):

    def __init__(self, note, parent=None):
        super().__init__(parent)

        self.note = note
        self.action = None

        self.setLayoutDirection(direction())
        self.setWindowTitle(
            note.get("title", "MiniNotes")
        )
        self.setMinimumSize(420, 430)

        layout = QVBoxLayout(self)

        paper = QFrame()

        paper.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS.get(note.get('color'), '#FFFFFF')};
                border: 1px solid #D8D2C8;
                border-radius: 12px;
            }}
        """)

        paper_layout = QVBoxLayout(paper)

        title = QLabel(note.get("title", ""))
        title.setWordWrap(True)
        title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            background: transparent;
        """)

        content = QLabel(note.get("content", ""))
        content.setWordWrap(True)

        alignment = (
            Qt.AlignmentFlag.AlignRight
            if direction() == Qt.LayoutDirection.RightToLeft
            else Qt.AlignmentFlag.AlignLeft
        )

        content.setAlignment(
            Qt.AlignmentFlag.AlignTop | alignment
        )
        content.setStyleSheet("background: transparent;")

        paper_layout.addWidget(title)
        paper_layout.addWidget(content, 1)

        due = format_due(note.get("due_datetime"))

        if due:
            due_label = QLabel(f"{tr('due')}: {due}")
            due_label.setStyleSheet(
                "background: transparent; font-weight: bold;"
            )
            paper_layout.addWidget(due_label)

        layout.addWidget(paper, 1)

        buttons = QHBoxLayout()

        edit_button = QPushButton(tr("edit_note"))
        delete_button = QPushButton(tr("delete_note"))
        close_button = QPushButton(tr("close"))

        pin_text = (
            tr("unpin")
            if note.get("pinned", False)
            else tr("pin")
        )

        pin_button = QPushButton(pin_text)

        floating_text = (
            tr("remove_floating")
            if note.get("floating", False)
            else tr("show_floating")
        )

        floating_button = QPushButton(floating_text)

        edit_button.clicked.connect(
            lambda: self.finish("edit")
        )

        delete_button.clicked.connect(
            lambda: self.finish("delete")
        )

        pin_button.clicked.connect(
            lambda: self.finish("toggle_pin")
        )

        floating_button.clicked.connect(
            lambda: self.finish("toggle_float")
        )

        close_button.clicked.connect(self.reject)

        buttons.addWidget(edit_button)
        buttons.addWidget(delete_button)
        buttons.addWidget(pin_button)
        buttons.addWidget(floating_button)

        if note.get("due_datetime"):
            calendar_button = QPushButton(tr("add_calendar"))
            calendar_button.clicked.connect(
                lambda: export_ics(note, self)
            )
            buttons.addWidget(calendar_button)

        buttons.addWidget(close_button)
        layout.addLayout(buttons)

    def finish(self, action):
        self.action = action
        self.accept()


class FloatingNote(QWidget):

    def __init__(self, parent, note):
        flags = (
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )

        super().__init__(None, flags)

        self.main_window = parent
        self.note_id = note["id"]
        self.allow_close = False
        self.drag_position = None

        self.setAttribute(
            Qt.WidgetAttribute.WA_DeleteOnClose,
            False
        )

        self.setWindowTitle(
            note.get("title", "MiniNotes")
        )

        self.setMinimumSize(230, 180)
        self.resize(300, 260)

        self.create_interface(note)

        geometry = note.get("floating_geometry")

        if (
            isinstance(geometry, list)
            and len(geometry) == 4
        ):
            try:
                x, y, width, height = map(int, geometry)

                self.setGeometry(
                    x,
                    y,
                    max(230, width),
                    max(180, height)
                )

            except (TypeError, ValueError):
                self.move(100, 100)

        else:
            offset = len(parent.floating_windows) * 30
            self.move(100 + offset, 100 + offset)

        self.normal_geometry = self.geometry()
        self.is_collapsed = False

        self.geometry_timer = QTimer(self)
        self.geometry_timer.setSingleShot(True)
        self.geometry_timer.timeout.connect(
            self.save_geometry
        )

    def create_interface(self, note):
        root = QVBoxLayout(self)
        self.root_layout = root
        root.setContentsMargins(9, 8, 9, 5)
        root.setSpacing(4)

        paper = QFrame()
        paper.setObjectName("floatingPaper")

        color = COLORS.get(
            note.get("color"),
            "#FFFFFF"
        )

        paper.setStyleSheet(f"""
            QFrame#floatingPaper {{
                background-color: {color};
                border: 1px solid #D0C8BD;
                border-radius: 12px;
            }}

            QLabel {{
                background: transparent;
                color: #243247;
            }}

            QPushButton {{
                background-color: rgba(255,255,255,190);
                color: #243247;
                border: 1px solid rgba(100,100,100,70);
                border-radius: 6px;
                padding: 4px 7px;
                font-size: 12px;
            }}

            QPushButton:hover {{
                background-color: white;
            }}
        """)

        paper_layout = QVBoxLayout(paper)
        self.paper_layout = paper_layout
        paper_layout.setContentsMargins(10, 8, 10, 8)
        paper_layout.setSpacing(7)

        header = QHBoxLayout()

        self.title_label = QLabel()
        self.title_label.setWordWrap(True)
        self.title_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
        """)

        self.edit_button = QPushButton(tr("floating_edit"))
        self.minimize_button = QPushButton("−")
        self.close_button = QPushButton("×")

        self.minimize_button.setToolTip(
            tr("floating_minimize")
        )

        self.close_button.setToolTip(
            tr("floating_close")
        )

        self.edit_button.clicked.connect(
            self.edit_note
        )

        self.minimize_button.clicked.connect(
            self.toggle_minimized
        )

        self.close_button.clicked.connect(
            self.remove_note
        )

        header.addWidget(self.title_label, 1)
        header.addWidget(self.edit_button)
        header.addWidget(self.minimize_button)
        header.addWidget(self.close_button)

        paper_layout.addLayout(header)

        self.content_label = QLabel()
        self.content_label.setWordWrap(True)
        self.content_label.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )
        self.content_label.setStyleSheet(
            "font-size: 14px;"
        )

        paper_layout.addWidget(
            self.content_label,
            1
        )

        self.due_label = QLabel()
        self.due_label.setStyleSheet(
            "font-weight: bold; font-size: 12px;"
        )

        paper_layout.addWidget(self.due_label)
        self.done_button = QPushButton(tr("mark_done"))
        self.done_button.clicked.connect(
            lambda: self.main_window.toggle_task_completion(self.note_id)
        )
        paper_layout.addWidget(self.done_button)

        root.addWidget(paper, 1)

        resize_row = QHBoxLayout()
        resize_row.addStretch()

        resize_grip = QSizeGrip(self)
        resize_row.addWidget(resize_grip)

        root.addLayout(resize_row)
        self.resize_grip = resize_grip

        self.update_note(note)

    def update_note(self, note):
        self.title_label.setText(
            note.get("title", "")
        )

        self.content_label.setText(
            note.get("content", "")
        )

        self.setWindowTitle(
            note.get("title", "MiniNotes")
        )

        due = format_due(
            note.get("due_datetime")
        )

        status = task_status_label(note)
        self.due_label.setText(
            f"{tr('due')}: {due}" + (f"  ·  {status}" if status else "") if due else ""
        )

        self.done_button.setText(
            tr("mark_undone") if note.get("completed") is True else tr("mark_done")
        )
        self.done_button.setVisible(bool(due) and not getattr(self, "is_collapsed", False))
        self.setLayoutDirection(direction())

        color = COLORS.get(
            note.get("color"),
            "#FFFFFF"
        )

        paper = self.findChild(
            QFrame,
            "floatingPaper"
        )

        if paper:
            paper.setStyleSheet(f"""
                QFrame#floatingPaper {{
                    background-color: {color};
                    border: 1px solid #D0C8BD;
                    border-radius: 12px;
                }}

                QLabel {{
                    background: transparent;
                    color: #243247;
                }}

                QPushButton {{
                    background-color: rgba(255,255,255,190);
                    color: #243247;
                    border: 1px solid rgba(100,100,100,70);
                    border-radius: 6px;
                    padding: 4px 7px;
                    font-size: 12px;
                }}

                QPushButton:hover {{
                    background-color: white;
                }}
            """)

    def edit_note(self):
        self.main_window.edit_note_by_id(
            self.note_id
        )

    def minimize_note(self):
        self.main_window.minimize_floating_note(
            self.note_id
        )

    def toggle_minimized(self):
        if self.is_collapsed:
            self.main_window.restore_floating_note(
                self.note_id
            )
        else:
            self.main_window.minimize_floating_note(
                self.note_id
            )

    def collapse_note(self):
        if self.is_collapsed:
            self.show()
            return

        self.geometry_timer.stop()
        self.normal_geometry = self.geometry()
        self.save_geometry()
        self.is_collapsed = True

        self.edit_button.hide()
        self.content_label.hide()
        self.due_label.hide()
        self.done_button.hide()
        self.resize_grip.hide()

        self.minimize_button.setText("↗")
        self.minimize_button.setToolTip(tr("floating_restore"))

        self.title_label.setWordWrap(False)
        self.root_layout.setContentsMargins(5, 4, 5, 4)
        self.root_layout.setSpacing(0)
        self.paper_layout.setContentsMargins(8, 4, 8, 4)
        self.paper_layout.setSpacing(0)

        self.setMinimumSize(190, 42)
        self.setMaximumHeight(58)
        self.resize(max(230, self.width()), 54)

        self.show()
        self.raise_()

    def expand_note(self):
        if not self.is_collapsed:
            self.show()
            return

        self.is_collapsed = False
        self.setMaximumHeight(16777215)
        self.setMinimumSize(230, 180)

        self.edit_button.show()
        self.content_label.show()
        self.due_label.show()
        note = self.main_window.get_note_by_id(self.note_id)
        self.done_button.setVisible(bool(note and parse_due(note.get("due_datetime"))))
        self.resize_grip.show()

        self.minimize_button.setText("−")
        self.minimize_button.setToolTip(tr("floating_minimize"))

        self.title_label.setWordWrap(True)
        self.root_layout.setContentsMargins(9, 8, 9, 5)
        self.root_layout.setSpacing(4)
        self.paper_layout.setContentsMargins(10, 8, 10, 8)
        self.paper_layout.setSpacing(7)

        if self.normal_geometry is not None:
            self.setGeometry(self.normal_geometry)

        self.show()
        self.raise_()
        self.activateWindow()
        self.geometry_timer.start(300)

    def remove_note(self):
        self.main_window.stop_floating_note(
            self.note_id
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

            event.accept()

    def mouseMoveEvent(self, event):
        if (
            self.drag_position is not None
            and event.buttons() & Qt.MouseButton.LeftButton
        ):
            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )

            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_position = None
        self.geometry_timer.start(400)
        event.accept()

    def moveEvent(self, event):
        super().moveEvent(event)

        if hasattr(self, "geometry_timer"):
            self.geometry_timer.start(400)

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "geometry_timer"):
            self.geometry_timer.start(400)

    def save_geometry(self):
        if self.is_collapsed:
            return

        self.normal_geometry = self.geometry()
        self.main_window.update_floating_geometry(
            self.note_id,
            self.geometry()
        )

    def shutdown(self):
        self.allow_close = True

        if hasattr(self, "geometry_timer"):
            self.geometry_timer.stop()

        self.save_geometry()
        self.close()

    def closeEvent(self, event):
        if not self.allow_close:
            self.main_window.stop_floating_note(
                self.note_id
            )

        event.accept()
class SettingsDialog(QDialog):

    def __init__(self, settings, parent=None):
        super().__init__(parent)

        self.settings = settings
        self.applied = dict(settings)

        self.setWindowTitle(tr("settings_title"))
        self.setMinimumSize(720, 470)
        self.setLayoutDirection(direction())

        root = QVBoxLayout(self)

        self.heading = QLabel(tr("settings_title"))
        self.heading.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

        root.addWidget(self.heading)

        body = QHBoxLayout()

        self.navigation = QListWidget()
        self.navigation.setMaximumWidth(180)

        self.stack = QStackedWidget()

        body.addWidget(self.navigation)
        body.addWidget(self.stack, 1)

        root.addLayout(body, 1)

        self.pages = {}
        self.build_pages()

        self.navigation.currentRowChanged.connect(
            self.stack.setCurrentIndex
        )

        self.navigation.setCurrentRow(0)

        self.page_keys = [
            "language",
            "notifications",
            "appearance",
            "backup",
            "information"
        ]

        buttons = QHBoxLayout()

        self.apply_btn = QPushButton(tr("apply"))
        self.ok_btn = QPushButton(tr("ok"))
        self.close_btn = QPushButton(tr("close"))

        self.apply_btn.clicked.connect(
            self.apply_settings
        )

        self.ok_btn.clicked.connect(
            self.accept_settings
        )

        self.close_btn.clicked.connect(
            self.reject
        )

        buttons.addWidget(self.apply_btn)
        buttons.addWidget(self.ok_btn)
        buttons.addWidget(self.close_btn)

        root.addLayout(buttons)

    def add_page(self, key, title):
        page = QWidget()
        layout = QVBoxLayout(page)

        label = QLabel(title)
        label.setWordWrap(True)

        layout.addWidget(label)

        self.navigation.addItem(title)
        self.stack.addWidget(page)

        self.pages[key] = (
            page,
            layout,
            label
        )

        return layout

    def build_pages(self):

        # שפה
        layout = self.add_page(
            "language",
            tr("language")
        )

        self.language_help = QLabel(
            tr("language_help")
        )

        layout.addWidget(self.language_help)

        self.language_combo = QComboBox()
        self.language_combo.addItem(
            "עברית",
            "he"
        )
        self.language_combo.addItem(
            "English",
            "en"
        )
        self.language_combo.addItem(
            "Русский",
            "ru"
        )

        self.language_combo.addItem(
            "العربية",
            "ar"
        )
        self.language_combo.addItem(
            "Español",
            "es"
        )

        index = self.language_combo.findData(
            self.settings.get("language", "he")
        )

        self.language_combo.setCurrentIndex(
            max(0, index)
        )

        layout.addWidget(self.language_combo)
        layout.addStretch()

        # התראות
        layout = self.add_page(
            "notifications",
            tr("notifications")
        )

        self.notifications_help = QLabel(
            tr("notifications_help")
        )

        self.notifications_help.setWordWrap(True)
        layout.addWidget(self.notifications_help)

        self.notifications_check = QCheckBox(
            tr("enable_notifications")
        )

        self.notifications_check.setChecked(
            self.settings.get(
                "notifications_enabled",
                True
            )
        )

        layout.addWidget(self.notifications_check)
        layout.addStretch()

        # מראה
        layout = self.add_page(
            "appearance",
            tr("appearance")
        )

        self.theme_label = QLabel(tr("theme"))
        layout.addWidget(self.theme_label)

        self.theme_combo = QComboBox()

        self.theme_combo.addItem(
            tr("light"),
            "light"
        )
        self.theme_combo.addItem(
            tr("dark"),
            "dark"
        )
        self.theme_combo.addItem(
            tr("system"),
            "system"
        )

        index = self.theme_combo.findData(
            self.settings.get("theme", "light")
        )

        self.theme_combo.setCurrentIndex(
            max(0, index)
        )

        layout.addWidget(self.theme_combo)

        self.font_label = QLabel(tr("font_size"))
        layout.addWidget(self.font_label)

        self.font_combo = QComboBox()

        self.font_combo.addItem(
            tr("normal"),
            "normal"
        )
        self.font_combo.addItem(
            tr("large"),
            "large"
        )

        index = self.font_combo.findData(
            self.settings.get("font_size", "normal")
        )

        self.font_combo.setCurrentIndex(
            max(0, index)
        )

        layout.addWidget(self.font_combo)
        layout.addStretch()

        # גיבוי ושחזור
        layout = self.add_page(
            "backup",
            tr("backup")
        )

        self.backup_help = QLabel(
            tr("backup_help")
        )

        layout.addWidget(self.backup_help)

        self.export_btn = QPushButton(
            tr("export_backup")
        )

        self.import_btn = QPushButton(
            tr("import_backup")
        )

        self.export_btn.clicked.connect(
            self.export_backup
        )

        self.import_btn.clicked.connect(
            self.import_backup
        )

        layout.addWidget(self.export_btn)
        layout.addWidget(self.import_btn)
        layout.addStretch()

        # מידע ועדכונים
        layout = self.add_page(
            "information",
            tr("information")
        )

        self.version_label = QLabel(
            f"{tr('version')}: {APP_VERSION}"
        )

        self.release_label = QLabel(
            f"{tr('last_update')}: {RELEASE_DATE}"
        )

        layout.addWidget(self.version_label)
        layout.addWidget(self.release_label)

        self.check_updates_button = QPushButton(
            tr("check_updates")
        )
        self.check_updates_button.clicked.connect(
            lambda: self.parent().start_update_check(
                manual=True,
                dialog_parent=self
            )
        )
        layout.addWidget(self.check_updates_button)
        layout.addStretch()

    def collect(self):
        return {
            **self.applied,
            "language": self.language_combo.currentData(),
            "notifications_enabled": (
                self.notifications_check.isChecked()
            ),
            "theme": self.theme_combo.currentData(),
            "font_size": self.font_combo.currentData()
        }

    def apply_settings(self):
        new_settings = self.collect()

        try:
            save_settings(new_settings)

        except OSError as error:
            QMessageBox.critical(
                self,
                tr("settings_title"),
                tr("save_error", error=error)
            )
            return False

        self.settings.clear()
        self.settings.update(new_settings)

        self.applied = dict(new_settings)

        global CURRENT_SETTINGS

        CURRENT_SETTINGS.clear()
        CURRENT_SETTINGS.update(new_settings)

        self.parent().settings_changed()

        self.retranslate_dialog()

        QMessageBox.information(
            self,
            tr("settings_title"),
            tr("settings_saved")
        )

        return True

    def retranslate_dialog(self):
        self.setLayoutDirection(direction())
        self.setWindowTitle(tr("settings_title"))
        self.heading.setText(tr("settings_title"))

        page_names = [
            "language",
            "notifications",
            "appearance",
            "backup",
            "information"
        ]

        for index, key in enumerate(self.page_keys):
            title = tr(key)

            self.navigation.item(index).setText(title)

            self.pages[page_names[index]][2].setText(
                title
            )

        self.language_help.setText(
            tr("language_help")
        )

        self.notifications_help.setText(
            tr("notifications_help")
        )

        self.notifications_check.setText(
            tr("enable_notifications")
        )

        self.apply_btn.setText(tr("apply"))
        self.ok_btn.setText(tr("ok"))
        self.close_btn.setText(tr("close"))
        self.check_updates_button.setText(tr("check_updates"))

        self.theme_label.setText(tr("theme"))
        self.font_label.setText(tr("font_size"))

        self.export_btn.setText(
            tr("export_backup")
        )

        self.import_btn.setText(
            tr("import_backup")
        )

        self.theme_combo.setItemText(
            0,
            tr("light")
        )

        self.theme_combo.setItemText(
            1,
            tr("dark")
        )

        self.theme_combo.setItemText(
            2,
            tr("system")
        )

        self.font_combo.setItemText(
            0,
            tr("normal")
        )

        self.font_combo.setItemText(
            1,
            tr("large")
        )

        self.backup_help.setText(
            tr("backup_help")
        )

        self.version_label.setText(
            f"{tr('version')}: {APP_VERSION}"
        )

        self.release_label.setText(
            f"{tr('last_update')}: {RELEASE_DATE}"
        )

    def accept_settings(self):
        if self.apply_settings():
            self.accept()

    def reject(self):
        self.settings.clear()
        self.settings.update(self.applied)

        global CURRENT_SETTINGS

        CURRENT_SETTINGS.clear()
        CURRENT_SETTINGS.update(self.applied)

        self.parent().settings_changed()

        super().reject()

    def export_backup(self):
        folder = (
            self.settings.get("backup_folder")
            or DATA_DIR
        )

        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("export_backup"),
            os.path.join(
                folder,
                "MiniNotes_backup.json"
            ),
            tr("backup_file")
        )

        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(
                    self.parent().notes,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            QMessageBox.information(
                self,
                tr("backup"),
                tr("backup_exported")
            )

        except (OSError, TypeError) as error:
            QMessageBox.warning(
                self,
                tr("backup"),
                tr("backup_error", error=error)
            )

    def import_backup(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            tr("choose_backup"),
            "",
            tr("backup_file")        )

        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                imported_notes = json.load(file)

            if (
                not isinstance(imported_notes, list)
                or any(
                    not isinstance(note, dict)
                    for note in imported_notes
                )
            ):
                raise ValueError(
                    "Invalid backup format"
                )

            used_ids = set()
            notes = []

            for note in imported_notes:
                normalized = normalize_note(
                    note,
                    used_ids
                )

                if normalized is not None:
                    notes.append(normalized)

            self.parent().close_all_floating_windows()

            self.parent().notes = notes

            self.parent().save_notes()
            self.parent().restore_floating_notes()
            self.parent().refresh_notes()
            self.parent().build_tray_menu()

            QMessageBox.information(
                self,
                tr("backup"),
                tr("backup_imported")
            )

        except (
            OSError,
            json.JSONDecodeError,
            ValueError
        ) as error:
            QMessageBox.warning(
                self,
                tr("backup"),
                tr("backup_error", error=error)
            )


class MiniNotes(QWidget):
    def __init__(self):
        super().__init__()

        self.settings = load_settings()

        CURRENT_SETTINGS.clear()
        CURRENT_SETTINGS.update(self.settings)

        self.notes = load_notes()
        self.notified = set()

        self.floating_windows = {}
        self.shutting_down = False

        self.setWindowTitle("MiniNotes")
        self.setMinimumSize(850, 620)
        self.setLayoutDirection(direction())

        self.setWindowIcon(
            QIcon(resource_path("mininotes.png"))
        )

        # יצירת הממשק
        self.create_interface()
        # יצירת סמל מגש המערכת לפני רענון הפתקים
        self.tray = QSystemTrayIcon(self)

        if not self.windowIcon().isNull():
            tray_icon = self.windowIcon()
        else:
            tray_icon = QApplication.style().standardIcon(
                QStyle.StandardPixmap.SP_ComputerIcon
            )

        self.tray.setIcon(tray_icon)

        self.tray.setVisible(
            QSystemTrayIcon.isSystemTrayAvailable()
        )

        self.tray.activated.connect(
            self.tray_activated
        )

        # כעת ניתן לרענן את הפתקים בבטחה
        self.refresh_notes()

        self.build_tray_menu()

        # הפעלת מערכת ההתראות
        self.notification_timer = QTimer(self)

        self.notification_timer.timeout.connect(
            self.check_notifications
        )

        self.notification_timer.start(15000)

        self.apply_style()

        # שחזור פתקים צפים לאחר טעינת הממשק
        QTimer.singleShot(
            300,
            self.restore_floating_notes
        )

        # Check for a newer official release after the interface has loaded.
        self.available_update = None
        QTimer.singleShot(3500, self.start_update_check)

    def start_update_check(self, manual=False, dialog_parent=None):
        worker = getattr(self, "update_check_worker", None)
        if worker is not None and worker.isRunning():
            return

        if manual and dialog_parent is not None:
            dialog_parent.check_updates_button.setEnabled(False)
            dialog_parent.check_updates_button.setText(
                tr("checking_updates")
            )

        self.update_check_worker = UpdateCheckWorker(self)
        self.update_check_worker.result_ready.connect(
            lambda result: self.handle_update_check(
                result,
                manual=manual,
                dialog_parent=dialog_parent
            )
        )
        self.update_check_worker.start()

    def handle_update_check(
        self,
        update_info,
        manual=False,
        dialog_parent=None
    ):
        if manual and dialog_parent is not None:
            dialog_parent.check_updates_button.setEnabled(True)
            dialog_parent.check_updates_button.setText(
                tr("check_updates")
            )

        message_parent = dialog_parent or self

        if isinstance(update_info, dict) and update_info.get("check_error"):
            if manual:
                QMessageBox.warning(
                    message_parent,
                    tr("update_available_title"),
                    tr("update_check_error")
                )
            return

        if not update_info:
            if manual:
                QMessageBox.information(
                    message_parent,
                    tr("information"),
                    tr("up_to_date")
                )
            return

        self.available_update = update_info

        dialog = QMessageBox(message_parent)
        dialog.setIcon(QMessageBox.Icon.Information)
        dialog.setWindowTitle(tr("update_available_title"))
        dialog.setText(
            tr(
                "update_available_text",
                version=update_info["version"]
            )
        )

        release_notes = (update_info.get("notes") or "").strip()
        if release_notes:
            dialog.setInformativeText(release_notes[:1500])

        download_button = dialog.addButton(
            tr("update_install"),
            QMessageBox.ButtonRole.AcceptRole
        )
        dialog.addButton(
            tr("update_later"),
            QMessageBox.ButtonRole.RejectRole
        )

        dialog.exec()

        if dialog.clickedButton() == download_button:
            download_url = update_info.get("url")
            if download_url:
                QDesktopServices.openUrl(QUrl(download_url))

    def create_interface(self):

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(12)

        # כותרת עליונה
        header = QHBoxLayout()

        self.menu_button = QToolButton()
        self.menu_button.setText("☰")

        self.menu_button.clicked.connect(
            self.show_main_menu
        )

        header.addWidget(self.menu_button)
        header.addStretch()

        self.title_label = QLabel()
        self.title_label.setPixmap(
            QIcon(resource_path("mininotes.png")).pixmap(48, 48)
        )
        self.title_label.setFixedSize(48, 48)
        self.title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.title_label.setToolTip("MiniNotes")

        header.addWidget(self.title_label)

        header.addStretch()
        header.addSpacing(45)

        root.addLayout(header)

        self.subtitle_label = QLabel(
            tr("app_subtitle")
        )

        self.subtitle_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        root.addWidget(self.subtitle_label)

        # אזור סיכום
        summary_layout = QHBoxLayout()

        self.total_summary = QLabel()
        self.upcoming_summary = QLabel()
        self.overdue_summary = QLabel()

        for label in (
            self.total_summary,
            self.upcoming_summary,
            self.overdue_summary
        ):
            label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            label.setMinimumHeight(48)

            label.setStyleSheet("""
                QLabel {
                    background-color: #FFFFFF;
                    border: 1px solid #D8E1EC;
                    border-radius: 9px;
                    padding: 8px;
                    font-weight: bold;
                }
            """)

            summary_layout.addWidget(label)

        root.addLayout(summary_layout)

        # חיפוש
        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            tr("search_ph")
        )

        self.search_input.setClearButtonEnabled(True)

        self.search_input.textChanged.connect(
            self.refresh_notes
        )

        root.addWidget(self.search_input)

        # מיון
        sort_layout = QHBoxLayout()

        self.sort_label = QLabel(tr("sort"))

        self.sort_combo = QComboBox()

        self.sort_combo.addItem(
            tr("sort_updated"),
            "updated"
        )

        self.sort_combo.addItem(
            tr("sort_created"),
            "created"
        )

        self.sort_combo.addItem(
            tr("sort_due"),
            "due"
        )

        self.sort_combo.addItem(
            tr("sort_title"),
            "title"
        )

        current_sort = self.settings.get(
            "sort_order",
            "updated"
        )

        sort_index = self.sort_combo.findData(
            current_sort
        )

        self.sort_combo.setCurrentIndex(
            max(0, sort_index)
        )

        self.sort_combo.currentIndexChanged.connect(
            self.change_sort
        )

        sort_layout.addWidget(self.sort_label)
        sort_layout.addWidget(self.sort_combo)
        self.calendar_view_button = QPushButton(tr("calendar_view"))
        self.calendar_view_button.clicked.connect(self.toggle_calendar_view)
        sort_layout.addWidget(self.calendar_view_button)
        sort_layout.addStretch()

        root.addLayout(sort_layout)

        # אזור תוכן
        content = QHBoxLayout()

        self.notes_list = QListWidget()
        self.notes_list.setMinimumWidth(190)

        self.notes_list.itemClicked.connect(
            self.show_note_in_dashboard
        )

        self.notes_list.itemDoubleClicked.connect(
            self.open_note_floating
        )

        self.notes_label = QLabel(tr("notes"))

        right_panel = QVBoxLayout()

        right_panel.addWidget(self.notes_label)
        right_panel.addWidget(self.notes_list, 1)

        self.finished_label = QLabel(tr("finished_tasks"))
        self.finished_label.setWordWrap(True)
        self.finished_list = QListWidget()
        self.finished_list.setMinimumWidth(190)
        self.finished_list.itemClicked.connect(self.show_note_in_dashboard)
        self.finished_list.itemDoubleClicked.connect(self.open_note_floating)
        finished_panel = QVBoxLayout()
        finished_panel.addWidget(self.finished_label)
        finished_panel.addWidget(self.finished_list, 1)

        self.note_panel = QFrame()
        self.note_panel.setObjectName("dashboardNotePanel")
        self.note_panel.setStyleSheet("""
            QFrame#dashboardNotePanel {
                background: #FFFFFF;
                border: 1px solid #D8E1EC;
                border-radius: 10px;
            }
            QLabel {
                background: transparent;
                border: none;
            }
        """)

        preview_layout = QVBoxLayout(self.note_panel)
        preview_layout.setContentsMargins(20, 18, 20, 18)
        preview_layout.setSpacing(12)

        self.welcome_label = QLabel()
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_label.setWordWrap(True)
        self.welcome_label.setStyleSheet(
            "font-size: 18px; padding: 25px; border: none;"
        )

        self.preview_title = QLabel()
        self.preview_title.setWordWrap(True)
        self.preview_title.setStyleSheet(
            "font-size: 22px; font-weight: bold; border: none;"
        )

        self.preview_content = QLabel()
        self.preview_content.setWordWrap(True)
        self.preview_content.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight
        )
        self.preview_content.setStyleSheet(
            "font-size: 16px; border: none;"
        )

        self.preview_due = QLabel()
        self.preview_due.setStyleSheet(
            "font-weight: bold; border: none;"
        )

        preview_buttons = QHBoxLayout()
        self.preview_edit_button = QPushButton(tr("edit_note"))
        self.preview_pin_button = QPushButton(tr("pin"))
        self.preview_delete_button = QPushButton(tr("delete_note"))
        self.preview_calendar_button = QPushButton(tr("add_calendar"))
        self.preview_done_button = QPushButton(tr("mark_done"))
        self.preview_done_button.clicked.connect(self.toggle_selected_completion)

        self.preview_edit_button.clicked.connect(self.edit_selected_note)
        self.preview_pin_button.clicked.connect(self.toggle_selected_pin)
        self.preview_delete_button.clicked.connect(self.delete_selected_note)
        self.preview_calendar_button.clicked.connect(self.add_selected_to_calendar)

        preview_buttons.addWidget(self.preview_edit_button)
        preview_buttons.addWidget(self.preview_pin_button)
        preview_buttons.addWidget(self.preview_delete_button)
        task_buttons = QHBoxLayout()
        task_buttons.addWidget(self.preview_calendar_button)
        task_buttons.addWidget(self.preview_done_button)

        preview_layout.addWidget(self.welcome_label, 1)
        preview_layout.addWidget(self.preview_title)
        preview_layout.addWidget(self.preview_content, 1)
        preview_layout.addWidget(self.preview_due)
        preview_layout.addLayout(preview_buttons)
        preview_layout.addLayout(task_buttons)

        self.current_note_id = None
        self.set_preview_visible(False)

        content.addLayout(right_panel, 1)
        content.addLayout(finished_panel, 1)
        content.addWidget(self.note_panel, 2)

        content_widget = QWidget()
        content_widget.setLayout(content)
        self.view_stack = QStackedWidget()
        self.view_stack.addWidget(content_widget)

        self.calendar_page = QWidget()
        calendar_page_layout = QVBoxLayout(self.calendar_page)
        calendar_content = QHBoxLayout()
        self.month_calendar = QCalendarWidget()
        self.month_calendar.setGridVisible(True)
        self.month_calendar.setMinimumWidth(390)
        self.month_calendar.selectionChanged.connect(self.refresh_calendar_day)
        calendar_content.addWidget(self.month_calendar, 2)

        calendar_side = QVBoxLayout()
        self.calendar_day_label = QLabel()
        self.calendar_day_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.calendar_items = QListWidget()
        self.calendar_items.itemDoubleClicked.connect(self.open_calendar_note)
        self.calendar_done_button = QPushButton(tr("mark_done"))
        self.calendar_items.currentItemChanged.connect(self.update_calendar_done_button)
        self.calendar_done_button.clicked.connect(self.toggle_calendar_completion)
        self.calendar_done_button.setEnabled(False)
        self.calendar_empty_label = QLabel(tr("calendar_empty"))
        self.calendar_empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.calendar_add_button = QPushButton(tr("calendar_add"))
        self.calendar_add_button.clicked.connect(self.add_calendar_note)
        calendar_side.addWidget(self.calendar_day_label)
        calendar_side.addWidget(self.calendar_items, 1)
        calendar_side.addWidget(self.calendar_empty_label)
        calendar_side.addWidget(self.calendar_done_button)
        calendar_side.addWidget(self.calendar_add_button)
        calendar_content.addLayout(calendar_side, 3)
        calendar_page_layout.addLayout(calendar_content, 1)
        self.view_stack.addWidget(self.calendar_page)
        root.addWidget(self.view_stack, 1)
        self.set_calendar_locale()
        self.refresh_calendar()

        # כפתורים תחתונים
        bottom_buttons = QHBoxLayout()

        self.add_button = QPushButton(
            tr("new_note")
        )

        self.add_button.clicked.connect(
            self.add_note
        )

        self.floating_button = QPushButton(
            tr("floating_notes")
        )

        self.floating_button.clicked.connect(
            self.show_floating_menu
        )

        bottom_buttons.addWidget(
            self.add_button,
            2
        )

        bottom_buttons.addWidget(
            self.floating_button,
            1
        )

        root.addLayout(bottom_buttons)

        self.status_label = QLabel()

        self.status_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        root.addWidget(self.status_label)

    def set_calendar_locale(self):
        language = CURRENT_SETTINGS.get("language", "en")
        if language == "he":
            locale = QLocale(QLocale.Language.Hebrew, QLocale.Country.Israel)
        elif language == "ar":
            locale = QLocale(QLocale.Language.Arabic)
        elif language == "es":
            locale = QLocale(QLocale.Language.Spanish)
        elif language == "ru":
            locale = QLocale(QLocale.Language.Russian)
        else:
            locale = QLocale(QLocale.Language.English)
        self.month_calendar.setLocale(locale)
        self.month_calendar.setLayoutDirection(direction())

    def toggle_calendar_view(self):
        if self.view_stack.currentIndex() == 0:
            self.view_stack.setCurrentIndex(1)
            self.calendar_view_button.setText(tr("notes_view"))
            self.refresh_calendar()
        else:
            self.view_stack.setCurrentIndex(0)
            self.calendar_view_button.setText(tr("calendar_view"))

    def refresh_calendar(self):
        if not hasattr(self, "month_calendar"):
            return
        self.month_calendar.setDateTextFormat(QDate(), QTextCharFormat())
        marked_dates = set()
        for note in self.notes:
            due = parse_due(note.get("due_datetime"))
            if due:
                marked_dates.add(QDate(due.year, due.month, due.day))
            created = note.get("created_at")
            if created:
                try:
                    created_date = datetime.fromisoformat(created).date()
                    marked_dates.add(QDate(created_date.year, created_date.month, created_date.day))
                except (TypeError, ValueError):
                    pass
        for date in marked_dates:
            fmt = QTextCharFormat()
            fmt.setBackground(QColor("#DCEBFA"))
            fmt.setForeground(QColor("#243247"))
            fmt.setFontWeight(700)
            self.month_calendar.setDateTextFormat(date, fmt)
        self.refresh_calendar_day()

    def refresh_calendar_day(self):
        if not hasattr(self, "month_calendar"):
            return
        selected = self.month_calendar.selectedDate()
        self.calendar_day_label.setText(
            f"{tr('calendar_day')}: {selected.toString('dd/MM/yyyy')}"
        )
        current = self.calendar_items.currentItem()
        selected_id = current.data(Qt.ItemDataRole.UserRole) if current else None
        self.calendar_items.clear()
        matches = []
        for note in self.notes:
            due = parse_due(note.get("due_datetime"))
            due_match = bool(due and due.date() == selected.toPython())
            created_match = False
            created = note.get("created_at")
            if created:
                try:
                    created_match = datetime.fromisoformat(created).date() == selected.toPython()
                except (TypeError, ValueError):
                    pass
            if due_match or created_match:
                matches.append((due or datetime.max, note, due_match))
        matches.sort(key=lambda item: (item[0], item[1].get("title", "").casefold()))
        for due, note, is_task in matches:
            prefix = f"{due.strftime('%H:%M')} - " if is_task and due != datetime.max else ""
            kind = task_status_label(note) or (tr("calendar_task") if due != datetime.max else tr("calendar_note"))
            item = QListWidgetItem(f"{prefix}{note.get('title', '')}  ({kind})")
            item.setData(Qt.ItemDataRole.UserRole, note.get("id"))
            self.calendar_items.addItem(item)
            if note.get("id") == selected_id:
                self.calendar_items.setCurrentItem(item)
        self.update_calendar_done_button()
        has_items = self.calendar_items.count() > 0
        self.calendar_items.setVisible(has_items)
        self.calendar_empty_label.setVisible(not has_items)

    def update_calendar_done_button(self, *_):
        item = self.calendar_items.currentItem()
        note = self.get_note_by_id(item.data(Qt.ItemDataRole.UserRole)) if item else None
        is_task = bool(note and parse_due(note.get("due_datetime")))
        self.calendar_done_button.setEnabled(is_task)
        self.calendar_done_button.setText(
            tr("mark_undone") if is_task and note.get("completed") is True else tr("mark_done")
        )

    def toggle_calendar_completion(self):
        item = self.calendar_items.currentItem()
        if item:
            self.toggle_task_completion(item.data(Qt.ItemDataRole.UserRole))

    def add_calendar_note(self):
        dialog = NoteEditor(self)
        selected = self.month_calendar.selectedDate()
        dialog.date_input.setText(selected.toString("dd/MM/yyyy"))
        dialog.due_check.setChecked(True)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        note = dialog.get_note()
        now = now_in_app_timezone().isoformat(timespec="minutes")
        note["id"] = str(uuid.uuid4())
        note["color"] = random.choice(list(COLORS))
        note["pinned"] = False
        note["created_at"] = now
        note["updated_at"] = now
        note["floating"] = False
        note["floating_minimized"] = False
        note["floating_geometry"] = None
        self.notes.append(note)
        self.save_notes()
        self.refresh_notes()
        self.month_calendar.setSelectedDate(selected)
        self.refresh_calendar()

    def open_calendar_note(self, item):
        note_id = item.data(Qt.ItemDataRole.UserRole)
        if note_id:
            self.edit_note_by_id(note_id)
            self.refresh_calendar()

    def apply_style(self):
        apply_app_style(QApplication.instance())
        self.setLayoutDirection(direction())

    def show_main_menu(self):

        menu = QMenu(self)
        menu.setLayoutDirection(direction())

        settings_action = menu.addAction(
            tr("settings")
        )

        about_action = menu.addAction(
            tr("about")
        )

        menu.addSeparator()

        exit_action = menu.addAction(
            tr("exit")
        )

        chosen = menu.exec(
            self.menu_button.mapToGlobal(
                self.menu_button.rect().bottomLeft()
            )
        )

        if chosen == settings_action:
            self.open_settings()

        elif chosen == about_action:
            QMessageBox.information(
                self,
                tr("about_title"),
                f"MiniNotes {APP_VERSION}\n{tr('info_text')}"
            )

        elif chosen == exit_action:
            self.exit_application()

    def open_settings(self):
        dialog = SettingsDialog(
            self.settings,
            self
        )

        dialog.exec()

    def settings_changed(self):
        self.setLayoutDirection(direction())

        self.apply_style()
        self.retranslate()
        self.refresh_all_floating_windows()
        self.build_tray_menu()

    def retranslate(self):
        self.subtitle_label.setText(
            tr("app_subtitle")
        )

        self.notes_label.setText(
            tr("notes")
        )

        self.search_input.setPlaceholderText(
            tr("search_ph")
        )

        self.sort_label.setText(
            tr("sort")
        )

        self.sort_combo.setItemText(
            0,
            tr("sort_updated")
        )

        self.sort_combo.setItemText(
            1,
            tr("sort_created")
        )

        self.sort_combo.setItemText(
            2,
            tr("sort_due")
        )

        self.sort_combo.setItemText(
            3,
            tr("sort_title")
        )

        self.add_button.setText(
            tr("new_note")
        )

        self.floating_button.setText(
            tr("floating_notes")
        )
        self.calendar_view_button.setText(
            tr("notes_view") if self.view_stack.currentIndex() == 1 else tr("calendar_view")
        )
        self.finished_label.setText(tr("finished_tasks"))
        self.calendar_add_button.setText(tr("calendar_add"))
        self.update_calendar_done_button()
        self.calendar_empty_label.setText(tr("calendar_empty"))
        self.set_calendar_locale()
        self.refresh_calendar()
        self.refresh_notes()

    def change_sort(self):
        selected = self.sort_combo.currentData()

        if not selected:
            return

        self.settings["sort_order"] = selected

        try:
            save_settings(self.settings)

        except OSError:
            pass

        self.refresh_notes()

    def update_summary(self):
        now = now_in_app_timezone()
        upcoming_limit = now + timedelta(days=7)

        upcoming = 0
        overdue = 0

        for note in self.notes:
            due = parse_due(
                note.get("due_datetime")
            )

            if due is None or note.get("completed") is True:
                continue

            if due <= now:
                overdue += 1

            elif due <= upcoming_limit:
                upcoming += 1

        self.total_summary.setText(
            f"{tr('summary_notes')}: {len(self.notes)}"
        )

        self.upcoming_summary.setText(
            f"{tr('summary_upcoming')}: {upcoming}"
        )

        self.overdue_summary.setText(
            f"{tr('summary_overdue')}: {overdue}"
        )

    def get_sorted_notes(self):
        sort_order = self.sort_combo.currentData()

        notes = list(enumerate(self.notes))

        if sort_order == "created":
            notes.sort(
                key=lambda entry: entry[1].get(
                    "created_at",
                    ""
                ),
                reverse=True
            )

        elif sort_order == "due":
            notes.sort(
                key=lambda entry: (
                    entry[1].get("due_datetime")
                    or "9999-12-31T23:59"
                )
            )

        elif sort_order == "title":
            notes.sort(
                key=lambda entry: (
                    entry[1].get(
                        "title",
                        ""
                    ).casefold()
                )
            )

        else:
            notes.sort(
                key=lambda entry: entry[1].get(
                    "updated_at",
                    ""
                ),
                reverse=True
            )

        # פתקים נעוצים תמיד מופיעים בראש הרשימה
        notes.sort(
            key=lambda entry: not entry[1].get(
                "pinned",
                False
            )
        )

        return notes

    def set_preview_visible(self, visible):
        self.welcome_label.setVisible(not visible)
        self.preview_title.setVisible(visible)
        self.preview_content.setVisible(visible)
        self.preview_due.setVisible(visible)
        self.preview_edit_button.setVisible(visible)
        self.preview_pin_button.setVisible(visible)
        self.preview_delete_button.setVisible(visible)
        self.preview_calendar_button.setVisible(visible)
        self.preview_done_button.setVisible(visible)

    def show_note_in_dashboard(self, item):
        index = item.data(Qt.ItemDataRole.UserRole)
        if index is None or not 0 <= index < len(self.notes):
            return

        note = self.notes[index]
        self.current_note_id = note.get("id")
        self.preview_title.setText(note.get("title", ""))
        self.preview_content.setText(note.get("content", ""))

        due = format_due(note.get("due_datetime"))
        status = task_status_label(note)
        self.preview_due.setText(
            f"{tr('due')}: {due}" + (f"  ·  {status}" if status else "") if due else ""
        )
        for notes_list in (self.notes_list, self.finished_list):
            if notes_list is not item.listWidget():
                notes_list.clearSelection()
                notes_list.setCurrentRow(-1)
        self.preview_pin_button.setText(
            tr("unpin") if note.get("pinned", False) else tr("pin")
        )

        self.note_panel.setStyleSheet(f"""
            QFrame#dashboardNotePanel {{
                background-color: {COLORS.get(note.get('color'), '#FFFFFF')};
                border: 1px solid #D8E1EC;
                border-radius: 10px;
            }}
            QLabel {{
                background: transparent;
                border: none;
                color: #243247;
            }}
        """)
        self.set_preview_visible(True)
        self.preview_calendar_button.setVisible(bool(due))
        self.preview_done_button.setVisible(bool(due))
        self.preview_done_button.setText(
            tr("mark_undone") if note.get("completed") is True else tr("mark_done")
        )

    def toggle_selected_completion(self):
        self.toggle_task_completion(self.current_note_id)

    def toggle_task_completion(self, note_id):
        note = self.get_note_by_id(note_id)
        if not note or parse_due(note.get("due_datetime")) is None:
            return
        note["completed"] = not (note.get("completed") is True)
        note["updated_at"] = now_in_app_timezone().isoformat(timespec="minutes")
        self.save_notes()
        self.refresh_notes()
        if note_id in self.floating_windows:
            self.floating_windows[note_id].update_note(note)

    def get_selected_note_index(self):
        for index, note in enumerate(self.notes):
            if note.get("id") == self.current_note_id:
                return index
        return None

    def edit_selected_note(self):
        index = self.get_selected_note_index()
        if index is not None:
            self.edit_note_at_index(index)
            self.refresh_notes()

    def toggle_selected_pin(self):
        index = self.get_selected_note_index()
        if index is None:
            return
        note = self.notes[index]
        note["pinned"] = not note.get("pinned", False)
        note["updated_at"] = now_in_app_timezone().isoformat(timespec="minutes")
        self.save_notes()
        self.refresh_notes()

    def delete_selected_note(self):
        index = self.get_selected_note_index()
        if index is None:
            return
        answer = QMessageBox.question(
            self, tr("delete_note"), tr("confirm_delete"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        note_id = self.notes[index].get("id")
        window = self.floating_windows.pop(note_id, None)
        if window:
            window.shutdown()
        self.notes.pop(index)
        self.current_note_id = None
        self.save_notes()
        self.refresh_notes()

    def add_selected_to_calendar(self):
        index = self.get_selected_note_index()
        if index is not None:
            export_ics(self.notes[index], self)

    def refresh_notes(self):
        selected_note_id = self.current_note_id
        self.notes_list.clear()
        self.finished_list.clear()
        now = now_in_app_timezone()
        self.finished_task_ids = self.get_finished_task_ids(now)

        search_text = (
            self.search_input.text().strip().casefold()
        )

        sorted_notes = self.get_sorted_notes()

        visible_count = 0

        for index, note in sorted_notes:
            title = note.get("title", "")
            content = note.get("content", "")

            searchable_text = (
                title + " " + content
            ).casefold()

            if (
                search_text
                and search_text not in searchable_text
            ):
                continue

            due = format_due(
                note.get("due_datetime")
            )

            display = ""

            if note.get("pinned", False):
                display += "📌  "

            if note.get("floating", False):
                display += "▣  "

            display += title

            status = task_status(note, now)
            if due:
                display += f"\n     {due}"
            if status == "completed":
                display += f"\n     ✓ {tr('task_done')}"
            elif status == "overdue":
                display += f"\n     {tr('task_overdue')}"

            item = QListWidgetItem(display)
            if status == "completed":
                font = item.font()
                font.setStrikeOut(True)
                item.setFont(font)

            item.setData(
                Qt.ItemDataRole.UserRole,
                index
            )

            target = self.finished_list if status in ("completed", "overdue") else self.notes_list
            target.addItem(item)

            visible_count += 1

        selected_item = None
        if selected_note_id:
            for notes_list in (self.notes_list, self.finished_list):
                for row in range(notes_list.count()):
                    item = notes_list.item(row)
                    index = item.data(Qt.ItemDataRole.UserRole)
                    if (
                        index is not None
                        and 0 <= index < len(self.notes)
                        and self.notes[index].get("id") == selected_note_id
                    ):
                        selected_item = item
                        break
                if selected_item is not None:
                    break

        if selected_item is not None:
            selected_item.listWidget().setCurrentItem(selected_item)
            self.show_note_in_dashboard(selected_item)
        else:
            self.current_note_id = None
            if not self.notes:
                message = f"{tr('empty_title')}\n\n{tr('empty_text')}"
            elif visible_count == 0:
                message = tr("no_results")
            else:
                message = tr("welcome")
            self.welcome_label.setText(message)
            self.set_preview_visible(False)

        self.update_summary()
        self.refresh_calendar()

        self.status_label.setText(
            tr("saved_count", n=len(self.notes))
        )

        if hasattr(self, "tray") and self.tray is not None:
            self.build_tray_menu()
            
    def save_notes(self):
        save_notes(self.notes)

    def add_note(self):
        dialog = NoteEditor(self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            note = dialog.get_note()

            now = now_in_app_timezone().isoformat(
                timespec="minutes"
            )

            note["id"] = str(uuid.uuid4())

            note["color"] = random.choice(
                list(COLORS)
            )

            note["pinned"] = False
            note["created_at"] = now
            note["updated_at"] = now

            note["floating"] = False
            note["floating_minimized"] = False
            note["floating_geometry"] = None

            self.notes.append(note)

            self.save_notes()
            self.refresh_notes()

    def open_note_floating(self, item):
        index = item.data(Qt.ItemDataRole.UserRole)
        if index is None or not 0 <= index < len(self.notes):
            return

        self.show_note_in_dashboard(item)
        self.start_floating_note(self.notes[index])

    def edit_note_at_index(self, index):
        if not 0 <= index < len(self.notes):
            return

        editor = NoteEditor(
            self,
            self.notes[index]
        )

        if editor.exec() != QDialog.DialogCode.Accepted:
            return

        old_note = self.notes[index]
        updated = editor.get_note()
        updated["completed"] = bool(
            updated.get("due_datetime") and old_note.get("completed") is True
        )

        updated["id"] = old_note.get(
            "id",
            str(uuid.uuid4())
        )

        updated["color"] = old_note.get(
            "color",
            "white"
        )

        updated["pinned"] = old_note.get(
            "pinned",
            False
        )

        updated["created_at"] = old_note.get(
            "created_at",
            ""
        )

        updated["updated_at"] = (
            now_in_app_timezone().isoformat(
                timespec="minutes"
            )
        )

        updated["floating"] = old_note.get(
            "floating",
            False
        )

        updated["floating_minimized"] = old_note.get(
            "floating_minimized",
            False
        )

        updated["floating_geometry"] = old_note.get(
            "floating_geometry"
        )

        self.notes[index] = updated

        self.save_notes()
        self.refresh_notes()

        note_id = updated["id"]

        if note_id in self.floating_windows:
            window = self.floating_windows[note_id]
            window.update_note(updated)

        self.build_tray_menu()

    def edit_note_by_id(self, note_id):
        for index, note in enumerate(self.notes):
            if note.get("id") == note_id:
                self.edit_note_at_index(index)
                return

    # -----------------------------------------
    # ניהול פתקים צפים
    # -----------------------------------------

    def get_note_by_id(self, note_id):
        for note in self.notes:
            if note.get("id") == note_id:
                return note

        return None

    def start_floating_note(self, note):
        note_id = note["id"]

        note["floating"] = True
        note["floating_minimized"] = False

        window = self.floating_windows.get(note_id)

        if window is None:
            window = FloatingNote(
                self,
                note
            )

            self.floating_windows[note_id] = window

        else:
            window.update_note(note)

        window.show()
        window.raise_()
        window.activateWindow()

        self.save_notes()
        self.refresh_notes()

    def stop_floating_note(self, note_id):
        note = self.get_note_by_id(note_id)

        if note is None:
            return

        note["floating"] = False
        note["floating_minimized"] = False

        window = self.floating_windows.pop(
            note_id,
            None
        )

        if window:
            window.allow_close = True
            window.geometry_timer.stop()
            window.save_geometry()
            window.hide()

        self.save_notes()
        self.refresh_notes()

    def minimize_floating_note(self, note_id):
        note = self.get_note_by_id(note_id)

        if note is None:
            return

        note["floating"] = True
        note["floating_minimized"] = True

        window = self.floating_windows.get(note_id)

        if window:
            window.collapse_note()

        self.save_notes()
        self.refresh_notes()
        self.build_tray_menu()

    def restore_floating_note(self, note_id):
        note = self.get_note_by_id(note_id)

        if note is None:
            return

        note["floating"] = True
        note["floating_minimized"] = False

        window = self.floating_windows.get(note_id)

        if window is None:
            window = FloatingNote(
                self,
                note
            )

            self.floating_windows[note_id] = window

        else:
            window.update_note(note)

        if window.is_collapsed:
            window.expand_note()
        else:
            window.show()
            window.raise_()
            window.activateWindow()

        self.save_notes()
        self.build_tray_menu()

    def restore_floating_notes(self):
        for note in self.notes:
            if not note.get("floating", False):
                continue

            note_id = note["id"]

            if note.get("floating_minimized", False):
                window = self.floating_windows.get(note_id)

                if window is None:
                    window = FloatingNote(self, note)
                    self.floating_windows[note_id] = window

                window.update_note(note)
                window.collapse_note()
            else:
                self.start_floating_note(note)

        self.build_tray_menu()

    def restore_all_floating_notes(self):
        for note in self.notes:
            if note.get("floating", False):
                self.restore_floating_note(
                    note["id"]
                )

        self.build_tray_menu()

    def update_floating_geometry(self, note_id, geometry):
        note = self.get_note_by_id(note_id)

        if note is None:
            return

        note["floating_geometry"] = [
            geometry.x(),
            geometry.y(),
            geometry.width(),
            geometry.height()
        ]

        try:
            self.save_notes()

        except OSError:
            pass

    def refresh_all_floating_windows(self):
        for note_id, window in list(
            self.floating_windows.items()
        ):
            note = self.get_note_by_id(note_id)

            if note is not None:
                window.update_note(note)

    def close_all_floating_windows(self):
        for window in list(
            self.floating_windows.values()
        ):
            window.shutdown()

        self.floating_windows.clear()

    # -----------------------------------------
    # תפריט פתקים צפים
    # -----------------------------------------

    def build_tray_menu(self):
        menu = QMenu(self)

        menu.setLayoutDirection(direction())

        show_main_action = menu.addAction(
            tr("app_subtitle")
        )

        show_main_action.triggered.connect(
            self.show_main_window
        )

        floating_menu = menu.addMenu(            tr("floating_notes")
        )

        floating_notes = [
            note for note in self.notes
            if note.get("floating", False)
        ]

        if not floating_notes:
            empty_action = floating_menu.addAction(
                tr("no_floating")
            )

            empty_action.setEnabled(False)

        else:
            for note in floating_notes:
                title = note.get(
                    "title",
                    "MiniNotes"
                )

                if note.get("floating_minimized", False):
                    title += f" ({tr('floating_minimized')})"

                action = floating_menu.addAction(title)

                note_id = note["id"]

                action.triggered.connect(
                    lambda checked=False, current_id=note_id:
                    self.restore_floating_note(current_id)
                )

            floating_menu.addSeparator()

            restore_all_action = floating_menu.addAction(
                tr("restore_all")
            )

            restore_all_action.triggered.connect(
                self.restore_all_floating_notes
            )

        menu.addSeparator()

        settings_action = menu.addAction(
            tr("settings")
        )

        settings_action.triggered.connect(
            self.open_settings
        )

        exit_action = menu.addAction(
            tr("exit")
        )

        exit_action.triggered.connect(
            self.exit_application
        )

        self.tray.setContextMenu(menu)

    def show_floating_menu(self):
        menu = QMenu(self)

        menu.setLayoutDirection(direction())

        floating_notes = [
            note for note in self.notes
            if note.get("floating", False)
        ]

        if not floating_notes:
            empty_action = menu.addAction(
                tr("no_floating")
            )

            empty_action.setEnabled(False)

        else:
            for note in floating_notes:
                title = note.get(
                    "title",
                    "MiniNotes"
                )

                if note.get("floating_minimized", False):
                    title += f" ({tr('floating_minimized')})"

                action = menu.addAction(title)

                note_id = note["id"]

                action.triggered.connect(
                    lambda checked=False, current_id=note_id:                    self.restore_floating_note(current_id)
                )

            menu.addSeparator()

            restore_all_action = menu.addAction(
                tr("restore_all")
            )

            restore_all_action.triggered.connect(
                self.restore_all_floating_notes
            )

        menu.exec(
            self.floating_button.mapToGlobal(
                self.floating_button.rect().bottomLeft()
            )
        )

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_main_window()

    def show_main_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    # -----------------------------------------
    # התראות
    # -----------------------------------------

    def get_finished_task_ids(self, now):
        return {note.get("id") for note in self.notes if task_status(note, now) in ("completed", "overdue")}

    def check_notifications(self):
        now = now_in_app_timezone()
        if self.get_finished_task_ids(now) != self.finished_task_ids:
            self.refresh_notes()
            self.refresh_all_floating_windows()

        if not self.settings.get(
            "notifications_enabled",
            True
        ):
            return

        for index, note in enumerate(self.notes):
            due = parse_due(
                note.get("due_datetime")
            )

            if due is None or note.get("completed") is True:
                continue

            key = (
                f"{note.get('id', index)}:"
                f"{note.get('due_datetime')}"
            )

            if due <= now and key not in self.notified:
                self.notified.add(key)

                title = tr("notification_title")

                message = tr(
                    "notification_text",
                    title=note.get("title", "")
                )

                if self.tray.isVisible():
                    self.tray.showMessage(
                        title,
                        message,
                        QSystemTrayIcon.MessageIcon.Information,
                        10000
                    )

                else:
                    QMessageBox.information(
                        self,
                        title,
                        tr(
                            "notification_fallback",
                            title=note.get("title", "")
                        )
                    )

    # -----------------------------------------
    # סגירת האפליקציה
    # -----------------------------------------

    def exit_application(self):
        """יציאה מלאה ומפורשת מהאפליקציה."""
        if self.shutting_down:
            return

        self.shutting_down = True

        # Stop background update work before Qt tears down its worker threads.
        check_worker = getattr(self, "update_check_worker", None)
        if check_worker is not None and check_worker.isRunning():
            check_worker.wait(11000)

        self.close_all_floating_windows()
        self.save_notes()
        self.tray.hide()
        self.close()
        QApplication.quit()

    def closeEvent(self, event):
        # סגירת הדאשבורד רק מסתירה אותו.
        # הפתקים הצפים וסמל המגש ממשיכים לפעול.
        if self.shutting_down:
            event.accept()
            return

        self.hide()
        event.ignore()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    settings = load_settings()

    if not has_saved_language():
        initial_language = read_installer_language() or system_language_code()
        language_dialog = FirstRunLanguageDialog(initial_language)
        language_dialog.exec()
        settings["language"] = language_dialog.selected_language
        try:
            save_settings(settings)
        except OSError:
            pass

    CURRENT_SETTINGS.clear()
    CURRENT_SETTINGS.update(settings)

    app.setLayoutDirection(direction())

    window = MiniNotes()
    window.show()

    sys.exit(app.exec())

