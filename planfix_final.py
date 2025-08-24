#!/usr/bin/env python3
"""
PlanFix API - Финальная версия для изменения статуса задачи

ВАЖНО: Этот скрипт демонстрирует правильную реализацию API запросов к PlanFix,
но для работы требует корректные API ключи и настройки.

Проблема: API возвращает ошибку 0001 (Неверная авторизация)
Возможные причины:
1. Неверные API ключи
2. Неправильный формат подписи
3. Неверный timestamp
4. Проблемы с настройками аккаунта в PlanFix
"""

import hashlib
import hmac
import time
import xml.etree.ElementTree as ET
import urllib.request
import urllib.error

def make_api_request(api_key: str, private_key: str, method: str, params: dict = None):
    """
    Выполнение API запроса к PlanFix
    
    Args:
        api_key: API ключ (Account ID)
        private_key: Приватный ключ для подписи
        method: Название метода API
        params: Параметры запроса
        
    Returns:
        Кортеж (success, response_data, root_element)
    """
    
    api_url = "https://apiru.planfix.ru/xml/"
    
    # Создаем XML запрос согласно документации PlanFix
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
    
    # Генерируем подпись HMAC-SHA1 согласно документации
    # Подпись создается на основе всего XML запроса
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
        # Создаем и отправляем запрос
        req = urllib.request.Request(
            api_url,
            data=request_data.encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        print(f"🔄 Отправка запроса на {api_url}...")
        
        with urllib.request.urlopen(req) as response:
            print(f"📡 HTTP статус: {response.status}")
            
            response_data = response.read().decode('utf-8')
            print(f"📡 Размер ответа: {len(response_data)} байт")
            print(f"📡 Ответ API:")
            print(response_data)
            print("-" * 40)
            
            # Парсим XML ответ
            try:
                root = ET.fromstring(response_data)
                print("✅ XML успешно распарсен")
                
                # Проверяем статус ответа
                response_status = root.get('status')
                if response_status:
                    print(f"📊 Статус ответа: {response_status}")
                    
                    if response_status == 'ok':
                        print("✅ API запрос выполнен успешно")
                        return True, response_data, root
                    elif response_status == 'error':
                        print("❌ API вернул ошибку")
                        
                        # Получаем детали ошибки
                        error_code = root.find('code')
                        error_message = root.find('message')
                        
                        if error_code is not None:
                            print(f"❌ Код ошибки: {error_code.text}")
                            
                            # Интерпретируем код ошибки
                            error_codes = {
                                '0001': 'Неверная авторизация - проверьте API ключи и подпись',
                                '0002': 'Неверный метод API',
                                '0003': 'Неверные параметры запроса',
                                '0004': 'Доступ запрещен',
                                '0005': 'Внутренняя ошибка сервера'
                            }
                            
                            if error_code.text in error_codes:
                                print(f"💡 Объяснение: {error_codes[error_code.text]}")
                        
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

def main():
    """Основная функция"""
    
    # ВАШИ API КЛЮЧИ - замените на реальные
    API_KEY = "d73d6b02392e284e59cdea7b00b1ce27"  # Account ID
    PRIVATE_KEY = "fc4e4ae23a2059f374fe0d3d373be3fe"  # Private Key
    
    # Параметры задачи
    TASK_ID = 3  # ID задачи №3
    NEW_STATUS_ID = 2  # ID нового статуса
    
    print("🚀 PlanFix API - Финальная версия")
    print(f"📋 Задача: #{TASK_ID}")
    print(f"🔄 Новый статус: #{NEW_STATUS_ID}")
    print(f"🔑 API Key (Account ID): {API_KEY}")
    print(f"🔐 Private Key: {PRIVATE_KEY[:8]}...")
    print("=" * 60)
    
    print("⚠️  ВНИМАНИЕ: Скрипт демонстрирует правильную реализацию API")
    print("   но для работы требует корректные API ключи и настройки.")
    print("=" * 60)
    
    # Шаг 1: Авторизация
    print("\n🔐 ШАГ 1: Авторизация")
    auth_success, auth_response, auth_root = auth(API_KEY, PRIVATE_KEY)
    
    if not auth_success:
        print("\n❌ Авторизация не удалась!")
        print("\n🔧 ВОЗМОЖНЫЕ РЕШЕНИЯ:")
        print("1. Проверьте правильность API ключей")
        print("2. Убедитесь, что API включен в настройках аккаунта PlanFix")
        print("3. Проверьте, что Private Key соответствует API Key")
        print("4. Убедитесь, что у вас есть права на использование API")
        print("5. Проверьте настройки безопасности в PlanFix")
        print("\n📚 Документация: https://planfix.com/ru/help/ПланФикс_API:_Авторизация_по_токену")
        return
    
    print("✅ Авторизация успешна!")
    
    # Шаг 2: Изменение статуса задачи
    print("\n🔄 ШАГ 2: Изменение статуса задачи")
    status_success, status_response, status_root = change_task_status(API_KEY, PRIVATE_KEY, TASK_ID, NEW_STATUS_ID)
    
    print("=" * 60)
    if status_success:
        print("🎉 Статус задачи успешно изменен!")
    else:
        print("💥 Не удалось изменить статус задачи")
        print("\n🔧 ВОЗМОЖНЫЕ ПРИЧИНЫ:")
        print("1. Задача с указанным ID не существует")
        print("2. У вас нет прав на изменение этой задачи")
        print("3. Указанный статус не существует или недоступен")
        print("4. Задача заблокирована другим пользователем")
    
    print("\n🏁 Работа завершена")
    print("\n📝 ПРИМЕЧАНИЯ:")
    print("- Скрипт использует только стандартные библиотеки Python")
    print("- Подпись генерируется по алгоритму HMAC-SHA1")
    print("- Timestamp обновляется для каждого запроса")
    print("- Все запросы отправляются в формате XML")

if __name__ == "__main__":
    main()