# Weaviate Agents Movie Assistant

Проект за интелигентен асистент с `Weaviate Query Agent` + `Transformation Agent` (`Movies`, `Actors`).

## Изисквания
- Python 3.10+
- Weaviate Cloud instance
- OpenAI API key

## Инсталиране

1. Клонирай репото
2. Създай virtualenv

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3. Създай `.env` файл с:

```dotenv
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your_weaviate_api_key
OPENAI_API_KEY=your_openai_api_key
``` 

## Зареждане данни

```bash
python load_dataset.py
```

## Стартиране Streamlit UI

```bash
streamlit run app.py
```

### Демонстрация
- Използвай полето за въпрос
- Натисни "Run sample queries" за 5 примерни заявки
- Бутоните и вградените статуси показват активни колекции

## Transformation Agent (по избор)

```bash
python transformation_agent.py
```

След стартиране, виж статус:

```python
from transformation_agent import get_workflow_status
print(get_workflow_status("workflow-id"))
```

## Колекции
- Movies: title, description, genre, rating
- Actors: name, age, movies

## Примерни въпроси
1. Препоръчай два филма от жанра екшън с рейтинг над 8.
2. Кой актьор от списъка играе в филми с поне 2 комедии?
3. Кой филм е най-високо оценен по жанр фентъзи?
4. Има ли актьор над 50 години, който работи в продукция от 2020 г.?
5. Предложи три драматични филма, подходящи за семейна вечер.

## Структура
- `load_dataset.py` - създаване на бази, зареждане, векторизация
- `query_agent.py` - QueryAgent wrapper и ask
- `app.py` - Streamlit интерфейс
- `transformation_agent.py` - Transformation workflow

## Дебъг
- Грешка Missing env → проверете `.env`
- Грешка CSV missing → поставете `datasets/movies.csv` и `datasets/fixed_movies.csv`
