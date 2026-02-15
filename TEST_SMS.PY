import requests
def sms(text1 , text2):
    # Define the API endpoint and API key
    api_key = "cd_bit_120226_nUC0pI"
    url = "https://www.circuitdigest.cloud/api/v1/send_sms?ID=101"

    # Set the payload with the recipient's mobile number and dynamic variables
    payload = {
        "mobiles": "919131544566",  # Replace with recipient's mobile number
        "var1": text1,         # Replace with your first variable
        "var2": text2  # Replace with your second variable
    }

    # Set the headers with the API key
    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json"
    }

    # Send the POST request
    response = requests.post(url, headers=headers, json=payload)

    # Handle the response
    if response.status_code == 200:
        print("SMS sent successfully!")
        print("Response:", response.json())
    else:
        print("Failed to send SMS. Status code:", response.status_code)
        print("Error:", response.text)