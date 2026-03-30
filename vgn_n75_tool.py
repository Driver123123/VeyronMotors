import hid
import time
import sys

# Известные VID/PID для клавиатур на базе популярных контроллеров (часто встречаются у VGN, Ajazz, Royal Kludge)
# VGN часто использует VID 0x258A (Sinowealth/Holtek совместимые) или 0x04D9, 0x0603
TARGET_VIDS = [0x258A, 0x04D9, 0x0603, 0x2000] 
TARGET_NAME_SUBSTRING = "N75"  # Часть имени устройства

def find_keyboard():
    print("Поиск клавиатуры VGN N75...")
    devices = hid.enumerate()
    
    for device in devices:
        vid = device['vendor_id']
        pid = device['product_id']
        manufacturer = device.get('manufacturer_string', '')
        product = device.get('product_string', '')
        path = device['path']
        
        # Проверяем по VID или по названию
        if vid in TARGET_VIDS or (TARGET_NAME_SUBSTRING.lower() in product.lower()):
            print(f"\n[НАЙДЕНО] Устройство:")
            print(f"  Vendor ID: 0x{vid:04X}")
            print(f"  Product ID: 0x{pid:04X}")
            print(f"  Производитель: {manufacturer}")
            print(f"  Продукт: {product}")
            print(f"  Путь: {path}")
            return {'vid': vid, 'pid': pid, 'path': path}
            
    print("\nУстройство не найдено среди известных VID. Вывод всех HID устройств:")
    for device in devices:
        print(f"  VID: 0x{device['vendor_id']:04X}, PID: 0x{device['product_id']:04X}, Product: {device.get('product_string', 'N/A')}")
    
    return None

def send_command(device_info, data):
    """Отправка сырых данных на устройство"""
    try:
        h = hid.Device(path=device_info['path'])
        print(f"\nПодключено к устройству. Отправка команды...")
        
        # Большинство HID устройств ожидают отчет длиной 64 байта (иногда меньше)
        # Заполняем нулями до 64 байт если нужно
        report_size = 64 
        if len(data) < report_size:
            data += [0] * (report_size - len(data))
            
        # Первый байт иногда это номер отчета (обычно 0), зависит от устройства
        # Пробуем отправить как есть (многие современные устройства принимают первый байт как часть данных)
        h.write(data)
        
        print("Команда отправлена.")
        
        # Попытка прочитать ответ (не все устройства отвечают)
        try:
            response = h.read(64, timeout=1000)
            if response:
                print(f"Ответ от устройства: {response}")
            else:
                print("Ответ не получен (это нормально для многих команд настройки).")
        except Exception as e:
            print(f"Ошибка чтения ответа: {e}")
            
        h.close()
        return True
        
    except Exception as e:
        print(f"Ошибка подключения или отправки: {e}")
        return False

def main():
    dev = find_keyboard()
    if not dev:
        print("\nНе удалось найти клавиатуру автоматически.")
        print("Попробуйте запустить скрипт от имени администратора/root.")
        print("Или уточните VID/PID через 'lsusb' (Linux) или 'Device Manager' (Windows).")
        return

    print("\n--- МЕНЮ ---")
    print("1. Тест подключения (отправка пустого пакета)")
    print("2. Смена цвета на Красный (Статический)")
    print("3. Смена цвета на Зеленый (Статический)")
    print("4. Смена цвета на Синий (Статический)")
    print("5. Режим 'Радуга' (Breathing/Rainbow)")
    print("6. Выключить подсветку")
    print("0. Выход")
    
    while True:
        choice = input("\nВыберите действие: ")
        
        command_data = []
        
        if choice == '1':
            # Пустой пакет или стандартный пинг
            command_data = [0x00] * 64 
            send_command(dev, command_data)
            
        elif choice == '2': # Красный
            # Гипотетическая команда: Заголовок + R + G + B + ...
            # Часто формат: [0xAA, 0x01, 0x02, R, G, B, ...] или специфичный для бренда
            # Для примера пробуем частый паттерн для Sonowealth/Holtek:
            # 0x21 - установка цвета, далее байты цветов
            command_data = [0x21, 0x01, 0xFF, 0x00, 0x00] + [0] * 59
            print("Отправка команды: Красный цвет (предположительный протокол)")
            send_command(dev, command_data)

        elif choice == '3': # Зеленый
            command_data = [0x21, 0x01, 0x00, 0xFF, 0x00] + [0] * 59
            print("Отправка команды: Зеленый цвет")
            send_command(dev, command_data)

        elif choice == '4': # Синий
            command_data = [0x21, 0x01, 0x00, 0x00, 0xFF] + [0] * 59
            print("Отправка команды: Синий цвет")
            send_command(dev, command_data)

        elif choice == '5': # Радуга
            # Часто код режима 0x05 или 0x06
            command_data = [0x21, 0x05] + [0] * 62
            print("Отправка команды: Режим Радуга")
            send_command(dev, command_data)

        elif choice == '6': # Выкл
            command_data = [0x21, 0x00] + [0] * 62
            print("Отправка команды: Выключить подсветку")
            send_command(dev, command_data)
            
        elif choice == '0':
            break
        else:
            print("Неверный выбор")

if __name__ == "__main__":
    # Предупреждение для Linux
    if sys.platform.startswith('linux'):
        print("ВНИМАНИЕ: На Linux может потребоваться запуск от root или настройка udev правил для доступа к HID.")
    
    main()
