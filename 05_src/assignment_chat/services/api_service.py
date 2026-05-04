import requests

VALET_BASE = "https://www.bankofcanada.ca/valet"

def get_prime_rate() -> str:
    try:
        r1 = requests.get(f"{VALET_BASE}/observations/V39078/json?recent=1", timeout=10)
        r2 = requests.get(f"{VALET_BASE}/observations/V80691311/json?recent_weeks=1", timeout=10)
        r1.raise_for_status()
        r2.raise_for_status()

        overnight_obs = r1.json().get("observations", [])
        prime_obs = r2.json().get("observations", [])

        date = overnight_obs[-1].get("d", "unknown date")
        overnight = overnight_obs[-1].get("V39078", {}).get("v", "N/A")
        prime = prime_obs[-1].get("V80691311", {}).get("v", "N/A") if prime_obs else "N/A"

        return (
            f"As of {date}:\n"
            f"- Bank of Canada target overnight rate: {overnight}%\n"
            f"- Chartered bank prime rate: {prime}%"
        )

    except requests.exceptions.Timeout:
        return "Request to Bank of Canada timed out. Please try again shortly."
    except requests.exceptions.RequestException as e:
        return f"Could not retrieve rate data from Bank of Canada: {str(e)}"
    except (KeyError, ValueError) as e:
        return f"Unexpected response format from Bank of Canada API: {str(e)}"