# Named-entity pools.
#
# Every entity is a Triple (Devanagari, Hinglish, English).  For people, places
# and organisations the English side is the usual transliteration, which is what
# a human translator writes.  All organisations are invented, so that no real
# company is named in a consent-backed recording.

from hindi_num import T

# An entity written once.
#
# With two parts the Latin spelling serves as both the Hinglish a speaker
# reads and the English a translator writes, which is right for invented
# names and for English words written in Devanagari. With three, the middle
# one is the Hinglish and the last the English.
def _n(hi, rom, en=None):
    return T(hi, rom, en if en is not None else rom)


MALE_FIRST = [_n(*p) for p in [
    ("सुरेश", "Suresh"), ("रमेश", "Ramesh"), ("अनिल", "Anil"), ("विनोद", "Vinod"),
    ("राजेश", "Rajesh"), ("मनोज", "Manoj"), ("दीपक", "Deepak"), ("संजय", "Sanjay"),
    ("अशोक", "Ashok"), ("प्रमोद", "Pramod"), ("हरिराम", "Hariram"), ("जितेंद्र", "Jitendra"),
    ("नरेश", "Naresh"), ("सतीश", "Satish"), ("मुकेश", "Mukesh"), ("राहुल", "Rahul"),
    ("अमित", "Amit"), ("विकास", "Vikas"), ("प्रवीण", "Praveen"), ("गौरव", "Gaurav"),
    ("नितिन", "Nitin"), ("अरविंद", "Arvind"), ("बलराम", "Balram"), ("धर्मेंद्र", "Dharmendra"),
    ("कैलाश", "Kailash"), ("ओमप्रकाश", "Omprakash"), ("शिवकुमार", "Shivkumar"),
    ("रघुवीर", "Raghuveer"), ("महेंद्र", "Mahendra"), ("सुधीर", "Sudhir"),
    ("भूपेंद्र", "Bhupendra"), ("यशपाल", "Yashpal"), ("तरुण", "Tarun"),
    ("निखिल", "Nikhil"), ("पंकज", "Pankaj"), ("सौरभ", "Saurabh"), ("जगदीश", "Jagdish"), ("बृजमोहन", "Brijmohan"),
    ("चंद्रकांत", "Chandrakant"), ("अभिषेक", "Abhishek"),
    ("उमेश", "Umesh"), ("लोकेश", "Lokesh"), ("तेजपाल", "Tejpal"),
]]

FEMALE_FIRST = [_n(*p) for p in [
    ("रजनी", "Rajni"), ("सुनीता", "Sunita"), ("कविता", "Kavita"), ("प्रिया", "Priya"),
    ("कमला", "Kamla"), ("मीना", "Meena"), ("सरिता", "Sarita"), ("अनीता", "Anita"),
    ("रेखा", "Rekha"), ("पूजा", "Pooja"), ("ममता", "Mamta"), ("शालिनी", "Shalini"),
    ("नीलम", "Neelam"), ("राधा", "Radha"), ("उषा", "Usha"), ("विमला", "Vimla"),
    ("स्वाति", "Swati"), ("दीपिका", "Deepika"), ("अंजलि", "Anjali"), ("श्वेता", "Shweta"),
    ("मनीषा", "Manisha"), ("ज्योति", "Jyoti"), ("पुष्पा", "Pushpa"), ("सविता", "Savita"),
    ("हेमलता", "Hemlata"), ("निर्मला", "Nirmala"), ("संगीता", "Sangeeta"),
    ("आरती", "Aarti"), ("वंदना", "Vandana"), ("रुचि", "Ruchi"), ("सीमा", "Seema"), ("कुसुम", "Kusum"),
    ("लक्ष्मी", "Lakshmi"), ("भावना", "Bhavna"), ("चित्रा", "Chitra"),
    ("मालती", "Malti"), ("रीना", "Reena"), ("तृप्ति", "Tripti"), ("ऐश्वर्या", "Aishwarya"),
]]

SURNAME = [_n(*p) for p in [
    ("अग्रवाल", "Agarwal"), ("यादव", "Yadav"), ("शर्मा", "Sharma"), ("वर्मा", "Verma"),
    ("गुप्ता", "Gupta"), ("सिंह", "Singh"), ("जोशी", "Joshi"), ("पांडे", "Pandey"),
    ("मिश्रा", "Mishra"), ("तिवारी", "Tiwari"), ("चौधरी", "Chaudhary"), ("मल्होत्रा", "Malhotra"),
    ("कपूर", "Kapoor"), ("सक्सेना", "Saxena"), ("श्रीवास्तव", "Srivastava"),
    ("पटेल", "Patel"), ("शाह", "Shah"), ("जैन", "Jain"), ("बंसल", "Bansal"),
    ("खन्ना", "Khanna"), ("सेठी", "Sethi"), ("आनंद", "Anand"), ("भारद्वाज", "Bhardwaj"),
    ("त्रिपाठी", "Tripathi"), ("दुबे", "Dubey"), ("राठौर", "Rathore"), ("सोलंकी", "Solanki"),
    ("चावला", "Chawla"), ("अहूजा", "Ahuja"), ("ग्रोवर", "Grover"), ("बजाज", "Bajaj"),
    ("नागपाल", "Nagpal"), ("भट्ट", "Bhatt"), ("पुरोहित", "Purohit"), ("राणा", "Rana"),
    ("कौशिक", "Kaushik"), ("गोयल", "Goyal"), ("मेहरा", "Mehra"), ("सिन्हा", "Sinha"),
]]

CITY = [_n(*p) for p in [
    ("जयपुर", "Jaipur"), ("लखनऊ", "Lucknow"), ("इंदौर", "Indore"), ("भोपाल", "Bhopal"),
    ("पटना", "Patna"), ("कानपुर", "Kanpur"), ("नागपुर", "Nagpur"), ("सूरत", "Surat"),
    ("अहमदाबाद", "Ahmedabad"), ("वाराणसी", "Varanasi"), ("आगरा", "Agra"),
    ("मेरठ", "Meerut"), ("रांची", "Ranchi"), ("रायपुर", "Raipur"), ("जोधपुर", "Jodhpur"),
    ("अमृतसर", "Amritsar"), ("लुधियाना", "Ludhiana"), ("देहरादून", "Dehradun"),
    ("ग्वालियर", "Gwalior"), ("जबलपुर", "Jabalpur"), ("उदयपुर", "Udaipur"),
    ("अजमेर", "Ajmer"), ("बरेली", "Bareilly"), ("गोरखपुर", "Gorakhpur"),
    ("हरिद्वार", "Haridwar"), ("नोएडा", "Noida"), ("ग़ाज़ियाबाद", "Ghaziabad"),
    ("फ़रीदाबाद", "Faridabad"), ("गुड़गाँव", "Gurgaon"), ("बीकानेर", "Bikaner"),
    ("मुरादाबाद", "Moradabad"), ("अलीगढ़", "Aligarh"), ("झाँसी", "Jhansi"),
    ("शिमला", "Shimla"), ("जालंधर", "Jalandhar"), ("सहारनपुर", "Saharanpur"),
]]

VILLAGE = [_n(*p) for p in [
    ("भीमपुरा", "Bhimpura"), ("रामगढ़ी", "Ramgarhi"), ("सोनपुरा", "Sonpura"),
    ("चंदनपुर", "Chandanpur"), ("बैरागढ़", "Bairagarh"), ("तिलकपुरा", "Tilakpura"),
    ("नरसिंहपुरा", "Narsinghpura"), ("हरिपुरा", "Haripura"), ("देवगढ़ी", "Devgarhi"),
    ("मानपुरा", "Manpura"), ("सुखनपुर", "Sukhanpur"), ("बाँसखेड़ी", "Banskhedi"),
    ("जमालपुरा", "Jamalpura"), ("कोटड़ी", "Kotri"), ("पीपलगाँव", "Peepalgaon"),
    ("धनौरा", "Dhanaura"), ("सरायकलां", "Saraikalan"), ("मोहनपुरा", "Mohanpura"),
]]

LOCALITY = [_n(*p) for p in [
    ("करोल बाग", "Karol Bagh"), ("मालवीय नगर", "Malviya Nagar"), ("राजेंद्र नगर", "Rajendra Nagar"),
    ("शास्त्री नगर", "Shastri Nagar"), ("गांधी चौक", "Gandhi Chowk"), ("सिविल लाइंस", "Civil Lines"),
    ("अशोक विहार", "Ashok Vihar"), ("विकास नगर", "Vikas Nagar"), ("सदर बाज़ार", "Sadar Bazaar"),
    ("नेहरू नगर", "Nehru Nagar"), ("आदर्श नगर", "Adarsh Nagar"), ("तिलक नगर", "Tilak Nagar"),
    ("इंदिरा कॉलोनी", "Indira Colony"), ("सुभाष नगर", "Subhash Nagar"),
    ("गोविंदपुरी", "Govindpuri"), ("कृष्णा नगर", "Krishna Nagar"),
]]

# All organisations below are invented.
BANK = [_n(*p) for p in [
    ("उदयपथ बैंक", "Udaypath Bank"), ("नीलगिरि फ़ाइनेंस", "Nilgiri Finance"),
    ("सरयू सहकारी बैंक", "Saryu Sahkari Bank"), ("प्रगति नागरिक बैंक", "Pragati Nagrik Bank"),
    ("अरुणोदय बैंक", "Arunoday Bank"), ("त्रिवेणी ग्रामीण बैंक", "Triveni Gramin Bank"),
    ("शिखर बैंक", "Shikhar Bank"), ("मरुधर बैंक", "Marudhar Bank"),
    ("चिनाब को-ऑपरेटिव बैंक", "Chinab Co-operative Bank"), ("सेतु फ़ाइनेंस", "Setu Finance"),
    ("किसान सहकारी बैंक", "Kisan Sahkari Bank"), ("दीपशिखा बैंक", "Deepshikha Bank"),
]]

HOSPITAL = [_n(*p) for p in [
    ("संजीवनी अस्पताल", "Sanjeevani Hospital"), ("आरोग्य मेडिकल सेंटर", "Aarogya Medical Centre"),
    ("नवजीवन हॉस्पिटल", "Navjeevan Hospital"), ("शांति नर्सिंग होम", "Shanti Nursing Home"),
    ("मातृछाया अस्पताल", "Matruchhaya Hospital"), ("सुदर्शन हेल्थकेयर", "Sudarshan Healthcare"),
    ("जीवनधारा अस्पताल", "Jeevandhara Hospital"), ("कृपा मेडिसिटी", "Kripa Medicity"),
]]

COMPANY = [_n(*p) for p in [
    ("तरंग टेक्नोलॉजीज़", "Tarang Technologies"), ("अविरल सॉफ़्टवेयर", "Aviral Software"),
    ("नवदीप इंडस्ट्रीज़", "Navdeep Industries"), ("सारथी लॉजिस्टिक्स", "Sarathi Logistics"),
    ("प्रखर सोल्यूशंस", "Prakhar Solutions"), ("वरुण एंटरप्राइज़ेज़", "Varun Enterprises"),
    ("मेघदूत मीडिया", "Meghdoot Media"), ("उत्कर्ष कंसल्टिंग", "Utkarsh Consulting"),
    ("शिवालिक मोटर्स", "Shivalik Motors"), ("रचना गारमेंट्स", "Rachna Garments"),
]]

SHOP = [_n(*p) for p in [
    ("बालाजी इलेक्ट्रॉनिक्स", "Balaji Electronics"), ("न्यू भारत स्टोर", "New Bharat Store"),
    ("गुप्ता जनरल स्टोर", "Gupta General Store"), ("श्री राम फ़र्नीचर", "Shri Ram Furniture"),
    ("अंबिका मोबाइल सेंटर", "Ambika Mobile Centre"), ("माँ दुर्गा स्वीट्स", "Maa Durga Sweets"),
    ("राजधानी कैटरर्स", "Rajdhani Caterers"), ("संगम टेंट हाउस", "Sangam Tent House"),
]]

SCHOOL = [_n(*p) for p in [
    ("सरस्वती विद्या मंदिर", "Saraswati Vidya Mandir"), ("ज्ञानदीप पब्लिक स्कूल", "Gyandeep Public School"),
    ("नालंदा अकादमी", "Nalanda Academy"), ("विवेकानंद कॉन्वेंट", "Vivekanand Convent"),
    ("आदर्श बाल विद्यालय", "Adarsh Bal Vidyalaya"),
]]

APARTMENT = [_n(*p) for p in [
    ("सनशाइन रेज़िडेंसी", "Sunshine Residency"), ("ग्रीन व्यू अपार्टमेंट्स", "Green View Apartments"),
    ("शिवम एन्क्लेव", "Shivam Enclave"), ("पार्क रॉयल सोसाइटी", "Park Royal Society"),
    ("अमरदीप टावर", "Amardeep Tower"), ("सिल्वर ओक अपार्टमेंट्स", "Silver Oak Apartments"),
    ("हरियाली हाइट्स", "Hariyali Heights"), ("मंगलम विहार", "Mangalam Vihar"),
]]

# Products, with gender marked for Hindi agreement where a template needs it.
APPLIANCE = [_n(*p) for p in [
    ("मिक्सर ग्राइंडर", "mixer grinder"), ("वॉशिंग मशीन", "washing machine"),
    ("माइक्रोवेव ओवन", "microwave oven"), ("इंडक्शन चूल्हा", "induction chulha", "induction stove"),
    ("वॉटर प्यूरीफ़ायर", "water purifier"), ("सीलिंग फ़ैन", "ceiling fan"),
    ("इलेक्ट्रिक केतली", "electric kettle"), ("एयर कूलर", "air cooler"),
    ("गीज़र", "geyser"), ("प्रेशर कुकर सेट", "pressure cooker set"),
]]

GADGET = [_n(*p) for p in [
    ("स्मार्टफ़ोन", "smartphone"), ("लैपटॉप", "laptop"), ("ब्लूटूथ स्पीकर", "Bluetooth speaker"),
    ("स्मार्ट वॉच", "smart watch"), ("प्रिंटर", "printer"), ("हेडफ़ोन", "headphones"),
    ("पावर बैंक", "power bank"), ("टैबलेट", "tablet"),
]]

CROP = [T(*p) for p in [
    ("सोयाबीन", "soyabean", "soyabean"), ("गेहूँ", "gehoon", "wheat"),
    ("सरसों", "sarson", "mustard"), ("धान", "dhaan", "paddy"),
    ("चना", "chana", "gram"), ("मक्का", "makka", "maize"),
    ("कपास", "kapaas", "cotton"), ("बाजरा", "baajra", "millet"),
    ("मूँगफली", "moongphali", "groundnut"), ("अरहर", "arhar", "pigeon pea"),
]]

DISH = [_n(*p) for p in [
    ("पनीर बटर मसाला", "paneer butter masala"), ("दाल मखनी", "dal makhani"),
    ("वेज बिरयानी", "veg biryani"), ("छोले भटूरे", "chole bhature"),
    ("मलाई कोफ़्ता", "malai kofta"), ("शाही पनीर", "shahi paneer"),
    ("आलू गोभी", "aloo gobhi"), ("मिक्स वेज", "mix veg", "mixed vegetables"),
]]

SWEET = [_n(*p) for p in [
    ("गुलाब जामुन", "gulab jamun"), ("रसमलाई", "rasmalai"), ("मूँग दाल हलवा", "moong dal halwa"),
    ("रसगुल्ला", "rasgulla"), ("गाजर का हलवा", "gaajar ka halwa", "carrot halwa"), ("जलेबी", "jalebi"),
    ("काजू कतली", "kaju katli"),
]]

DEPARTMENT = [_n(*p) for p in [
    ("कार्डियोलॉजी", "cardiology"), ("ऑर्थोपेडिक्स", "orthopaedics"),
    ("न्यूरोलॉजी", "neurology"), ("डर्मेटोलॉजी", "dermatology"),
    ("जनरल मेडिसिन", "general medicine"), ("ईएनटी", "ENT"),
    ("नेफ़्रोलॉजी", "nephrology"), ("गैस्ट्रोएंटरोलॉजी", "gastroenterology"),
]]

MEDICINE = [_n(*p) for p in [
    ("पेनिसिलिन", "penicillin"), ("सल्फ़ा ड्रग्स", "sulpha drugs"),
    ("एस्पिरिन", "aspirin"), ("आयोडीन", "iodine"),
]]

JOB_TITLE = [_n(*p) for p in [
    ("सीनियर एनालिस्ट", "senior analyst"), ("प्रोजेक्ट मैनेजर", "project manager"),
    ("सेल्स एग्ज़ीक्यूटिव", "sales executive"), ("अकाउंट्स ऑफ़िसर", "accounts officer"),
    ("सॉफ़्टवेयर इंजीनियर", "software engineer"), ("एचआर एग्ज़ीक्यूटिव", "HR executive"),
    ("ब्रांच मैनेजर", "branch manager"), ("क्वालिटी इंस्पेक्टर", "quality inspector"),
]]

TRAIN = [_n(*p) for p in [
    ("शताब्दी एक्सप्रेस", "Shatabdi Express"), ("इंटरसिटी एक्सप्रेस", "Intercity Express"),
    ("जन शताब्दी", "Jan Shatabdi"), ("संपर्क क्रांति", "Sampark Kranti"),
    ("गरीब रथ", "Garib Rath"),
]]

COURIER = [_n(*p) for p in [
    ("तेज़गति कूरियर", "Tezgati Courier"), ("भारत एक्सप्रेस लॉजिस्टिक्स", "Bharat Express Logistics"),
    ("शीघ्रदूत पार्सल", "Shighradoot Parcel"), ("मारुत डिलीवरी", "Marut Delivery"),
]]

TELECOM = [_n(*p) for p in [
    ("स्वरसेतु टेलीकॉम", "Swarsetu Telecom"), ("नभ मोबाइल", "Nabh Mobile"),
    ("संचारनेट", "SancharNet"), ("वेगतरंग ब्रॉडबैंड", "Vegtarang Broadband"),
]]

INSURER = [_n(*p) for p in [
    ("सुरक्षा कवच इंश्योरेंस", "Suraksha Kavach Insurance"), ("जीवनसेतु बीमा", "Jeevansetu Bima"),
    ("अभय जनरल इंश्योरेंस", "Abhay General Insurance"), ("रक्षक बीमा कंपनी", "Rakshak Bima Company"),
]]

RELATION_M = [T(*p) for p in [
    ("पिताजी", "pitaji", "father"), ("बेटा", "beta", "son"),
    ("भाई", "bhai", "brother"), ("ससुर जी", "sasur ji", "father-in-law"),
    ("चाचा जी", "chacha ji", "uncle"), ("दामाद", "daamaad", "son-in-law"),
]]

RELATION_F = [T(*p) for p in [
    ("माँ", "maa", "mother"), ("बेटी", "beti", "daughter"),
    ("बहन", "behan", "sister"), ("सास जी", "saas ji", "mother-in-law"),
    ("चाची जी", "chachi ji", "aunt"), ("पत्नी", "patni", "wife"),
]]


# Names pair within a community, so no script ever produces a mix that would
# not occur in life.
MUSLIM_M = [_n(*p) for p in [
    ("इरफ़ान", "Irfan"), ("ज़ाहिद", "Zahid"), ("सलीम", "Saleem"),
    ("नदीम", "Nadeem"), ("रिज़वान", "Rizwan"), ("अख़्तर", "Akhtar"),
    ("शाहिद", "Shahid"), ("इमरान", "Imran"), ("फ़ैज़ान", "Faizan"),
]]
MUSLIM_F = [_n(*p) for p in [
    ("नाज़िया", "Nazia"), ("शबनम", "Shabnam"), ("फ़रीदा", "Farida"),
    ("रुख़साना", "Rukhsana"), ("सायरा", "Saira"), ("नसीम", "Naseem"),
    ("अफ़साना", "Afsana"),
]]
MUSLIM_SUR = [_n(*p) for p in [
    ("क़ुरैशी", "Qureshi"), ("अंसारी", "Ansari"), ("सिद्दीक़ी", "Siddiqui"),
    ("ख़ान", "Khan"), ("शेख़", "Sheikh"), ("सैफ़ी", "Saifi"), ("अली", "Ali"),
]]

SIKH_M = [_n(*p) for p in [
    ("हरजीत", "Harjeet"), ("गुरप्रीत", "Gurpreet"), ("सुरिंदर", "Surinder"),
    ("रविंदर", "Ravinder"), ("मनजीत", "Manjeet"), ("जसवंत", "Jaswant"),
    ("बलजीत", "Baljeet"),
]]
SIKH_F = [_n(*p) for p in [
    ("हरप्रीत", "Harpreet"), ("जसविंदर", "Jasvinder"), ("मनप्रीत", "Manpreet"),
    ("सिमरन", "Simran"), ("कुलदीप", "Kuldeep"),
]]
# Singh and Kaur are not interchangeable: a woman is Kaur and a man is Singh,
# so a speaker called Surinder Kaur cannot say "बोल रहा हूँ".  The other three
# are family names and go with either.
_SIKH_FAMILY = [_n(*p) for p in [
    ("सेठी", "Sethi"), ("बेदी", "Bedi"), ("अरोड़ा", "Arora"),
]]
SIKH_SUR_M = [_n("सिंह", "Singh")] + _SIKH_FAMILY
SIKH_SUR_F = [_n("कौर", "Kaur")] + _SIKH_FAMILY
SIKH_SUR = SIKH_SUR_M + [_n("कौर", "Kaur")]

SOUTH_M = [_n(*p) for p in [
    ("श्रीनिवास", "Srinivas"), ("वेंकटेश", "Venkatesh"), ("मुरली", "Murali"),
    ("रघुनाथ", "Raghunath"), ("सुब्रमण्यम", "Subramanyam"),
]]
SOUTH_F = [_n(*p) for p in [
    ("लता", "Latha"), ("पद्मा", "Padma"), ("शारदा", "Sharada"),
    ("कविता", "Kavitha"), ("मीनाक्षी", "Meenakshi"),
]]
SOUTH_SUR = [_n(*p) for p in [
    ("नायर", "Nair"), ("मेनन", "Menon"), ("अय्यर", "Iyer"), ("राव", "Rao"),
    ("रेड्डी", "Reddy"), ("पिल्लई", "Pillai"),
]]

MARATHI_SUR = [_n(*p) for p in [
    ("देशपांडे", "Deshpande"), ("कुलकर्णी", "Kulkarni"), ("जोशी", "Joshi"),
    ("पाटिल", "Patil"), ("शिंदे", "Shinde"),
]]

# (male pool, female pool, surname pool, how often it comes up)
# The surname pool may be a pair, (for men, for women), where the surname
# itself carries gender.
_COMMUNITIES = [
    (MALE_FIRST, FEMALE_FIRST, SURNAME, 62),
    (MUSLIM_M, MUSLIM_F, MUSLIM_SUR, 14),
    (SIKH_M, SIKH_F, (SIKH_SUR_M, SIKH_SUR_F), 10),
    (SOUTH_M, SOUTH_F, SOUTH_SUR, 8),
    (MALE_FIRST, FEMALE_FIRST, MARATHI_SUR, 6),
]


# surnames already spoken in the script being built, so two unrelated people
# in one call do not turn out to be namesakes
_TAKEN = set()


def start_script():
    _TAKEN.clear()


# A person's full name, drawn so the first name and surname belong together.
def full_name(rng, gender=None):
    if gender is None:
        gender = rng.choice(["m", "f"])
    total = sum(c[3] for c in _COMMUNITIES)
    pick = rng.randrange(total)
    for males, females, surnames, weight in _COMMUNITIES:
        if pick < weight:
            break
        pick -= weight
    first = rng.choice(males if gender == "m" else females)
    if isinstance(surnames, tuple):
        surnames = surnames[0] if gender == "m" else surnames[1]
    last = rng.choice(surnames)
    for _ in range(12):
        if last.en not in _TAKEN:
            break
        last = rng.choice(surnames)
    _TAKEN.add(last.en)
    return T(f"{first.hi} {last.hi}", f"{first.rom} {last.rom}",
             f"{first.en} {last.en}")
