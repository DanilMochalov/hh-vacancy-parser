import json
import os
from typing import List, Dict


def prepare_for_ai_analysis(json_file: str, output_file: str = None):
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            vacancies = json.load(f)
    except FileNotFoundError:
        print(f"❌ Файл {json_file} не найден")
        return
    except json.JSONDecodeError:
        print(f"❌ Ошибка при чтении JSON файла")
        return
    
    if not isinstance(vacancies, list):
        print("❌ Неверный формат данных")
        return
    
    prepared_data = []
    
    for vacancy in vacancies:
        snippet = vacancy.get('snippet', '')
        if isinstance(snippet, dict):
            requirements = snippet.get('requirement', '')
            responsibilities = snippet.get('responsibility', '')
        else:
            requirements = snippet if snippet else vacancy.get('requirements', '')
            responsibilities = vacancy.get('responsibility', '')
        
        key_skills = vacancy.get('key_skills', [])
        key_skills_list = vacancy.get('key_skills_list', [])
        
        if key_skills_list:
            skills = key_skills_list
        elif key_skills:
            if isinstance(key_skills, str):
                skills = [s.strip() for s in key_skills.split(',') if s.strip()]
            elif isinstance(key_skills, list):
                skills = [skill.get('name', '') if isinstance(skill, dict) else str(skill) 
                         for skill in key_skills]
            else:
                skills = []
        else:
            skills = []
        
        experience = vacancy.get('experience', '')
        if isinstance(experience, dict):
            experience = experience.get('name', '')
        
        employment = vacancy.get('employment', '')
        if isinstance(employment, dict):
            employment = employment.get('name', '')
        
        salary_from = vacancy.get('salary_from')
        salary_to = vacancy.get('salary_to')
        currency = vacancy.get('currency', '')
        
        if salary_from is None:
            salary = vacancy.get('salary')
            if salary and isinstance(salary, dict):
                salary_from = salary.get('from')
                salary_to = salary.get('to')
                currency = salary.get('currency', '')
        
        item = {
            'id': vacancy.get('id'),
            'title': vacancy.get('name', ''),
            'description': vacancy.get('description', ''),
            'requirements': requirements,
            'responsibilities': responsibilities,
            'skills': skills,
            'experience': experience,
            'employment': employment,
            'salary': {
                'from': salary_from,
                'to': salary_to,
                'currency': currency,
            },
            'url': vacancy.get('url', '') or vacancy.get('alternate_url', ''),
        }
        
        full_text = f"""
Название: {item['title']}
Описание: {item['description']}
Требования: {item['requirements']}
Обязанности: {item['responsibilities']}
Навыки: {', '.join(item['skills'])}
Опыт: {item['experience']}
"""
        item['full_text'] = full_text.strip()
        
        prepared_data.append(item)
    
    if output_file is None:
        base_name = os.path.splitext(json_file)[0]
        output_file = f"{base_name}_for_ai.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(prepared_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Подготовлено {len(prepared_data)} вакансий")
    print(f"💾 Данные сохранены в {output_file}")
    print(f"\n📋 Формат данных:")
    print(f"   - Каждая вакансия содержит: название, описание, требования, навыки")
    print(f"   - Поле 'full_text' содержит весь текст для анализа в нейросети")
    print(f"   - Данные готовы для загрузки в ChatGPT, Claude, или другие LLM")
    
    prompt_file = output_file.replace('.json', '_prompt.txt')
    create_ai_prompt(prepared_data, prompt_file)
    
    return output_file


def create_ai_prompt(vacancies: List[Dict], output_file: str):
    sample_vacancies = vacancies[:50]
    
    prompt = """Проанализируй следующие вакансии на позиции Python/ML разработчика и ответь на вопросы:

1. Какие технологии и инструменты упоминаются чаще всего? Составь топ-20.
2. Какие основные задачи и обязанности встречаются в вакансиях? Сгруппируй их по категориям.
3. Какие навыки и компетенции требуются чаще всего? Составь топ-15.
4. Какой план обучения ты бы рекомендовал на основе этих вакансий?
5. Какие практические задачи нужно уметь решать?

Вакансии:

"""
    
    for i, vacancy in enumerate(sample_vacancies, 1):
        prompt += f"\n{'='*80}\n"
        prompt += f"ВАКАНСИЯ {i}\n"
        prompt += f"{'='*80}\n"
        prompt += vacancy['full_text']
        prompt += "\n\n"
    
    prompt += "\n" + "="*80 + "\n"
    prompt += "Пожалуйста, проанализируй эти вакансии и ответь на вопросы выше.\n"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(prompt)
    
    print(f"💾 Промпт для нейросети сохранен в {output_file}")
    print(f"   Вы можете скопировать содержимое и вставить в ChatGPT/Claude для анализа")


def main():
    import sys
    
    if len(sys.argv) < 2:
        json_files = [f for f in os.listdir('.') if f.startswith('vacancies_') and f.endswith('_extracted.json')]
        if not json_files:
            print("❌ Не найден файл с вакансиями")
            print("💡 Использование: python prepare_for_ai.py <путь_к_json_файлу>")
            return
        
        json_file = sorted(json_files)[-1]
        print(f"📁 Используется файл: {json_file}")
    else:
        json_file = sys.argv[1]
    
    prepare_for_ai_analysis(json_file)


if __name__ == "__main__":
    main()

