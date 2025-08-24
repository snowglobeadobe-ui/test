#!/usr/bin/env python3
"""
PlanFix API клиент с использованием только стандартных библиотек Python
"""

import hashlib
import hmac
import time
import xml.etree.ElementTree as ET
import urllib.request
import urllib.parse
import urllib.error
from typing import Dict, Any

class PlanFixAPI:
    def __init__(self, api_key: str, private_key: str, base_url: str = "https://apiru.planfix.ru/xml/"):
        """
        Инициализация PlanFix API клиента
        
        Args:
            api_key: API ключ
            private_key: Приватный ключ
            base_url: Базовый URL для API запросов
        """
        self.api_key = api_key
        self.private_key = private_key
        self.base_url = base_url
        
    def _generate_signature(self, data: str) -> str:
        """
        Генерация подписи для запроса
        
        Args:
            data: Данные для подписи
            
        Returns:
            HMAC-SHA1 подпись в hex формате
        """
        return hmac.new(
            self.private_key.encode('utf-8'),
            data.encode('utf-8'),
            hashlib.sha1
        ).hexdigest()
    
    def _make_request(self, method: str, params: Dict[str, Any] = None) -> ET.Element:
        """
        Выполнение API запроса с использованием urllib
        
        Args:
            method: Название метода API
            params: Параметры запроса
            
        Returns:
            XML ответ от API
        """
        # Создаем XML запрос
        request_data = f"""<?xml version="1.0" encoding="UTF-8"?>
<request method="{method}">
    <account>{self.api_key}</account>
    <timestamp>{int(time.time())}</timestamp>
    <params>
"""
        
        if params:
            for key, value in params.items():
                if isinstance(value, dict):
                    request_data += f"        <{key}>\n"
                    for sub_key, sub_value in value.items():
                        request_data += f"            <{sub_key}>{sub_value}</{sub_key}>\n"
                    request_data += f"        </{key}>\n"
                else:
                    request_data += f"        <{key}>{value}</{key}>\n"
        
        request_data += """    </params>
</request>"""
        
        # Генерируем подпись
        signature = self._generate_signature(request_data)
        
        # Создаем запрос
        req = urllib.request.Request(
            self.base_url,
            data=request_data.encode('utf-8'),
            headers={
                'Content-Type': 'application/xml; charset=utf-8',
                'X-Signature': signature,
                'User-Agent': 'PlanFix-API-Python/1.0'
            },
            method='POST'
        )
        
        try:
            # Отправляем запрос
            with urllib.request.urlopen(req) as response:
                response_data = response.read().decode('utf-8')
                
                # Парсим XML ответ
                try:
                    root = ET.fromstring(response_data)
                    return root
                except ET.ParseError as e:
                    raise Exception(f"XML Parse Error: {e} - Response: {response_data}")
                    
        except urllib.error.HTTPError as e:
            raise Exception(f"HTTP Error: {e.code} - {e.read().decode('utf-8')}")
        except urllib.error.URLError as e:
            raise Exception(f"URL Error: {e.reason}")
    
    def auth(self) -> bool:
        """
        Авторизация в API
        
        Returns:
            True если авторизация успешна
        """
        try:
            response = self._make_request("auth.get")
            
            # Проверяем статус ответа
            status = response.find('.//status')
            if status is not None and status.text == 'ok':
                print("✅ Авторизация успешна!")
                return True
            else:
                error = response.find('.//error')
                if error is not None:
                    print(f"❌ Ошибка авторизации: {error.text}")
                else:
                    print("❌ Неизвестная ошибка авторизации")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при авторизации: {e}")
            return False
    
    def change_task_status(self, task_id: int, status_id: int) -> bool:
        """
        Изменение статуса задачи
        
        Args:
            task_id: ID задачи
            status_id: ID нового статуса
            
        Returns:
            True если статус изменен успешно
        """
        try:
            params = {
                'id': task_id,
                'status': status_id
            }
            
            response = self._make_request("task.changeStatus", params)
            
            # Проверяем статус ответа
            status = response.find('.//status')
            if status is not None and status.text == 'ok':
                print(f"✅ Статус задачи #{task_id} успешно изменен на статус #{status_id}")
                return True
            else:
                error = response.find('.//error')
                if error is not None:
                    print(f"❌ Ошибка изменения статуса: {error.text}")
                else:
                    print("❌ Неизвестная ошибка изменения статуса")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при изменении статуса: {e}")
            return False
    
    def get_task_info(self, task_id: int) -> Dict[str, Any]:
        """
        Получение информации о задаче
        
        Args:
            task_id: ID задачи
            
        Returns:
            Словарь с информацией о задаче
        """
        try:
            params = {'id': task_id}
            response = self._make_request("task.get", params)
            
            # Проверяем статус ответа
            status = response.find('.//status')
            if status is not None and status.text == 'ok':
                task = response.find('.//task')
                if task is not None:
                    task_info = {}
                    for child in task:
                        task_info[child.tag] = child.text
                    return task_info
                else:
                    print("❌ Информация о задаче не найдена")
                    return {}
            else:
                error = response.find('.//error')
                if error is not None:
                    print(f"❌ Ошибка получения информации о задаче: {error.text}")
                else:
                    print("❌ Неизвестная ошибка получения информации о задаче")
                return {}
                
        except Exception as e:
            print(f"❌ Ошибка при получении информации о задаче: {e}")
            return {}


def main():
    """
    Основная функция для демонстрации работы с API
    """
    # Конфигурация API
    API_KEY = "d73d6b02392e284e59cdea7b00b1ce27"
    PRIVATE_KEY = "fc4e4ae23a2059f374fe0d3d373be3fe"
    
    # Создаем экземпляр API клиента
    api = PlanFixAPI(API_KEY, PRIVATE_KEY)
    
    print("🚀 Подключение к PlanFix API...")
    print(f"📡 API URL: {api.base_url}")
    print(f"🔑 API Key: {API_KEY[:8]}...")
    print(f"🔐 Private Key: {PRIVATE_KEY[:8]}...")
    print("-" * 50)
    
    # Авторизация
    if not api.auth():
        print("❌ Не удалось авторизоваться. Завершение работы.")
        return
    
    print("-" * 50)
    
    # Получаем информацию о задаче №3
    task_id = 3
    print(f"📋 Получение информации о задаче #{task_id}...")
    task_info = api.get_task_info(task_id)
    
    if task_info:
        print(f"✅ Задача #{task_id} найдена:")
        for key, value in task_info.items():
            if value:
                print(f"   {key}: {value}")
    
    print("-" * 50)
    
    # Изменяем статус задачи №3
    # Примечание: status_id нужно заменить на реальный ID статуса из вашей системы
    new_status_id = 2  # Пример: 2 = "В работе", 3 = "Завершено" и т.д.
    
    print(f"🔄 Изменение статуса задачи #{task_id} на статус #{new_status_id}...")
    
    # Запрашиваем подтверждение пользователя
    confirm = input(f"Вы уверены, что хотите изменить статус задачи #{task_id} на #{new_status_id}? (y/n): ")
    
    if confirm.lower() in ['y', 'yes', 'да', 'д']:
        success = api.change_task_status(task_id, new_status_id)
        if success:
            print("✅ Статус задачи успешно изменен!")
        else:
            print("❌ Не удалось изменить статус задачи")
    else:
        print("❌ Операция отменена пользователем")
    
    print("-" * 50)
    print("🏁 Работа завершена")


if __name__ == "__main__":
    main()