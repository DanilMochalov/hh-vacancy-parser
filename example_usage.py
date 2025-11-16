"""
Пример использования парсера hh.ru
Демонстрирует основные возможности
"""
from hh_parser import HHParser
from analyzer import VacancyAnalyzer
from prepare_for_ai import prepare_for_ai_analysis


def example_basic_usage():
    """Базовый пример использования"""
    print("=" * 80)
    print("ПРИМЕР 1: Сбор вакансий")
    print("=" * 80)
    
    parser = HHParser()
    
    # Поиск вакансий
    search_queries = ["python machine learning", "python ml"]
    vacancies = parser.collect_vacancies(
        search_queries=search_queries,
        total_count=50,  # Для примера берем меньше
        area=113  # Россия
    )
    
    # Сохранение
    if vacancies:
        json_file = parser.save_to_json(vacancies)
        csv_file = parser.save_to_csv(vacancies)
        print(f"\n✅ Данные сохранены:")
        print(f"   JSON: {json_file}")
        print(f"   CSV: {csv_file}")
        return json_file.replace('.json', '_extracted.json')
    return None


def example_analysis(extracted_file):
    """Пример анализа данных"""
    if not extracted_file:
        print("\n❌ Нет данных для анализа")
        return
    
    print("\n" + "=" * 80)
    print("ПРИМЕР 2: Анализ вакансий")
    print("=" * 80)
    
    analyzer = VacancyAnalyzer(extracted_file)
    analysis = analyzer.generate_report()
    
    if analysis:
        print("\n✅ Анализ завершен!")
        print(f"   Найдено технологий: {len(analysis.get('top_technologies', {}))}")
        print(f"   Найдено навыков: {len(analysis.get('top_skills', {}))}")


def example_ai_preparation(extracted_file):
    """Пример подготовки для AI"""
    if not extracted_file:
        print("\n❌ Нет данных для подготовки")
        return
    
    print("\n" + "=" * 80)
    print("ПРИМЕР 3: Подготовка для анализа в нейросетях")
    print("=" * 80)
    
    ai_file = prepare_for_ai_analysis(extracted_file)
    print(f"\n✅ Данные готовы для анализа в нейросетях: {ai_file}")


if __name__ == "__main__":
    print("\n🚀 Примеры использования парсера hh.ru\n")
    
    # Пример 1: Сбор данных
    extracted_file = example_basic_usage()
    
    # Пример 2: Анализ
    example_analysis(extracted_file)
    
    # Пример 3: Подготовка для AI
    example_ai_preparation(extracted_file)
    
    print("\n" + "=" * 80)
    print("✅ Все примеры выполнены!")
    print("=" * 80)

