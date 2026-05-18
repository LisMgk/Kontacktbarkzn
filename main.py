import flet as ft
from database import Database
from datetime import datetime, timedelta

db = Database()

def main(page: ft.Page):
    page.title = "Restaurant Manager"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.Colors.WHITE
    page.padding = 0
    
    # Цветовая схема (нежно-светло-рыжий + чёрный + белый)
    COLORS = {
        'primary': ft.Colors.ORANGE_700,
        'secondary': ft.Colors.BLACK,
        'background': ft.Colors.WHITE,
        'accent': ft.Colors.ORANGE_50,
        'text': ft.Colors.BLACK87,
        'error': ft.Colors.RED_600,
        'success': ft.Colors.GREEN_600,
    }
    
    current_user = None
    
    # ========== ЭКРАН ВХОДА ==========
    phone_field = ft.TextField(label="Номер телефона", value="89503236641", prefix_icon=ft.Icons.PHONE, bgcolor=ft.Colors.WHITE)
    password_field = ft.TextField(label="Пароль", value="admin", password=True, can_reveal_password=True)
    
    def login_click(e):
        nonlocal current_user
        user = db.get_user(phone_field.value, password_field.value)
        if user:
            current_user = user
            if user[7] == 1:
                show_change_password()
            else:
                show_main_app()
        else:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Неверный номер или пароль", color=ft.Colors.WHITE), bgcolor=COLORS['error'])
            page.snack_bar.open = True
            page.update()
    
    def show_login():
        nonlocal current_user
        current_user = None
        page.clean()
        phone_field.value = "89503236641"
        password_field.value = "admin"
        
        page.add(
            ft.Container(
                content=ft.Column([
                    ft.Container(height=50),
                    ft.Icon(ft.Icons.RESTAURANT_ROUNDED, size=100, color=COLORS['primary']),
                    ft.Text("Restaurant Manager", size=32, weight=ft.FontWeight.BOLD, color=COLORS['primary']),
                    ft.Text("Управление рестораном", size=16, color=ft.Colors.GREY_600),
                    ft.Container(height=40),
                    phone_field,
                    password_field,
                    ft.Container(height=20),
                    ft.ElevatedButton(
                        "Войти в систему", 
                        on_click=login_click, 
                        bgcolor=COLORS['primary'], 
                        color=ft.Colors.WHITE,
                        width=250,
                        height=45
                    ),
                    ft.Container(height=30),
                    ft.Text("Тестовые данные в описании", size=12, color=ft.Colors.GREY_500),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
                expand=True,
                alignment=ft.alignment.center,
                bgcolor=COLORS['background']
            )
        )
        page.update()
    
    def show_change_password():
        page.clean()
        new_pwd = ft.TextField(label="Новый пароль", password=True, can_reveal_password=True, width=300)
        confirm_pwd = ft.TextField(label="Подтвердите пароль", password=True, can_reveal_password=True, width=300)
        
        def save_password(e):
            if new_pwd.value == confirm_pwd.value and len(new_pwd.value) >= 4:
                db.update_password(current_user[0], new_pwd.value)
                show_main_app()
            else:
                page.snack_bar = ft.SnackBar(ft.Text("❌ Пароли не совпадают или слишком короткий"), bgcolor=COLORS['error'])
                page.snack_bar.open = True
                page.update()
        
        page.add(
            ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.LOCK_OUTLINE, size=80, color=COLORS['primary']),
                    ft.Text("Смена пароля", size=28, weight=ft.FontWeight.BOLD),
                    ft.Text("Это ваш первый вход. Установите новый пароль", size=14, color=ft.Colors.GREY_600),
                    ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                    new_pwd,
                    confirm_pwd,
                    ft.ElevatedButton("Сохранить пароль", on_click=save_password, bgcolor=COLORS['primary'], color=ft.Colors.WHITE),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20),
                padding=40,
                expand=True,
                alignment=ft.alignment.center
            )
        )
        page.update()
    
    # ========== БОКОВОЕ МЕНЮ ==========
    def get_nav_items():
        position = current_user[4] if current_user else ''
        items = []
        
        if position in ['управляющий', 'директор', 'су шеф', 'бар менеджер']:
            items.append(ft.NavigationRailDestination(label="Заявки", icon=ft.Icons.ASSIGNMENT))
        
        items.append(ft.NavigationRailDestination(label="Чат", icon=ft.Icons.CHAT))
        items.append(ft.NavigationRailDestination(label="График", icon=ft.Icons.CALENDAR_MONTH))
        
        if position not in ['управляющий', 'директор', 'менеджер', 'бар менеджер', 'су шеф']:
            items.append(ft.NavigationRailDestination(label="Доходы", icon=ft.Icons.ATTACH_MONEY))
        
        items.append(ft.NavigationRailDestination(label="Больничный", icon=ft.Icons.MEDICAL_SERVICES))
        
        if position not in ['управляющий', 'директор', 'су шеф', 'бар менеджер']:
            items.append(ft.NavigationRailDestination(label="Аттестация", icon=ft.Icons.QUIZ))
        
        if position == 'хостес':
            items.append(ft.NavigationRailDestination(label="Брони", icon=ft.Icons.TABLE_RESTAURANT))
        
        if position == 'официант':
            items.append(ft.NavigationRailDestination(label="Акции", icon=ft.Icons.LOCAL_OFFER))
        
        if position in ['менеджер', 'управляющий', 'директор', 'бар менеджер', 'су шеф']:
            items.append(ft.NavigationRailDestination(label="Управление", icon=ft.Icons.SETTINGS))
        
        return items
    
    # ========== ГЛАВНЫЙ ЭКРАН ==========
    def show_main_app():
        page.clean()
        
        today = datetime.now().strftime('%Y-%m-%d')
        work_day_active = db.get_work_day_status(today)
        
        rail = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            extended=True,
            min_width=80,
            min_extended_width=180,
            leading=ft.Icon(ft.Icons.RESTAURANT_MENU, color=COLORS['primary']),
            destinations=get_nav_items(),
            bgcolor=COLORS['background'],
            on_change=lambda e: show_content(e.control.selected_index)
        )
        
        content_area = ft.Container(expand=True, padding=20)
        
        def show_content(index):
            content_area.content = get_content_by_index(index)
            page.update()
        
        def get_top_bar():
            status_text = "✅ Рабочий день активен" if work_day_active else "⏸ Рабочий день не начат"
            status_color = COLORS['success'] if work_day_active else COLORS['error']
            
            return ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text(f"{current_user[3]}", size=18, weight=ft.FontWeight.BOLD),
                        ft.Text(f"{current_user[4]}", size=14, color=ft.Colors.GREY_600),
                    ]),
                    ft.Row([
                        ft.Text(status_text, size=12, color=status_color),
                        ft.IconButton(
                            icon=ft.Icons.PLAY_ARROW if not work_day_active else ft.Icons.STOP,
                            bgcolor=COLORS['primary'],
                            icon_color=ft.Colors.WHITE,
                            on_click=toggle_work_day
                        ),
                        ft.IconButton(icon=ft.Icons.LOGOUT, on_click=lambda e: show_login(), icon_color=COLORS['secondary']),
                    ])
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=ft.padding.only(left=20, right=20, top=10, bottom=10),
                bgcolor=COLORS['accent']
            )
        
        def toggle_work_day(e):
            nonlocal work_day_active
            today = datetime.now().strftime('%Y-%m-%d')
            new_status = not work_day_active
            
            if new_status:
                user_shifts = db.get_shifts(current_user[0])
                for shift in user_shifts:
                    if shift[2] == today:
                        shift_start = int(shift[3].split(':')[0])
                        current_hour = datetime.now().hour
                        if current_hour < shift_start - 1:
                            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Вы не можете начать смену раньше чем за час до начала"), bgcolor=COLORS['error'])
                            page.snack_bar.open = True
                            page.update()
                            return
            
            db.set_work_day_status(today, new_status, current_user[0] if new_status else None)
            work_day_active = new_status
            show_main_app()
        
        def get_content_by_index(index):
            nav_items = get_nav_items()
            if index >= len(nav_items):
                return ft.Text("Страница не найдена")
            
            label = nav_items[index].label
            
            if label == "Чат":
                return get_chat_view()
            elif label == "График":
                return get_schedule_view()
            elif label == "Доходы":
                return get_income_view()
            elif label == "Больничный":
                return get_sick_leave_view()
            elif label == "Аттестация":
                return get_certification_view()
            elif label == "Заявки":
                return get_supply_view()
            elif label == "Брони":
                return get_reservations_view()
            elif label == "Акции":
                return get_promotions_view()
            elif label == "Управление":
                return get_management_view()
            else:
                return ft.Text("Контент в разработке")
        
        # ========== ЧАТ ==========
        def get_chat_view():
            if current_user[4] == 'повар':
                chat_type = 'kitchen'
                chat_name = "🍳 Чат кухни"
            elif current_user[4] == 'су шеф':
                chat_type = 'kitchen'
                chat_name = "🍳 Чат кухни"
            elif current_user[4] == 'бармен':
                chat_type = 'bar'
                chat_name = "🍸 Чат бара"
            elif current_user[4] == 'бар менеджер':
                chat_type = 'bar'
                chat_name = "🍸 Чат бара"
            elif current_user[4] == 'официант':
                chat_type = 'waiter'
                chat_name = "👨‍🍳 Чат официантов"
            else:
                chat_type = 'general'
                chat_name = "💬 Общий чат"
            
            messages = db.get_messages(chat_type, current_user[0])
            
            messages_view = ft.ListView(expand=True, spacing=10, reverse=True)
            
            for msg in messages[:50]:
                is_self = msg[3] == current_user[0]
                messages_view.controls.insert(0,
                    ft.Container(
                        content=ft.Column([
                            ft.Text(msg[10] if len(msg) > 10 else "Пользователь", size=12, weight=ft.FontWeight.BOLD, color=COLORS['primary'] if not is_self else ft.Colors.GREY_700),
                            ft.Text(msg[6], size=14, color=COLORS['text']),
                            ft.Text(msg[7][11:16] if msg[7] else "", size=10, color=ft.Colors.GREY_500),
                        ]),
                        padding=10,
                        bgcolor=COLORS['accent'] if not is_self else COLORS['primary'],
                        border_radius=10,
                        margin=ft.margin.only(left=50 if is_self else 0, right=50 if not is_self else 0),
                    )
                )
            
            message_input = ft.TextField(hint_text="Введите сообщение...", expand=True, border_radius=20)
            
            def send_message(e):
                if message_input.value:
                    db.send_message(chat_type, current_user[0], None, message_input.value)
                    message_input.value = ""
                    show_main_app()
            
            return ft.Column([
                ft.Text(chat_name, size=24, weight=ft.FontWeight.BOLD),
                ft.Container(content=messages_view, expand=True, border=ft.border.all(1, ft.Colors.GREY_300), border_radius=10, padding=10),
                ft.Row([message_input, ft.IconButton(icon=ft.Icons.SEND_ROUNDED, on_click=send_message, bgcolor=COLORS['primary'], icon_color=ft.Colors.WHITE)])
            ], expand=True, spacing=10)
        
        # ========== ГРАФИК ==========
        def get_schedule_view():
            shifts = db.get_shifts(current_user[0])
            all_workers = db.get_all_users_by_position(current_user[4]) if current_user[4] in ['менеджер', 'управляющий'] else []
            
            schedule_items = []
            for shift in shifts:
                date = datetime.strptime(shift[2], '%Y-%m-%d').strftime('%d.%m (%a)')
                schedule_items.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Text(date, weight=ft.FontWeight.BOLD, size=16),
                            ft.Text(f"{shift[3]} - {shift[4]}", size=14),
                            ft.ElevatedButton(
                                "🔄 Запросить замену", 
                                bgcolor=COLORS['accent'],
                                color=COLORS['primary'],
                                on_click=lambda e, s=shift: show_exchange_dialog(s),
                                height=35
                            )
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        padding=15,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=15,
                        width=120
                    )
                )
            
            def show_exchange_dialog(shift):
                workers = db.get_all_users_by_position(current_user[4])
                worker_options = [ft.dropdown.Option(str(w[0]), w[1]) for w in workers if w[0] != current_user[0]]
                
                if not worker_options:
                    page.snack_bar = ft.SnackBar(ft.Text("Нет сотрудников для замены"), bgcolor=COLORS['error'])
                    page.snack_bar.open = True
                    page.update()
                    return
                
                worker_dropdown = ft.Dropdown(label="Выберите сотрудника", options=worker_options, width=200)
                
                def send_exchange(e):
                    if worker_dropdown.value:
                        db.create_shift_exchange(current_user[0], int(worker_dropdown.value), shift[0])
                        page.dialog.open = False
                        page.snack_bar = ft.SnackBar(ft.Text("✅ Запрос на замену отправлен!"), bgcolor=COLORS['success'])
                        page.snack_bar.open = True
                        page.update()
                
                page.dialog = ft.AlertDialog(
                    title=ft.Text("Замена смены"),
                    content=ft.Column([ft.Text(f"Смена {shift[2]}", weight=ft.FontWeight.BOLD), worker_dropdown], tight=True),
                    actions=[ft.TextButton("Отправить", on_click=send_exchange), ft.TextButton("Отмена", on_click=lambda e: setattr(page.dialog, 'open', False))],
                )
                page.dialog.open = True
                page.update()
            
            return ft.Column([
                ft.Text("📅 График смен", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Текущая неделя", size=14, color=ft.Colors.GREY_600),
                ft.Container(height=10),
                ft.Row(schedule_items, scroll=ft.ScrollMode.AUTO, spacing=15, wrap=True) if schedule_items else ft.Text("Нет смен на эту неделю"),
            ], spacing=15)
        
        # ========== ДОХОДЫ ==========
        def get_income_view():
            if current_user[4] in ['менеджер', 'управляющий', 'директор', 'бар менеджер', 'су шеф']:
                return ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.VISIBILITY_OFF, size=80, color=ft.Colors.GREY_400),
                        ft.Text("Доходы скрыты для вашей должности", size=18, color=ft.Colors.GREY_600),
                        ft.Text("Обратитесь к руководству для получения информации", size=12, color=ft.Colors.GREY_500),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    expand=True,
                    alignment=ft.alignment.center
                )
            
            shifts = db.get_shifts(current_user[0])
            hours_worked = len(shifts) * 9
            
            if current_user[4] == 'хостес':
                daily_rate = 2500
                income = len(shifts) * daily_rate
                return ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.ATTACH_MONEY, size=60, color=COLORS['primary']),
                        ft.Text(f"{income:,} ₽", size=48, weight=ft.FontWeight.BOLD, color=COLORS['primary']),
                        ft.Text(f"Ставка: {daily_rate} ₽/сутки", size=16),
                        ft.Text(f"Отработано смен: {len(shifts)}", size=14),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    expand=True,
                    alignment=ft.alignment.center
                )
            else:
                hourly_rate = current_user[5] if current_user[5] else 80
                income = hours_worked * hourly_rate
                return ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.ATTACH_MONEY, size=60, color=COLORS['primary']),
                        ft.Text(f"{income:,} ₽", size=48, weight=ft.FontWeight.BOLD, color=COLORS['primary']),
                        ft.Text(f"Ставка: {hourly_rate} ₽/час", size=16),
                        ft.Text(f"Отработано часов: {hours_worked}", size=14),
                        ft.Text(f"Смен: {len(shifts)}", size=14),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    expand=True,
                    alignment=ft.alignment.center
                )
        
        # ========== БОЛЬНИЧНЫЙ ==========
        def get_sick_leave_view():
            start_date = ft.TextField(label="Дата начала (ГГГГ-ММ-ДД)", hint_text="2024-12-01")
            end_date = ft.TextField(label="Дата окончания (ГГГГ-ММ-ДД)", hint_text="2024-12-07")
            
            def submit_sick_leave(e):
                if start_date.value and end_date.value:
                    db.create_sick_leave(current_user[0], start_date.value, end_date.value, "")
                    page.snack_bar = ft.SnackBar(ft.Text("✅ Заявка на больничный отправлена менеджеру"), bgcolor=COLORS['success'])
                    page.snack_bar.open = True
                    start_date.value = ""
                    end_date.value = ""
                    page.update()
            
            return ft.Column([
                ft.Text("🏥 Оформление больничного", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Заполните форму. Менеджер рассмотрит вашу заявку", size=14, color=ft.Colors.GREY_600),
                ft.Divider(),
                start_date,
                end_date,
                ft.ElevatedButton("📤 Отправить заявку", on_click=submit_sick_leave, bgcolor=COLORS['primary'], color=ft.Colors.WHITE),
            ], spacing=15)
        
        # ========== АТТЕСТАЦИЯ ==========
        def get_certification_view():
            questions = [
                "1. Каковы основные правила гигиены на рабочем месте?",
                "2. Как правильно оформить возврат товара от гостя?",
                "3. Какие действия при возникновении конфликтной ситуации с гостем?",
                "4. Опишите процедуру открытия и закрытия смены",
                "5. Какие меры безопасности при работе с горячей посудой?",
                "6. Как правильно принимать заказ у гостя?",
                "7. Что делать, если гость остался недоволен блюдом?",
                "8. Какие аллергены должны быть указаны в меню?",
                "9. Опишите стандарты сервиса в ресторане",
                "10. Как действовать при пожаре или эвакуации?",
            ]
            
            answer_fields = [ft.TextField(label=q, multiline=True, min_lines=2) for q in questions]
            answers_list = ft.Column(answer_fields, spacing=15, scroll=ft.ScrollMode.AUTO, height=500)
            
            def submit_certification(e):
                answers = "; ".join([f"Вопрос {i+1}: {field.value}" for i, field in enumerate(answer_fields) if field.value])
                department = current_user[4]
                db.create_certification(current_user[0], department, answers)
                page.snack_bar = ft.SnackBar(ft.Text("✅ Аттестация отправлена на проверку!"), bgcolor=COLORS['success'])
                page.snack_bar.open = True
                page.update()
            
            return ft.Column([
                ft.Text("📝 Аттестация", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Ответьте на вопросы открыто", size=14, color=ft.Colors.GREY_600),
                answers_list,
                ft.ElevatedButton("📤 Отправить на проверку", on_click=submit_certification, bgcolor=COLORS['primary'], color=ft.Colors.WHITE),
            ], spacing=15, expand=True)
        
        # ========== ЗАЯВКИ НА ПРОДУКТЫ ==========
        def get_supply_view():
            if current_user[4] not in ['управляющий', 'су шеф', 'бар менеджер']:
                return ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.LOCK, size=80, color=ft.Colors.GREY_400),
                        ft.Text("Доступ запрещён", size=20, color=ft.Colors.RED),
                        ft.Text("Только управляющий, су-шеф и бар-менеджер могут создавать заявки", size=12, color=ft.Colors.GREY_600),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    expand=True,
                    alignment=ft.alignment.center
                )
            
            product = ft.TextField(label="Название продукта", width=300)
            quantity = ft.TextField(label="Количество", keyboard_type=ft.KeyboardType.NUMBER, width=150)
            unit = ft.Dropdown(label="Ед. измерения", options=[ft.dropdown.Option("кг"), ft.dropdown.Option("л"), ft.dropdown.Option("шт")], width=150)
            
            pending_requests = db.get_supply_requests()
            pending_list = ft.Column()
            for req in pending_requests:
                pending_list.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Column([
                                ft.Text(f"📦 {req[1]}", weight=ft.FontWeight.BOLD),
                                ft.Text(f"{req[2]} {req[3]}", size=12),
                                ft.Text(f"От: {req[8]}", size=10, color=ft.Colors.GREY_600),
                            ]),
                            ft.IconButton(icon=ft.Icons.CHECK_CIRCLE, icon_color=COLORS['success'], on_click=lambda e, rid=req[0]: approve_request(rid))
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        padding=10,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=10
                    )
                )
            
            def approve_request(req_id):
                db.approve_supply_request(req_id)
                page.snack_bar = ft.SnackBar(ft.Text("✅ Заявка одобрена"), bgcolor=COLORS['success'])
                page.snack_bar.open = True
                show_main_app()
            
            def create_request(e):
                if product.value and quantity.value and unit.value:
                    db.create_supply_request(product.value, float(quantity.value), unit.value, current_user[0])
                    page.snack_bar = ft.SnackBar(ft.Text("✅ Заявка создана!"), bgcolor=COLORS['success'])
                    page.snack_bar.open = True
                    product.value = ""
                    quantity.value = ""
                    page.update()
            
            return ft.Column([
                ft.Text("📦 Заявка на продукты", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Создать новую заявку", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([product, quantity, unit], wrap=True),
                ft.ElevatedButton("➕ Создать заявку", on_click=create_request, bgcolor=COLORS['primary'], color=ft.Colors.WHITE),
                ft.Divider(),
                ft.Text("Ожидающие заявки", size=16, weight=ft.FontWeight.BOLD),
                pending_list if pending_list.controls else ft.Text("Нет ожидающих заявок", color=ft.Colors.GREY_500),
            ], spacing=15, scroll=ft.ScrollMode.AUTO)
        
        # ========== БРОНИ СТОЛОВ ==========
        def get_reservations_view():
            name = ft.TextField(label="Имя гостя", width=200)
            phone = ft.TextField(label="Телефон", value="+7", width=200)
            guests = ft.TextField(label="Количество гостей", keyboard_type=ft.KeyboardType.NUMBER, width=150)
            time = ft.TextField(label="Время (ЧЧ:ММ)", value="19:00", width=150)
            date = ft.TextField(label="Дата (ГГГГ-ММ-ДД)", value=datetime.now().strftime('%Y-%m-%d'), width=150)
            
            recommended_tables = []
            table_dropdown = ft.Dropdown(label="Выберите стол", width=200)
            
            def update_tables(e):
                nonlocal recommended_tables
                if time.value and guests.value and date.value:
                    full_time = f"{date.value} {time.value}"
                    recommended_tables = db.get_available_tables(full_time, int(guests.value) if guests.value else 2)
                    table_dropdown.options = [ft.dropdown.Option(str(t), f"Стол {t}") for t in recommended_tables]
                    page.update()
            
            time.on_change = update_tables
            guests.on_change = update_tables
            date.on_change = update_tables
            
            def create_reservation(e):
                if name.value and phone.value and guests.value and table_dropdown.value:
                    full_time = f"{date.value} {time.value}"
                    db.create_reservation(name.value, phone.value, int(guests.value), full_time, int(table_dropdown.value))
                    page.snack_bar = ft.SnackBar(ft.Text(f"✅ Бронь создана! Стол {table_dropdown.value}"), bgcolor=COLORS['success'])
                    page.snack_bar.open = True
                    name.value = ""
                    phone.value = "+7"
                    guests.value = ""
                    page.update()
            
            today_reservations = db.get_all_reservations(date.value if date.value else datetime.now().strftime('%Y-%m-%d'))
            reservations_list = ft.Column()
            for res in today_reservations:
                reservations_list.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Text(f"👤 {res[1]}", weight=ft.FontWeight.BOLD),
                            ft.Text(f"👥 {res[3]} чел"),
                            ft.Text(f"⏰ {res[4][11:16]}"),
                            ft.Text(f"📋 Стол {res[5]}"),
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        padding=10,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=10
                    )
                )
            
            return ft.Column([
                ft.Text("📅 Бронирование столов", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("🤖 ИИ-анализ: выберите дату и время для рекомендации свободных столов", size=12, color=COLORS['primary']),
                ft.Divider(),
                ft.Row([name, phone], wrap=True),
                ft.Row([guests, date, time], wrap=True),
                table_dropdown,
                ft.ElevatedButton("🔔 Забронировать", on_click=create_reservation, bgcolor=COLORS['primary'], color=ft.Colors.WHITE),
                ft.Divider(),
                ft.Text("Сегодняшние брони", size=16, weight=ft.FontWeight.BOLD),
                reservations_list if reservations_list.controls else ft.Text("Нет броней на сегодня", color=ft.Colors.GREY_500),
            ], spacing=15, scroll=ft.ScrollMode.AUTO)
        
        # ========== АКЦИИ ==========
        def get_promotions_view():
            is_manager = current_user[4] in ['менеджер', 'управляющий', 'директор', 'бар менеджер', 'су шеф']
            
            promo_type_filter = None
            if current_user[4] == 'официант':
                promotions = db.get_promotions()
            elif current_user[4] == 'бармен':
                promotions = db.get_promotions('bar')
            elif current_user[4] == 'повар':
                promotions = db.get_promotions('kitchen')
            else:
                promotions = db.get_promotions()
            
            promotions_list = ft.Column(spacing=10)
            
            for promo in promotions:
                type_icon = "🍸" if promo[4] == "bar" else "🍽️" if promo[4] == "kitchen" else "⭐"
                promotions_list.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Column([
                                ft.Text(f"{type_icon} {promo[1]}", size=16, weight=ft.FontWeight.BOLD),
                                ft.Text(promo[2], size=13, color=ft.Colors.GREY_700),
                                ft.Text(f"🗓 Действует до: {promo[3]}", size=11, color=ft.Colors.GREY_500),
                            ], spacing=5)
                        ]),
                        padding=15,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=10,
                        bgcolor=COLORS['accent']
                    )
                )
            
            add_form = ft.Column()
            if is_manager:
                promo_title = ft.TextField(label="Название акции", width=300)
                promo_description = ft.TextField(label="Описание", multiline=True, min_lines=2, width=400)
                promo_until = ft.TextField(label="Действует до (ГГГГ-ММ-ДД)", value=(datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'), width=200)
                promo_type = ft.Dropdown(
                    label="Тип акции", width=150,
                    options=[
                        ft.dropdown.Option("bar", "🍸 Барные акции"),
                        ft.dropdown.Option("kitchen", "🍽️ Акции на еду"),
                        ft.dropdown.Option("general", "⭐ Общие акции")
                    ]
                )
                
                def add_promotion(e):
                    if promo_title.value and promo_description.value:
                        db.add_promotion(promo_title.value, promo_description.value, promo_until.value, promo_type.value, current_user[0])
                        page.snack_bar = ft.SnackBar(ft.Text("✅ Акция добавлена!"), bgcolor=COLORS['success'])
                        page.snack_bar.open = True
                        show_main_app()
                
                add_form = ft.Column([
                    ft.Text("➕ Добавить новую акцию", size=18, weight=ft.FontWeight.BOLD),
                    ft.Row([promo_title, promo_type], wrap=True),
                    promo_description,
                    promo_until,
                    ft.ElevatedButton("📢 Опубликовать акцию", on_click=add_promotion, bgcolor=COLORS['primary'], color=ft.Colors.WHITE),
                    ft.Divider(),
                ])
            
            return ft.Column([
                ft.Text("🎉 Акции и спецпредложения", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Что нового в баре и на кухне", size=14, color=ft.Colors.GREY_600),
                ft.Divider(),
                promotions_list,
                add_form
            ], scroll=ft.ScrollMode.AUTO, spacing=15)
        
        # ========== УПРАВЛЕНИЕ ==========
        def get_management_view():
            pending_sick = db.get_pending_sick_leaves()
            pending_certs_bar = db.get_pending_certifications('бармен')
            pending_certs_kitchen = db.get_pending_certifications('повар')
            pending_certs_waiter = db.get_pending_certifications('официант')
            
            sick_list = ft.Column()
            for sl in pending_sick:
                sick_list.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Column([
                                ft.Text(f"👤 {sl[7]} ({sl[8]})", weight=ft.FontWeight.BOLD),
                                ft.Text(f"📅 {sl[2]} - {sl[3]}"),
                            ]),
                            ft.Row([
                                ft.IconButton(icon=ft.Icons.CHECK, icon_color=COLORS['success'], on_click=lambda e, sid=sl[0]: approve_sick(sid, True)),
                                ft.IconButton(icon=ft.Icons.CLOSE, icon_color=COLORS['error'], on_click=lambda e, sid=sl[0]: approve_sick(sid, False)),
                            ])
                        ]),
                        padding=10,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=10
                    )
                )
            
            def approve_sick(sick_id, approved):
                db.approve_sick_leave(sick_id, approved)
                show_main_app()
            
            cert_lists = ft.Column()
            
            for cert in pending_certs_bar + pending_certs_kitchen + pending_certs_waiter:
                cert_lists.controls.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Text(f"👤 {cert[7]} ({cert[8]})", weight=ft.FontWeight.BOLD),
                            ft.Text(f"Ответы: {cert[4][:100]}...", size=12),
                            ft.Row([
                                ft.ElevatedButton("✅ Принять", on_click=lambda e, cid=cert[0]: approve_cert(cid, True), bgcolor=COLORS['success']),
                                ft.ElevatedButton("❌ Отклонить", on_click=lambda e, cid=cert[0]: approve_cert(cid, False), bgcolor=COLORS['error']),
                            ])
                        ]),
                        padding=10,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=10
                    )
                )
            
            def approve_cert(cert_id, passed):
                db.approve_certification(cert_id, 100 if passed else 0, current_user[0], passed)
                show_main_app()
            
            return ft.Column([
                ft.Text("⚙️ Управление", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Заявки на больничный", size=18, weight=ft.FontWeight.BOLD),
                sick_list if sick_list.controls else ft.Text("Нет заявок", color=ft.Colors.GREY_500),
                ft.Divider(),
                ft.Text("Аттестации на проверке", size=18, weight=ft.FontWeight.BOLD),
                cert_lists if cert_lists.controls else ft.Text("Нет аттестаций", color=ft.Colors.GREY_500),
            ], spacing=15, scroll=ft.ScrollMode.AUTO)
        
        page.add(
            ft.Row([
                rail,
                ft.VerticalDivider(width=1, color=ft.Colors.GREY_300),
                ft.Column([
                    get_top_bar(),
                    content_area
                ], expand=True)
            ], expand=True, spacing=0)
        )
        show_content(0)
        page.update()
    
    show_login()

ft.app(target=main)
