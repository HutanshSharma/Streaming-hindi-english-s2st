# Getting about: school vans, office cabs, auto fares, goods autos, ambulances.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_schoolvan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), locality=S.pick(rng, E.LOCALITY),
        child=S.person(rng), driver=S.person(rng, "m"), reg=S.vehicle_reg(rng, st),
        monthly=rupees(rng.choice([1400, 1800, 2400, 3000])),
        hike=rupees(rng.choice([200, 400, 600])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        pickup=clock(rng.choice([6, 7]), rng.choice([0, 15, 30]), "subah"),
        drop=clock(rng.choice([1, 2, 3]), rng.choice([0, 30]), "dopahar"),
        late=small(rng.choice([20, 30, 45])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_schoolvan = Scenario(
    "school_van", "A school van running late and asking for more money",
    ["times", "amounts", "names", "digits", "negation", "condition"],
    b_schoolvan,
    [
        L(
            V("{greet}, {name} {g_bol}, स्कूल वैन को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, school van ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about the school van."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {child} की माँ हूँ।",
              "{greet}, main {name} {g_bol} {locality} se, {child} ki maan hoon.",
              "{greet}, this is {name} from {locality}; I am {child}'s parent."),
            V("वैन {reg} रोज़ {late} मिनट देर से आ रही है।",
              "Van {reg} roz {late} minute der se aa rahi hai.",
              "Van {reg} comes {late} minutes late every day."),
            V("{name} {g_bol}, {d1} से किराया भी बढ़ा दिया गया है।",
              "{name} {g_bol}, {d1} se kiraaya bhi badha diya gaya hai.",
              "This is {name}; the fare has also been raised from {d1}."),
        ),
        L(
            V("वैन का नंबर {reg} है और चालक {driver} हैं।",
              "Van ka number {reg} hai aur chaalak {driver} hain.",
              "The van number is {reg} and the driver is {driver}."),
            V("महीने का {monthly} देती हूँ, अब {hike} और माँगा जा रहा है।",
              "Maheene ka {monthly} deti hoon, ab {hike} aur maanga ja raha hai.",
              "I pay {monthly} a month, and now {hike} more is being asked."),
        ),
        L(
            V("{pickup} पर आना चाहिए, पर {late} मिनट बाद आती है।",
              "{pickup} par aana chaahiye, par {late} minute baad aati hai.",
              "It should come at {pickup}, but arrives {late} minutes later."),
            V("लौटते समय भी {drop} के बाद ही छोड़ती है।",
              "Lautte samay bhi {drop} ke baad hi chhodti hai.",
              "On the way back too, it drops only after {drop}."),
        ),
        OPT(
            V("{school} में देर से पहुँचने पर {child} को रोका जाता है।",
              "{school} mein der se pahunchne par {child} ko roka jaata hai.",
              "At {school}, {child} is held back for arriving late."),
            V("दो बार शिकायत भी दर्ज हो चुकी है।",
              "Do baar shikaayat bhi darj ho chuki hai.",
              "A complaint has been recorded twice as well."),
        ),
        L(
            V("मैंने न कभी किराया रोका, न कोई शिकायत की थी।",
              "Maine na kabhi kiraaya roka, na koi shikaayat ki thi.",
              "I have never withheld the fare, nor complained before."),
            V("{monthly} हर महीने पहली तारीख़ को दे देती हूँ।",
              "{monthly} har mahine pehli taareekh ko de deti hoon.",
              "I pay {monthly} on the first of every month."),
        ),
        OPT(
            V("{driver} से कहा भी, पर वे रास्ता लंबा बताते हैं।",
              "{driver} se kaha bhi, par we raasta lamba bataate hain.",
              "I spoke to {driver}, and he says the route is long."),
            V("पर रास्ता तो पहले भी यही था।",
              "Par raasta to pehle bhi yahi tha.",
              "But the route was the same before as well."),
        ),
        OPT(
            V("{locality} के और बच्चे भी इसी वैन में जाते हैं।",
              "{locality} ke aur bachche bhi isi van mein jaate hain.",
              "Other children from {locality} go in the same van."),
            V("सबके घरवाले यही कह रहे हैं।",
              "Sabke gharwaale yahi keh rahe hain.",
              "All their families are saying the same thing."),
        ),
        OPT(
            V("{hike} देने में आपत्ति नहीं, अगर समय ठीक हो जाए।",
              "{hike} dene mein aapatti nahin, agar samay theek ho jaaye.",
              "I have no objection to {hike}, if the timing is put right."),
            V("पर देर भी हो और पैसा भी बढ़े, यह ठीक नहीं।",
              "Par der bhi ho aur paisa bhi badhe, yah theek nahin.",
              "But late and dearer both together is not right."),
        ),
        L(
            V("अगर {days} दिन में समय ठीक नहीं हुआ, तो मैं वैन बदल {g_lunga}।",
              "Agar {days} din mein samay theek nahin hua, to main van badal {g_lunga}.",
              "If the timing is not fixed within {days} days, I will change the van."),
            V("अगर {pickup} पर आने लगे, तो मैं {hike} भी दे {g_dunga}।",
              "Agar {pickup} par aane lage, to main {hike} bhi de {g_dunga}.",
              "If it starts coming at {pickup}, I will pay {hike} as well."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कल से समय क्या रहेगा।",
              "Kripya {phone} par bata dijiye ki kal se samay kya rahega.",
              "Please tell me on {phone} what the timing will be from tomorrow."),
            V("{driver} से बात करके {phone} पर ख़बर कर दीजिए।",
              "{driver} se baat karke {phone} par khabar kar dijiye.",
              "Speak to {driver} and let me know on {phone}."),
        ),
    ])


def b_officecab(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), reg=S.vehicle_reg(rng, st),
        monthly=rupees(rng.choice([2800, 3600, 4800])),
        charge=rupees(rng.choice([180, 260, 350])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        shift=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "raat"),
        late=small(rng.choice([25, 40, 55])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_officecab = Scenario(
    "office_cab", "A night-shift office cab that stopped coming",
    ["times", "amounts", "organisations", "digits", "negation", "condition"],
    b_officecab,
    [
        L(
            V("{greet}, {name} {g_bol}, दफ़्तर की कैब को लेकर शिकायत है।",
              "{greet}, {name} {g_bol}, daftar ki cab ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about the office cab."),
            V("{greet}, मैं {name} {g_bol} {company} में काम {g_karta} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein kaam {g_karta} hoon.",
              "{greet}, this is {name}; I work at {company}."),
            V("{d1} से कैब {reg} आनी बंद हो गई है।",
              "{d1} se cab {reg} aani band ho gayi hai.",
              "Since {d1} the cab {reg} has stopped coming."),
            V("{name} {g_bol}, {shift} की शिफ़्ट है, लौटना मुश्किल हो गया है।",
              "{name} {g_bol}, {shift} ki shift hai, lautna mushkil ho gaya hai.",
              "This is {name}; my shift is at {shift}, and getting back has become difficult."),
        ),
        L(
            V("बुकिंग संख्या {ref} है और कैब {reg} लगी हुई थी।",
              "Booking sankhya {ref} hai aur cab {reg} lagi hui thi.",
              "The booking number is {ref} and cab {reg} was assigned."),
            V("महीने का {monthly} वेतन से ही कट जाता है।",
              "Maheene ka {monthly} vetan se hi kat jaata hai.",
              "{monthly} a month is deducted straight from my salary."),
        ),
        L(
            V("{shift} पर छूटने के बाद {late} मिनट खड़े रहना पड़ता है।",
              "{shift} par chhootne ke baad {late} minute khade rehna padta hai.",
              "After finishing at {shift}, I have to stand around for {late} minutes."),
            V("कई बार तो ऑटो से {charge} देकर घर जाना पड़ा।",
              "Kai baar to auto se {charge} dekar ghar jaana pada.",
              "Several times I have had to go home by auto, paying {charge}."),
        ),
        OPT(
            V("{locality} रास्ते में ही पड़ता है, कोई चक्कर नहीं है।",
              "{locality} raaste mein hi padta hai, koi chakkar nahin hai.",
              "{locality} is right on the route; it is no detour."),
            V("पहले कैब बिना कहे ही रुक जाती थी।",
              "Pehle cab bina kahe hi ruk jaati thi.",
              "Earlier the cab used to stop without being asked."),
        ),
        L(
            V("मैंने न कभी कैब छोड़ी, न बिना बताए छुट्टी ली।",
              "Maine na kabhi cab chhodi, na bina bataaye chhutti li.",
              "I have never skipped the cab, nor taken leave without informing."),
            V("{ref} पर हर दिन की एंट्री दर्ज है।",
              "{ref} par har din ki entry darj hai.",
              "Every day's entry is recorded on {ref}."),
        ),
        OPT(
            V("रात में {city} में अकेले लौटना सुरक्षित नहीं लगता।",
              "Raat mein {city} mein akele lautna surakshit nahin lagta.",
              "Coming back alone at night in {city} does not feel safe."),
            V("इसीलिए कैब की सुविधा ली थी।",
              "Isiliye cab ki suvidha li thi.",
              "That is exactly why I took the cab facility."),
        ),
        OPT(
            V("{charge} रोज़ का ख़र्च मेरे बस का नहीं है।",
              "{charge} roz ka kharch mere bas ka nahin hai.",
              "{charge} a day is beyond what I can afford."),
            V("महीने का {monthly} पहले ही कट रहा है।",
              "Maheene ka {monthly} pehle hi kat raha hai.",
              "{monthly} is already being deducted every month."),
        ),
        OPT(
            V("अगर दूसरी कैब लगानी हो, तो {phone} पर बता दीजिए।",
              "Agar doosri cab lagaani ho, to {phone} par bata dijiye.",
              "If another cab has to be assigned, tell me on {phone}."),
            V("{d2} से नई व्यवस्था हो जाए तो बेहतर रहेगा।",
              "{d2} se nayi vyavastha ho jaaye to behtar rahega.",
              "It would be better if a new arrangement starts from {d2}."),
        ),
        L(
            V("अगर {days} दिन में कैब नहीं लगी, तो मैं शिफ़्ट बदलवा {g_lunga}।",
              "Agar {days} din mein cab nahin lagi, to main shift badalva {g_lunga}.",
              "If no cab is assigned within {days} days, I will get my shift changed."),
            V("अगर {reg} दोबारा लग जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {reg} dobaara lag jaaye, to koi shikaayat nahin rahegi.",
              "If {reg} is put back on, I will have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("कैब तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Cab tay hote hi {phone} par khabar kar dijiye.",
              "As soon as a cab is assigned, let me know on {phone}."),
        ),
    ])


def b_goodsauto(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), appliance=S.pick(rng, E.APPLIANCE),
        reg=S.vehicle_reg(rng, st),
        quote=rupees(rng.choice([400, 600, 900, 1300])),
        asked=rupees(rng.choice([700, 1000, 1500, 2000])),
        trips=small(rng.choice([2, 3, 4])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_goodsauto = Scenario(
    "goods_auto", "A goods auto asking more than the quoted fare",
    ["amounts", "places", "numbers", "digits", "negation", "self-correction"],
    b_goodsauto,
    [
        L(
            V("{greet}, {name} {g_bol}, सामान ढोने के किराए की बात है।",
              "{greet}, {name} {g_bol}, saamaan dhone ke kiraaye ki baat hai.",
              "{greet}, this is {name}; this is about a fare for carrying goods."),
            V("{greet}, मैं {name} {g_bol} {locality} से, ऑटो {reg} बुक किया था।",
              "{greet}, main {name} {g_bol} {locality} se, auto {reg} book kiya tha.",
              "{greet}, this is {name} from {locality}; I booked auto {reg}."),
            V("{d1} को {quote} का भाव तय हुआ था।",
              "{d1} ko {quote} ka bhaav tay hua tha.",
              "On {d1} a fare of {quote} was settled."),
            V("{name} {g_bol}, पहुँचने पर {asked} माँगे जाने लगे।",
              "{name} {g_bol}, pahunchne par {asked} maange jaane lage.",
              "This is {name}; on arrival {asked} began to be demanded."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और {quote} तय हुआ था।",
              "Gaadi ka number {reg} hai aur {quote} tay hua tha.",
              "The vehicle number is {reg} and {quote} had been settled."),
            V("{shop} से {locality} तक का किराया था, और कुछ नहीं।",
              "{shop} se {locality} tak ka kiraaya tha, aur kuch nahin.",
              "It was the fare from {shop} to {locality}, nothing else."),
        ),
        L(
            V("सामान में सिर्फ़ एक {appliance} और कुछ डिब्बे थे।",
              "Saamaan mein sirf ek {appliance} aur kuch dibbe the.",
              "The goods were only one {appliance} and a few cartons."),
            V("{asked} माँगे, नहीं, सॉरी, उससे भी कुछ ज़्यादा माँगे गए।",
              "{asked} maange, nahin, sorry, usse bhi kuch zyaada maange gaye.",
              "{asked} was demanded — no, sorry, somewhat more than that."),
        ),
        OPT(
            V("{trips} चक्कर की बात कभी नहीं हुई थी।",
              "{trips} chakkar ki baat kabhi nahin hui thi.",
              "There was never any talk of {trips} trips."),
            V("एक ही बार में सब सामान आ गया था।",
              "Ek hi baar mein sab saamaan aa gaya tha.",
              "All the goods came in a single trip."),
        ),
        L(
            V("मैंने न सामान बढ़ाया, न रास्ता बदला।",
              "Maine na saamaan badhaaya, na raasta badla.",
              "I did not add to the goods, nor change the route."),
            V("{time} पर गाड़ी आई और सीधे {locality} पहुँची।",
              "{time} par gaadi aayi aur seedhe {locality} pahunchi.",
              "The vehicle came at {time} and went straight to {locality}."),
        ),
        OPT(
            V("चढ़ाने-उतारने में हमारे अपने आदमी लगे थे।",
              "Chadhaane-utaarne mein hamaare apne aadmi lage the.",
              "Our own men did the loading and unloading."),
            V("चालक ने सिर्फ़ गाड़ी चलाई, और कुछ नहीं किया।",
              "Chaalak ne sirf gaadi chalaai, aur kuch nahin kiya.",
              "The driver only drove; he did nothing else."),
        ),
        OPT(
            V("{city} में इतनी दूरी का किराया {quote} ही बनता है।",
              "{city} mein itni doori ka kiraaya {quote} hi banta hai.",
              "In {city}, the fare for that distance works out to {quote}."),
            V("बाक़ी लोगों से पूछ {g_chuka} हूँ, सबने यही बताया।",
              "Baaki logon se poochh {g_chuka} hoon, sabne yahi bataaya.",
              "I have asked others, and everyone said the same."),
        ),
        OPT(
            V("{quote} मैं ख़ुशी से दे {g_dunga}, वही तय था।",
              "{quote} main khushi se de {g_dunga}, wahi tay tha.",
              "I will gladly pay {quote}; that was what was settled."),
            V("पर {asked} देने का कोई कारण नहीं बनता।",
              "Par {asked} dene ka koi kaaran nahin banta.",
              "But there is no reason to pay {asked}."),
        ),
        L(
            V("अगर {days} दिन में बात नहीं बनी, तो मैं शिकायत दर्ज करवा {g_dunga}।",
              "Agar {days} din mein baat nahin bani, to main shikaayat darj karva {g_dunga}.",
              "If this is not settled within {days} days, I will register a complaint."),
            V("अगर {quote} पर मान जाएँ, तो मैं आज ही दे {g_dunga}।",
              "Agar {quote} par maan jaayen, to main aaj hi de {g_dunga}.",
              "If they agree to {quote}, I will pay today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {reg} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {reg} par kya tay hua.",
              "Please tell me on {phone} what has been settled on {reg}."),
            V("बात हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Baat ho jaaye to {phone} par khabar kar dijiye.",
              "Once it is settled, let me know on {phone}."),
        ),
    ])


def b_ambulance2(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), village=S.pick(rng, E.VILLAGE),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_M),
        reg=S.vehicle_reg(rng, st),
        charge=rupees(rng.choice([1800, 2600, 3800, 5200])),
        km=small(rng.choice([18, 26, 40, 55])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([11, 12, 1]), rng.choice([0, 30]), "raat"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_ambulance2 = Scenario(
    "ambulance_hire", "Booking an ambulance to move a patient between towns",
    ["places", "times", "amounts", "numbers", "negation", "condition"],
    b_ambulance2,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, एक एंबुलेंस चाहिए।",
              "{greet}, {name} {g_bol} {village} se, ek ambulance chaahiye.",
              "{greet}, this is {name} from {village}; I need an ambulance."),
            V("{greet}, मैं {name} {g_bol}, मरीज़ को {city} ले जाना है।",
              "{greet}, main {name} {g_bol}, mareez ko {city} le jaana hai.",
              "{greet}, this is {name}; a patient has to be taken to {city}."),
            V("{d1} को {time} तक गाड़ी चाहिए, देर नहीं हो सकती।",
              "{d1} ko {time} tak gaadi chaahiye, der nahin ho sakti.",
              "A vehicle is needed by {time} on {d1}; there can be no delay."),
            V("{name} {g_bol}, मेरे {relation} की हालत ठीक नहीं है।",
              "{name} {g_bol}, mere {relation} ki haalat theek nahin hai.",
              "This is {name}; my {relation} is in a bad way."),
        ),
        L(
            V("{village} से {hospital} तक क़रीब {km} किलोमीटर है।",
              "{village} se {hospital} tak kareeb {km} kilometre hai.",
              "It is about {km} kilometres from {village} to {hospital}."),
            V("{charge} का भाव सुना है, यही रहेगा न?",
              "{charge} ka bhaav suna hai, yahi rahega na?",
              "I hear the charge is {charge}; will that hold?"),
        ),
        L(
            V("मरीज़ को लिटाकर ले जाना है, बैठ नहीं {g_sakta}।",
              "Mareez ko litaakar le jaana hai, baith nahin {g_sakta}.",
              "The patient has to go lying down; he cannot sit."),
            V("ऑक्सीजन की भी ज़रूरत पड़ सकती है, वह साथ होनी चाहिए।",
              "Oxygen ki bhi zaroorat pad sakti hai, wah saath honi chaahiye.",
              "Oxygen may also be needed, and should be on board."),
        ),
        OPT(
            V("{hospital} में {d2} को भर्ती करवाना तय हो चुका है।",
              "{hospital} mein {d2} ko bharti karvaana tay ho chuka hai.",
              "Admission at {hospital} on {d2} has already been arranged."),
            V("वहाँ के डॉक्टर ने समय दे दिया है।",
              "Wahaan ke doctor ne samay de diya hai.",
              "The doctor there has given a time."),
        ),
        L(
            V("साथ में दो लोग जाएँगे, उससे ज़्यादा नहीं।",
              "Saath mein do log jaayenge, usse zyaada nahin.",
              "Two people will travel along, no more."),
            V("न रास्ते में कहीं रुकना है, न कोई और काम है।",
              "Na raaste mein kahin rukna hai, na koi aur kaam hai.",
              "There is no stopping on the way, and no other errand."),
        ),
        OPT(
            V("गाड़ी {reg} ही आएगी या कोई और भेजेंगे?",
              "Gaadi {reg} hi aayegi ya koi aur bhejenge?",
              "Will vehicle {reg} come, or will you send another?"),
            V("चालक का नंबर भी {phone} पर भेज दीजिए।",
              "Chaalak ka number bhi {phone} par bhej dijiye.",
              "Please send the driver's number to {phone} as well."),
        ),
        OPT(
            V("{village} तक का रास्ता कच्चा है, बड़ी गाड़ी मुश्किल से आती है।",
              "{village} tak ka raasta kachcha hai, badi gaadi mushkil se aati hai.",
              "The road to {village} is unmetalled; a large vehicle struggles."),
            V("गाँव के बाहर तक आ जाइए, हम वहीं पहुँचा देंगे।",
              "Gaanv ke baahar tak aa jaaiye, hum wahin pahuncha denge.",
              "Come as far as the edge of the village and we will bring him there."),
        ),
        OPT(
            V("{charge} में वापसी भी शामिल है या अलग लगेगा?",
              "{charge} mein waapsi bhi shaamil hai ya alag lagega?",
              "Does {charge} include the return, or is that separate?"),
            V("हमें सिर्फ़ जाना है, लौटना नहीं है।",
              "Hamein sirf jaana hai, lautna nahin hai.",
              "We only need the outward journey, not the return."),
        ),
        L(
            V("अगर {time} तक गाड़ी नहीं आई, तो {d2} का समय निकल जाएगा।",
              "Agar {time} tak gaadi nahin aayi, to {d2} ka samay nikal jaayega.",
              "If the vehicle does not come by {time}, the slot on {d2} will be lost."),
            V("अगर {charge} पर तय हो जाए, तो मैं अभी हाँ कर {g_dunga}।",
              "Agar {charge} par tay ho jaaye, to main abhi haan kar {g_dunga}.",
              "If it is settled at {charge}, I will say yes right now."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि गाड़ी कब चलेगी।",
              "Kripya {phone} par bata dijiye ki gaadi kab chalegi.",
              "Please tell me on {phone} when the vehicle will start."),
            V("बुकिंग {ref} पक्की होते ही {phone} पर ख़बर कर दीजिए।",
              "Booking {ref} pakki hote hi {phone} par khabar kar dijiye.",
              "As soon as booking {ref} is confirmed, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_schoolvan, sc_officecab, sc_goodsauto, sc_ambulance2]
