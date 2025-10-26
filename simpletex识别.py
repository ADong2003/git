import tkinter as tk
from PIL import ImageGrab
import datetime
import json
import requests
from random import Random
import hashlib
import pyperclip  # 新增导入，用于操作剪贴板

# 配置API信息
SIMPLETEX_APP_ID = "QRycJtnIbSgQOWO3id0DZOnf"
SIMPLETEX_APP_SECRET = "6Gli6LNElaUgcXK9MLoy6usados3aKsS"

# 全局变量存储最后一次识别的结果
last_result = ""

# 随机字符串生成函数
def random_str(randomlength=16):
    str = ''
    chars = 'AaBbCcDdEeFfGgHhIiJjKkLlMmNnOoPpQqRrSsTtUuVvWwXxYyZz0123456789'
    length = len(chars) - 1
    random = Random()
    for i in range(randomlength):
        str += chars[random.randint(0, length)]
    return str

# 生成请求数据
def get_req_data(req_data, appid, secret):
    header = {}
    header["timestamp"] = str(int(datetime.datetime.now().timestamp()))
    header["random-str"] = random_str(16)
    header["app-id"] = appid
    pre_sign_string = ""
    sorted_keys = list(req_data.keys()) + list(header)
    sorted_keys.sort()
    for key in sorted_keys:
        if pre_sign_string:
            pre_sign_string += "&"
        if key in header:
            pre_sign_string += key + "=" + str(header[key])
        else:
            pre_sign_string += key + "=" + str(req_data[key])

    pre_sign_string += "&secret=" + secret
    header["sign"] = hashlib.md5(pre_sign_string.encode()).hexdigest()
    return header, req_data

# 请求API并返回结果
def process_image_and_request():
    global last_result  # 引用全局变量
    
    # 从剪切板获取图像
    image = ImageGrab.grabclipboard()

    # 确保剪切板上有图像
    if image:
        # 将图像保存为 test.png
        image.save('test.png')
        result_text.insert(tk.END, "图像已保存为 test.png\n")
    else:
        result_text.insert(tk.END, "剪切板上没有图像\n")
        return

    img_file = {"file": open("test.png", 'rb')}
    data = {}  # 请求参数数据（非文件型参数），视情况填入，可以参考各个接口的参数说明
    header, data = get_req_data(data, SIMPLETEX_APP_ID, SIMPLETEX_APP_SECRET)

    # 发起API请求
    try:
##        res = requests.post("https://server.simpletex.cn/api/latex_ocr_turbo", files=img_file, data=data, headers=header)
        res = requests.post("https://server.simpletex.cn/api/latex_ocr", files=img_file, data=data, headers=header)
        last_result = json.loads(res.text)["res"]['latex']
        result_text.insert(tk.END, f"请求结果：\n{last_result}\n")
    except Exception as e:
        result_text.insert(tk.END, f"请求失败：{e}\n")

# 复制LaTeX结果到剪贴板
def copy_latex_result():
    global last_result
    if last_result:
        pyperclip.copy(last_result)
        result_text.insert(tk.END, "LaTeX结果已复制到剪贴板！\n")
    else:
        result_text.insert(tk.END, "没有可复制的LaTeX结果！\n")

# 设置tkinter界面
root = tk.Tk()
root.title("图像处理与API请求")

# 创建一个按钮来开始执行操作
start_button = tk.Button(root, text="开始执行", command=process_image_and_request)
start_button.pack(pady=10)

# 创建一个复制按钮
copy_button = tk.Button(root, text="复制LaTeX结果", command=copy_latex_result)
copy_button.pack(pady=5)

# 创建一个文本框来显示结果
result_text = tk.Text(root, height=15, width=80)
result_text.pack(pady=10)

# 启动界面
root.mainloop()
