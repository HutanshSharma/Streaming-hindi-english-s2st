# Household help, second set: laundry, maids, gardeners, tank cleaning, movers.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_laundry(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_F),
        charge=rupees(rng.choice([350, 600, 900, 1400])),
        value=rupees(rng.choice([4000, 7000, 12000])),
        pieces=small(rng.choice([4, 6, 9])),
        slip=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([2, 3, 5])),
        weeks=small(rng.randrange(2, 6)), **g)


sc_laundry = Scenario(
    "laundry_damage", "A garment ruined at the dry cleaner",
    ["amounts", "numbers", "products", "digits", "negation", "self-correction"],
    b_laundry,
    [
        L(
            V("{greet}, {name} {g_bol}, धुलाई में कपड़ा ख़राब हो गया है।",
              "{greet}, {name} {g_bol}, dhulaai mein kapda kharaab ho gaya hai.",
              "{greet}, this is {name}; a garment has been ruined in the cleaning."),
            V("{greet}, मैं {name} {g_bol} {locality} से, पर्ची {slip} मेरी है।",
              "{greet}, main {name} {g_bol} {locality} se, parchi {slip} meri hai.",
              "{greet}, this is {name} from {locality}; slip {slip} is mine."),
            V("{d1} को {pieces} कपड़े दिए थे, एक का रंग उड़ गया।",
              "{d1} ko {pieces} kapde diye the, ek ka rang ud gaya.",
              "I gave {pieces} garments on {d1}, and the colour has gone out of one."),
            V("{name} {g_bol}, वह साड़ी {value} की थी।",
              "{name} {g_bol}, wah saari {value} ki thi.",
              "This is {name}; that sari was worth {value}."),
        ),
        L(
            V("पर्ची संख्या {slip} है और {pieces} कपड़े दर्ज हैं।",
              "Parchi sankhya {slip} hai aur {pieces} kapde darj hain.",
              "The slip number is {slip} and {pieces} garments are recorded."),
            V("धुलाई का {charge} भी दे {g_chuka} हूँ।",
              "Dhulaai ka {charge} bhi de {g_chuka} hoon.",
              "I have paid the {charge} for cleaning as well."),
        ),
        L(
            V("वह साड़ी मेरी {relation} की थी, शादी में पहननी थी।",
              "Wah saari meri {relation} ki thi, shaadi mein pehanni thi.",
              "That sari was my {relation}'s, to be worn at a wedding."),
            V("{value} की थी, नहीं, सॉरी, उससे भी कुछ ज़्यादा की थी।",
              "{value} ki thi, nahin, sorry, usse bhi kuch zyaada ki thi.",
              "It was worth {value} — no, sorry, somewhat more than that."),
        ),
        OPT(
            V("{d2} को ही कार्यक्रम है, अब क्या पहनेंगी।",
              "{d2} ko hi kaaryakram hai, ab kya pehnengi.",
              "The function is on {d2}, and now what will she wear."),
            V("दूसरी वैसी साड़ी मिलना भी मुश्किल है।",
              "Doosri waisi saari milna bhi mushkil hai.",
              "Finding another sari like it would be hard too."),
        ),
        L(
            V("देते समय कोई दाग़ या कमी नहीं थी।",
              "Dete samay koi daag ya kami nahin thi.",
              "There was no stain or fault when it was handed over."),
            V("{slip} पर भी ऐसा कुछ नहीं लिखा था।",
              "{slip} par bhi aisa kuch nahin likha tha.",
              "Nothing of the sort was written on {slip} either."),
        ),
        OPT(
            V("{shop} पर दिखाया तो कहा गया कि कपड़ा ही ऐसा था।",
              "{shop} par dikhaaya to kaha gaya ki kapda hi aisa tha.",
              "When I showed it at {shop}, I was told the fabric itself was like that."),
            V("पर पहले भी यही साड़ी धुलवाई थी, तब कुछ नहीं हुआ था।",
              "Par pehle bhi yahi saari dhulvaai thi, tab kuch nahin hua tha.",
              "But this same sari was cleaned before and nothing happened then."),
        ),
        OPT(
            V("{weeks} हफ़्ते से आपके यहाँ ही कपड़े {g_deta} आ {g_raha} हूँ।",
              "{weeks} hafte se aapke yahaan hi kapde {g_deta} aa {g_raha} hoon.",
              "I have been giving my clothes here for {weeks} weeks."),
            V("कभी कोई शिकायत नहीं की, यह पहली बार है।",
              "Kabhi koi shikaayat nahin ki, yah pehli baar hai.",
              "I have never complained before; this is the first time."),
        ),
        OPT(
            V("पूरा {value} नहीं चाहिए, कुछ तो भरपाई होनी चाहिए।",
              "Poora {value} nahin chaahiye, kuch to bharpaai honi chaahiye.",
              "I do not want the whole {value}; something should be made good."),
            V("{charge} भी वापस कर दीजिए, तो बात बन जाएगी।",
              "{charge} bhi waapas kar dijiye, to baat ban jaayegi.",
              "If you return the {charge} as well, it will do."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein kuch tay nahin hua, to main shikaayat kar {g_dunga}.",
              "If nothing is settled within {days} days, I will complain."),
            V("अगर कुछ भरपाई हो जाए, तो मैं आगे भी आता रह {g_dunga}।",
              "Agar kuch bharpaai ho jaaye, to main aage bhi aata reh {g_dunga}.",
              "If something is made good, I will keep coming here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {slip} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {slip} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {slip}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_maid(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY),
        monthly=rupees(rng.choice([4000, 5500, 7500, 9500])),
        fee=rupees(rng.choice([2000, 3000, 5000])),
        hours=small(rng.choice([2, 3, 4])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        start=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])), **g)


sc_maid = Scenario(
    "household_help", "Arranging household help through an agency",
    ["times", "amounts", "organisations", "numbers", "negation", "condition"],
    b_maid,
    [
        L(
            V("{greet}, {name} {g_bol}, घर के काम के लिए किसी की ज़रूरत है।",
              "{greet}, {name} {g_bol}, ghar ke kaam ke liye kisi ki zaroorat hai.",
              "{greet}, this is {name}; I need somebody for housework."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {locality} में है।",
              "{greet}, main {name} {g_bol} {apartment} se, {locality} mein hai.",
              "{greet}, this is {name} from {apartment}, which is in {locality}."),
            V("{d1} से शुरू करवाना है, रोज़ {hours} घंटे का काम है।",
              "{d1} se shuru karvaana hai, roz {hours} ghante ka kaam hai.",
              "I want to start from {d1}; it is {hours} hours of work a day."),
            V("{name} {g_bol}, महीने का {monthly} दे {g_sakta}।",
              "{name} {g_bol}, maheene ka {monthly} de {g_sakta}.",
              "This is {name}; I can pay {monthly} a month."),
        ),
        L(
            V("काम {start} से शुरू होगा, {hours} घंटे का रहेगा।",
              "Kaam {start} se shuru hoga, {hours} ghante ka rahega.",
              "The work will start at {start} and run {hours} hours."),
            V("महीने का {monthly} और आपका {fee} शुल्क, यही हिसाब है?",
              "Maheene ka {monthly} aur aapka {fee} shulk, yahi hisaab hai?",
              "{monthly} a month and your fee of {fee} — is that the reckoning?"),
        ),
        L(
            V("सफ़ाई और बर्तन, बस यही दो काम हैं।",
              "Safaai aur bartan, bas yahi do kaam hain.",
              "Cleaning and dishes — just those two jobs."),
            V("खाना बनाना नहीं है, वह हम ख़ुद कर लेते हैं।",
              "Khaana banaana nahin hai, wah hum khud kar lete hain.",
              "There is no cooking; we manage that ourselves."),
        ),
        OPT(
            V("{apartment} में लिफ़्ट है, ऊपर आने में दिक़्क़त नहीं होगी।",
              "{apartment} mein lift hai, oopar aane mein dikkat nahin hogi.",
              "There is a lift in {apartment}, so coming up will be no trouble."),
            V("गेट पर पहचान पत्र दिखाना होता है, वह बता दीजिएगा।",
              "Gate par pehchaan patra dikhaana hota hai, wah bata dijiyega.",
              "An identity card has to be shown at the gate; do mention that."),
        ),
        L(
            V("न रविवार को आना है, न त्योहार पर।",
              "Na ravivaar ko aana hai, na tyohaar par.",
              "There is no coming on Sundays, nor on festivals."),
            V("{start} से पहले आने की भी ज़रूरत नहीं है।",
              "{start} se pehle aane ki bhi zaroorat nahin hai.",
              "There is no need to come before {start} either."),
        ),
        OPT(
            V("पहचान पत्र और पता, दोनों की कॉपी चाहिए होगी।",
              "Pehchaan patra aur pata, donon ki copy chaahiye hogi.",
              "A copy of both the identity card and the address will be needed."),
            V("सोसायटी में दर्ज करवाना पड़ता है, यही नियम है।",
              "Society mein darj karvaana padta hai, yahi niyam hai.",
              "It has to be registered with the society; that is the rule."),
        ),
        OPT(
            V("{locality} के आसपास की हों, तो समय पर पहुँच पाएँगी।",
              "{locality} ke aaspaas ki hon, to samay par pahunch paayengi.",
              "If she lives near {locality}, she will be able to reach on time."),
            V("{company} के बारे में अच्छा सुना था, इसलिए फ़ोन किया।",
              "{company} ke baare mein achchha suna tha, isliye phone kiya.",
              "I had heard good things about {company}, which is why I rang."),
        ),
        OPT(
            V("पहले {days} दिन देख लेंगे, फिर पक्का कर देंगे।",
              "Pehle {days} din dekh lenge, phir pakka kar denge.",
              "We will see how it goes for {days} days and then make it permanent."),
            V("काम ठीक रहा तो {d2} से {monthly} बढ़ा भी दूँगा।",
              "Kaam theek raha to {d2} se {monthly} badha bhi doonga.",
              "If the work is good, I will raise {monthly} from {d2} as well."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं मिला, तो मुझे कहीं और देखना पड़ेगा।",
              "Agar {days} din mein koi nahin mila, to mujhe kahin aur dekhna padega.",
              "If nobody is found within {days} days, I will have to look elsewhere."),
            V("अगर {d1} से कोई आ जाए, तो मैं {fee} उसी दिन दे {g_dunga}।",
              "Agar {d1} se koi aa jaaye, to main {fee} usi din de {g_dunga}.",
              "If somebody can come from {d1}, I will pay {fee} that day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कोई मिला या नहीं।",
              "Kripya {phone} par bata dijiye ki koi mila ya nahin.",
              "Please tell me on {phone} whether anybody has been found."),
            V("नाम तय होते ही {phone} पर भिजवा दीजिए।",
              "Naam tay hote hi {phone} par bhijva dijiye.",
              "As soon as a name is settled, send it to {phone}."),
        ),
    ])


def b_tank(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY),
        charge=rupees(rng.choice([1200, 2000, 3200, 4500])),
        litres=small(rng.choice([500, 1000, 2000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        months=small(rng.choice([6, 9, 12])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_tank = Scenario(
    "tank_cleaning", "A water tank cleaning booked before the rains",
    ["times", "amounts", "numbers", "places", "negation", "condition"],
    b_tank,
    [
        L(
            V("{greet}, {name} {g_bol}, पानी की टंकी साफ़ करवानी है।",
              "{greet}, {name} {g_bol}, paani ki tanki saaf karvaani hai.",
              "{greet}, this is {name}; I need the water tank cleaned."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {locality} में है।",
              "{greet}, main {name} {g_bol} {apartment} se, {locality} mein hai.",
              "{greet}, this is {name} from {apartment}, in {locality}."),
            V("टंकी {litres} लीटर की है, छत पर लगी है।",
              "Tanki {litres} litre ki hai, chhat par lagi hai.",
              "The tank holds {litres} litres and is on the roof."),
            V("{name} {g_bol}, {d1} को करवाना {g_chahta}।",
              "{name} {g_bol}, {d1} ko karvaana {g_chahta}.",
              "This is {name}; I want it done on {d1}."),
        ),
        L(
            V("{litres} लीटर की टंकी है, {charge} का भाव सुना है।",
              "{litres} litre ki tanki hai, {charge} ka bhaav suna hai.",
              "It is a {litres} litre tank, and I hear the charge is {charge}."),
            V("{d1} को {time} तक आ जाइए, घर पर रहूँगा।",
              "{d1} ko {time} tak aa jaaiye, ghar par rahoonga.",
              "Come by {time} on {d1}; I will be at home."),
        ),
        L(
            V("{months} महीने से सफ़ाई नहीं हुई, पानी में गंध आने लगी है।",
              "{months} mahine se safaai nahin hui, paani mein gandh aane lagi hai.",
              "It has not been cleaned for {months} months, and the water has started smelling."),
            V("बरसात से पहले करवा लेना ठीक रहेगा।",
              "Barsaat se pehle karva lena theek rahega.",
              "It would be best to have it done before the rains."),
        ),
        OPT(
            V("छत तक सीढ़ी है, ऊपर जाने में दिक़्क़त नहीं होगी।",
              "Chhat tak seedhi hai, oopar jaane mein dikkat nahin hogi.",
              "There are stairs to the roof, so getting up will be no trouble."),
            V("बिजली और पानी, दोनों वहीं मिल जाएँगे।",
              "Bijli aur paani, donon wahin mil jaayenge.",
              "Electricity and water are both available up there."),
        ),
        L(
            V("टंकी में कोई दरार नहीं है, सिर्फ़ सफ़ाई चाहिए।",
              "Tanki mein koi daraar nahin hai, sirf safaai chaahiye.",
              "There is no crack in the tank; only cleaning is needed."),
            V("न ढक्कन टूटा है, न कोई पाइप बदलना है।",
              "Na dhakkan toota hai, na koi pipe badalna hai.",
              "The lid is not broken, and no pipe needs changing."),
        ),
        OPT(
            V("{charge} में दवा भी शामिल रहेगी न?",
              "{charge} mein dawa bhi shaamil rahegi na?",
              "Will the disinfectant be included in {charge}?"),
            V("बाद में अलग से कुछ न लगे, यही पूछ {g_raha} हूँ।",
              "Baad mein alag se kuch na lage, yahi poochh {g_raha} hoon.",
              "I am only asking so nothing extra comes up later."),
        ),
        OPT(
            V("काम में कितना समय लगेगा, यह भी बता दीजिए।",
              "Kaam mein kitna samay lagega, yah bhi bata dijiye.",
              "Do tell me how long the work will take."),
            V("उतनी देर पानी बंद रखना पड़ेगा, घर में बताना होगा।",
              "Utni der paani band rakhna padega, ghar mein bataana hoga.",
              "The water will have to be off that long, and I must tell the household."),
        ),
        OPT(
            V("{company} के आदमी पहले भी {locality} में काम कर चुके हैं।",
              "{company} ke aadmi pehle bhi {locality} mein kaam kar chuke hain.",
              "The men from {company} have worked in {locality} before."),
            V("पड़ोसी ने ही आपका नाम बताया था।",
              "Padosi ne hi aapka naam bataaya tha.",
              "It was a neighbour who gave me your name."),
        ),
        L(
            V("अगर {d1} को न हो सके, तो {d2} का बता दीजिए।",
              "Agar {d1} ko na ho sake, to {d2} ka bata dijiye.",
              "If {d1} is not possible, tell me about {d2}."),
            V("अगर {charge} पर तय हो जाए, तो मैं {days} दिन पहले याद दिला {g_dunga}।",
              "Agar {charge} par tay ho jaaye, to main {days} din pehle yaad dila {g_dunga}.",
              "If it is settled at {charge}, I will remind you {days} days before."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} को आ पाएँगे या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} ko aa paayenge ya nahin.",
              "Please tell me on {phone} whether you can come on {d1}."),
            V("आदमी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending men, let me know on {phone}."),
        ),
    ])


def b_gardener(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        shop=S.pick(rng, E.SHOP),
        monthly=rupees(rng.choice([1200, 1800, 2500, 3500])),
        plants=small(rng.choice([12, 20, 35, 50])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7, 8]), rng.choice([0, 30]), "subah"),
        visits=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_gardener = Scenario(
    "gardener_visits", "A gardener who has stopped coming on the agreed days",
    ["times", "amounts", "numbers", "places", "negation", "condition"],
    b_gardener,
    [
        L(
            V("{greet}, {name} {g_bol}, माली आना बंद हो गया है।",
              "{greet}, {name} {g_bol}, maali aana band ho gaya hai.",
              "{greet}, this is {name}; the gardener has stopped coming."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {locality} में है।",
              "{greet}, main {name} {g_bol} {apartment} se, {locality} mein hai.",
              "{greet}, this is {name} from {apartment}, in {locality}."),
            V("{d1} से एक बार भी नहीं आया, पौधे सूख रहे हैं।",
              "{d1} se ek baar bhi nahin aaya, paudhe sookh rahe hain.",
              "He has not come once since {d1}, and the plants are drying."),
            V("{name} {g_bol}, महीने का {monthly} दे {g_chuka} हूँ।",
              "{name} {g_bol}, maheene ka {monthly} de {g_chuka} hoon.",
              "This is {name}; I have paid {monthly} for the month."),
        ),
        L(
            V("महीने में {visits} बार आना तय था, पर्ची {ref} पर है।",
              "Maheene mein {visits} baar aana tay tha, parchi {ref} par hai.",
              "It was settled he would come {visits} times a month; it is on slip {ref}."),
            V("महीने का {monthly} पहले ही दे {g_chuka} हूँ।",
              "Maheene ka {monthly} pehle hi de {g_chuka} hoon.",
              "I have already paid {monthly} for the month."),
        ),
        L(
            V("बालकनी में {plants} गमले हैं, सबको पानी चाहिए।",
              "Balcony mein {plants} gamle hain, sabko paani chaahiye.",
              "There are {plants} pots on the balcony, and all need watering."),
            V("{time} के आसपास आता था, अब कोई ख़बर नहीं।",
              "{time} ke aaspaas aata tha, ab koi khabar nahin.",
              "He used to come around {time}, and now there is no word."),
        ),
        OPT(
            V("कुछ पौधे {shop} से नए लाए थे, वे भी मुरझा रहे हैं।",
              "Kuch paudhe {shop} se naye laaye the, we bhi murjha rahe hain.",
              "Some plants were newly brought from {shop}, and they are wilting too."),
            V("गर्मी में दो दिन भी छूट जाए तो नुक़सान हो जाता है।",
              "Garmi mein do din bhi chhoot jaaye to nuksaan ho jaata hai.",
              "In this heat even two missed days do damage."),
        ),
        L(
            V("मैंने न कभी पैसा रोका, न कोई शिकायत की।",
              "Maine na kabhi paisa roka, na koi shikaayat ki.",
              "I have never withheld payment, nor complained."),
            V("{ref} पर जो तय था, वही माँग {g_raha} हूँ।",
              "{ref} par jo tay tha, wahi maang {g_raha} hoon.",
              "I am only asking for what was settled on {ref}."),
        ),
        OPT(
            V("अगर वे नहीं आ सकते, तो किसी और को भेज दीजिए।",
              "Agar we nahin aa sakte, to kisi aur ko bhej dijiye.",
              "If he cannot come, send somebody else."),
            V("मुझे किसी से कोई शिकायत नहीं है।",
              "Mujhe kisi se koi shikaayat nahin hai.",
              "I have no complaint against anybody."),
        ),
        OPT(
            V("{apartment} के गेट पर नाम दर्ज करवाना पड़ता है।",
              "{apartment} ke gate par naam darj karvaana padta hai.",
              "A name has to be registered at the gate of {apartment}."),
            V("जो आए, उसका नाम {phone} पर भेज दीजिए।",
              "Jo aaye, uska naam {phone} par bhej dijiye.",
              "Whoever comes, send me the name on {phone}."),
        ),
        OPT(
            V("खाद और मिट्टी मैं ख़ुद ले आ {g_jaunga}।",
              "Khaad aur mitti main khud le aa {g_jaunga}.",
              "I will bring the manure and soil myself."),
            V("बस काम समय पर हो जाए, इतना काफ़ी है।",
              "Bas kaam samay par ho jaaye, itna kaafi hai.",
              "The work just needs doing on time; that is enough."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं आया, तो मैं {monthly} देना बंद कर {g_dunga}।",
              "Agar {days} din mein koi nahin aaya, to main {monthly} dena band kar {g_dunga}.",
              "If nobody comes within {days} days, I will stop paying {monthly}."),
            V("अगर {d2} से नियमित आने लगे, तो कोई शिकायत नहीं रहेगी।",
              "Agar {d2} se niyamit aane lage, to koi shikaayat nahin rahegi.",
              "If he starts coming regularly from {d2}, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when somebody will come for {ref}."),
            V("भेजने से पहले {phone} पर समय बता दीजिए।",
              "Bhejne se pehle {phone} par samay bata dijiye.",
              "Before sending, tell me the time on {phone}."),
        ),
    ])


SCENARIOS = [sc_laundry, sc_maid, sc_tank, sc_gardener]
