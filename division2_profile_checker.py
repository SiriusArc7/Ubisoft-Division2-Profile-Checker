import requests
import sys
import json
import time
import datetime
import base64
import os

# 設定値のデフォルト値（環境変数または設定ファイルから取得）
def get_config():
    """設定値を環境変数または設定ファイルから取得"""
    config = {}

    # 環境変数から取得を試行
    config['email'] = os.environ.get('email')
    config['password'] = os.environ.get('password')
    config['ubiAuthAppId'] = os.environ.get('ubiAuthAppId')
    config['ubiAppId'] = os.environ.get('ubiAppId')

    # 環境変数がない場合は設定ファイルから取得
    if not all(config.values()):
        try:
            with open('ubi_config.json', 'r', encoding='utf-8') as f:
                file_config = json.load(f)
                for key in config:
                    if config[key] is None and key in file_config:
                        config[key] = file_config[key]
        except (FileNotFoundError, json.JSONDecodeError):
            pass

    return config

def validate_config(config):
    """必須設定値が揃っているか確認"""
    missing_keys = [key for key, value in config.items() if not value]
    if missing_keys:
        print(f"Missing required config values: {', '.join(missing_keys)}")
        print("Set them via environment variables or ubi_config.json.")
        sys.exit(1)

# グローバル設定値
_config = get_config()
validate_config(_config)
email = _config['email']
password = _config['password']
ubiAuthAppId = _config['ubiAuthAppId']
ubiAppId = _config['ubiAppId']

def get_ticket():
    url = f"https://public-ubiservices.ubi.com/v3/profiles/sessions"
    credential = f"{email}:{password}"
    encoded_credential = base64.b64encode(credential.encode()).decode()
    headers = {
        "User-Agent": "Massgate",
        "Ubi-AppId": ubiAuthAppId,
        "Ubi-RequestedPlatformType": "uplay",
        "Authorization": f"Basic {encoded_credential}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, headers=headers, json={"rememberMe": "true"})
        response.raise_for_status()  # Raise an exception for bad status codes
        response_data = response.json()
        if 'ticket' in response_data:
            ticket = response_data['ticket']
            return ticket
        else:
            print("No ticket found in response")
            return None
        
    except requests.exceptions.RequestException as e:
        print(f"Error getting Ubisoft auth ticket: {e}")
        print(f"Response status code: {response.status_code if 'response' in locals() else 'N/A'}")
        print(f"Response text: {response.text if 'response' in locals() else 'N/A'}")
        sys.exit(1)

def get_profile(ticket, name_on_platform):
    url = f"https://public-ubiservices.ubi.com/v2/profiles?nameOnPlatform={name_on_platform}&platformType=uplay"

    headers = {
        "Ubi-Appid": ubiAppId,
        "Authorization": "Ubi_v1 t=" + ticket,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise an exception for bad status codes

        # Parse response JSON and extract userId
        response_data = response.json()

        # Extract userId from profiles array
        if 'profiles' in response_data and len(response_data['profiles']) > 0:
            user_id = response_data['profiles'][0]['userId']
            print(f"Extracted userId: <<{user_id}>>")
            return user_id, response_data
        else:
            print("No profiles found in response")
            return None, response_data

    except requests.exceptions.RequestException as e:
        print(f"Error getting Ubisoft profile: {e}")
        print(f"Response status code: {response.status_code if 'response' in locals() else 'N/A'}")
        print(f"Response text: {response.text if 'response' in locals() else 'N/A'}")
        sys.exit(1)

def get_user_details(ticket, user_id):
    # spaceId=60859c37-949d-49e2-8fc8-6d8dc40f1a9e はTom Clancy's The Division 2固有の値
    url = f"https://public-ubiservices.ubi.com/v1/profiles/{user_id}/statscard?spaceId=60859c37-949d-49e2-8fc8-6d8dc40f1a9e"

    headers = {
        "Ubi-Appid": ubiAppId,
        "Authorization": "Ubi_v1 t=" + ticket,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/",
        "Accept-Language": "ja-JP,ja;q=0.9,en-US;q=0.8,en;q=0.7",
        "Ubi-LocaleCode": "ja-JP"
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise an exception for bad status codes

        # Parse response JSON
        response_data = response.json()
        return response_data

    except requests.exceptions.RequestException as e:
        print(f"Error getting The Division 2 statscard: {e}")
        print(f"Response status code: {response.status_code if 'response' in locals() else 'N/A'}")
        print(f"Response text: {response.text if 'response' in locals() else 'N/A'}")
        sys.exit(1)

def save_response_to_file(data, filename):
    """レスポンスデータをJSONファイルとして保存する"""
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Response saved to: {filename}")
    except Exception as e:
        print(f"Error saving file {filename}: {e}")

if __name__ == "__main__":
    print("Script started")
    if len(sys.argv) != 2:
        print("Usage: python division2_profile_checker.py <nameOnPlatform>")
        sys.exit(1)

    name_on_platform = sys.argv[1]
    print(f"Input name: {name_on_platform}")

    # Get current timestamp for filename
    now = datetime.datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M")

    # First request to get userId and response data
    ticket = get_ticket()
    print(f"Waiting 3 seconds before second request...")
    time.sleep(3)

    user_id, first_response = get_profile(ticket, name_on_platform)

    if user_id and first_response:
        # Save first response to file
        first_filename = f"log/{timestamp}_{name_on_platform}_id.json"
        save_response_to_file(first_response, first_filename)

        print(f"Waiting 3 seconds before third request...")
        time.sleep(3)

        # Second request using extracted userId
        second_response = get_user_details(ticket, user_id)

        if second_response:
            # Save second response to file (同じタイムスタンプを使用)
            second_filename = f"log/{timestamp}_{name_on_platform}_stats.json"
            save_response_to_file(second_response, second_filename)

    print("Script completed")
