import requests

def get_exchange_rate(target_currency, base_currency="USD"):
    """
    Fetches the latest exchange rate from the given base_currency to the target_currency.
    """
    if target_currency.upper() == base_currency.upper():
        return 1.0

    url = f"https://v6.exchangerate-api.com/v6/86c2d1c6f0c0aa37f0211ed4/latest/{base_currency.upper()}"
    
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()   # Converts error into exception
        data = response.json()  # Raw response to dict
        
        if "conversion_rates" in data:
            rates = data["conversion_rates"]
            target = target_currency.upper()
            if target in rates:
                return rates[target]
            else:
                raise ValueError(f"Currency {target} not found in exchange rates.")
        else:
            raise ValueError("Invalid response format from Exchange Rate API.")
    except requests.exceptions.RequestException as e:
        # We could log this error in a real scenario
        raise ConnectionError(f"Failed to connect to Exchange Rate API: {str(e)}")
