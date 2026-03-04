"""
🏢 VFS Office Configuration Helper
Simple office config class for testing
"""

class OfficeConfig:
    """Simple office configuration class"""
    
    def __init__(self, office_data, office_key):
        self.name = office_key
        self.city = office_data.get("city", "")
        self.full_name = office_data.get("name", "")
        self.base_url = office_data.get("url", "")
        self.appointment_url = office_data.get("appointment_url", "")
        
    def __str__(self):
        return f"OfficeConfig({self.name} - {self.city})"

def create_office_config(office_key="ankara"):
    """Create office config from turkey_offices data"""
    
    # Simple Netherlands office data for testing
    office_data = {
        "name": "Netherlands Visa Application Centre - Ankara",
        "city": "Ankara", 
        "url": "https://visa.vfsglobal.com/tur/en/nld",
        "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
    }
    
    return OfficeConfig(office_data, office_key)