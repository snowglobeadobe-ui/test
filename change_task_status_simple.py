#!/usr/bin/env python3
"""
Простой скрипт для изменения статуса задачи в PlanFix (только стандартные библиотеки)
"""

import hashlib
import hmac
import time
import xml.etree.ElementTree as ET
import urllib.request
import urllib.error

def change_task_status(api_key: str, private_key: str, task_id: int, new_status_id: int):
    """
    Изменение статуса задачи в PlanFix
    
    Args:
        api_key: API ключ
        private_key: Приватный ключ  
        task_id: ID задачи
        new_status_id: ID нового статуса
    """
    
    # URL API
    api_url = "https://apiru.planfix.ru/xml/"
    
    # Создаем XML запрос
    timestamp = int(time.time())
    request_data = f"""<?xml version="1.0" encoding="UTF-8"?>
<request method="task.changeStatus">
    <account>{api_key}</account>
    <timestamp>{timestamp}</timestamp>
    <params>
        <id>{task_id}</id>
        <status>{new_status_id}</status>
    </params>
</request>"""
    
    # Генерируем подпись HMAC-SHA1
    signature = hmac.new(
        private_key.encode('utf-8'),
        request_data.encode('utf-8'),
        hashlib.sha1
    ).hexdigest()
    
    # Заголовки запроса
    headers = {
        'Content-Type': 'application/xml; charset=utf-8',
        'X-Signature': signature,
        'User-Agent': 'PlanFix-API-Python/1.0'
    }
    
    try:
        # Создаем запрос
        req = urllib.request.Request(
            api_url,
            data=request_data.encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        # Отправляем запрос
        print(f"🔄 Отправка запроса на изменение статуса задачи #{task_id}...")
        
        with urllib.request.urlopen(req) as response:
            response_data = response.read().decode('utf-8')
            
            # Парсим ответ
            root = ET.fromstring(response_data)
            status = root.find('.//status')
            
            if status is not None and status.text == 'ok':
                print(f"✅ Статус задачи #{task_id} успешно изменен на #{new_status_id}")
                return True
            else:
                error = root.find('.//error')
                if error is not None:
                    print(f"❌ Ошибка API: {error.text}")
                else:
                    print("❌ Неизвестная ошибка API")
                return False
                
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP ошибка: {e.code}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"Ответ: {error_body}")
        except:
            pass
        return False
    except urllib.error.URLError as e:
        print(f"❌ Ошибка URL: {e.reason}")
        return False
    except Exception as e:
        print(f"❌ Ошибка при выполнении запроса: {e}")
        return False

def main():
    """Основная функция"""
    
    # Ваши API ключи
    API_KEY = "d73d6b02392e284e59cdea7b00b1ce27"
    PRIVATE_KEY = "fc4e4ae23a2059f374fe0d3d373be3fe"
    
    # Параметры задачи
    TASK_ID = 3  # ID задачи №3
    NEW_STATUS_ID = 2  # ID нового статуса (измените на нужный)
    
    print("🚀 PlanFix API - Изменение статуса задачи")
    print(f"📋 Задача: #{TASK_ID}")
    print(f"🔄 Новый статус: #{NEW_STATUS_ID}")
    print("-" * 40)
    
    # Выполняем изменение статуса
    success = change_task_status(API_KEY, PRIVATE_KEY, TASK_ID, NEW_STATUS_ID)
    
    if success:
        print("🎉 Операция выполнена успешно!")
    else:
        print("💥 Операция завершилась с ошибкой")
    
    print("-" * 40)

if __name__ == "__main__":
    main()