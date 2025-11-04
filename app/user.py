import requests

url = "http://127.0.0.1:5000/login"

# 请求体（自己定义内容）
payload = {
    "username": "tom",
    "password": "123456"
}

# 一定要用 json=payload，让 requests 自动转 JSON
res = requests.post(url, json=payload)

#print("状态码:", res.status_code)
print(res.json()["message"]) # 解析成 JSON
token =res.json()["token"]
headers = {"Authorization": f"Bearer {token}"}
res = requests.get("http://127.0.0.1:5000/profile", headers=headers)

print("状态码:", res.status_code)
print("原始响应:", res.text)

url = "http://127.0.0.1:5000/register"
payload = {
    "username": "newuser",
    "password": "mypassword"
}
res = requests.post(url, json=payload)
print(res.json())