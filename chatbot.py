import re
from datetime import date

def process_message(message):

    message = message.lower()

    if "spent" in message or "spend" in message:

        amount = re.findall(r'\d+', message)

        if amount:
            amount = float(amount[0])
        else:
            return "Please specify amount"

        if "food" in message or "lunch" in message:
            category = "Food"
        elif "uber" in message or "transport" in message:
            category = "Transport"
        else:
            category = "Other"

        return f"Added expense of ${amount} under {category}"

    elif "show" in message:
        return "Fetching your expenses..."

    elif "delete" in message:
        return "Deleting last expense..."

    else:
        return "Sorry, I didn't understand."