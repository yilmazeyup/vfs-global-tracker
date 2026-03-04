"""
🇹🇷 Türkiye'deki TÜM VFS Global Hollanda Vize Merkezleri
Güncel liste - 8 merkez
"""

TURKEY_VFS_OFFICES = {
    "netherlands": {
        "ankara": {
            "name": "Netherlands Visa Application Centre - Ankara",
            "city": "Ankara",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        },
        "antalya": {
            "name": "Netherlands Visa Application Centre - Antalya", 
            "city": "Antalya",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        },
        "bursa": {
            "name": "Netherlands Visa Application Centre - Bursa",
            "city": "Bursa",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        },
        "edirne": {
            "name": "Netherlands Visa Application Centre - Edirne",
            "city": "Edirne",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        },
        "gaziantep": {
            "name": "Netherlands Visa Application Centre - Gaziantep",
            "city": "Gaziantep",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        },
        "istanbul_altunizade": {
            "name": "Netherlands Visa Application Centre - Istanbul Altunizade",
            "city": "İstanbul (Altunizade)",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        },
        "istanbul_beyoglu": {
            "name": "Netherlands Visa Application Centre - Istanbul Beyoğlu",
            "city": "İstanbul (Beyoğlu)",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        },
        "izmir": {
            "name": "Netherlands Visa application center -Izmir",
            "city": "İzmir",
            "url": "https://visa.vfsglobal.com/tur/en/nld",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/nld/book-an-appointment"
        }
    },
    "germany": {
        # Almanya için de eklenebilir
        "ankara": {
            "name": "Germany Visa Application Centre - Ankara",
            "city": "Ankara",
            "url": "https://visa.vfsglobal.com/tur/en/deu",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/deu/book-an-appointment"
        },
        "istanbul": {
            "name": "Germany Visa Application Centre - Istanbul",
            "city": "İstanbul", 
            "url": "https://visa.vfsglobal.com/tur/en/deu",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/deu/book-an-appointment"
        },
        "izmir": {
            "name": "Germany Visa Application Centre - Izmir",
            "city": "İzmir",
            "url": "https://visa.vfsglobal.com/tur/en/deu",
            "appointment_url": "https://visa.vfsglobal.com/tur/en/deu/book-an-appointment"
        }
    }
}

# Quick access functions
def get_all_netherlands_offices():
    """Tüm Hollanda ofislerini getir"""
    return TURKEY_VFS_OFFICES["netherlands"]

def get_office_by_city(city_name):
    """Şehir adına göre ofis bilgisi getir"""
    for country, offices in TURKEY_VFS_OFFICES.items():
        for office_key, office_data in offices.items():
            if office_data["city"].lower() == city_name.lower():
                return office_data
    return None

def get_office_count():
    """Toplam ofis sayısı"""
    total = 0
    for country, offices in TURKEY_VFS_OFFICES.items():
        total += len(offices)
    return total

# Test
if __name__ == "__main__":
    print(f"🇹🇷 Türkiye'de toplam {get_office_count()} VFS ofisi bulunuyor")
    print("\n🇳🇱 HOLLANDA OFİSLERİ:")
    for key, office in get_all_netherlands_offices().items():
        print(f"  • {office['city']}: {office['name']}")