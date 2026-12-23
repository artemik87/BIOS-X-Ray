<img width="1365" height="684" alt="Снимок экрана 2026-12-23 121157" src="https://github.com/user-attachments/assets/04b77bf7-35f4-437a-9d93-c2bb198af8ab" />
<img width="1365" height="689" alt="Снимок экрана 2026-12-23 121206" src="https://github.com/user-attachments/assets/1054c5f0-0ab3-4745-a25e-e7469907cbb5" />
<img width="1360" height="689" alt="Снимок экрана 2026-12-23 121715" src="https://github.com/user-attachments/assets/c15188e3-27df-41ec-86be-b803640de4cc" />
<img width="1365" height="689" alt="Снимок экрана 2026-12-23 121724" src="https://github.com/user-attachments/assets/c5221b84-f6b6-4131-882f-e88eb243fa6d" />
EN

BIOS X-Ray is a lightweight, standalone visual firmware inspector for Windows that extracts and renders interactive setup menus directly from raw .rom, .bin, .cap, .fd, .bio, and .wph BIOS images — without flashing hardware or booting heavy virtual machines.

✨ Key Features

3 Built-in Parsing Engines:
UEFI 2.1 – 2.10 HII/IFR Engine: Parses EFI_HII_PACKAGE_FORMS & EFI_HII_STRING_PACKAGE (AMI Aptio IV/V, Phoenix SecureCore, modern InsydeH2O) with automatic LZMA and Zstandard decompression.
EFI 1.10 / Insyde HII 1.0 Engine: Extracts legacy UEFI setup trees and unlocked hidden tabs (Power, Advanced) from early InsydeH2O / Compal laptop firmware.
Legacy 16-bit CMOS Engine: Scans classic Award Modular BIOS, AMIBIOS8, and PhoenixBIOS 4.0 images.
Auto BIOS Color Detection: Automatically switches the screen theme to match the detected firmware era (Modern Dark UEFI, Insyde Classic Blue, or Legacy CMOS Blue).
4-Zone Layout & Corrupted Dump Protection: Displays file metadata, firmware architecture passport, live menu screen, and diagnostics log. If a damaged or non-BIOS file is loaded, the screen switches to NO SIGNAL with an exact error code (ERR 0x01 – 0x05).
Bilingual UI (EN / RU) & Full Keyboard Navigation: Navigate tabs with ← / →, move with ↑ / ↓, enter submenus or toggle values with Enter, and return with Esc.

🚀 Quick Start

Download BIOS_X-Ray.exe from the Releases on GitHub.
Click Open BIOS and select any .rom, .bin, .cap, .fd, .bio, or .wph image.
Inspect visible and unlocked tabs, submenu trees, and VarOffset addresses safely offline.

RU

*BIOS X-Ray* — лёгкая автономная утилита для Windows, которая вскрывает бинарные образы прошивок (`.rom`, `.bin`, `.cap`, `.fd`, `.bio`, `.wph`) и строит интерактивный экран меню BIOS прямо в окне программы без прошивки железа и запуска громоздких виртуальных машин.

✨ Основные возможности

3 встроенных движка парсинга:

*UEFI 2.1 – 2.10 HII/IFR* разбирает таблицы форм `EFI\_HII\_PACKAGE\_FORMS` и строк `EFI\_HII\_STRING\_PACKAGE` (AMI Aptio IV/V, Phoenix SecureCore, современные InsydeH2O) с автоматической распаковкой `LZMA` и `Zstandard`.

*EFI 1.10 / Insyde HII 1.0* извлекает структуру меню из ранних прошивок InsydeH2O / Compal.

*Legacy 16-bit CMOS* сканирует классические 16-битные прошивки `Award Modular BIOS`, `AMIBIOS8` и `PhoenixBIOS 4.0`.

*Автоподгрузка цвета BIOS* программа сама включает аутентичную тему экрана под поколение прошивки (`Modern Dark UEFI`, `Insyde Blue` или `Legacy CMOS Blue`).

*4-зонный интерфейс и защита от битых дампов* при загрузке повреждённого файла окно предпросмотра переключается в чёрный экран `NO SIGNAL` с выводом точного кода ошибки (`ERR 0x01 – 0x05`).

*Двуязычный интерфейс (`RU / EN`) и управление с клавиатуры* переключение вкладок стрелками `← / →`, навигация `↑ / ↓`, вход в подменю / переключение значений по `Enter`, возврат назад по `Esc`.



🚀 Быстрый старт

1. Скачайте `BIOS\_X-Ray.exe` из раздела [Releases].

2. Нажмите *Открыть BIOS* и выберите файл прошивки (`.rom`, `.bin`, `.cap`, `.fd`, `.bio`, `.wph`).

3. Изучайте структуру вкладок, подменю и адреса переменных `VarOffset` полностью офлайн.


