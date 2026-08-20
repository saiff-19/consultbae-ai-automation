import re

def normalize_name(name: str) -> str:
    """
    Lowercases the name, strips leading/trailing spaces,
    and collapses multiple spaces into a single space.
    """
    if not isinstance(name, str) or not name.strip():
        return ""
    name = name.lower().strip()
    return re.sub(r'\s+', ' ', name)

def normalize_email(email: str) -> str:
    """
    Lowercases and strips whitespace.
    """
    if not isinstance(email, str) or not email.strip():
        return ""
    return email.lower().strip()

def normalize_phone(phone: str) -> str:
    """
    Removes non-numeric characters.
    Strips leading 0 or 91 if length > 10.
    Returns last 10 digits as a standardized string for matching Indian mobile numbers.
    """
    if not isinstance(phone, str):
        phone = str(phone)
    
    # Remove all non-numeric chars
    numeric_phone = re.sub(r'\D', '', phone)
    
    if not numeric_phone:
        return ""
        
    # Standardize to 10 digits if it matches Indian format
    if len(numeric_phone) == 11 and numeric_phone.startswith('0'):
        numeric_phone = numeric_phone[1:]
    elif len(numeric_phone) == 12 and numeric_phone.startswith('91'):
        numeric_phone = numeric_phone[2:]
        
    return numeric_phone

def determine_match(person_a, person_b) -> bool:
    """
    person_a and person_b are dicts with normalized 'name', 'email', 'phone'
    Returns True if deterministic match criteria are met.
    """
    # Strong match: Phone numbers match (and are not empty)
    if person_a.get('phone') and person_b.get('phone') and person_a['phone'] == person_b['phone']:
        return True
        
    # Strong match: Email addresses match (and are not empty)
    if person_a.get('email') and person_b.get('email') and person_a['email'] == person_b['email']:
        return True
        
    # Composite match: Name and Phone match
    if person_a.get('name') and person_b.get('name') and person_a['name'] == person_b['name']:
        if person_a.get('phone') and person_b.get('phone') and person_a['phone'] == person_b['phone']:
            return True
        if person_a.get('email') and person_b.get('email') and person_a['email'] == person_b['email']:
            return True
            
    return False
