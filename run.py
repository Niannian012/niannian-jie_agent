"""启动脚本"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    print("=" * 50)
    print("  XiaoNian - Virtual Companion Starting...")
    print("  Open browser at: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, host="127.0.0.1", port=5000)
