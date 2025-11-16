import json
import re
from collections import Counter
from typing import List, Dict
import os


class VacancyAnalyzer:
    TECH_KEYWORDS = {
        'python': ['python', 'python3', 'python 3'],
        'ml_frameworks': ['tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn', 'xgboost', 
                         'lightgbm', 'catboost', 'fastai', 'transformers', 'huggingface'],
        'data_libs': ['pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn', 'plotly', 'bokeh'],
        'databases': ['postgresql', 'postgres', 'mysql', 'mongodb', 'redis', 'clickhouse', 
                     'elasticsearch', 'cassandra', 'sqlite', 'oracle', 'sql server'],
        'big_data': ['spark', 'hadoop', 'kafka', 'airflow', 'dask', 'ray'],
        'cloud': ['aws', 'azure', 'gcp', 'google cloud', 's3', 'ec2', 'lambda', 'kubernetes', 'docker'],
        'ml_ops': ['mlflow', 'kubeflow', 'dvc', 'wandb', 'neptune', 'sagemaker'],
        'deployment': ['docker', 'kubernetes', 'fastapi', 'flask', 'django', 'streamlit', 'gradio'],
        'cv': ['opencv', 'pillow', 'pil', 'yolo', 'detectron'],
        'nlp': ['nltk', 'spacy', 'bert', 'gpt', 'transformer', 'word2vec', 'gensim'],
        'stats': ['statistics', 'hypothesis testing', 'a/b testing', 'experimental design'],
    }
    
    def __init__(self, json_file: str):
        self.json_file = json_file
        self.vacancies = self.load_data()
    
    def load_data(self) -> List[Dict]:
        try:
            with open(self.json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except FileNotFoundError:
            print(f"❌ Файл {self.json_file} не найден")
            return []
        except json.JSONDecodeError:
            print(f"❌ Ошибка при чтении JSON файла {self.json_file}")
            return []
    
    def extract_text(self, vacancy: Dict) -> str:
        snippet = vacancy.get('snippet', '')
        if isinstance(snippet, dict):
            requirement = snippet.get('requirement', '')
            responsibility = snippet.get('responsibility', '')
        else:
            requirement = snippet if snippet else vacancy.get('requirements', '')
            responsibility = vacancy.get('responsibility', '')
        
        texts = [
            vacancy.get('name', ''),
            vacancy.get('description', ''),
            requirement,
            responsibility,
        ]
        
        key_skills = vacancy.get('key_skills', [])
        if key_skills:
            if isinstance(key_skills, str):
                texts.append(key_skills)
            elif isinstance(key_skills, list) and len(key_skills) > 0:
                if isinstance(key_skills[0], dict):
                    skills_text = ' '.join([skill.get('name', '') for skill in key_skills])
                else:
                    skills_text = ' '.join(key_skills)
                texts.append(skills_text)
        
        return ' '.join(texts).lower()
    
    def find_technologies(self, text: str) -> Dict[str, List[str]]:
        found_tech = {}
        
        for category, keywords in self.TECH_KEYWORDS.items():
            found = []
            for keyword in keywords:
                pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
                if re.search(pattern, text, re.IGNORECASE):
                    found.append(keyword)
            if found:
                found_tech[category] = found
        
        return found_tech
    
    def extract_tasks(self, vacancy: Dict) -> List[str]:
        tasks = []
        
        description = vacancy.get('description', '')
        snippet = vacancy.get('snippet', '')
        if isinstance(snippet, dict):
            responsibility = snippet.get('responsibility', '')
        else:
            responsibility = vacancy.get('responsibility', '')
        
        text = description + ' ' + responsibility
        
        task_patterns = [
            r'(?:разработка|создание|построение|внедрение|реализация|оптимизация|улучшение|анализ|исследование)[^.]{10,200}',
            r'(?:обучение|тренировка|fine-tuning|развертывание|deployment)[^.]{10,200}',
            r'(?:обработка|preprocessing|feature engineering|feature extraction)[^.]{10,200}',
        ]
        
        for pattern in task_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            tasks.extend(matches)
        
        return tasks[:10]
    
    def analyze_all(self) -> Dict:
        if not self.vacancies:
            return {}
        
        all_technologies = Counter()
        all_tasks = []
        all_skills = Counter()
        experience_levels = Counter()
        salary_ranges = []
        
        for vacancy in self.vacancies:
            text = self.extract_text(vacancy)
            tech = self.find_technologies(text)
            for category, techs in tech.items():
                for t in techs:
                    all_technologies[t] += 1
            
            key_skills = vacancy.get('key_skills', [])
            key_skills_list = vacancy.get('key_skills_list', [])
            
            if key_skills_list:
                for skill_name in key_skills_list:
                    if skill_name:
                        all_skills[skill_name.lower()] += 1
            elif key_skills:
                if isinstance(key_skills, str):
                    skills = [s.strip() for s in key_skills.split(',')]
                    for skill_name in skills:
                        if skill_name:
                            all_skills[skill_name.lower()] += 1
                elif isinstance(key_skills, list):
                    for skill in key_skills:
                        if isinstance(skill, dict):
                            skill_name = skill.get('name', '')
                        else:
                            skill_name = str(skill)
                        if skill_name:
                            all_skills[skill_name.lower()] += 1
            
            tasks = self.extract_tasks(vacancy)
            all_tasks.extend(tasks)
            
            experience = vacancy.get('experience', '')
            if isinstance(experience, dict):
                experience = experience.get('name', '')
            if experience:
                experience_levels[experience] += 1
            
            salary_from = vacancy.get('salary_from')
            if salary_from is not None:
                salary_ranges.append(salary_from)
            else:
                salary = vacancy.get('salary')
                if salary and isinstance(salary, dict) and salary.get('from'):
                    salary_ranges.append(salary['from'])
        
        salary_stats = {}
        if salary_ranges:
            salary_stats = {
                'min': min(salary_ranges),
                'max': max(salary_ranges),
                'avg': sum(salary_ranges) / len(salary_ranges),
                'median': sorted(salary_ranges)[len(salary_ranges) // 2]
            }
        
        return {
            'total_vacancies': len(self.vacancies),
            'top_technologies': dict(all_technologies.most_common(30)),
            'top_skills': dict(all_skills.most_common(50)),
            'experience_distribution': dict(experience_levels),
            'salary_statistics': salary_stats,
            'sample_tasks': all_tasks[:50],  # Примеры задач
        }
    
    def generate_report(self, output_file: str = None):
        """Генерация отчета с анализом"""
        print("🔍 Анализ вакансий...")
        analysis = self.analyze_all()
        
        if not analysis:
            print("❌ Нет данных для анализа")
            return
        
        if output_file is None:
            output_file = "analysis_report.txt"
        
        report_lines = [
            "=" * 80,
            "📊 ОТЧЕТ ПО АНАЛИЗУ ВАКАНСИЙ PYTHON/ML",
            "=" * 80,
            f"\n📈 Всего проанализировано вакансий: {analysis['total_vacancies']}",
            "\n" + "=" * 80,
            "\n🔧 ТОП-30 ТЕХНОЛОГИЙ И ИНСТРУМЕНТОВ:",
            "=" * 80,
        ]
        
        for i, (tech, count) in enumerate(analysis['top_technologies'].items(), 1):
            percentage = (count / analysis['total_vacancies']) * 100
            report_lines.append(f"{i:2d}. {tech:30s} - {count:3d} раз ({percentage:5.1f}%)")
        
        report_lines.extend([
            "\n" + "=" * 80,
            "\n💼 ТОП-50 НАВЫКОВ (из требований):",
            "=" * 80,
        ])
        
        for i, (skill, count) in enumerate(analysis['top_skills'].items(), 1):
            percentage = (count / analysis['total_vacancies']) * 100
            report_lines.append(f"{i:2d}. {skill:40s} - {count:3d} раз ({percentage:5.1f}%)")
        
        report_lines.extend([
            "\n" + "=" * 80,
            "\n📊 РАСПРЕДЕЛЕНИЕ ПО ОПЫТУ:",
            "=" * 80,
        ])
        
        for exp, count in analysis['experience_distribution'].items():
            percentage = (count / analysis['total_vacancies']) * 100
            report_lines.append(f"  {exp:30s} - {count:3d} вакансий ({percentage:5.1f}%)")
        
        if analysis['salary_statistics']:
            salary = analysis['salary_statistics']
            report_lines.extend([
                "\n" + "=" * 80,
                "\n💰 СТАТИСТИКА ПО ЗАРПЛАТАМ:",
                "=" * 80,
                f"  Минимальная: {salary['min']:,.0f} руб.",
                f"  Максимальная: {salary['max']:,.0f} руб.",
                f"  Средняя: {salary['avg']:,.0f} руб.",
                f"  Медианная: {salary['median']:,.0f} руб.",
            ])
        
        report_lines.extend([
            "\n" + "=" * 80,
            "\n📝 ПРИМЕРЫ ЗАДАЧ ИЗ ВАКАНСИЙ:",
            "=" * 80,
        ])
        
        for i, task in enumerate(analysis['sample_tasks'][:20], 1):
            task_short = task[:200] + "..." if len(task) > 200 else task
            report_lines.append(f"\n{i:2d}. {task_short}")
        
        report_lines.extend([
            "\n" + "=" * 80,
            "\n✅ Анализ завершен!",
            "=" * 80,
        ])
        
        report_text = "\n".join(report_lines)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f"\n💾 Отчет сохранен в {output_file}")
        print("\n" + report_text)
        
        json_output = output_file.replace('.txt', '.json')
        with open(json_output, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, ensure_ascii=False, indent=2)
        
        print(f"💾 Данные анализа сохранены в JSON: {json_output}")
        
        return analysis


def main():
    """Основная функция для запуска анализатора"""
    import sys
    
    if len(sys.argv) < 2:
        # Ищем последний созданный файл с вакансиями
        json_files = [f for f in os.listdir('.') if f.startswith('vacancies_') and f.endswith('_extracted.json')]
        if not json_files:
            print("❌ Не найден файл с вакансиями")
            print("💡 Использование: python analyzer.py <путь_к_json_файлу>")
            return
        
        json_file = sorted(json_files)[-1]  # Берем последний
        print(f"📁 Используется файл: {json_file}")
    else:
        json_file = sys.argv[1]
    
    analyzer = VacancyAnalyzer(json_file)
    analyzer.generate_report()


if __name__ == "__main__":
    main()

