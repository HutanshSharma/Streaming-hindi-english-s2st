# Category of every name phrase of the test references, read in its sentence.
# Phrases not listed are persons (checked by printing them in split_names.py).
PLACE = """Madhya Pradesh|Gwalior|Pradesh|Chambal|Malwa|Betul|Chhindwara|Ganj Basoda|Vidisha|Morena|Khandwa|Indore|
Jabalpur|Rajasthan|Pradesh's|Begusarai|India|Gujarat|Delhi|Lucknow|Saharanpur|Jaipur|Narayan Singh Circle|Kela Devi|
Pune|Karauli|Radha Mohan Madan Mohan|Pachnawa|Vartman Nagar|Kanan National Park|Harda|Hindaun|Roshanpura|Gulmohar Colony|
Chunabhatti|MP Nagar|Kanchan Niwas|Promoli|Mohan Nagar|Hindaun City|Nariyal Kheda|Bhopal|DIG Bungalow|Narekhera|
Bhagwati Sthan|Hajipur|Amritsar|Bihar|Kollam|Gurgaon|Park Royal Society|Gandhi Chowk|Sukhanpur|Sunshine Residency|
Ramgarhi|Raipur|Surat|Green View Apartments|Haridwar|Jalandhar|Indira Colony|Devgarhi|Meerut|Mohanpura|Shivam Enclave|
Adarsh Nagar|Gorakhpur|Hariyali Heights|Ashok Vyas|Ashok Vihar|Bairagarh|Saraikalan|Mangalam Vihar|Subhash Nagar|
Banskhedi|Malviya Nagar|Bagh|Sadar Bazaar|Nehru Nagar|Tilak Nagar|Bikaner|Govindpuri|Vikas Nagar|Rajendra Nagar|
Karol Bagh|Aligarh|Jodhpur|Peepalgaon|Narsinghpura|Jamalpura"""
ORG = """Congress|Samajwadi Party|Bhil Party|Pichhda Varg Morcha|Aam Aadmi Party|BJP's|Congress's|Public Service Center|
Nagar Nigam Chhindwara|Sadar|Indira Gandhi Ayurveda Institute|Raj Hotel|Saraswati Vidya Mandir|Gurukul School|Meesho|
Amazon Bazaar|Amazon|Uber|Ola Uber|Swadisht Bhojan Restaurant|Google|Municipal Corporation|Sunflower School|Swiggy|
Bagwan Hotel|Raju Dhaba|Jammu|Kashmir Gramin Bank|South Indian Bank|Jio Payments Bank|Amazon Pay|Indian Overseas Bank|
Amazon Pay QR|Employees' State Insurance|CoWIN|Tata CLiQ|Chhattisgarh Rajya Gramin Bank|Craftsvilla|Karur Vysya Bank|
Ola Money|SancharNet|Adarsh Bal Vidyalaya|Meghdoot Media|Pragati Nagrik Bank|Sangam Tent House|Shri Ram Furniture|
Gupta General Store|Maa Durga Sweets|Triveni Gramin Bank|Gramin Bank|Shikhar Bank|Setu Finance|Sanjeevani Hospital|
Prakhar Solutions|Mobile Centre|Ambika Mobile Centre|Shivalik Motors|New Bharat Store|Utkarsh Consulting|
Gyandeep Public School|Sidu Finance|Suraksha Kavach Insurance|Chenab|Bank|Tarang Technologies|Sahkari Bank|
Saryu Sahkari Bank|Marudhar Bank|Nilgiri Finance|Nalanda Academy|Sarathi Logistics|Durga Sweets|Jeevan Dhara Hospital|
Vivekanand Convent|Rajdhani Caterers|Chinab|Jeevansetu Bima|Vidya Mandir|Rakshak Bima Company|Aarogya Medical Centre|
Varun Enterprises|Rachna Garments"""
PRODUCT = """Free Fire|Batman|Vivo|Bolero|Scorpio|Bluetooth|Usha|Covovax|Piardo|Garden|Mantra|Astonish|Bergner|Sri Sri Tattva|
Laxton|Kuber Industries Disney|Kores|Voila|Google Chrome|Aadhaar|Golden|Rohu"""
OTHER = """Come|Hindutva|Hindu|Muslim|Tehsildar's|South Indian|Diwali|Indian|Chinese|All India"""


def table():
    lab = {}
    for cat, block in (("place", PLACE), ("organisation", ORG), ("product or brand", PRODUCT), ("other", OTHER)):
        for p in block.replace("\n", "").split("|"):
            assert p not in lab, p
            lab[p] = cat
    return lab
