#!/usr/bin/env python3
"""
Script to extract Russian test cases from PDF, translate to English, and upload to Testoria API
"""

import pdfplumber
import json
import re
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

# API Configuration
API_BASE_URL = os.getenv("FEATURE_API_LINK", "https://api.testoria.gammait.net")
ADMIN_USERNAME = os.getenv("FEATURE_ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("FEATURE_ADMIN_PASSWORD", "Admin123")
PROJECT_ID = 2

# Simple translation mapping for common Russian -> English test case terms
TRANSLATION_MAP = {
    "Регистрация": "Registration",
    "Вход": "Login",
    "Выход": "Logout",
    "Сброс пароля": "Password Reset",
    "Пользователь": "User",
    "Администратор": "Administrator",
    "Гость": "Guest",
    "Высокий": "High",
    "Средний": "Medium",
    "Низкий": "Low",
    "Товар": "Product",
    "Корзина": "Cart",
    "Заказ": "Order",
    "Категория": "Category",
    "Бренд": "Brand",
    "Поиск": "Search",
    "Добавление": "Adding",
    "Удаление": "Deletion",
    "Обновление": "Update",
    "Управление": "Management",
    "Предусловия": "Preconditions",
    "Постусловие": "Postcondition",
    "Ожидаемый результат": "Expected Result",
    "Шаг": "Step",
    "Перейти": "Navigate",
    "Нажать": "Click",
    "Ввести": "Enter",
    "Проверить": "Verify",
    "Убедиться": "Ensure",
    "Открывается": "Opens",
    "Загружается": "Loads",
    "Отображается": "Displays",
    "Успех": "Success",
    "Ошибка": "Error",
    "Активен": "Active",
    "Одобрен": "Approved",
    "Отклонён": "Rejected",
    "Панель администратора": "Admin Panel",
    "Каталог": "Catalog",
    "Дашборд": "Dashboard",
    "Профиль": "Profile",
    "Настройки": "Settings",
    "Email": "Email",
    "Пароль": "Password",
    "Телефон": "Phone",
    "Компания": "Company",
    "Имя": "First Name",
    "Фамилия": "Last Name",
    "Статус": "Status",
    "Дата": "Date",
    "Цена": "Price",
    "Количество": "Quantity",
    "Описание": "Description",
    "Фильтр": "Filter",
    "Поле": "Field",
    "Кнопка": "Button",
    "Форма": "Form",
    "Таблица": "Table",
    "Список": "List",
    "Иконка": "Icon",
    "Изображение": "Image",
    "Ссылка": "Link",
    "Диалог": "Dialog",
    "Уведомление": "Notification",
    "Сообщение": "Message",
    "Перезагрузить": "Reload",
    "Сохранить": "Save",
    "Отправить": "Submit",
    "Редактировать": "Edit",
    "Создать": "Create",
    "Удалить": "Delete",
    "Восстановить": "Restore",
    "Отключить": "Disable",
    "Включить": "Enable",
    "Переключить": "Switch",
    "Язык": "Language",
    "RU": "RU",
    "EN": "EN",
    "RO": "RO",
}

class TestCaseUploader:
    def __init__(self, api_base_url: str, admin_username: str, admin_password: str):
        self.api_base_url = api_base_url
        self.admin_username = admin_username
        self.admin_password = admin_password
        self.token = None
        self.session = requests.Session()

    def authenticate(self) -> bool:
        """Authenticate with API and get token"""
        try:
            resp = self.session.post(
                f"{self.api_base_url}/api/v1/auth/login",
                data={
                    "username": self.admin_username,
                    "password": self.admin_password,
                    "grant_type": "password"
                },
                verify=False
            )
            if resp.status_code == 200:
                data = resp.json()
                self.token = data.get("access_token")
                self.session.headers.update({
                    "Authorization": f"Bearer {self.token}",
                    "Content-Type": "application/json"
                })
                print(f"✓ Authenticated successfully")
                return True
            else:
                print(f"✗ Authentication failed: {resp.status_code}")
                print(f"  Response: {resp.text}")
                return False
        except Exception as e:
            print(f"✗ Authentication error: {e}")
            return False

    def extract_test_cases_from_pdf(self, pdf_path: str) -> Dict[str, Dict]:
        """Extract all test cases from PDF"""
        print(f"\n📄 Extracting test cases from {pdf_path}...")

        all_text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    all_text += text + "\n"

        test_cases = {}

        # Split by test case pattern (TC-XXX)
        tc_pattern = r"TC-\d{3}"
        matches = list(re.finditer(tc_pattern, all_text))

        for i, match in enumerate(matches):
            tc_id = match.group()
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(all_text)
            tc_text = all_text[start:end]

            test_cases[tc_id] = self._parse_test_case(tc_id, tc_text)

        print(f"✓ Extracted {len(test_cases)} test cases")
        return test_cases

    def _parse_test_case(self, tc_id: str, text: str) -> Dict:
        """Parse a single test case from raw text"""

        # Extract title (first line after TC-XXX)
        title_match = re.search(rf"{tc_id}\s*[—-]\s*(.+?)(?:\n|$)", text)
        title = title_match.group(1).strip() if title_match else tc_id

        # Extract priority (Высокий/Средний/Низкий)
        priority_ru = "medium"
        if "Высокий" in text.split('\n')[0:5]:
            priority_ru = "high"
        elif "Низкий" in text.split('\n')[0:5]:
            priority_ru = "low"

        # Extract preconditions
        preconditions = ""
        precon_match = re.search(r"Предусловия?:?\s*\n((?:[^#\n]|\n(?!\s*#))*?)(?=\n#|\nПостусловие|$)", text, re.IGNORECASE)
        if precon_match:
            preconditions = precon_match.group(1).strip()

        # Extract steps with expected results
        steps = []
        step_pattern = r"(\d+)\s+(.+?)(?=\n\d+\s+|$)"

        steps_section = re.search(r"#\s*Шаг\s*Ожидаемый\s*результат\s*\n(.*?)(?=\n\nПостусловие|\nПостусловие|$)", text, re.IGNORECASE | re.DOTALL)

        if steps_section:
            steps_text = steps_section.group(1)
            # Parse step lines
            step_lines = [line for line in steps_text.split('\n') if line.strip()]

            i = 0
            while i < len(step_lines):
                line = step_lines[i]
                if re.match(r'^\d+\s+', line):
                    parts = line.split(None, 1)
                    if len(parts) >= 2:
                        step_num = parts[0]
                        step_desc = parts[1]

                        # Get expected result (next line)
                        expected = ""
                        if i + 1 < len(step_lines) and not re.match(r'^\d+\s+', step_lines[i + 1]):
                            expected = step_lines[i + 1]
                            i += 1

                        steps.append({
                            "step": step_desc,
                            "expected": expected
                        })

                i += 1

        # Extract postconditions
        postconditions = ""
        postcon_match = re.search(r"Постусловие:?\s*\n(.+?)(?=\n|$)", text)
        if postcon_match:
            postconditions = postcon_match.group(1).strip()

        return {
            "id": tc_id,
            "title": title,
            "priority": priority_ru,
            "preconditions": preconditions,
            "steps": steps,
            "description": postconditions,
            "raw_text": text[:500]  # Keep first 500 chars for reference
        }

    def translate_test_case(self, tc: Dict) -> Dict:
        """Translate a test case from Russian to English using pattern matching"""

        translated_tc = {
            "id": tc["id"],
            "title": self._translate_text(tc["title"]),
            "priority": self._translate_priority(tc["priority"]),
            "preconditions": self._translate_text(tc["preconditions"]),
            "steps": [
                {
                    "step": self._translate_text(s["step"]),
                    "expected": self._translate_text(s["expected"])
                }
                for s in tc["steps"]
            ],
            "description": self._translate_text(tc["description"])
        }

        return translated_tc

    def _translate_text(self, text: str) -> str:
        """Translate Russian text to English using term mapping"""
        if not text:
            return text

        # Apply translation map
        translated = text
        for ru_term, en_term in TRANSLATION_MAP.items():
            # Case-insensitive replacement for better coverage
            pattern = re.compile(re.escape(ru_term), re.IGNORECASE)
            translated = pattern.sub(en_term, translated)

        return translated

    def _translate_priority(self, priority: str) -> str:
        """Translate priority level"""
        priority_map = {
            "high": "high",
            "medium": "medium",
            "low": "low",
            "Высокий": "high",
            "Средний": "medium",
            "Низкий": "low",
        }
        return priority_map.get(priority, "medium")

    def create_test_case_in_api(self, tc: Dict, project_id: int, suite_id: int) -> Optional[int]:
        """Create a test case in the Testoria API"""

        payload = {
            "suite_id": suite_id,
            "title": tc["title"],
            "description": tc.get("description", ""),
            "preconditions": tc.get("preconditions", ""),
            "steps": tc.get("steps", []),
            "priority": tc.get("priority", "medium"),
            "type": "manual",
            "status": "active",
            "tags": [tc["id"]]
        }

        try:
            resp = self.session.post(
                f"{self.api_base_url}/api/v1/projects/{project_id}/test-cases",
                json=payload
            )

            if resp.status_code in (200, 201):
                result = resp.json()
                tc_id = result.get("id")
                print(f"  ✓ {tc['id']}: {tc['title'][:50]}... (ID: {tc_id})")
                return tc_id
            else:
                print(f"  ✗ {tc['id']}: Failed - {resp.status_code}")
                print(f"    Response: {resp.text[:200]}")
                return None
        except Exception as e:
            print(f"  ✗ {tc['id']}: Error - {e}")
            return None

    def upload_all_test_cases(self, test_cases: Dict, project_id: int, suite_id: int):
        """Upload all translated test cases to the project"""

        print(f"\n🔄 Translating {len(test_cases)} test cases to English...")
        translated_cases = {}

        for i, (tc_id, tc) in enumerate(test_cases.items(), 1):
            print(f"  [{i}/{len(test_cases)}] Translating {tc_id}...")
            translated = self.translate_test_case(tc)
            translated_cases[tc_id] = translated

        print(f"\n📤 Uploading {len(translated_cases)} test cases to project {project_id}, suite {suite_id}...")

        uploaded_count = 0
        for tc_id, tc in translated_cases.items():
            if self.create_test_case_in_api(tc, project_id, suite_id):
                uploaded_count += 1

        print(f"\n✓ Upload complete: {uploaded_count}/{len(translated_cases)} test cases uploaded successfully")
        return translated_cases


def main():
    print("=" * 70)
    print("Loial B2B Test Cases - Russian to English Translator & Uploader")
    print("=" * 70)

    # Initialize uploader
    uploader = TestCaseUploader(API_BASE_URL, ADMIN_USERNAME, ADMIN_PASSWORD)

    # Step 1: Authenticate
    print("\n🔐 Authenticating...")
    if not uploader.authenticate():
        print("Failed to authenticate. Exiting.")
        return

    # Get suite ID
    suite_id = None
    if os.path.exists(".suite_id"):
        with open(".suite_id", "r") as f:
            suite_id = int(f.read().strip())
        print(f"✓ Using test suite ID: {suite_id}")
    else:
        print("Error: Suite ID not found. Run setup first.")
        return

    # Step 2: Extract test cases from PDF
    pdf_path = "Loial_B2B_Test_Cases.pdf"
    if not os.path.exists(pdf_path):
        print(f"Error: {pdf_path} not found")
        return

    test_cases = uploader.extract_test_cases_from_pdf(pdf_path)

    # Step 3: Translate and upload
    translated = uploader.upload_all_test_cases(test_cases, PROJECT_ID, suite_id)

    # Save summary
    summary = {
        "total_extracted": len(test_cases),
        "total_uploaded": len(translated),
        "project_id": PROJECT_ID,
        "suite_id": suite_id,
        "test_cases": translated
    }

    with open("upload_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Summary saved to upload_summary.json")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
