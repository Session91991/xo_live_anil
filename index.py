from flask import Flask, request, jsonify
import random
import requests

app = Flask(__name__)

def random_mobile():
    return str(random.randint(70, 99)) + "".join(str(random.randint(0,9)) for _ in range(8))

def random_device_id():
    chars = "abcdef0123456789"
    return "".join(random.choice(chars) for _ in range(32))

def random_ip():
    return ".".join(str(random.randint(1,255)) for _ in range(4))

def post_form(url, fields, extra_headers={}):
    headers = {
        "content-type": "application/x-www-form-urlencoded",
        "user-agent": "okhttp/4.12.0",
        "X-Forwarded-For": random_ip(),
        "Client-IP": random_ip(),
        "True-Client-IP": random_ip(),
    }
    headers.update(extra_headers)

    try:
        r = requests.post(url, data=fields, headers=headers, verify=False)
        return r.text, None
    except Exception as e:
        return None, str(e)


@app.route("/", methods=["GET"])
def api():
    ref = request.args.get("ref", "").strip()

    if ref == "":
        return jsonify({"success": False, "message": "No refer code"})

    mobile = random_mobile()
    device = random_device_id()

    otp_raw, otp_err = post_form(
        "https://play.xolive.tv/sms",
        {"areaCode":"91","mobile":mobile,"event":"mobilelogin"}
    )

    if otp_err:
        return jsonify({"success": False, "message": "OTP Failed"})

    try:
        otp_json = requests.utils.json.loads(otp_raw)
    except:
        return jsonify({"success": False, "message": "OTP Parse Failed"})

    if otp_json.get("code") != 1:
        return jsonify({"success": False, "message": "OTP Failed"})

    login_raw, login_err = post_form(
        "https://play.xolive.tv/api/user/mobilecaptchalogin",
        {"areaCode": "91", "captcha": "1234", "mobile": mobile, "deviceid": device}
    )

    if login_err:
        return jsonify({"success": False, "message": "Login Failed"})

    try:
        login_json = requests.utils.json.loads(login_raw)
    except:
        return jsonify({"success": False, "message": "Login Parse Failed"})

    token = login_json.get("data", {}).get("userinfo", {}).get("token", "")

    if token == "":
        return jsonify({"success": False, "message": "Login Failed"})

    bind_raw, bind_err = post_form(
        "https://play.xolive.tv/api/agent/bind_fath",
        {"fath_code": ref},
        {"token": token}
    )

    if bind_err:
        return jsonify({"success": False, "message": "Bind Failed"})

    return jsonify({
        "success": True,
        "message": "Success!",
        "mobile": mobile,
        "deviceid": device
    })


# Vercel serverless handler
def handler(request, context):
    return app(request, context)