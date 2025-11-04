from flask import Flask, request, jsonify
import pymysql
import jwt
import datetime
SECRET_KEY = "mysecretkey" 
app = Flask(__name__)

def get_connection():
    return pymysql.connect(
        host="localhost",   # 你的 MySQL 主机
        user="root",        # 用户名
        password="ljj21041102",  # 登录密码
        database="flask_demo",
        charset="utf8mb4"
    )

def get_user_by_token(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE username=%s", (username,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None # 返回 (username, password) 或 None

@app.route("/login",methods=["POST"])
def login_api():
    data = request.get_json()
    user_name = data.get("username")
    pwd = data.get("password")
    user_psd = get_user_by_token(user_name)

    if user_psd:
        db_password = user_psd
        if pwd == db_password:
            payload = {
                "user_name":user_name,
                "exp":datetime.datetime.utcnow() + datetime.timedelta(hours=2)  # 2小时过期
            }
            token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
            return jsonify({"message": "登录成功","token":token})
        else:
            return jsonify({"message": "用户名或密码错误"}), 401
    else:
        return jsonify({"message": "用户名或密码错误"}), 403
   
@app.route("/profile", methods=["GET"])
def profile():
    token = request.headers.get("Authorization")  # 从请求头里取 token
    if not token:
        return jsonify({"message": "缺少 token"}), 403

    try:
        payload = jwt.decode(token.split(" ")[1], SECRET_KEY, algorithms=["HS256"])
        username = payload["user_name"]
        return jsonify({"username": username, "info": "这是用户资料"})
    except jwt.ExpiredSignatureError:
        return jsonify({"message": "token 已过期"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"message": "无效的 token"}), 403
    
    
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "用户名和密码不能为空"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    # 检查用户是否已存在
    cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
    row = cursor.fetchone()

    if row:
        conn.close()
        return jsonify({"message": "用户已存在"}), 400

    # 插入新用户
    cursor.execute(
        "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
        (username, password, "user")
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "注册成功"}), 201
   
if __name__ == "__main__":
    app.run(debug=True)


