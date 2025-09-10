from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, ConversationHandler
import random
import datetime
import re

TELEGRAM_BOT_TOKEN = "7673595327:AAF3keTJBCn2FA-EodKAPYd5v4Xi19ZjXYc"

# Состояния диалога
CHOOSING_MODE, IN_SESSION = range(2)

# Хранилище сессий пользователей
user_sessions = {}

# Увеличенная база вопросов для логического режима
LOGIC_QUESTIONS = [
    "🔍 Давайте разберем вашу ситуацию по шагам:\n\n1. В чем именно заключается проблема?\n2. Что вы уже пробовали сделать?\n3. Что мешает решению?\n4. Какие ресурсы или помощь вам нужны?\n5. Какой будет ваш первый шаг?",
    "📊 Проанализируем вместе:\n\n1. Какова ваша главная цель в этой ситуации?\n2. Что уже работает хорошо?\n3. Что требует улучшения и почему?\n4. Какие возможности вы видите?\n5. Как вы измерите успех?",
    "🛠️ Структурируем подход:\n\n1. Опишите идеальный результат\n2. Что стоит на пути к этому результату?\n3. Что полностью под вашим контролем?\n4. Что вне вашего контроля?\n5. Какой минимальный шаг можно сделать прямо сейчас?",
    "🎯 Стратегический анализ:\n\n1. В чем коренная причина проблемы?\n2. Какие есть альтернативные решения?\n3. Какие будут последствия каждого варианта?\n4. Что говорит ваша интуиция?\n5. Какой план действий на неделю?",
    "💡 Поиск решений:\n\n1. Если бы не было ограничений, что бы вы сделали?\n2. Как бы решил эту проблему ваш наставник?\n3. Что вы упускаете из виду?\n4. Какие скрытые возможности есть?\n5. Что нужно сделать в первую очередь?",
    "🤔 Глубокий анализ:\n\n1. Какие предположения вы делаете в этой ситуации?\n2. Что подтверждает эти предположения, а что им противоречит?\n3. Как можно проверить эти предположения?\n4. Что изменится, если эти предположения окажутся неверными?\n5. Какой подход будет наиболее устойчивым к неопределенности?",
    "🧩 Системное мышление:\n\n1. Как эта ситуация связана с другими аспектами вашей жизни?\n2. Какие скрытые взаимосвязи существуют?\n3. Какова система в целом, частью которой является эта ситуация?\n4. Какие долгосрочные последствия могут возникнуть?\n5. Как можно усилить положительные и ослабить отрицательные связи?",
    "⚖️ Взвешивание решений:\n\n1. Какие критерии важны для вас при принятии решения?\n2. Какой вес имеет каждый из этих критериев?\n3. Как каждый вариант соответствует этим критериям?\n4. Что говорит ваше рациональное мышление, а что - интуиция?\n5. Какой вариант оставит вам меньше сожалений в будущем?"
]

# Увеличенная база вопросов для философского режима
PHILOSOPHY_QUESTIONS = [
    "🌌 Погрузимся в глубины вашего запроса:\n\n1. Что вы чувствуете в этой ситуации?\n2. Почему это так важно для вас?\n3. Как это связано с вашими глубинными ценностями?\n4. Что бы сказала ваша мудрая будущая версия себя?\n5. Какой урок несет эта ситуация?",
    "💭 Исследуем вместе:\n\n1. Какие эмоции вызывает эта ситуация?\n2. Что стоит за этими эмоциями?\n3. Как это отражает вашу истинную природу?\n4. Что сказал бы древний философ об этом?\n5. Как это переживание меняет вас?",
    "🕊️ Поразмышляем о глубоком:\n\n1. Что это значит для вашего жизненного пути?\n2. Какие потребности действительно важны?\n3. Как это вписывается в вашу личную историю?\n4. Что действительно имеет значение в конечном счете?\n5. Какой смысл вы можете извлечь?",
    "🌟 Экзистенциальное исследование:\n\n1. Как эта ситуация связана с вашим предназначением?\n2. Что она открывает в вас нового?\n3. Как это влияет на ваше видение мира?\n4. Что бы вы сделали, если бы не боялись?\n5. Какой след хотите оставить в этой ситуации?",
    "📜 Философский диалог:\n\n1. Что для вас значит быть собой в этой ситуации?\n2. Как это связано с вашей свободой выбора?\n3. Что важнее: процесс или результат?\n4. Какова ваша ответственность в этом?\n5. Что останется с вами после разрешения ситуации?",
    "🌠 Трансформационный подход:\n\n1. Как эта ситуация может преобразовать вас?\n2. Что она учит вас о принятии и отпускании?\n3. Как вы можете найти красоту в этом несовершенном моменте?\n4. Что значит быть человеком в этой ситуации?\n5. Как вы можете интегрировать этот опыт в свою историю?",
    "🌀 Внутренний компас:\n\n1. Что ваше внутреннее чувство говорит об этом?\n2. Где вы находите тишину среди шума?\n3. Как вы отличаете голос страха от голоса мудрости?\n4. Что значит быть верным себе в этом?\n5. Как вы можете слушать себя более глубоко?",
    "🌅 Перспектива вечности:\n\n1. Как это выглядит с точки зрения вашего жизненного пути?\n2. Что действительно важно, когда вы смотрите на свою жизнь целиком?\n3. Какой совет вы дали бы другу в similar ситуации?\n4. Что останется, когда эмоции утихнут?\n5. Как вы хотите вспоминать об этом через годы?"
]

# Увеличенная база инсайтов для логического режима
LOGIC_INSIGHTS = [
    "🔍 Ваш ключевой инсайт: решение начинается с первого шага. Вы склонны к аналитическому мышлению, что помогает видеть структуру проблемы, но иногда мешает начать действовать. Ваша ценность — практичность.",
    "📊 Основное открытие: вы ищете устойчивые решения. Ваша сила в способности видеть системные взаимосвязи. Рекомендуется фокусироваться на одном аспекте за раз для большего прогресса.",
    "🛠️ Инсайт: вы цените контроль и предсказуемость. Это дает чувство безопасности, но может ограничивать спонтанные возможности. Баланс между планированием и гибкостью — ваш путь к growth.",
    "🎯 Ваш паттерн: стремление к оптимальному результату. Это приводит к качественным решениям, но иногда к задержкам. Ценность завершения важнее перфекционизма.",
    "💡 Ключевое осознание: вы хорошо определяете root cause проблем. Это сильная сторона. Сфокусируйтесь на действиях, а не на анализе, чтобы ускорить прогресс.",
    "🤔 Глубинное понимание: вы склонны к тщательному анализу, что является сильной стороной, но иногда приводит к 'параличу анализа'. Доверяйте своей способности принимать решения даже при неполной информации.",
    "🧩 Системный инсайт: вы видите взаимосвязи там, где другие видят отдельные элементы. Используйте эту способность для создания комплексных решений, но не забывайте о простых действиях здесь и сейчас.",
    "⚖️ Балансирующее откровение: ваша сила в способности взвешивать разные варианты. Иногда лучший выбор — это тот, который позволяет двигаться вперед, даже если он не идеален."
]

# Увеличенная база инсайтов для философского режима
PHILOSOPHY_INSIGHTS = [
    "🌌 Глубинный инсайт: вы ищете meaning behind events. Ваша ценность — authenticity и глубокие connections. Возможно, ответ уже в вашем внутреннем knowing.",
    "💭 Откровение: вы чувствительны к эмоциональным nuances. Это дар, но иногда burden. Принятие paradoxes — ваш путь к peace.",
    "🕊️ Основное осознание: вы стремитесь к harmony и purpose. Ваша journey — это integration противоположностей внутри себя.",
    "🌟 Инсайт: вы ищете transcendence в ordinary. Ваша ценность — depth over breadth. Возможно, answers уже в present moment, а не в future seeking.",
    "📜 Глубинное понимание: ваш path — это self-discovery через questioning. Ценность процесса важнее destination. Trust your inner wisdom.",
    "🌠 Трансформационное откровение: вы находитесь в процессе превращения challenge в opportunity. Ваша способность находить смысл в трудностях — это суперсила, которая ведет к глубокой трансформации.",
    "🌀 Экзистенциальный инсайт: ваше поиск смысла — это не недостаток, а признак глубины. Иногда questions важнее answers, а journey ценнее destination.",
    "🌅 Перспективный инсайт: вы обладаете способностью видеть beyond immediate circumstances. Эта перспектива помогает находить meaning в повседневности и connection с чем-то большим."
]

# Дополнительные глубокие вопросы для философского режима
DEEP_PHILOSOPHY_QUESTIONS = [
    "🌌 Глубокое погружение:\n\n6. Как эта ситуация отражает ваши глубинные убеждения о мире?\n7. Что бы вы изменили в своем восприятии, чтобы чувствовать больше покоя?\n8. Какой самый ценный урок вы можете извлечь из этого опыта?\n9. Что это говорит о вашем жизненном предназначении?\n10. Как вы можете интегрировать это понимание в свою повседневную жизнь?",
    "💭 Экзистенциальное исследование:\n\n6. Как этот опыт связан с вашим представлением о свободе?\n7. Что для вас значит «быть настоящим» в этой ситуации?\n8. Как это переживание меняет ваше понимание времени?\n9. Что останется важным через 5 лет?\n10. Как вы можете выразить благодарность за этот опыт?",
    "🕊️ Метафизический диалог:\n\n6. Как эта ситуация связана с вашими представлениями о душе?\n7. Что говорит ваше высшее «Я» об этом?\n8. Как вы можете превратить эту challenge в gift?\n9. Что это открывает в отношении вашей связи с универсумом?\n10. Какой самый любящий взгляд вы можете применить к этой ситуации?",
    "🌠 Трансцендентный поиск:\n\n6. Как это переживание связано с вашим чувством принадлежности к чему-то большему?\n7. Что значит быть частью вселенной в этом контексте?\n8. Как вы можете найти священное в обыденном?\n9. Что это учит вас о природе реальности?\n10. Как вы можете жить более осознанно после этого осознания?"
]

# Ключевые слова для определения тем и настроения
KEYWORD_CATEGORIES = {
    "работа": ["работа", "проект", "карьера", "начальник", "коллеги", "задача", "дедлайн"],
    "отношения": ["отношения", "любовь", "друг", "партнер", "семья", "родители", "дети"],
    "здоровье": ["здоровье", "болезнь", "боль", "врач", "диета", "спорт", "самочувствие"],
    "финансы": ["деньги", "финансы", "бюджет", "заработок", "траты", "инвестиции", "долги"],
    "развитие": ["развитие", "рост", "обучение", "навыки", "потенциал", "саморазвитие", "изменения"],
    "духовность": ["духовность", "смысл", "вера", "медитация", "осознанность", "призвание", "предназначение"]
}

EMOTION_KEYWORDS = {
    "тревога": ["тревог", "беспоко", "страх", "опасен", "боюсь", "паник", "нервни"],
    "грусть": ["груст", "печал", "тоск", "одиноче", "разочарован", "боль", "потер"],
    "гнев": ["зло", "гнев", "раздраж", "ярост", "возмущен", "ненавист", "обид"],
    "радость": ["радос", "счаст", "удовольств", "восторг", "энерги", "вдохновен", "оптимизм"],
    "спокойствие": ["споко", "умиротвор", "баланс", "гармони", "удовлетворен", "принят", "мир"]
}

async def ask_ai(prompt, mode, question_count=0):
    """Бесплатные умные вопросы без API"""
    if mode == "logic":
        return random.choice(LOGIC_QUESTIONS)
    else:
        # Для философского режима после 5 вопросов добавляем глубокие
        if question_count >= 5:
            return random.choice(DEEP_PHILOSOPHY_QUESTIONS)
        return random.choice(PHILOSOPHY_QUESTIONS)

def analyze_user_message(message):
    """Анализирует сообщение пользователя для определения тем и эмоций"""
    message_lower = message.lower()
    
    # Определяем категории
    categories = []
    for category, keywords in KEYWORD_CATEGORIES.items():
        if any(keyword in message_lower for keyword in keywords):
            categories.append(category)
    
    # Определяем эмоции
    emotions = []
    for emotion, keywords in EMOTION_KEYWORDS.items():
        if any(keyword in message_lower for keyword in keywords):
            emotions.append(emotion)
    
    return categories, emotions

def generate_insight(mode, user_responses):
    """Генерация инсайта на основе режима и ответов пользователя"""
    if mode == "logic":
        insight_pool = LOGIC_INSIGHTS
    else:
        insight_pool = PHILOSOPHY_INSIGHTS
    
    # Анализируем последний ответ пользователя
    if user_responses:
        last_response = user_responses[-1]
        categories, emotions = analyze_user_message(last_response)
        
        # Выбираем инсайт на основе анализа
        if emotions:
            # Подбираем инсайт в зависимости от эмоций
            if "тревога" in emotions:
                insight_pool = [insight for insight in insight_pool if "безопасност" in insight.lower() or "контрол" in insight.lower() or "практичн" in insight.lower()]
            elif "грусть" in emotions:
                insight_pool = [insight for insight in insight_pool if "смысл" in insight.lower() or "принят" in insight.lower() or "трансформац" in insight.lower()]
            elif "гнев" in emotions:
                insight_pool = [insight for insight in insight_pool if "баланс" in insight.lower() or "гармон" in insight.lower() or "принят" in insight.lower()]
            elif "радость" in emotions:
                insight_pool = [insight for insight in insight_pool if "рост" in insight.lower() or "вдохновен" in insight.lower() or "потенциал" in insight.lower()]
            elif "спокойствие" in emotions:
                insight_pool = [insight for insight in insight_pool if "глубин" in insight.lower() or "мудрос" in insight.lower() or "осознан" in insight.lower()]
        
        if categories:
            # Подбираем инсайт в зависимости от категорий
            if "работа" in categories:
                insight_pool = [insight for insight in insight_pool if "практичн" in insight.lower() or "решен" in insight.lower() or "действ" in insight.lower()]
            elif "отношения" in categories:
                insight_pool = [insight for insight in insight_pool if "connect" in insight.lower() or "гармон" in insight.lower() or "принят" in insight.lower()]
            elif "здоровье" in categories:
                insight_pool = [insight for insight in insight_pool if "баланс" in insight.lower() or "принят" in insight.lower() or "self-care" in insight.lower()]
            elif "финансы" in categories:
                insight_pool = [insight for insight in insight_pool if "практичн" in insight.lower() or "устойчив" in insight.lower() or "решен" in insight.lower()]
            elif "развитие" in categories:
                insight_pool = [insight for insight in insight_pool if "рост" in insight.lower() or "потенциал" in insight.lower() or "трансформац" in insight.lower()]
            elif "духовность" in categories:
                insight_pool = [insight for insight in insight_pool if "смысл" in insight.lower() or "глубин" in insight.lower() or "осознан" in insight.lower()]
    
    # Если после фильтрации не осталось подходящих инсайтов, используем все доступные
    if not insight_pool:
        insight_pool = LOGIC_INSIGHTS if mode == "logic" else PHILOSOPHY_INSIGHTS
    
    insight = random.choice(insight_pool)
    
    # Добавляем персонализацию на основе ответов
    if user_responses:
        last_response = user_responses[-1]
        # Извлекаем ключевые слова из ответа
        words = re.findall(r'\b\w{4,}\b', last_response.lower())
        if words:
            keyword = random.choice(words)
            insight = insight.replace("ситуация", f"ситуация, связанная с '{keyword}'")
    
    return insight

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    # Сохраняем время начала сессии
    user_sessions[user_id] = {
        'mode': None, 
        'start_time': datetime.datetime.now(),
        'message_count': 0,
        'responses': [],
        'awaiting_insight': False
    }
    
    welcome_message = f"""🌟 Привет, {user_name}!

Каждый день мы сталкиваемся с мыслями и эмоциями, которые часто остаются неисследованными. 
inSight помогает не просто записывать их, а глубоко понимать через правильные вопросы.

✨ *Как это работает?*
1. Выбери режим под свое настроение
2. Опиши свою ситуацию или мысль
3. Получи серию провокационных вопросов
4. Обрети ясность и персонализированный инсайт

Твои ответы нигде не сохраняются — это безопасное пространство для твоей рефлексии.

*Доступные команды:*
✅ /start - Начать диалог
🧠 /logic - Логический анализ
💭 /philosophy - Философские размышления
💡 /insight - Получить инсайт
🏠 /main - Главное меню
↩️ /back - Назад
❓ /help - Помощь
⛔️ /stop - Завершить сессию
"""
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown')
    return CHOOSING_MODE

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
🤖 *Помощь по командам inSight*

*Основные команды:*
✅ /start - начать диалог с ботом
🏠 /main - вернуться в главное меню  
↩️ /back - вернуться к выбору режима
❓ /help - показать эту справку
💡 /insight - получить инсайт на основе текущей беседы
⛔️ /stop - завершить текущую сессию

*Режимы работы:*
🧠 /logic - аналитический подход к решению проблем (5 вопросов + инсайт)
💭 /philosophy - глубокое исследование мыслей и эмоций (10 вопросов + инсайт)

*Как это работает?*
1. Выбери режим, который соответствует твоему запросу
2. Опиши свою ситуацию, мысль или эмоцию
3. Получи серию провокационных вопросов для рефлексии
4. После 5 вопросов в логическом режиме или 10 в философском — получи инсайт
5. Исследуй новые перспективы и находи инсайты

💫 *Совет:* Чем подробнее ты опишешь свой запрос, тем более релевантные вопросы получишь!
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    # Сбрасываем сессию
    user_sessions[user_id] = {
        'mode': None, 
        'start_time': datetime.datetime.now(),
        'message_count': 0,
        'responses': [],
        'awaiting_insight': False
    }
    
    await update.message.reply_text(
        f"⛔️ Сессия остановлена. {user_name}, возвращаемся в главное меню!\n\n"
        "Используй /start чтобы начать новую сессию."
    )
    return ConversationHandler.END

async def back_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_id = update.effective_user.id
    if user_id in user_sessions:
        user_sessions[user_id]['mode'] = None
        user_sessions[user_id]['message_count'] = 0
        user_sessions[user_id]['responses'] = []
    
    await update.message.reply_text(
        "↩️ Возвращаемся к выбору режима:\n\n"
        "🧠 /logic - для ясности и решения проблем\n"
        "💭 /philosophy - для глубоких размышлений\n\n"
        "❓ /help - узнать больше о возможностях"
    )
    return CHOOSING_MODE

async def main_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    # Сбрасываем сессию
    user_sessions[user_id] = {
        'mode': None, 
        'start_time': datetime.datetime.now(),
        'message_count': 0,
        'responses': [],
        'awaiting_insight': False
    }
    
    await update.message.reply_text(
        f"🏠 {user_name}, возвращаемся в главное меню!\n\n"
        "Используй /start чтобы начать новую сессию."
    )
    return CHOOSING_MODE

async def insight_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда для принудительного получения инсайта"""
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    if user_id not in user_sessions or not user_sessions[user_id]['mode']:
        await update.message.reply_text("Сначала выбери режим через /logic или /philosophy")
        return
    
    mode = user_sessions[user_id]['mode']
    responses = user_sessions[user_id]['responses']
    
    insight = generate_insight(mode, responses)
    personalized_insight = f"{user_name}, {insight}"
    
    await update.message.reply_text(personalized_insight)
    user_sessions[user_id]['awaiting_insight'] = False
    user_sessions[user_id]['message_count'] = 0

async def logic_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    user_sessions[user_id] = {
        'mode': 'logic', 
        'start_time': datetime.datetime.now(),
        'message_count': 0,
        'responses': [],
        'awaiting_insight': False
    }
    
    await update.message.reply_text(
        "🧠 *Режим Логики* — мы будем анализировать ситуацию структурно, искать практические решения и составлять план действий! После 5 вопросов вы получите персонализированный инсайт.\n\n"
        f"{user_name}, теперь опиши свою ситуацию, мысль или эмоцию. Чем подробнее — тем лучше! ✨",
        parse_mode='Markdown'
    )
    return IN_SESSION

async def philosophy_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    user_sessions[user_id] = {
        'mode': 'philosophy', 
        'start_time': datetime.datetime.now(),
        'message_count': 0,
        'responses': [],
        'awaiting_insight': False
    }
    
    await update.message.reply_text(
        "💭 *Режим Философии* — мы погрузимся в глубины вашего запроса, исследуем скрытые смыслы и экзистенциальные аспекты. После 5 обычных и 5 глубоких вопросов вы получите инсайт.\n\n"
        f"{user_name}, теперь опиши свою ситуацию, мысль или эмоцию. Чем подробнее — тем лучше! ✨",
        parse_mode='Markdown'
    )
    return IN_SESSION

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик текстовых сообщений в состоянии сессии"""
    user_id = update.effective_user.id
    user_message = update.message.text
    user_name = update.effective_user.first_name

    # Если это не текстовое сообщение (команда), игнорируем
    if user_message.startswith('/'):
        return IN_SESSION

    if user_id not in user_sessions:
        await update.message.reply_text("Давай начнем с начала! Отправь /start")
        return ConversationHandler.END

    # Сохраняем ответ пользователя
    user_sessions[user_id]['responses'].append(user_message)
    
    # Увеличиваем счетчик сообщений
    user_sessions[user_id]['message_count'] += 1

    mode = user_sessions[user_id].get('mode')
    if not mode:
        await update.message.reply_text("Сначала выбери режим через /logic или /philosophy")
        return CHOOSING_MODE

    # Проверяем, не пора ли дать инсайт
    message_count = user_sessions[user_id]['message_count']
    if (mode == 'logic' and message_count >= 5) or (mode == 'philosophy' and message_count >= 10):
        insight = generate_insight(mode, user_sessions[user_id]['responses'])
        personalized_insight = f"{user_name}, {insight}\n\n✨ Хочешь продолжить исследование или начать новую сессию? Используй /main для возврата в меню."
        
        await update.message.reply_text(personalized_insight)
        user_sessions[user_id]['message_count'] = 0
        user_sessions[user_id]['awaiting_insight'] = False
        return IN_SESSION

    # Добавляем небольшую задержку для "естественности"
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    ai_response = await ask_ai(user_message, mode, user_sessions[user_id]['message_count'])
    
    # Добавляем персонализированное обращение
    personalized_response = f"{user_name}, {ai_response}\n\n💫 Продолжим исследование? Опиши свои мысли или чувства..."
    
    # Счетчик вопросов для пользователя
    question_num = user_sessions[user_id]['message_count']
    if mode == 'philosophy' and question_num > 5:
        personalized_response += f"\n\n📊 Вопрос {question_num}/10 до инсайта"
    elif mode == 'logic':
        personalized_response += f"\n\n📊 Вопрос {question_num}/5 до инсайта"
    
    await update.message.reply_text(personalized_response)
    
    return IN_SESSION

def main() -> None:
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("main", main_command))
    application.add_handler(CommandHandler("back", back_command))
    application.add_handler(CommandHandler("insight", insight_command))
    application.add_handler(CommandHandler("stop", stop_command))
    application.add_handler(CommandHandler("logic", logic_command))
    application.add_handler(CommandHandler("philosophy", philosophy_command))

    # Основной обработчик диалога
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            CHOOSING_MODE: [
                CommandHandler('logic', logic_command),
                CommandHandler('philosophy', philosophy_command),
                CommandHandler('help', help_command),
                CommandHandler('back', back_command),
                CommandHandler('main', main_command),
                CommandHandler('stop', stop_command)
            ],
            IN_SESSION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message),
                CommandHandler('insight', insight_command),
                CommandHandler('back', back_command),
                CommandHandler('main', main_command),
                CommandHandler('stop', stop_command),
                CommandHandler('help', help_command)
            ]
        },
        fallbacks=[
            CommandHandler('stop', stop_command),
            CommandHandler('main', main_command)
        ],
        allow_reentry=True
    )

    application.add_handler(conv_handler)
    
    print("🤖 Бот запущен! Теперь с улучшенным контентом и без интерактивной панели!")
    application.run_polling()

if __name__ == '__main__':
    main()
    # Добавьте в конец вашего основного файла с ботом:

from signal import signal, SIGINT, SIGTERM
import sys

def graceful_shutdown(signum, frame):
    """Обработка graceful shutdown"""
    print(f"Получен сигнал {signum}, завершаем работу...")
    # Здесь можно добавить сохранение состояния, если нужно
    sys.exit(0)

if __name__ == '__main__':
    # Регистрируем обработчики сигналов для graceful shutdown
    signal(SIGINT, graceful_shutdown)
    signal(SIGTERM, graceful_shutdown)
    
    print("🚀 Запускаем бота на Railway...")
    print("🤖 Бот готов к работе!")
    print("📝 Логи будут отображаться здесь")
    
    try:
        main()
    except Exception as e:
        print(f"❌ Произошла ошибка: {e}")
        # Перезапуск через 5 секунд
        time.sleep(5)