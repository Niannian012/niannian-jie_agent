"""念念姐桌宠启动器 - 浮动桌面宠物窗口"""
import webview
import webbrowser
import os

CHAT_URL = "http://127.0.0.1:5000"
PET_URL = "http://127.0.0.1:5000/pet"


class PetAPI:
    """桌宠窗口与 Python 后端通信的 API"""

    def open_chat(self):
        """打开聊天窗口 - 每次点都打开浏览器"""
        webbrowser.open(CHAT_URL)

    def close_pet(self):
        """关闭桌宠"""
        os._exit(0)


def main():
    pet_window = webview.create_window(
        title="NianNian Jie",
        url=PET_URL,
        width=300,
        height=380,
        frameless=True,
        transparent=True,
        on_top=True,
        resizable=False,
        easy_drag=True,
        js_api=PetAPI(),
    )
    webview.start(debug=False)


if __name__ == "__main__":
    main()
