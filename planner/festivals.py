"""Festival dates for 2027, plus late December 2026 (New Delhi).

Checked against Drik Panchang listings where they could be found, and against
sunrise/sunset tithis calculated for New Delhi. Eid dates depend on the moon.
"""
from datetime import date

_LIST = """
01-01 New Year's Day
01-14 Bhogi; Lohri
01-15 Makar Sankranti; Pongal
01-16 Kanuma
01-26 Republic Day
02-11 Vasant Panchami
03-06 Maha Shivaratri
03-10 Eid-ul-Fitr (moon)
03-21 Holika Dahan
03-22 Holi
03-26 Good Friday
04-07 Ugadi (Telugu New Year); Gudi Padwa; Chaitra Navratri begins
04-14 Baisakhi; Tamil New Year; Ambedkar Jayanti
04-15 Ram Navami
04-19 Mahavir Jayanti
04-20 Hanuman Jayanti
05-09 Akshaya Tritiya
05-17 Eid-ul-Adha (moon)
05-20 Buddha Purnima
07-05 Jagannath Rath Yatra
07-18 Guru Purnima
08-06 Nagula Panchami (Nag Panchami)
08-13 Varalakshmi Vratham
08-15 Independence Day
08-17 Raksha Bandhan
08-25 Krishna Janmashtami
09-04 Vinayaka Chavithi (Ganesh Chaturthi)
09-12 Onam
09-14 Anant Chaturdashi
09-30 Sharad Navratri begins
10-02 Gandhi Jayanti
10-07 Durga Ashtami
10-09 Maha Navami; Dussehra
10-18 Atla Taddi; Karwa Chauth
10-27 Dhanteras
10-28 Naraka Chaturdashi
10-29 Diwali (Lakshmi Puja)
10-30 Karthika Masam begins; Govardhan Puja
10-31 Bhai Dooj
11-02 Nagula Chavithi
11-04 Chhath Puja
11-14 Karthika Pournami; Guru Nanak Jayanti
12-25 Christmas
"""

FESTIVALS = {}
for _row in _LIST.strip().splitlines():
    _d, _names = _row.split(" ", 1)
    FESTIVALS[date(2027, int(_d[:2]), int(_d[3:]))] = [n.strip() for n in _names.split(";")]
FESTIVALS[date(2026, 12, 25)] = ["Christmas"]
