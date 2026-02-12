# app.py
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, abort
from functools import wraps
from datetime import datetime
import json
import os
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = app.config['SECRET_KEY']


# ---------- Работа с JSON ----------
def load_faq():
    """Загружает вопросы из JSON-файла с правильной обработкой пустого файла"""

    # Проверяем, существует ли файл
    if not os.path.exists(app.config['FAQ_JSON_PATH']):
        # Файла нет - создаём с демо-данными
        return create_demo_faq()

    # Файл есть, но проверяем, не пустой ли он
    if os.path.getsize(app.config['FAQ_JSON_PATH']) == 0:
        # Файл пустой - записываем демо-данные
        return create_demo_faq()

    # Файл существует и не пустой - читаем
    try:
        with open(app.config['FAQ_JSON_PATH'], 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not data:  # Если файл содержит пустой список
                return create_demo_faq()
            return data
    except json.JSONDecodeError:
        # Файл повреждён - перезаписываем демо-данными
        print("Файл faq.json повреждён, создаём заново...")
        return create_demo_faq()


def create_demo_faq():
    """Создаёт демонстрационные данные и сохраняет их в файл"""
    demo_data = [
        {
            "id": 1,
            "category": "Начало работы",
            "question": "С чего начать работу с системой?",
            "answer": "1. Откройте лист «Данные».\n2. Начните заполнять строку с регистрационного номера.\n3. Обязательно выберите способ подачи из выпадающего списка.\n4. Укажите специальности буквами «о» или «к».",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            "id": 2,
            "category": "Ввод данных",
            "question": "Как указать, на какие специальности поступает абитуриент?",
            "answer": "В столбцах с кодами специальностей поставьте:\n• «о» (русская) — оригинал документа\n• «к» (русская) — копия документа\n\nЯчейка автоматически окрасится в зелёный (оригинал) или оранжевый (копия).",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            "id": 3,
            "category": "Автоматизация",
            "question": "Когда данные появляются на листе специальности?",
            "answer": "Скрипт запускается автоматически каждые 30 минут. Максимальное время ожидания — 30 минут.\n\nЕсли нужно срочно — запустите скрипт вручную:\n«Расширения» → «Apps Script» → запустить функцию transferData().",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            "id": 4,
            "category": "Проверка данных",
            "question": "Что значит жёлтая подсветка строки?",
            "answer": "Система нашла абитуриента с такой же фамилией. Это предупреждение о возможном дубликате.\n\n✅ Проверьте, разные ли это люди.\n❌ Если это повторная подача — удалите лишнюю запись.",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            "id": 5,
            "category": "Спец. специальности",
            "question": "Как работают оценки для творческих специальностей?",
            "answer": "Для специальностей «Реклама», «Садпарк», «Красота» оценка вносится один раз на любом из этих листов. Скрипт автоматически синхронизирует её по всем листам, где есть этот абитуриент.",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            "id": 6,
            "category": "Отчёты",
            "question": "Как распечатать отчёт для заместителя директора?",
            "answer": "1. Перейдите на лист «Сводка для руководства».\n2. Нажмите Ctrl+P (или Файл → Печать).\n3. В настройках ничего не меняйте — всё уже настроено под формат А4.\n4. Нажмите «Печать» или сохраните в PDF.",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            "id": 7,
            "category": "Ошибки",
            "question": "Что делать, если я случайно сломал формулу?",
            "answer": "НЕ ПЫТАЙТЕСЬ ПОЧИНИТЬ САМОСТОЯТЕЛЬНО.\n\nНемедленно сообщите администратору системы. Критические области должны быть защищены от редактирования — если вы смогли их изменить, значит, настройки прав доступа требуют корректировки.",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            "id": 8,
            "category": "Доступность",
            "question": "Можно ли работать с телефона?",
            "answer": "Да, Google Таблицы работают в мобильном приложении и браузере. Но для массового ввода данных мы рекомендуем использовать компьютер — так быстрее и меньше ошибок.",
            "order": 1,
            "is_active": True,
            "views": 0,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    ]

    with open(app.config['FAQ_JSON_PATH'], 'w', encoding='utf-8') as f:
        json.dump(demo_data, f, ensure_ascii=False, indent=2)

    return demo_data


def save_faq(data):
    """Сохраняет вопросы в JSON-файл"""
    with open(app.config['FAQ_JSON_PATH'], 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_next_id(faqs):
    """Возвращает следующий доступный ID"""
    if not faqs:
        return 1
    return max(item['id'] for item in faqs) + 1


# ---------- Декоратор для защиты админки ----------
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)

    return decorated_function


# ---------- Маршруты для пользователей ----------
@app.route('/')
def index():
    """Главная страница с FAQ"""
    faqs = load_faq()

    # Фильтруем только активные вопросы
    active_faqs = [f for f in faqs if f.get('is_active', True)]

    # Группируем по категориям
    categories = {}
    for faq in active_faqs:
        cat = faq.get('category', 'Общее')
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(faq)

    # Сортируем вопросы внутри категорий по order
    for cat in categories:
        categories[cat].sort(key=lambda x: x.get('order', 0))

    total_views = sum(f.get('views', 0) for f in active_faqs)

    return render_template('index.html',
                           categories=categories,
                           total_views=total_views,
                           total_questions=len(active_faqs),
                           now=datetime.now())


@app.route('/search')
def search():
    """Поиск по вопросам"""
    query = request.args.get('q', '').strip().lower()
    if not query:
        return redirect(url_for('index'))

    faqs = load_faq()
    active_faqs = [f for f in faqs if f.get('is_active', True)]

    results = []
    for faq in active_faqs:
        if query in faq['question'].lower() or query in faq['answer'].lower():
            results.append(faq)

    return render_template('index.html',
                           categories={'🔍 Результаты поиска': results},
                           search_query=query,
                           now=datetime.now())


@app.route('/question/<int:question_id>')
def question_detail(question_id):
    """Детальная страница вопроса (для ссылок)"""
    faqs = load_faq()
    faq = next((f for f in faqs if f['id'] == question_id), None)
    if not faq:
        abort(404)

    # Увеличиваем счётчик просмотров
    for f in faqs:
        if f['id'] == question_id:
            f['views'] = f.get('views', 0) + 1
            save_faq(faqs)
            break

    return render_template('question.html', faq=faq)


# ---------- Маршруты для админки ----------
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Вход в админ-панель"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == app.config['ADMIN_USERNAME'] and password == app.config['ADMIN_PASSWORD']:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin.html', error='Неверный логин или пароль')

    return render_template('admin.html')


@app.route('/admin/logout')
def admin_logout():
    """Выход из админки"""
    session.pop('admin_logged_in', None)
    return redirect(url_for('index'))


@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Панель управления FAQ"""
    faqs = load_faq()
    # Сортируем по ID для удобства
    faqs.sort(key=lambda x: x['id'], reverse=True)

    stats = {
        'total': len(faqs),
        'active': len([f for f in faqs if f.get('is_active', True)]),
        'inactive': len([f for f in faqs if not f.get('is_active', True)]),
        'total_views': sum(f.get('views', 0) for f in faqs)
    }

    return render_template('admin_dashboard.html', faqs=faqs, stats=stats)


@app.route('/admin/add', methods=['POST'])
@admin_required
def admin_add():
    """Добавление нового вопроса"""
    faqs = load_faq()

    new_faq = {
        'id': get_next_id(faqs),
        'category': request.form.get('category', 'Общее'),
        'question': request.form.get('question'),
        'answer': request.form.get('answer'),
        'order': int(request.form.get('order', 0)),
        'is_active': 'is_active' in request.form,
        'views': 0,
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

    faqs.append(new_faq)
    save_faq(faqs)
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/edit/<int:question_id>', methods=['POST'])
@admin_required
def admin_edit(question_id):
    """Редактирование вопроса"""
    faqs = load_faq()

    for faq in faqs:
        if faq['id'] == question_id:
            faq['category'] = request.form.get('category', faq['category'])
            faq['question'] = request.form.get('question', faq['question'])
            faq['answer'] = request.form.get('answer', faq['answer'])
            faq['order'] = int(request.form.get('order', faq.get('order', 0)))
            faq['is_active'] = 'is_active' in request.form
            break

    save_faq(faqs)
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/toggle/<int:question_id>')
@admin_required
def admin_toggle(question_id):
    """Включение/выключение вопроса"""
    faqs = load_faq()

    for faq in faqs:
        if faq['id'] == question_id:
            faq['is_active'] = not faq.get('is_active', True)
            break

    save_faq(faqs)
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete/<int:question_id>')
@admin_required
def admin_delete(question_id):
    """Удаление вопроса"""
    faqs = load_faq()
    faqs = [f for f in faqs if f['id'] != question_id]
    save_faq(faqs)
    return redirect(url_for('admin_dashboard'))


# ---------- API для статистики ----------
@app.route('/api/stats')
def api_stats():
    faqs = load_faq()
    active_faqs = [f for f in faqs if f.get('is_active', True)]

    return jsonify({
        'total_questions': len(faqs),
        'active_questions': len(active_faqs),
        'total_views': sum(f.get('views', 0) for f in faqs)
    })


# ---------- Обработка ошибок ----------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    # Проверяем, что папки существуют
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)

    # Загружаем при первом запуске для создания файла
    load_faq()

    app.run(debug=True)