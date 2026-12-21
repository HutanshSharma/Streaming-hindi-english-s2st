# Telecom, fourth set: cable TV, newspaper delivery, modem returns, SIM blocks.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_cable(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY),
        monthly=rupees(rng.choice([300, 450, 650, 900])),
        hike=rupees(rng.choice([100, 150, 250])),
        channels=small(rng.choice([80, 120, 180])),
        lost=small(rng.choice([8, 15, 25])),
        acct=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])),
        months=small(rng.randrange(6, 40)), **g)


sc_cable = Scenario(
    "cable_package", "A cable package losing channels while the price rises",
    ["organisations", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_cable,
    [
        L(
            V("{greet}, {name} {g_bol}, केबल के पैकेज में गड़बड़ है।",
              "{greet}, {name} {g_bol}, cable ke package mein gadbad hai.",
              "{greet}, this is {name}; there is a problem with a cable package."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, खाता {acct} है।",
              "{greet}, main {name} {g_bol} {apartment} se, khaata {acct} hai.",
              "{greet}, this is {name} from {apartment}; the account is {acct}."),
            V("{d1} से {lost} चैनल बंद हो गए हैं।",
              "{d1} se {lost} channel band ho gaye hain.",
              "Since {d1}, {lost} channels have stopped."),
            V("{name} {g_bol}, ऊपर से {hike} और माँगा जा रहा है।",
              "{name} {g_bol}, oopar se {hike} aur maanga ja raha hai.",
              "This is {name}; and on top of that {hike} more is being demanded."),
        ),
        L(
            V("खाता संख्या {acct} है और महीने का {monthly} {g_deta} हूँ।",
              "Khaata sankhya {acct} hai aur maheene ka {monthly} {g_deta} hoon.",
              "The account number is {acct} and I pay {monthly} a month."),
            V("पैकेज में {channels} चैनल होने चाहिए थे।",
              "Package mein {channels} channel hone chaahiye the.",
              "The package was to have {channels} channels."),
        ),
        L(
            V("अब {lost} चैनल गायब हैं, बताया भी नहीं गया।",
              "Ab {lost} channel gaayab hain, bataaya bhi nahin gaya.",
              "Now {lost} channels are missing, and I was not even told."),
            V("{lost} गए, नहीं, सॉरी, उससे भी कुछ ज़्यादा बंद हुए हैं।",
              "{lost} gaye, nahin, sorry, usse bhi kuch zyaada band hue hain.",
              "{lost} went — no, sorry, somewhat more than that have stopped."),
        ),
        OPT(
            V("घर में बच्चे और बुज़ुर्ग, दोनों देखते हैं।",
              "Ghar mein bachche aur buzurg, donon dekhte hain.",
              "Both the children and the elderly at home watch it."),
            V("जो चैनल बंद हुए, वही सबसे ज़्यादा देखे जाते थे।",
              "Jo channel band hue, wahi sabse zyaada dekhe jaate the.",
              "The channels that stopped were the most watched."),
        ),
        L(
            V("मैंने न कभी भुगतान रोका, न कोई शिकायत की।",
              "Maine na kabhi bhugtaan roka, na koi shikaayat ki.",
              "I have never withheld payment, nor complained."),
            V("{months} महीने से हर महीने समय पर {g_deta} आ {g_raha} हूँ।",
              "{months} mahine se har mahine samay par {g_deta} aa {g_raha} hoon.",
              "For {months} months I have paid on time every month."),
        ),
        OPT(
            V("{locality} में बाक़ी लोगों के भी यही चैनल बंद हुए हैं।",
              "{locality} mein baaki logon ke bhi yahi channel band hue hain.",
              "The same channels have stopped for others in {locality} too."),
            V("सबने मिलकर पूछा, कोई सीधा जवाब नहीं मिला।",
              "Sabne milkar poochha, koi seedha jawaab nahin mila.",
              "We asked together and got no straight answer."),
        ),
        OPT(
            V("अगर चैनल महँगे हो गए हैं, तो पहले बताना चाहिए था।",
              "Agar channel mehnge ho gaye hain, to pehle bataana chaahiye tha.",
              "If the channels have become dearer, I should have been told first."),
            V("तब मैं पैकेज ही बदल {g_leta}।",
              "Tab main package hi badal {g_leta}.",
              "Then I would have changed the package."),
        ),
        OPT(
            V("{hike} देने को तैयार हूँ, अगर {channels} पूरे मिलें।",
              "{hike} dene ko taiyaar hoon, agar {channels} poore milen.",
              "I am willing to pay {hike} if all {channels} come."),
            V("कम चैनल और ज़्यादा पैसा, यह ठीक नहीं।",
              "Kam channel aur zyaada paisa, yah theek nahin.",
              "Fewer channels and more money is not right."),
        ),
        L(
            V("अगर {days} दिन में चैनल वापस नहीं आए, तो मैं कनेक्शन कटवा {g_dunga}।",
              "Agar {days} din mein channel waapas nahin aaye, to main connection katva {g_dunga}.",
              "If the channels do not come back within {days} days, I will have the connection cut."),
            V("अगर {monthly} पर ही सब मिल जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {monthly} par hi sab mil jaaye, to koi shikaayat nahin rahegi.",
              "If everything comes at {monthly}, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {acct} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done on {acct}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_newspaper(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY),
        monthly=rupees(rng.choice([280, 380, 520])),
        short=rupees(rng.choice([60, 100, 160])),
        missed=small(rng.choice([5, 8, 12])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_newspaper = Scenario(
    "newspaper_delivery", "A newspaper bill charging for days it never came",
    ["amounts", "numbers", "times", "digits", "negation", "condition"],
    b_newspaper,
    [
        L(
            V("{greet}, {name} {g_bol}, अख़बार के हिसाब में गड़बड़ है।",
              "{greet}, {name} {g_bol}, akhbaar ke hisaab mein gadbad hai.",
              "{greet}, this is {name}; there is an error in the newspaper account."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, खाता {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, khaata {ref} hai.",
              "{greet}, this is {name} from {apartment}; the account is {ref}."),
            V("इस महीने {missed} दिन अख़बार आया ही नहीं।",
              "Is maheene {missed} din akhbaar aaya hi nahin.",
              "This month the paper did not come at all on {missed} days."),
            V("{name} {g_bol}, फिर भी पूरे महीने का {monthly} जोड़ा गया है।",
              "{name} {g_bol}, phir bhi poore maheene ka {monthly} joda gaya hai.",
              "This is {name}; and still the full month's {monthly} has been charged."),
        ),
        L(
            V("खाता {ref} है और महीने का {monthly} बनता है।",
              "Khaata {ref} hai aur maheene ka {monthly} banta hai.",
              "The account is {ref} and the month comes to {monthly}."),
            V("{missed} दिन का हिसाब लगाएँ, तो क़रीब {short} कम होना चाहिए।",
              "{missed} din ka hisaab lagaayen, to kareeb {short} kam hona chaahiye.",
              "Counting {missed} days, about {short} should come off."),
        ),
        L(
            V("अख़बार {time} तक आ जाना चाहिए, कई दिन दोपहर में आया।",
              "Akhbaar {time} tak aa jaana chaahiye, kai din dopahar mein aaya.",
              "The paper should come by {time}, and on several days it came at noon."),
            V("तब तक पढ़ने का कोई मतलब नहीं रह जाता।",
              "Tab tak padhne ka koi matlab nahin reh jaata.",
              "By then there is no point in reading it."),
        ),
        OPT(
            V("{d1} से {d2} तक मैं घर पर ही था।",
              "{d1} se {d2} tak main ghar par hi tha.",
              "From {d1} to {d2} I was at home."),
            V("गेट पर रजिस्टर में भी उन दिनों की एंट्री नहीं है।",
              "Gate par register mein bhi un dinon ki entry nahin hai.",
              "The register at the gate has no entry for those days either."),
        ),
        L(
            V("मैंने न कभी पैसा रोका, न कभी देर से दिया।",
              "Maine na kabhi paisa roka, na kabhi der se diya.",
              "I have never withheld money, nor paid late."),
            V("{ref} पर पिछले महीनों का हिसाब साफ़ रहा है।",
              "{ref} par pichhle maheenon ka hisaab saaf raha hai.",
              "The account on {ref} has been clear in past months."),
        ),
        OPT(
            V("{locality} में और लोगों का भी यही कहना है।",
              "{locality} mein aur logon ka bhi yahi kehna hai.",
              "Others in {locality} say the same thing."),
            V("{shop} से बात की तो कहा गया कि लड़का बदल गया है।",
              "{shop} se baat ki to kaha gaya ki ladka badal gaya hai.",
              "When I spoke to {shop}, I was told the delivery boy has changed."),
        ),
        OPT(
            V("नया लड़का रास्ता नहीं जानता, यही लगता है।",
              "Naya ladka raasta nahin jaanta, yahi lagta hai.",
              "It seems the new boy does not know the route."),
            V("एक बार साथ भेज दीजिए, मैं पता दिखा {g_dunga}।",
              "Ek baar saath bhej dijiye, main pata dikha {g_dunga}.",
              "Send him along once and I will show him the address."),
        ),
        OPT(
            V("{monthly} देने में कोई आपत्ति नहीं, बस हिसाब सही हो।",
              "{monthly} dene mein koi aapatti nahin, bas hisaab sahi ho.",
              "I have no objection to paying {monthly}, so long as the account is right."),
            V("अगली बार से रजिस्टर में दस्तख़त करवा लीजिए।",
              "Agli baar se register mein dastakhat karva lijiye.",
              "From next time, have a signature taken in the register."),
        ),
        L(
            V("अगर {days} दिन में हिसाब ठीक नहीं हुआ, तो मैं अख़बार बंद करवा {g_dunga}।",
              "Agar {days} din mein hisaab theek nahin hua, to main akhbaar band karva {g_dunga}.",
              "If the account is not corrected within {days} days, I will have the paper stopped."),
            V("अगर {short} कम कर दिया जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {short} kam kar diya jaaye, to baat yahin khatm ho jaayegi.",
              "If {short} is taken off, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {ref}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


def b_modem(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), apartment=S.pick(rng, E.APARTMENT),
        city=S.pick(rng, E.CITY),
        deposit=rupees(rng.choice([1000, 1500, 2500])),
        final=rupees(rng.choice([400, 700, 1200])),
        acct=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_modem = Scenario(
    "modem_deposit", "A router deposit not refunded after the connection closed",
    ["organisations", "amounts", "digits", "numbers", "negation", "condition"],
    b_modem,
    [
        L(
            V("{greet}, {name} {g_bol}, राउटर की जमानत वापस नहीं मिली।",
              "{greet}, {name} {g_bol}, router ki zamaanat waapas nahin mili.",
              "{greet}, this is {name}; the router deposit has not been refunded."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, खाता {acct} था।",
              "{greet}, main {name} {g_bol} {apartment} se, khaata {acct} tha.",
              "{greet}, this is {name} from {apartment}; the account was {acct}."),
            V("{d1} को कनेक्शन बंद करवा {g_chuka} हूँ, राउटर भी लौटा दिया।",
              "{d1} ko connection band karva {g_chuka} hoon, router bhi lauta diya.",
              "I had the connection closed on {d1} and returned the router too."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, {deposit} नहीं आया।",
              "{name} {g_bol}, {weeks} hafte ho gaye, {deposit} nahin aaya.",
              "This is {name}; {weeks} weeks have passed and {deposit} has not come."),
        ),
        L(
            V("खाता संख्या {acct} थी और जमानत {deposit} की थी।",
              "Khaata sankhya {acct} thi aur zamaanat {deposit} ki thi.",
              "The account number was {acct} and the deposit was {deposit}."),
            V("राउटर लौटाने की रसीद {ref} मेरे पास है।",
              "Router lautaane ki raseed {ref} mere paas hai.",
              "I have the receipt {ref} for returning the router."),
        ),
        L(
            V("आख़िरी बिल {final} का था, वह भी भर {g_chuka} हूँ।",
              "Aakhiri bill {final} ka tha, wah bhi bhar {g_chuka} hoon.",
              "The final bill was {final}, and I have paid that too."),
            V("अब कुछ भी बाक़ी नहीं है, यह उन्होंने भी माना था।",
              "Ab kuch bhi baaki nahin hai, yah unhone bhi maana tha.",
              "Nothing is outstanding now, and they admitted that themselves."),
        ),
        OPT(
            V("{city} में दूसरी जगह शिफ़्ट हो गया था।",
              "{city} mein doosri jagah shift ho gaya tha.",
              "I had shifted to another place in {city}."),
            V("इसीलिए कनेक्शन बंद करवाना पड़ा था।",
              "Isiliye connection band karvaana pada tha.",
              "That is why the connection had to be closed."),
        ),
        L(
            V("राउटर में कोई टूट-फूट नहीं थी, डिब्बे समेत लौटाया था।",
              "Router mein koi toot-phoot nahin thi, dibbe samet lautaaya tha.",
              "There was no damage to the router; it was returned with the box."),
            V("न कोई तार कम था, न कोई पुर्ज़ा।",
              "Na koi taar kam tha, na koi purza.",
              "No cable was missing, and no part."),
        ),
        OPT(
            V("{telecom} के ऐप पर स्थिति अब भी लंबित दिखती है।",
              "{telecom} ke app par sthiti ab bhi lambit dikhti hai.",
              "On the {telecom} app the status still shows as pending."),
            V("कॉल सेंटर पर हर बार नई शिकायत संख्या मिलती है।",
              "Call centre par har baar nayi shikaayat sankhya milti hai.",
              "At the call centre I get a new complaint number every time."),
        ),
        OPT(
            V("{deposit} बड़ी रक़म नहीं है, पर मेरी है।",
              "{deposit} badi rakam nahin hai, par meri hai.",
              "{deposit} is not a large sum, but it is mine."),
            V("लौटाने में इतनी देर नहीं होनी चाहिए।",
              "Lautaane mein itni der nahin honi chaahiye.",
              "Returning it should not take this long."),
        ),
        OPT(
            V("अगर खाते का विवरण चाहिए, तो {phone} पर बता दीजिए।",
              "Agar khaate ka vivaran chaahiye, to {phone} par bata dijiye.",
              "If account details are needed, tell me on {phone}."),
            V("{ref} की कॉपी भी भेज {g_sakta}।",
              "{ref} ki copy bhi bhej {g_sakta}.",
              "I can send a copy of {ref} as well."),
        ),
        L(
            V("अगर {days} दिन में {deposit} नहीं आया, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein {deposit} nahin aaya, to main shikaayat kar {g_dunga}.",
              "If {deposit} does not come within {days} days, I will complain."),
            V("अगर {d2} तक लौट जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {d2} tak laut jaaye, to baat yahin khatm ho jaayegi.",
              "If it comes back by {d2}, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened on {ref}."),
            V("पैसा भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa bhejte hi {phone} par khabar kar dijiye.",
              "As soon as the money is sent, let me know on {phone}."),
        ),
    ])


def b_simblock(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), bank=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        mobile=S.phone(rng, st), phone=S.phone(rng, st),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2,
        years=small(rng.randrange(3, 16)),
        days=small(rng.choice([2, 3, 5])), **g)


sc_simblock = Scenario(
    "sim_blocked2", "A number barred without notice over a verification",
    ["organisations", "places", "numbers", "digits", "negation", "condition"],
    b_simblock,
    [
        L(
            V("{greet}, {name} {g_bol}, मेरा नंबर बंद कर दिया गया है।",
              "{greet}, {name} {g_bol}, mera number band kar diya gaya hai.",
              "{greet}, this is {name}; my number has been barred."),
            V("{greet}, मैं {name} {g_bol} {locality} से, नंबर {mobile} है।",
              "{greet}, main {name} {g_bol} {locality} se, number {mobile} hai.",
              "{greet}, this is {name} from {locality}; the number is {mobile}."),
            V("{d1} से न कॉल जा रही है, न आ रही है।",
              "{d1} se na call ja rahi hai, na aa rahi hai.",
              "Since {d1} no call goes out or comes in."),
            V("{name} {g_bol}, {years} साल से यही नंबर चला {g_raha} हूँ।",
              "{name} {g_bol}, {years} saal se yahi number chala {g_raha} hoon.",
              "This is {name}; I have used this number for {years} years."),
        ),
        L(
            V("नंबर {mobile} है और {years} साल से मेरे नाम पर है।",
              "Number {mobile} hai aur {years} saal se mere naam par hai.",
              "The number is {mobile} and has been in my name for {years} years."),
            V("कोई सूचना नहीं आई, अचानक बंद हो गया।",
              "Koi soochna nahin aayi, achaanak band ho gaya.",
              "No intimation came; it stopped suddenly."),
        ),
        L(
            V("{bank} के सारे संदेश इसी नंबर पर आते थे।",
              "{bank} ke saare sandesh isi number par aate the.",
              "All the messages from {bank} used to come to this number."),
            V("अब ओटीपी न आने से कोई काम नहीं हो पा रहा।",
              "Ab OTP na aane se koi kaam nahin ho pa raha.",
              "Now with no OTP coming, nothing can be done."),
        ),
        OPT(
            V("कहा जा रहा है कि काग़ज़ दोबारा देने होंगे।",
              "Kaha ja raha hai ki kaagaz dobaara dene honge.",
              "I am told the papers have to be given again."),
            V("पर पहले भी सब जमा कर चुका था।",
              "Par pehle bhi sab jama kar chuka tha.",
              "But I had submitted everything before as well."),
        ),
        L(
            V("{mobile} पर न कोई बकाया है, न कोई शिकायत दर्ज है।",
              "{mobile} par na koi bakaaya hai, na koi shikaayat darj hai.",
              "There is nothing outstanding on {mobile}, and no complaint recorded."),
            V("न मैंने नंबर किसी और को दिया, न कोई ग़लत इस्तेमाल किया।",
              "Na maine number kisi aur ko diya, na koi galat istemaal kiya.",
              "I did not give the number to anybody, nor misuse it."),
        ),
        OPT(
            V("{city} के केंद्र पर जाकर काग़ज़ दिखा {g_chuka} हूँ।",
              "{city} ke kendra par jaakar kaagaz dikha {g_chuka} hoon.",
              "I went to the centre in {city} and showed the papers."),
            V("वहाँ से कहा गया कि दो दिन में चालू हो जाएगा।",
              "Wahaan se kaha gaya ki do din mein chaalu ho jaayega.",
              "There I was told it would be restored in two days."),
        ),
        OPT(
            V("{d2} तक भी कुछ नहीं हुआ, वही हाल है।",
              "{d2} tak bhi kuch nahin hua, wahi haal hai.",
              "By {d2} nothing had happened; it is the same."),
            V("इस बीच कई ज़रूरी कॉल छूट गई हैं।",
              "Is beech kai zaroori call chhoot gayi hain.",
              "Several important calls have been missed in the meantime."),
        ),
        OPT(
            V("अगर कोई काग़ज़ चाहिए, तो {phone} पर बता दीजिए।",
              "Agar koi kaagaz chaahiye, to {phone} par bata dijiye.",
              "If any paper is needed, tell me on {phone}."),
            V("यह मेरे घर का दूसरा नंबर है, इसी पर कॉल कीजिए।",
              "Yah mere ghar ka doosra number hai, isi par call kijiye.",
              "This is the other number at my house; call on it."),
        ),
        L(
            V("अगर {days} दिन में नंबर चालू नहीं हुआ, तो मैं पोर्ट करवा {g_lunga}।",
              "Agar {days} din mein number chaalu nahin hua, to main port karva {g_lunga}.",
              "If the number is not restored within {days} days, I will port it."),
            V("अगर आज ही चालू हो जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar aaj hi chaalu ho jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If it is restored today, I will have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("नंबर चालू होते ही {phone} पर ख़बर कर दीजिए।",
              "Number chaalu hote hi {phone} par khabar kar dijiye.",
              "As soon as the number is restored, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_cable, sc_newspaper, sc_modem, sc_simblock]
