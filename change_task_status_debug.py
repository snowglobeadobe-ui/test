#!/usr/bin/env python3
"""
Отладочная версия скрипта для изменения статуса задачи в PlanFix
"""

import hashlib
import hmac
import time
import xml.etree.ElementTree as ET
import urllib.request
import urllib.error

def print_xml_structure(element, level=0):
    """Рекурсивно выводит структуру XML элемента"""
    indent = "  " * level
    text = element.text.strip() if element.text else ""
    print(f"{indent}<{element.tag}>{text}")
    
    for child in element:
        print_xml_structure(child, level + 1)
    
    if element.tail and element.tail.strip():
        print(f"{indent}{element.tail.strip()}")

def change_task_status_debug(api_key: str, private_key: str, task_id: int, new_status_id: int):
    """
    Изменение статуса задачи в PlanFix с подробной отладкой
    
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
    
    print("📝 XML запрос:")
    print(request_data)
    print("-" * 40)
    
    # Генерируем подпись HMAC-SHA1
    signature = hmac.new(
        private_key.encode('utf-8'),
        request_data.encode('utf-8'),
        hashlib.sha1
    ).hexdigest()
    
    print(f"🔐 Подпись HMAC-SHA1: {signature}")
    print("-" * 40)
    
    # Заголовки запроса
    headers = {
        'Content-Type': 'application/xml; charset=utf-8',
        'X-Signature': signature,
        'User-Agent': 'PlanFix-API-Python/1.0'
    }
    
    print("📋 Заголовки запроса:")
    for key, value in headers.items():
        print(f"   {key}: {value}")
    print("-" * 40)
    
    try:
        # Создаем запрос
        req = urllib.request.Request(
            api_url,
            data=request_data.encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        # Отправляем запрос
        print(f"🔄 Отправка запроса на {api_url}...")
        
        with urllib.request.urlopen(req) as response:
            print(f"📡 HTTP статус: {response.status}")
            print(f"📡 HTTP заголовки ответа:")
            for key, value in response.getheaders():
                print(f"   {key}: {value}")
            
            response_data = response.read().decode('utf-8')
            print(f"📡 Размер ответа: {len(response_data)} байт")
            print(f"📡 Ответ API:")
            print(response_data)
            print("-" * 40)
            
            # Парсим ответ
            try:
                root = ET.fromstring(response_data)
                print("✅ XML успешно распарсен")
                
                # Выводим структуру XML
                print("📋 Структура XML ответа:")
                print_xml_structure(root)
                print("-" * 40)
                
                # Проверяем атрибут status в корневом элементе
                response_status = root.get('status')
                if response_status:
                    print(f"📊 Статус ответа (атрибут): {response_status}")
                    
                    if response_status == 'ok':
                        print(f"✅ Статус задачи #{task_id} успешно изменен на #{new_status_id}")
                        return True
                    elif response_status == 'error':
                        print("❌ API вернул ошибку")
                        
                        # Ищем код ошибки
                        error_code = root.find('code')
                        if error_code is not None:
                            print(f"❌ Код ошибки: {error_code.text}")
                        
                        # Ищем сообщение об ошибке
                        error_message = root.find('message')
                        if error_message is not None and error_message.text:
                            print(f"❌ Сообщение об ошибке: {error_message.text}")
                        else:
                            print("❌ Сообщение об ошибке отсутствует")
                    else:
                        print(f"❌ Неизвестный статус ответа: {response_status}")
                else:
                    print("❌ Атрибут status не найден в корневом элементе")
                
                return False
                
            except ET.ParseError as e:
                print(f"❌ Ошибка парсинга XML: {e}")
                print(f"📝 Сырой ответ: {response_data}")
                return False
                
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP ошибка: {e.code}")
        print(f"📝 Заголовки ошибки:")
        for key, value in e.headers.items():
            print(f"   {key}: {value}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"📝 Тело ошибки: {error_body}")
        except:
            pass
        return False
    except urllib.error.URLError as e:
        print(f"❌ Ошибка URL: {e.reason}")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Основная функция"""
    
    # Ваши API ключи
    API_KEY = "d73d6b02392e284e59cdea7b00b1ce27"
    PRIVATE_KEY = "fc4e4ae23a2059f374fe0d3d373be3fe"
    
    # Параметры задачи
    TASK_ID = 3  # ID задачи №3
    NEW_STATUS_ID = 2  # ID нового статуса (измените на нужный)
    
    print("🚀 PlanFix API - Отладочное изменение статуса задачи")
    print(f"📋 Задача: #{TASK_ID}")
    print(f"🔄 Новый статус: #{NEW_STATUS_ID}")
    print(f"🔑 API Key: {API_KEY}")
    print(f"🔐 Private Key: {PRIVATE_KEY[:8]}...")
    print("=" * 60)
    
    # Выполняем изменение статуса с отладкой
    success = change_task_status_debug(API_KEY, PRIVATE_KEY, TASK_ID, NEW_STATUS_ID)
    
    print("=" * 60)
    if success:
        print("🎉 Операция выполнена успешно!")
    else:
        print("💥 Операция завершилась с ошибкой")
    
    print("🏁 Работа завершена")

if __name__ == "__main__":
    main()