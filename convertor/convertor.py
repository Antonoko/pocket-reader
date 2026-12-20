import os
import json
import sys
from pathlib import Path

def change_to_script_directory():
    if hasattr(sys, 'frozen'):               #check if the program is running as a PyInstaller bundled executable
        os.chdir(os.path.dirname(sys.executable))   #change dir to the .exe directory
    else:
        os.chdir(os.path.dirname(__file__))  #change dir to .py script directory

MAX_CHAR_PER_TXT = 30000

# PRT: pocket reader text
def print_title():
    clear_screen()
    print("""

    Pocket Reader 是一款运行在 playdate 上的中文阅读器。

    本工具可以将 txt 转换为支持阅读的 .PRT 文件（可以先使用 calibre 将电子书转为 txt）
    接着通过以下步骤导入到 playdate：

    1. 将 playdate 设置为“数据传输模式”：
        Settings → System → Reboot to Data Disk → 通过数据线连接到电脑上

    2. 将转换完成的 .PRT 文件放于 Data/com.haru.pocket_reader 中
          
    3. 退出“数据传输模式”，打开 Pocket Reader 即可阅读

    -------------------------------------------------------------------
""")
    
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def press_any_key_to_continue():
    input("\n按回车键继续...")


def load_glyphs():
    path = Path(__file__).with_name("pocketReaderConverter") / "glyphs.js"
    table = json.loads(path.read_text("utf8").split("const glyphs = ", 1)[1].strip().removesuffix(";"))
    return set(table["supported"]), {
        char: f"【{reading}】"
        for reading, chars in table["readings"].items() for char in chars
    }


SUPPORTED, PINYIN = load_glyphs()
SPACING = {"\t": "    ", "　": "  ", "\xa0": " "}


def convert_text(text):
    parts, current = [], []
    replaced = unknown = 0
    for char in text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n"):
        if char in SUPPORTED:
            token = char
        elif char in SPACING:
            token = SPACING[char]
        elif char in PINYIN:
            token = PINYIN[char]
            replaced += 1
        else:
            token = "?"
            unknown += 1
        if len(current) + len(token) > MAX_CHAR_PER_TXT:
            parts.append(current)
            current = []
        current.extend(token)
    if not current:
        raise ValueError("文件内容为空")
    parts.append(current)
    return parts, replaced, unknown


def convert_file():
    while(True):
        print_title()
        print(f"""
        请将 txt 文件拖入到窗口中，然后回车确认：
        （超过 {MAX_CHAR_PER_TXT} 字将会自动拆分为多个文件）
            
        """)
        input_txt_filepath = input("> ")
        input_txt_filepath = input_txt_filepath.strip()
        input_txt_filepath = input_txt_filepath.strip('\"').replace('\\ ', ' ')
        if not os.path.exists(input_txt_filepath):
            print("""
            似乎文件不存在……
""")
            print(input_txt_filepath)
            press_any_key_to_continue()
        elif not input_txt_filepath.lower().endswith(".txt"):
            print("""
            似乎文件不是 txt 格式。
""")
            press_any_key_to_continue()
        else:
            break
    

    try:
        path = Path(input_txt_filepath)
        parts, replaced, unknown = convert_text(path.read_text("utf8"))
        print(f"已转拼音 {replaced} 字，无法识别并替换为 ? 的字符 {unknown} 个。")
        for i, part in enumerate(parts, 1):
            suffix = f"_{i}" if len(parts) > 1 else ""
            output = Path(f"{path.stem}{suffix}.PRT")
            output.write_text(json.dumps({"text": part}, ensure_ascii=False, separators=(",", ":")), "utf8")
            print(f"已保存 {output.resolve()}")
    except Exception as e:
        print(f"转换似乎失败了，报错原因：{e}")
    
    press_any_key_to_continue()


if __name__ == "__main__":
    change_to_script_directory()
    try:
        while True:
            convert_file()
    except (EOFError, KeyboardInterrupt):
        pass