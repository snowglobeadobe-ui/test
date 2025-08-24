#!/usr/bin/env python3
"""
PlanFix API - Авторизация и изменение статуса задачи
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

def make_api_request(api_key: str, private_key: str, method: str, params: dict = None):
    """
    Выполнение API запроса к PlanFix
    
    Args:
        api_key: API ключ
        private_key: Приватный ключ
        method: Название метода API
        params: Параметры запроса
        
    Returns:
        Кортеж (success, response_data, root_element)
    """
    
    api_url = "https://apiru.planfix.ru/xml/"
    
    # Создаем XML запрос
    timestamp = int(time.time())
    request_data = f"""<?xml version="1.0" encoding="UTF-8"?>
<request method="{method}">
    <account>{api_key}</account>
    <timestamp>{timestamp}</timestamp>
    <params>
"""
    
    if params:
        for key, value in params.items():
            request_data += f"        <{key}>{value}</{key}>\n"
    
    request_data += """    </params>
</request>"""
    
    print(f"📝 XML запрос для метода '{method}':")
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
                        print("✅ API запрос выполнен успешно")
                        return True, response_data, root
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
                
                return False, response_data, root
                
            except ET.ParseError as e:
                print(f"❌ Ошибка парсинга XML: {e}")
                print(f"📝 Сырой ответ: {response_data}")
                return False, response_data, None
                
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP ошибка: {e.code}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"📝 Тело ошибки: {error_body}")
        except:
            pass
        return False, None, None
    except urllib.error.URLError as e:
        print(f"❌ Ошибка URL: {e.reason}")
        return False, None, None
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False, None, None

def auth(api_key: str, private_key: str):
    """Авторизация в API"""
    print("🔐 Выполнение авторизации...")
    return make_api_request(api_key, private_key, "auth.get")

def change_task_status(api_key: str, private_key: str, task_id: int, new_status_id: int):
    """Изменение статуса задачи"""
    print(f"🔄 Изменение статуса задачи #{task_id} на #{new_status_id}...")
    params = {'id': task_id, 'status': new_status_id}
    return make_api_request(api_key, private_key, "task.changeStatus", params)

def get_task_info(api_key: str, private_key: str, task_id: int):
    """Получение информации о задаче"""
    print(f"📋 Получение информации о задаче #{task_id}...")
    params = {'id': task_id}
    return make_api_request(api_key, private_key, "task.get", params)

def main():
    """Основная функция"""
    
    # Ваши API ключи
    API_KEY = "d73d6b02392e284e59cdea7b00b1ce27"
    PRIVATE_KEY = "fc4e4ae23a2059f374fe0d3d373be3fe"
    
    # Параметры задачи
    TASK_ID = 3  # ID задачи №3
    NEW_STATUS_ID = 2  # ID нового статуса (измените на нужный)
    
    print("🚀 PlanFix API - Авторизация и изменение статуса задачи")
    print(f"📋 Задача: #{TASK_ID}")
    print(f"🔄 Новый статус: #{NEW_STATUS_ID}")
    print(f"🔑 API Key: {API_KEY}")
    print(f"🔐 Private Key: {PRIVATE_KEY[:8]}...")
    print("=" * 60)
    
    # Шаг 1: Авторизация
    print("\n🔐 ШАГ 1: Авторизация")
    auth_success, auth_response, auth_root = auth(API_KEY, PRIVATE_KEY)
    
    if not auth_success:
        print("❌ Авторизация не удалась. Завершение работы.")
        return
    
    print("✅ Авторизация успешна!")
    
    # Шаг 2: Получение информации о задаче
    print("\n📋 ШАГ 2: Получение информации о задаче")
    task_success, task_response, task_root = get_task_info(API_KEY, PRIVATE_KEY, TASK_ID)
    
    if task_success:
        print("✅ Информация о задаче получена")
        # Здесь можно вывести детали задачи
    else:
        print("⚠️ Не удалось получить информацию о задаче, но продолжаем...")
    
    # Шаг 3: Изменение статуса задачи
    print("\n🔄 ШАГ 3: Изменение статуса задачи")
    status_success, status_response, status_root = change_task_status(API_KEY, PRIVATE_KEY, TASK_ID, NEW_STATUS_ID)
    
    print("=" * 60)
    if status_success:
        print("🎉 Статус задачи успешно изменен!")
    else:
        print("💥 Не удалось изменить статус задачи")
    
    print("🏁 Работа завершена")

if __name__ == "__main__":
    main()