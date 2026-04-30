import re

def extract_id_number(text):
    if not text:
        return None

    normalized_text = " ".join(text.split())

    labeled_patterns = [
        r"(?:id(?:\s*no\.?|\s*number)?|national\s*id(?:\s*no\.?|\s*number)?)[:\s-]*(\d{6,10})",
        r"(?:client\s*id|license\s*id)[:\s-]*(\d{6,10})",
    ]

    for pattern in labeled_patterns:
        match = re.search(pattern, normalized_text, flags=re.IGNORECASE)
        if match:
            return match.group(1)

    matches = re.findall(r"\b\d{7,8}\b", normalized_text)

    if matches:
        return matches[0]

    return None