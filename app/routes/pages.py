"""页面路由"""
from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def index():
    """主页面 - 聊天界面"""
    return render_template("chat.html")


@pages_bp.route("/pet")
def pet():
    """桌宠窗口 - 图片版"""
    return render_template("pet.html")
