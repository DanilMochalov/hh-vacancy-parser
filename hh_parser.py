import requests
import json
import csv
import time
from datetime import datetime
from typing import List, Dict, Optional


class HHParser:
    BASE_URL = "https://api.hh.ru/vacancies"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def search_vacancies(self, text: str = "python ml machine learning",
                       area: int = 113, per_page: int = 100, page: int = 0) -> Dict:
        params = {
            'text': text,
            'area': area,
            'per_page': min(per_page, 100),
            'page': page,
        }
        
        try:
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе: {e}")
            return {}
    
    def get_vacancy_details(self, vacancy_id: str) -> Optional[Dict]:
        url = f"{self.BASE_URL}/{vacancy_id}"
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при получении вакансии {vacancy_id}: {e}")
            return None
    
    def collect_vacancies(self, search_queries: List[str],
                         total_count: int = 200, area: int = 113) -> List[Dict]:
        all_vacancies = []
        vacancy_ids = set()
        
        for query in search_queries:
            if len(all_vacancies) >= total_count:
                break
                
            print(f"\n🔍 Поиск по запросу: '{query}'")
            page = 0
            found_total = None
            
            while len(all_vacancies) < total_count:
                print(f"📄 Загрузка страницы {page + 1}...")
                data = self.search_vacancies(text=query, area=area, page=page, per_page=100)
                
                if not data or 'items' not in data:
                    print(f"  ⚠️ Нет данных для запроса '{query}'")
                    break
                
                if found_total is None:
                    found_total = data.get('found', 0)
                    pages_total = data.get('pages', 0)
                    print(f"  📊 Найдено вакансий: {found_total}, страниц: {pages_total}")
                
                items = data.get('items', [])
                if not items:
                    print(f"  ⚠️ Нет вакансий на странице {page + 1}")
                    break
                
                print(f"  📋 Получено {len(items)} вакансий на странице, уникальных: ", end='')
                new_count = 0
                
                for item in items:
                    vacancy_id = item.get('id')
                    if vacancy_id and vacancy_id not in vacancy_ids:
                        vacancy_ids.add(vacancy_id)
                        new_count += 1
                        
                        details = self.get_vacancy_details(vacancy_id)
                        if details:
                            all_vacancies.append(details)
                            print(f"\r  📋 Получено {len(items)} вакансий на странице, уникальных: {new_count}, всего собрано: {len(all_vacancies)}/{total_count}", end='', flush=True)
                        
                        time.sleep(0.5)
                        
                        if len(all_vacancies) >= total_count:
                            break
                
                print()
                
                pages = data.get('pages', 0)
                if page >= pages - 1 or pages == 0:
                    print(f"  ✅ Завершен обход всех страниц для запроса '{query}'")
                    break
                
                page += 1
                
                if len(all_vacancies) >= total_count:
                    break
                
                time.sleep(1)
        
        print(f"\n✅ Собрано {len(all_vacancies)} вакансий")
        return all_vacancies[:total_count]
    
    def extract_vacancy_data(self, vacancy: Dict) -> Dict:
        salary = vacancy.get('salary')
        salary_str = "Не указана"
        if salary:
            if salary.get('from') and salary.get('to'):
                salary_str = f"{salary['from']} - {salary['to']} {salary.get('currency', '')}"
            elif salary.get('from'):
                salary_str = f"от {salary['from']} {salary.get('currency', '')}"
            elif salary.get('to'):
                salary_str = f"до {salary['to']} {salary.get('currency', '')}"
        
        key_skills = [skill.get('name', '') for skill in vacancy.get('key_skills', [])]
        employer = vacancy.get('employer', {})
        address = vacancy.get('address', {})
        address_str = address.get('raw', 'Не указан') if address else 'Не указан'
        
        return {
            'id': vacancy.get('id'),
            'name': vacancy.get('name', ''),
            'description': vacancy.get('description', ''),
            'snippet': vacancy.get('snippet', {}).get('requirement', ''),
            'salary': salary_str,
            'salary_from': salary.get('from') if salary else None,
            'salary_to': salary.get('to') if salary else None,
            'currency': salary.get('currency', '') if salary else '',
            'experience': vacancy.get('experience', {}).get('name', ''),
            'employment': vacancy.get('employment', {}).get('name', ''),
            'schedule': vacancy.get('schedule', {}).get('name', ''),
            'key_skills': ', '.join(key_skills),
            'key_skills_list': key_skills,
            'employer_name': employer.get('name', ''),
            'employer_url': employer.get('alternate_url', ''),
            'area': vacancy.get('area', {}).get('name', ''),
            'address': address_str,
            'published_at': vacancy.get('published_at', ''),
            'url': vacancy.get('alternate_url', ''),
            'requirements': vacancy.get('snippet', {}).get('requirement', ''),
            'responsibility': vacancy.get('snippet', {}).get('responsibility', ''),
        }
    
    def save_to_json(self, vacancies: List[Dict], filename: str = None):
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"vacancies_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(vacancies, f, ensure_ascii=False, indent=2)
        
        print(f"💾 Полные данные сохранены в {filename}")
        
        extracted = [self.extract_vacancy_data(v) for v in vacancies]
        extracted_filename = filename.replace('.json', '_extracted.json')
        with open(extracted_filename, 'w', encoding='utf-8') as f:
            json.dump(extracted, f, ensure_ascii=False, indent=2)
        
        print(f"💾 Извлеченные данные сохранены в {extracted_filename}")
        return extracted_filename
    
    def save_to_csv(self, vacancies: List[Dict], filename: str = None):
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"vacancies_{timestamp}.csv"
        
        extracted = [self.extract_vacancy_data(v) for v in vacancies]
        
        if not extracted:
            print("❌ Нет данных для сохранения")
            return
        
        csv_data = []
        for v in extracted:
            row = v.copy()
            row['key_skills'] = ', '.join(row.get('key_skills_list', []))
            del row['key_skills_list']
            csv_data.append(row)
        
        fieldnames = csv_data[0].keys()
        
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_data)
        
        print(f"💾 Данные сохранены в CSV: {filename}")
        return filename


def main():
    parser = HHParser()
    
    search_queries = [
        "python machine learning",
        "python ml",
        "python data scientist",
        "python deep learning",
        "python neural network",
        "python tensorflow",
        "python pytorch",
        "python sklearn",
        "python машинное обучение",
        "python ml разработчик",
        "python data science",
        "python аналитик данных",
        "python ml engineer",
        "python mlops",
        "python computer vision",
        "python nlp",
    ]
    
    print("🚀 Начинаем сбор вакансий...")
    vacancies = parser.collect_vacancies(
        search_queries=search_queries,
        total_count=200,
        area=113
    )
    
    if not vacancies:
        print("❌ Не удалось собрать вакансии")
        return
    
    print("\n💾 Сохранение данных...")
    json_file = parser.save_to_json(vacancies)
    csv_file = parser.save_to_csv(vacancies)
    
    print(f"\n✅ Готово! Собрано {len(vacancies)} вакансий")
    print(f"📁 JSON файл: {json_file}")
    print(f"📁 CSV файл: {csv_file}")


if __name__ == "__main__":
    main()

