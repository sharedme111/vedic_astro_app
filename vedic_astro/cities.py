"""
World Cities Database (181 cities with aliases & IANA timezones),
Default Chart Configuration, and DST-aware Timezone Resolution.
"""

import datetime
try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None


# Core Presets & Book Reference Cities (preserve [0]=Morbi, [1]=Ahmedabad!)
WORLD_CITIES = [
    # Core Presets & Book Reference Cities (preserve [0]=Morbi, [1]=Ahmedabad!)
    {"name": "Morbi, Gujarat, India", "lat": 22.81731, "lon": 70.8377, "tzName": "Asia/Kolkata"},
    {"name": "Ahmedabad, Gujarat, India", "lat": 23.0225, "lon": 72.5714, "tzName": "Asia/Kolkata"},
    {"name": "New Delhi, India", "aliases": ["Delhi", "Karolbagh", "Karol Bagh"], "lat": 28.6139, "lon": 77.2090, "tzName": "Asia/Kolkata"},
    {"name": "Mumbai, Maharashtra, India", "aliases": ["Bombay"], "lat": 19.0760, "lon": 72.8777, "tzName": "Asia/Kolkata"},
    {"name": "Bengaluru, Karnataka, India", "aliases": ["Bangalore"], "lat": 12.9716, "lon": 77.5946, "tzName": "Asia/Kolkata"},
    {"name": "Chennai, Tamil Nadu, India", "aliases": ["Madras"], "lat": 13.0827, "lon": 80.2707, "tzName": "Asia/Kolkata"},
    {"name": "Kolkata, West Bengal, India", "aliases": ["Calcutta"], "lat": 22.5726, "lon": 88.3639, "tzName": "Asia/Kolkata"},
    {"name": "Hyderabad, Telangana, India", "lat": 17.3850, "lon": 78.4867, "tzName": "Asia/Kolkata"},
    {"name": "Pune, Maharashtra, India", "aliases": ["Poona"], "lat": 18.5204, "lon": 73.8567, "tzName": "Asia/Kolkata"},
    {"name": "Surat, Gujarat, India", "lat": 21.1702, "lon": 72.8311, "tzName": "Asia/Kolkata"},
    {"name": "Vadodara, Gujarat, India", "aliases": ["Baroda"], "lat": 22.3072, "lon": 73.1812, "tzName": "Asia/Kolkata"},
    {"name": "Rajkot, Gujarat, India", "lat": 22.3039, "lon": 70.8022, "tzName": "Asia/Kolkata"},
    {"name": "Gandhinagar, Gujarat, India", "lat": 23.2156, "lon": 72.6369, "tzName": "Asia/Kolkata"},
    {"name": "Bhavnagar, Gujarat, India", "lat": 21.7645, "lon": 72.1519, "tzName": "Asia/Kolkata"},
    {"name": "Jamnagar, Gujarat, India", "lat": 22.4707, "lon": 70.0577, "tzName": "Asia/Kolkata"},
    {"name": "Junagadh, Gujarat, India", "lat": 21.5222, "lon": 70.4579, "tzName": "Asia/Kolkata"},
    {"name": "Bhuj, Gujarat, India", "lat": 23.2420, "lon": 69.6669, "tzName": "Asia/Kolkata"},
    {"name": "Anand, Gujarat, India", "lat": 22.5645, "lon": 72.9289, "tzName": "Asia/Kolkata"},
    {"name": "Mehsana, Gujarat, India", "lat": 23.5880, "lon": 72.3693, "tzName": "Asia/Kolkata"},
    {"name": "Navsari, Gujarat, India", "lat": 20.9467, "lon": 72.9520, "tzName": "Asia/Kolkata"},
    {"name": "Vapi, Gujarat, India", "lat": 20.3893, "lon": 72.9106, "tzName": "Asia/Kolkata"},
    {"name": "Bharuch, Gujarat, India", "lat": 21.7051, "lon": 72.9959, "tzName": "Asia/Kolkata"},
    {"name": "Jaipur, Rajasthan, India", "lat": 26.9124, "lon": 75.7873, "tzName": "Asia/Kolkata"},
    {"name": "Jodhpur, Rajasthan, India", "lat": 26.2389, "lon": 73.0243, "tzName": "Asia/Kolkata"},
    {"name": "Udaipur, Rajasthan, India", "lat": 24.5854, "lon": 73.7125, "tzName": "Asia/Kolkata"},
    {"name": "Ajmer, Rajasthan, India", "lat": 26.4499, "lon": 74.6399, "tzName": "Asia/Kolkata"},
    {"name": "Kota, Rajasthan, India", "lat": 25.2138, "lon": 75.8648, "tzName": "Asia/Kolkata"},
    {"name": "Bikaner, Rajasthan, India", "lat": 28.0229, "lon": 73.3119, "tzName": "Asia/Kolkata"},
    {"name": "Lucknow, Uttar Pradesh, India", "lat": 26.8467, "lon": 80.9462, "tzName": "Asia/Kolkata"},
    {"name": "Kanpur, Uttar Pradesh, India", "lat": 26.4499, "lon": 80.3319, "tzName": "Asia/Kolkata"},
    {"name": "Agra, Uttar Pradesh, India", "lat": 27.1767, "lon": 78.0081, "tzName": "Asia/Kolkata"},
    {"name": "Varanasi, Uttar Pradesh, India", "aliases": ["Benares", "Banaras", "Kashi"], "lat": 25.3176, "lon": 82.9739, "tzName": "Asia/Kolkata"},
    {"name": "Prayagraj, Uttar Pradesh, India", "aliases": ["Allahabad"], "lat": 25.4358, "lon": 81.8463, "tzName": "Asia/Kolkata"},
    {"name": "Mathura, Uttar Pradesh, India", "lat": 27.4924, "lon": 77.6737, "tzName": "Asia/Kolkata"},
    {"name": "Meerut, Uttar Pradesh, India", "lat": 28.9845, "lon": 77.7064, "tzName": "Asia/Kolkata"},
    {"name": "Noida, Uttar Pradesh, India", "lat": 28.5355, "lon": 77.3910, "tzName": "Asia/Kolkata"},
    {"name": "Ghaziabad, Uttar Pradesh, India", "lat": 28.6692, "lon": 77.4538, "tzName": "Asia/Kolkata"},
    {"name": "Moradabad, Uttar Pradesh, India", "lat": 28.8386, "lon": 78.7733, "tzName": "Asia/Kolkata"},
    {"name": "Bareilly, Uttar Pradesh, India", "lat": 28.3670, "lon": 79.4304, "tzName": "Asia/Kolkata"},
    {"name": "Gorakhpur, Uttar Pradesh, India", "lat": 26.7606, "lon": 83.3732, "tzName": "Asia/Kolkata"},
    {"name": "Chandigarh, India", "lat": 30.7333, "lon": 76.7794, "tzName": "Asia/Kolkata"},
    {"name": "Amritsar, Punjab, India", "lat": 31.6340, "lon": 74.8723, "tzName": "Asia/Kolkata"},
    {"name": "Ludhiana, Punjab, India", "lat": 30.9010, "lon": 75.8573, "tzName": "Asia/Kolkata"},
    {"name": "Jalandhar, Punjab, India", "aliases": ["Jullundur"], "lat": 31.3260, "lon": 75.5762, "tzName": "Asia/Kolkata"},
    {"name": "Patiala, Punjab, India", "lat": 30.3398, "lon": 76.3869, "tzName": "Asia/Kolkata"},
    {"name": "Gurugram, Haryana, India", "aliases": ["Gurgaon"], "lat": 28.4595, "lon": 77.0266, "tzName": "Asia/Kolkata"},
    {"name": "Faridabad, Haryana, India", "lat": 28.4089, "lon": 77.3178, "tzName": "Asia/Kolkata"},
    {"name": "Shimla, Himachal Pradesh, India", "lat": 31.1048, "lon": 77.1734, "tzName": "Asia/Kolkata"},
    {"name": "Dehradun, Uttarakhand, India", "lat": 30.3165, "lon": 78.0322, "tzName": "Asia/Kolkata"},
    {"name": "Haridwar, Uttarakhand, India", "lat": 29.9457, "lon": 78.1642, "tzName": "Asia/Kolkata"},
    {"name": "Kashipur, Uttarakhand, India", "lat": 29.2104, "lon": 78.9619, "tzName": "Asia/Kolkata"},
    {"name": "Jammu, J&K, India", "lat": 32.7266, "lon": 74.8570, "tzName": "Asia/Kolkata"},
    {"name": "Srinagar, J&K, India", "lat": 34.0837, "lon": 74.7973, "tzName": "Asia/Kolkata"},
    {"name": "Indore, Madhya Pradesh, India", "lat": 22.7196, "lon": 75.8577, "tzName": "Asia/Kolkata"},
    {"name": "Bhopal, Madhya Pradesh, India", "lat": 23.2599, "lon": 77.4126, "tzName": "Asia/Kolkata"},
    {"name": "Gwalior, Madhya Pradesh, India", "lat": 26.2183, "lon": 78.1828, "tzName": "Asia/Kolkata"},
    {"name": "Jabalpur, Madhya Pradesh, India", "lat": 23.1815, "lon": 79.9864, "tzName": "Asia/Kolkata"},
    {"name": "Ujjain, Madhya Pradesh, India", "lat": 23.1765, "lon": 75.7885, "tzName": "Asia/Kolkata"},
    {"name": "Raipur, Chhattisgarh, India", "lat": 21.2514, "lon": 81.6296, "tzName": "Asia/Kolkata"},
    {"name": "Nagpur, Maharashtra, India", "lat": 21.1458, "lon": 79.0882, "tzName": "Asia/Kolkata"},
    {"name": "Nashik, Maharashtra, India", "aliases": ["Nasik"], "lat": 19.9975, "lon": 73.7898, "tzName": "Asia/Kolkata"},
    {"name": "Thane, Maharashtra, India", "lat": 19.2183, "lon": 72.9781, "tzName": "Asia/Kolkata"},
    {"name": "Aurangabad, Maharashtra, India", "aliases": ["Chhatrapati Sambhajinagar"], "lat": 19.8762, "lon": 75.3433, "tzName": "Asia/Kolkata"},
    {"name": "Kolhapur, Maharashtra, India", "lat": 16.7050, "lon": 74.2433, "tzName": "Asia/Kolkata"},
    {"name": "Solapur, Maharashtra, India", "lat": 17.6599, "lon": 75.9064, "tzName": "Asia/Kolkata"},
    {"name": "Panaji, Goa, India", "aliases": ["Panjim"], "lat": 15.4909, "lon": 73.8278, "tzName": "Asia/Kolkata"},
    {"name": "Patna, Bihar, India", "lat": 25.5941, "lon": 85.1376, "tzName": "Asia/Kolkata"},
    {"name": "Gaya, Bihar, India", "lat": 24.7914, "lon": 85.0002, "tzName": "Asia/Kolkata"},
    {"name": "Ranchi, Jharkhand, India", "lat": 23.3441, "lon": 85.3096, "tzName": "Asia/Kolkata"},
    {"name": "Jamshedpur, Jharkhand, India", "lat": 22.8046, "lon": 86.2029, "tzName": "Asia/Kolkata"},
    {"name": "Bhubaneswar, Odisha, India", "lat": 20.2961, "lon": 85.8245, "tzName": "Asia/Kolkata"},
    {"name": "Cuttack, Odisha, India", "lat": 20.4625, "lon": 85.8830, "tzName": "Asia/Kolkata"},
    {"name": "Berhampur, Odisha, India", "lat": 19.3150, "lon": 84.7941, "tzName": "Asia/Kolkata"},
    {"name": "Siliguri, West Bengal, India", "lat": 26.7271, "lon": 88.3953, "tzName": "Asia/Kolkata"},
    {"name": "Guwahati, Assam, India", "lat": 26.1445, "lon": 91.7362, "tzName": "Asia/Kolkata"},
    {"name": "Visakhapatnam, Andhra Pradesh, India", "lat": 17.6868, "lon": 83.2185, "tzName": "Asia/Kolkata"},
    {"name": "Vijayawada, Andhra Pradesh, India", "lat": 16.5062, "lon": 80.6480, "tzName": "Asia/Kolkata"},
    {"name": "Tirupati, Andhra Pradesh, India", "lat": 13.6288, "lon": 79.4192, "tzName": "Asia/Kolkata"},
    {"name": "Warangal, Telangana, India", "lat": 17.9689, "lon": 79.5941, "tzName": "Asia/Kolkata"},
    {"name": "Karimnagar, Telangana, India", "lat": 18.4386, "lon": 79.1288, "tzName": "Asia/Kolkata"},
    {"name": "Nizamabad, Telangana, India", "lat": 18.6725, "lon": 78.0941, "tzName": "Asia/Kolkata"},
    {"name": "Guntur, Andhra Pradesh, India", "lat": 16.3067, "lon": 80.4365, "tzName": "Asia/Kolkata"},
    {"name": "Belagavi, Karnataka, India", "aliases": ["Belgaum"], "lat": 15.8497, "lon": 74.4977, "tzName": "Asia/Kolkata"},
    {"name": "Porbandar, Gujarat, India", "lat": 21.6417, "lon": 69.6293, "tzName": "Asia/Kolkata"},
    {"name": "Nadiad, Gujarat, India", "lat": 22.6916, "lon": 72.8634, "tzName": "Asia/Kolkata"},
    {"name": "Mysuru, Karnataka, India", "aliases": ["Mysore"], "lat": 12.2958, "lon": 76.6394, "tzName": "Asia/Kolkata"},
    {"name": "Mangaluru, Karnataka, India", "aliases": ["Mangalore"], "lat": 12.9141, "lon": 74.8560, "tzName": "Asia/Kolkata"},
    {"name": "Hubballi, Karnataka, India", "aliases": ["Hubli"], "lat": 15.3647, "lon": 75.1240, "tzName": "Asia/Kolkata"},
    {"name": "Madurai, Tamil Nadu, India", "lat": 9.935556, "lon": 78.130556, "tzName": "Asia/Kolkata"},
    {"name": "Coimbatore, Tamil Nadu, India", "lat": 11.0168, "lon": 76.9558, "tzName": "Asia/Kolkata"},
    {"name": "Tiruchirappalli, Tamil Nadu, India", "aliases": ["Trichy"], "lat": 10.7905, "lon": 78.7047, "tzName": "Asia/Kolkata"},
    {"name": "Salem, Tamil Nadu, India", "lat": 11.6643, "lon": 78.1460, "tzName": "Asia/Kolkata"},
    {"name": "Erode, Tamil Nadu, India", "lat": 11.3410, "lon": 77.7172, "tzName": "Asia/Kolkata"},
    {"name": "Kochi, Kerala, India", "aliases": ["Cochin"], "lat": 9.9312, "lon": 76.2673, "tzName": "Asia/Kolkata"},
    {"name": "Thiruvananthapuram, Kerala, India", "aliases": ["Trivandrum"], "lat": 8.5241, "lon": 76.9366, "tzName": "Asia/Kolkata"},
    {"name": "Kozhikode, Kerala, India", "aliases": ["Calicut"], "lat": 11.2588, "lon": 75.7804, "tzName": "Asia/Kolkata"},
    {"name": "Thrissur, Kerala, India", "aliases": ["Trichur"], "lat": 10.5276, "lon": 76.2144, "tzName": "Asia/Kolkata"},

    # South Asia & Middle East
    {"name": "Kathmandu, Nepal", "lat": 27.7172, "lon": 85.3240, "tzName": "Asia/Kathmandu"},
    {"name": "Colombo, Sri Lanka", "lat": 6.9271, "lon": 79.8612, "tzName": "Asia/Colombo"},
    {"name": "Dhaka, Bangladesh", "lat": 23.8103, "lon": 90.4125, "tzName": "Asia/Dhaka"},
    {"name": "Karachi, Pakistan", "lat": 24.8607, "lon": 67.0011, "tzName": "Asia/Karachi"},
    {"name": "Lahore, Pakistan", "lat": 31.5204, "lon": 74.3587, "tzName": "Asia/Karachi"},
    {"name": "Dubai, UAE", "lat": 25.2048, "lon": 55.2708, "tzName": "Asia/Dubai"},
    {"name": "Abu Dhabi, UAE", "lat": 24.4539, "lon": 54.3773, "tzName": "Asia/Dubai"},
    {"name": "Doha, Qatar", "lat": 25.2854, "lon": 51.5310, "tzName": "Asia/Qatar"},
    {"name": "Riyadh, Saudi Arabia", "lat": 24.7136, "lon": 46.6753, "tzName": "Asia/Riyadh"},
    {"name": "Muscat, Oman", "lat": 23.5880, "lon": 58.3829, "tzName": "Asia/Muscat"},
    {"name": "Kuwait City, Kuwait", "lat": 29.3759, "lon": 47.9774, "tzName": "Asia/Kuwait"},
    {"name": "Tel Aviv, Israel", "lat": 32.0853, "lon": 34.7818, "tzName": "Asia/Jerusalem"},

    # North America
    {"name": "New York, NY, USA", "lat": 40.7128, "lon": -74.0060, "tzName": "America/New_York"},
    {"name": "Los Angeles, CA, USA", "lat": 34.0522, "lon": -118.2437, "tzName": "America/Los_Angeles"},
    {"name": "Chicago, IL, USA", "lat": 41.8781, "lon": -87.6298, "tzName": "America/Chicago"},
    {"name": "Houston, TX, USA", "lat": 29.7604, "lon": -95.3698, "tzName": "America/Chicago"},
    {"name": "Dallas, TX, USA", "lat": 32.7767, "lon": -96.7970, "tzName": "America/Chicago"},
    {"name": "Austin, TX, USA", "lat": 30.2672, "lon": -97.7431, "tzName": "America/Chicago"},
    {"name": "San Francisco, CA, USA", "lat": 37.7749, "lon": -122.4194, "tzName": "America/Los_Angeles"},
    {"name": "San Jose, CA, USA", "lat": 37.3382, "lon": -121.8863, "tzName": "America/Los_Angeles"},
    {"name": "Seattle, WA, USA", "lat": 47.6062, "lon": -122.3321, "tzName": "America/Los_Angeles"},
    {"name": "Boston, MA, USA", "lat": 42.3601, "lon": -71.0589, "tzName": "America/New_York"},
    {"name": "Washington, DC, USA", "lat": 38.9072, "lon": -77.0369, "tzName": "America/New_York"},
    {"name": "Philadelphia, PA, USA", "lat": 39.9526, "lon": -75.1652, "tzName": "America/New_York"},
    {"name": "Atlanta, GA, USA", "lat": 33.7490, "lon": -84.3880, "tzName": "America/New_York"},
    {"name": "Miami, FL, USA", "lat": 25.7617, "lon": -80.1918, "tzName": "America/New_York"},
    {"name": "Phoenix, AZ, USA", "lat": 33.4484, "lon": -112.0740, "tzName": "America/Phoenix"},
    {"name": "Denver, CO, USA", "lat": 39.7392, "lon": -104.9903, "tzName": "America/Denver"},
    {"name": "Detroit, MI, USA", "lat": 42.3314, "lon": -83.0458, "tzName": "America/Detroit"},
    {"name": "Minneapolis, MN, USA", "lat": 44.9778, "lon": -93.2650, "tzName": "America/Chicago"},
    {"name": "Southampton, NY, USA", "lat": 40.884167, "lon": -72.3900, "tzName": "America/New_York"},
    {"name": "Akron, OH, USA", "lat": 41.0814, "lon": -81.5190, "tzName": "America/New_York"},
    {"name": "Honolulu, HI, USA", "lat": 21.3069, "lon": -157.8583, "tzName": "Pacific/Honolulu"},
    {"name": "Toronto, Canada", "lat": 43.6532, "lon": -79.3832, "tzName": "America/Toronto"},
    {"name": "Vancouver, Canada", "lat": 49.2827, "lon": -123.1207, "tzName": "America/Vancouver"},
    {"name": "Montreal, Canada", "lat": 45.5017, "lon": -73.5673, "tzName": "America/Toronto"},
    {"name": "Calgary, Canada", "lat": 51.0447, "lon": -114.0719, "tzName": "America/Edmonton"},
    {"name": "Ottawa, Canada", "lat": 45.4215, "lon": -75.6972, "tzName": "America/Toronto"},
    {"name": "Mexico City, Mexico", "lat": 19.4326, "lon": -99.1332, "tzName": "America/Mexico_City"},

    # Europe
    {"name": "London, UK", "lat": 51.5074, "lon": -0.1278, "tzName": "Europe/London"},
    {"name": "Manchester, UK", "lat": 53.4808, "lon": -2.2426, "tzName": "Europe/London"},
    {"name": "Birmingham, UK", "lat": 52.4862, "lon": -1.8904, "tzName": "Europe/London"},
    {"name": "Edinburgh, UK", "lat": 55.9533, "lon": -3.1883, "tzName": "Europe/London"},
    {"name": "Bath, UK", "lat": 51.3811, "lon": -2.3590, "tzName": "Europe/London"},
    {"name": "Ipswich, UK", "lat": 52.0567, "lon": 1.1482, "tzName": "Europe/London"},
    {"name": "Dublin, Ireland", "lat": 53.3498, "lon": -6.2603, "tzName": "Europe/Dublin"},
    {"name": "Paris, France", "lat": 48.8566, "lon": 2.3522, "tzName": "Europe/Paris"},
    {"name": "Berlin, Germany", "lat": 52.5200, "lon": 13.4050, "tzName": "Europe/Berlin"},
    {"name": "Munich, Germany", "lat": 48.1351, "lon": 11.5820, "tzName": "Europe/Berlin"},
    {"name": "Frankfurt, Germany", "lat": 50.1109, "lon": 8.6821, "tzName": "Europe/Berlin"},
    {"name": "Amsterdam, Netherlands", "lat": 52.3676, "lon": 4.9041, "tzName": "Europe/Amsterdam"},
    {"name": "Zurich, Switzerland", "lat": 47.3769, "lon": 8.5417, "tzName": "Europe/Zurich"},
    {"name": "Madrid, Spain", "lat": 40.4168, "lon": -3.7038, "tzName": "Europe/Madrid"},
    {"name": "Barcelona, Spain", "lat": 41.3874, "lon": 2.1686, "tzName": "Europe/Madrid"},
    {"name": "Rome, Italy", "lat": 41.9028, "lon": 12.4964, "tzName": "Europe/Rome"},
    {"name": "Milan, Italy", "lat": 45.4642, "lon": 9.1900, "tzName": "Europe/Rome"},
    {"name": "Imola, Italy", "lat": 44.3559, "lon": 11.7167, "tzName": "Europe/Rome"},
    {"name": "Vienna, Austria", "lat": 48.2082, "lon": 16.3738, "tzName": "Europe/Vienna"},
    {"name": "Stockholm, Sweden", "lat": 59.3293, "lon": 18.0686, "tzName": "Europe/Stockholm"},
    {"name": "Oslo, Norway", "lat": 59.9139, "lon": 10.7522, "tzName": "Europe/Oslo"},
    {"name": "Warsaw, Poland", "lat": 52.2297, "lon": 21.0122, "tzName": "Europe/Warsaw"},
    {"name": "Bucharest, Romania", "lat": 44.4268, "lon": 26.1025, "tzName": "Europe/Bucharest"},
    {"name": "Athens, Greece", "lat": 37.9838, "lon": 23.7275, "tzName": "Europe/Athens"},
    {"name": "Istanbul, Turkey", "lat": 41.0082, "lon": 28.9784, "tzName": "Europe/Istanbul"},
    {"name": "Moscow, Russia", "lat": 55.7558, "lon": 37.6173, "tzName": "Europe/Moscow"},

    # Asia-Pacific, South America & Africa
    {"name": "Singapore", "lat": 1.3521, "lon": 103.8198, "tzName": "Asia/Singapore"},
    {"name": "Kuala Lumpur, Malaysia", "lat": 3.1390, "lon": 101.6869, "tzName": "Asia/Kuala_Lumpur"},
    {"name": "Bangkok, Thailand", "lat": 13.7563, "lon": 100.5018, "tzName": "Asia/Bangkok"},
    {"name": "Jakarta, Indonesia", "lat": -6.2088, "lon": 106.8456, "tzName": "Asia/Jakarta"},
    {"name": "Manila, Philippines", "lat": 14.5995, "lon": 120.9842, "tzName": "Asia/Manila"},
    {"name": "Hong Kong", "lat": 22.3193, "lon": 114.1694, "tzName": "Asia/Hong_Kong"},
    {"name": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503, "tzName": "Asia/Tokyo"},
    {"name": "Seoul, South Korea", "lat": 37.5665, "lon": 126.9780, "tzName": "Asia/Seoul"},
    {"name": "Beijing, China", "lat": 39.9042, "lon": 116.4074, "tzName": "Asia/Shanghai"},
    {"name": "Shanghai, China", "lat": 31.2304, "lon": 121.4737, "tzName": "Asia/Shanghai"},
    {"name": "Sydney, Australia", "lat": -33.8688, "lon": 151.2093, "tzName": "Australia/Sydney"},
    {"name": "Melbourne, Australia", "lat": -37.8136, "lon": 144.9631, "tzName": "Australia/Melbourne"},
    {"name": "Brisbane, Australia", "lat": -27.4698, "lon": 153.0251, "tzName": "Australia/Brisbane"},
    {"name": "Perth, Australia", "lat": -31.9505, "lon": 115.8605, "tzName": "Australia/Perth"},
    {"name": "Auckland, New Zealand", "lat": -36.8485, "lon": 174.7633, "tzName": "Pacific/Auckland"},
    {"name": "Sao Paulo, Brazil", "lat": -23.533333, "lon": -46.616667, "tzName": "America/Sao_Paulo"},
    {"name": "Rio de Janeiro, Brazil", "lat": -22.9068, "lon": -43.1729, "tzName": "America/Sao_Paulo"},
    {"name": "Buenos Aires, Argentina", "lat": -34.6037, "lon": -58.3816, "tzName": "America/Argentina/Buenos_Aires"},
    {"name": "Johannesburg, South Africa", "lat": -26.2041, "lon": 28.0473, "tzName": "Africa/Johannesburg"},
    {"name": "Nairobi, Kenya", "lat": -1.2921, "lon": 36.8219, "tzName": "Africa/Nairobi"},
    {"name": "Cairo, Egypt", "lat": 30.0444, "lon": 31.2357, "tzName": "Africa/Cairo"},
    {"name": "Lagos, Nigeria", "lat": 6.5244, "lon": 3.3792, "tzName": "Africa/Lagos"},
]


DEFAULT_CHART = {
    "name": "Dishant",
    "gender": "M",
    "dob": "1999-12-18",
    "tob": "12:45:00",
    "place": "Morbi, India",
    "lat": 22.81731,
    "lon": 70.8377,
    "tzName": "Asia/Kolkata",
    "tzOverride": "",
}


# Fallback standard UTC offsets (hours) if OS tzdata is unavailable (e.g., minimal Windows install)
TZ_FALLBACK_OFFSETS = {
    "Asia/Kolkata": 5.5,
    "Asia/Kathmandu": 5.75,
    "Asia/Colombo": 5.5,
    "Asia/Dhaka": 6.0,
    "Asia/Karachi": 5.0,
    "Asia/Dubai": 4.0,
    "Asia/Qatar": 3.0,
    "Asia/Riyadh": 3.0,
    "Asia/Muscat": 4.0,
    "Asia/Kuwait": 3.0,
    "Asia/Jerusalem": 2.0,
    "America/New_York": -5.0,
    "America/Los_Angeles": -8.0,
    "America/Chicago": -6.0,
    "America/Phoenix": -7.0,
    "America/Denver": -7.0,
    "America/Detroit": -5.0,
    "Pacific/Honolulu": -10.0,
    "America/Toronto": -5.0,
    "America/Vancouver": -8.0,
    "America/Edmonton": -7.0,
    "America/Mexico_City": -6.0,
    "Europe/London": 0.0,
    "Europe/Dublin": 0.0,
    "Europe/Paris": 1.0,
    "Europe/Berlin": 1.0,
    "Europe/Amsterdam": 1.0,
    "Europe/Zurich": 1.0,
    "Europe/Madrid": 1.0,
    "Europe/Rome": 1.0,
    "Europe/Vienna": 1.0,
    "Europe/Stockholm": 1.0,
    "Europe/Oslo": 1.0,
    "Europe/Warsaw": 1.0,
    "Europe/Bucharest": 2.0,
    "Europe/Athens": 2.0,
    "Europe/Istanbul": 3.0,
    "Europe/Moscow": 3.0,
    "Asia/Singapore": 8.0,
    "Asia/Kuala_Lumpur": 8.0,
    "Asia/Bangkok": 7.0,
    "Asia/Jakarta": 7.0,
    "Asia/Manila": 8.0,
    "Asia/Hong_Kong": 8.0,
    "Asia/Tokyo": 9.0,
    "Asia/Seoul": 9.0,
    "Asia/Shanghai": 8.0,
    "Australia/Sydney": 10.0,
    "Australia/Melbourne": 10.0,
    "Australia/Brisbane": 10.0,
    "Australia/Perth": 8.0,
    "Pacific/Auckland": 12.0,
    "America/Sao_Paulo": -3.0,
    "America/Argentina/Buenos_Aires": -3.0,
    "Africa/Johannesburg": 2.0,
    "Africa/Nairobi": 3.0,
    "Africa/Cairo": 2.0,
    "Africa/Lagos": 1.0,
}


def parse_tz_override(val) -> float:
    """Parse a manual UTC offset override like '5.5', '-4', '+05:30', '-04:00' into decimal hours."""
    s = str(val).strip()
    if ":" in s:
        sign = -1.0 if s.startswith("-") else 1.0
        clean = s.lstrip("+-")
        parts = clean.split(":")
        hrs = float(parts[0])
        mins = float(parts[1]) if len(parts) > 1 else 0.0
        return sign * (hrs + mins / 60.0)
    return float(s)


def resolve_tz_offset(tz_name: str, dt_local: datetime.datetime, tz_override: str = "") -> float:
    """
    Resolve the exact UTC offset in decimal hours for dt_local.
    Priority:
      1. Explicit non-empty tz_override (float or +/-HH:MM)
      2. Historical IANA timezone via zoneinfo.ZoneInfo(tz_name) (DST-accurate!)
      3. Standard offset fallback from TZ_FALLBACK_OFFSETS
    """
    if tz_override is not None and str(tz_override).strip() != "":
        return parse_tz_override(tz_override)

    if tz_name and ZoneInfo is not None:
        try:
            zi = ZoneInfo(tz_name)
            offset = dt_local.replace(tzinfo=zi).utcoffset()
            if offset is not None:
                return offset.total_seconds() / 3600.0
        except Exception:
            pass

    if tz_name in TZ_FALLBACK_OFFSETS:
        return TZ_FALLBACK_OFFSETS[tz_name]
    return 0.0


def find_city(query: str):
    """
    Find a city in WORLD_CITIES by exact name, alias, primary city name, or partial substring.
    Examples: 'Morbi, India', 'Morbi', 'Bombay', 'Karol Bagh', 'New Delhi, India'.
    """
    if not query:
        return None
    q = query.strip().lower()
    if not q:
        return None

    # 1. Exact full name or alias match
    for city in WORLD_CITIES:
        if city["name"].lower() == q:
            return city
        for al in city.get("aliases", []):
            if al.lower() == q:
                return city

    # 2. Primary city token match (e.g., "Morbi, India" -> first token "morbi")
    q_primary = q.split(",")[0].strip()
    for city in WORLD_CITIES:
        c_primary = city["name"].split(",")[0].strip().lower()
        if c_primary == q_primary:
            return city
        for al in city.get("aliases", []):
            if al.lower() == q_primary:
                return city

    # 3. Substring match on full name or alias
    for city in WORLD_CITIES:
        if q in city["name"].lower() or any(q in al.lower() for al in city.get("aliases", [])):
            return city
    return None


def search_cities(query: str = "", limit: int = 25) -> list:
    """
    Tokenized search across WORLD_CITIES names & aliases while preserving default order
    ([0]=Morbi, [1]=Ahmedabad). Handles queries like 'morbi india', 'morbi, india', 'bombay'.
    """
    import re
    if not query or not query.strip():
        return WORLD_CITIES[:limit]
    q_clean = query.strip().lower()
    tokens = [t for t in re.split(r"[\s,]+", q_clean) if t]
    if not tokens:
        return WORLD_CITIES[:limit]

    starts = []
    contains = []
    for city in WORLD_CITIES:
        name_l = city["name"].lower()
        aliases_l = [a.lower() for a in city.get("aliases", [])]
        hay = name_l + " " + " ".join(aliases_l)
        if all(t in hay for t in tokens):
            first_tok = tokens[0]
            if name_l.startswith(first_tok) or any(a.startswith(first_tok) for a in aliases_l):
                starts.append(city)
            else:
                contains.append(city)
    return (starts + contains)[:limit]


# Backward-compatible ordered dict: city_name -> (lat, lon, standard_tz_offset)
CITY_PRESETS = {
    c["name"]: (c["lat"], c["lon"], TZ_FALLBACK_OFFSETS.get(c["tzName"], 0.0))
    for c in WORLD_CITIES
}
