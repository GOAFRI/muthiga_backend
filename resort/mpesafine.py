import requests
import base64
from datetime import datetime
from requests.auth import HTTPBasicAuth

class MpesaClient:
    def __init__(self):
        # Your specific keys
        self.consumer_key = "wfIA9c2v3w2EBRgtjWTbRaE5pXPpVicnStVQUsyonBYo4Fjy"
        self.consumer_secret = "ZNpivp2gEidLTtltQEtsk742jfRLgCBTeZQfMuZI82SASyAOKBNqG5ApAqBPKljm"
        
        # UNIVERSAL SANDBOX CONSTANTS (Use these for 174379)
        self.shortcode = "174379"
        self.passkey = "bfb279f9aa9bdbcf158e97dd71a467cf78e6b72ada1ed2c919dc5958912473"
        
        self.token_url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
        self.stk_push_url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
        self.callback_url = "https://shadiness-viewless-nest.ngrok-free.dev/api/mpesa/callback/"

    def get_token(self):
        try:
            res = requests.get(self.token_url, auth=HTTPBasicAuth(self.consumer_key, self.consumer_secret))
            return res.json().get('access_token') if res.status_code == 200 else None
        except:
            return None

    def stk_push(self, phone, amount, reference):
        token = self.get_token()
        if not token: return {"Error": "Auth Failed"}

        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password = base64.b64encode(f"{self.shortcode}{self.passkey}{timestamp}".encode()).decode('utf-8')
        
        # Format phone to 254...
        phone = str(phone).strip().replace('+', '')
        if phone.startswith('0'): phone = '254' + phone[1:]

        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        payload = {
            "BusinessShortCode": self.shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(float(amount)),
            "PartyA": phone,
            "PartyB": self.shortcode,
            "PhoneNumber": phone,
            "CallBackURL": self.callback_url,
            "AccountReference": reference,
            "TransactionDesc": f"Payment {reference}"
        }

        response = requests.post(self.stk_push_url, json=payload, headers=headers)
        print(f"STK Result: {response.text}")
        return response.json()