import streamlit as st
import requests

# Function to get number details from NumVerify
def get_numverify_details(number):
    api_key = "YOUR_NUMVERIFY_API_KEY"  # From numverify.com
    url = f"http://apilayer.net/api/validate?access_key={api_key}&number={number}&country_code=IN&format=1"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if data['valid']:
            return {
                "Number": data['number'],
                "Country": data['country_name'],
                "Location": data['location'] or "Not available",
                "Carrier": data['carrier'] or "Not available",
                "Line Type": data['line_type'] or "Not available"
            }
        else:
            return {"Error": "Invalid number"}
    else:
        return {"Error": "NumVerify API request failed"}

# Function to get name from WhitePages
def get_whitepages_name(number):
    api_key = "YOUR_WHITEPAGES_API_KEY"  # From whitepages.com
    url = f"https://proapi.whitepages.com/3.0/phone?phone={number}&api_key={api_key}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if 'belongs_to' in data and data['belongs_to']:
            person = data['belongs_to'][0]
            name = f"{person.get('firstname', '')} {person.get('middlename', '')} {person.get('lastname', '')}".strip()
            return {
                "Name": name or "Not available",
                "Address": person.get('current_addresses', [{}])[0].get('street_line_1', 'Not available') if person.get('current_addresses') else "Not available"
            }
        else:
            return {"Name": "Not available", "Address": "Not available"}
    else:
        return {"Error": "WhitePages API request failed"}

# Combined function
def get_full_details(number):
    numverify_data = get_numverify_details(number)
    if "Error" in numverify_data:
        return numverify_data
    
    whitepages_data = get_whitepages_name(number)
    if "Error" in whitepages_data:
        numverify_data["Name"] = "Lookup failed"
        numverify_data["Address"] = "Lookup failed"
    else:
        numverify_data.update(whitepages_data)
    
    return numverify_data

# Streamlit UI
st.title("Phone Number Details Checker (India Focus with Name Lookup)")
number = st.text_input("Enter phone number (e.g., +91XXXXXXXXXX):")
if st.button("Check Details"):
    if number:
        details = get_full_details(number)
        if "Error" in details:
            st.error(details["Error"])
        else:
            st.write("**Full Details:**")
            for key, value in details.items():
                st.write(f"{key}: {value}")
    else:
        st.warning("Please enter a number.")
