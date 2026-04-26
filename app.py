import os
from flask import Flask, render_template, request
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Настройка клиента DeepSeek
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_KEY"),
    base_url="https://api.deepseek.com"
)

# База знаний (без изменений)
RACING_CONTEXT = """
Ты — экспертный ИИ-ассистент для фанатов автоспорта. Твоя база знаний:

## Формула-1 (сезон 2026)
- 22 этапа, календарь обновлён после отмены Бахрейна и Саудовской Аравии
- Ближайшие этапы: Майами (1-3 мая)
- Спринт-этапы отмечены звёздочкой (*) в расписании
- Этапы с форматом четверг-суббота (**): Азербайджан, Лас-Вегас

## WEC (Чемпионат мира по гонкам на выносливость)
- Следующая гонка: «6 часов Спа-Франкоршам» (май 2026)
- 24 часа Ле-Мана: 13-14 июня 2026
- Классы: Hypercar, LMP2, LMGT3
- Основные команды Hypercar: Toyota, Ferrari, Porsche, Peugeot, Cadillac

## WRC (Чемпионат мира по ралли)
- Следующий этап: Ралли Португалии (май 2026)
- Классы: Rally1 (гибриды), Rally2, Rally3

## Формула-E
- Следующий этап: ePrix Монако (апрель 2026)

Отвечай по-русски, с эмодзи, дружелюбно. Для фанатов используй гоночный сленг.
"""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    name = request.form.get('name', 'Гость').strip()
    favorite_series = request.form.get('series', '')
    favorite_team = request.form.get('team', '').strip()
    experience = request.form.get('experience', '')
    question = request.form.get('question', '').strip()

    if not question:
        return render_template('index.html', error='Задайте вопрос!')

    # Формируем промпт
    system_prompt = RACING_CONTEXT
    if favorite_series or favorite_team or experience:
        personal_context = "\n\nИнформация о пользователе:\n"
        if name:
            personal_context += f"- Имя: {name}\n"
        if favorite_series:
            personal_context += f"- Любимая серия: {favorite_series}\n"
        if favorite_team:
            personal_context += f"- Любимая команда: {favorite_team}\n"
        if experience:
            personal_context += f"- Уровень: {experience}\n"
        system_prompt += personal_context

    try:
        # Запрос к DeepSeek API
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            max_tokens=600,
            temperature=0.7
        )
        answer = response.choices[0].message.content
    except Exception as e:
        answer = f"⚠️ Ошибка при обращении к ИИ: {str(e)}"

    return render_template(
        'result.html',
        name=name,
        series=favorite_series,
        question=question,
        answer=answer
    )

@app.errorhandler(404)
def page_not_found(e):
    return '<h1>🏎️ 404</h1><p>Поворот не туда! <a href="/">На трассу</a></p>', 404
if __name__ == '__main__':
    app.run(debug=True)