# Utilities, third set: smart meters, load changes, name transfers, piped gas.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_smartmeter(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY),
        usual=rupees(rng.choice([900, 1400, 1900])),
        bill=rupees(rng.choice([4200, 6800, 9500])),
        units=small(rng.choice([180, 260, 380, 520])),
        meter=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 18)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_smartmeter = Scenario(
    "smart_meter", "A new smart meter showing impossible consumption",
    ["amounts", "numbers", "places", "digits", "negation", "self-correction"],
    b_smartmeter,
    [
        L(
            V("{greet}, {name} {g_bol}, नए मीटर का बिल बहुत ज़्यादा आया है।",
              "{greet}, {name} {g_bol}, naye meter ka bill bahut zyaada aaya hai.",
              "{greet}, this is {name}; the bill from the new meter is far too high."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, मीटर {meter} है।",
              "{greet}, main {name} {g_bol} {apartment} se, meter {meter} hai.",
              "{greet}, this is {name} from {apartment}; the meter is {meter}."),
            V("{d1} को नया मीटर लगा था, उसके बाद से यही हाल है।",
              "{d1} ko naya meter laga tha, uske baad se yahi haal hai.",
              "The new meter was fitted on {d1}, and it has been like this since."),
            V("{name} {g_bol}, इस बार {bill} का बिल आया है।",
              "{name} {g_bol}, is baar {bill} ka bill aaya hai.",
              "This is {name}; this time a bill of {bill} has come."),
        ),
        L(
            V("मीटर संख्या {meter} है और बिल {bill} का बना है।",
              "Meter sankhya {meter} hai aur bill {bill} ka bana hai.",
              "The meter number is {meter} and the bill is {bill}."),
            V("{months} महीने से हर महीने {usual} के आसपास आता था।",
              "{months} mahine se har mahine {usual} ke aaspaas aata tha.",
              "For {months} months it used to come around {usual}."),
        ),
        L(
            V("इस बार {units} यूनिट दिखाई गई हैं, जो हो ही नहीं सकतीं।",
              "Is baar {units} unit dikhaayi gayi hain, jo ho hi nahin saktin.",
              "This time {units} units are shown, which simply cannot be."),
            V("{usual} आता था, नहीं, सॉरी, उससे भी कम आता था।",
              "{usual} aata tha, nahin, sorry, usse bhi kam aata tha.",
              "It used to be {usual} — no, sorry, it used to be even less."),
        ),
        OPT(
            V("घर में न एसी है, न कोई बड़ा उपकरण चलता है।",
              "Ghar mein na AC hai, na koi bada upkaran chalta hai.",
              "There is no air conditioner at home, and no large appliance runs."),
            V("{months} महीने में कुछ भी नया नहीं जोड़ा था।",
              "{months} mahine mein kuch bhi naya nahin joda tha.",
              "Nothing new was added in those {months} months."),
        ),
        L(
            V("मैंने न मीटर से छेड़छाड़ की, न कोई तार जोड़ा।",
              "Maine na meter se chhedchhaad ki, na koi taar joda.",
              "I did not tamper with the meter, nor join any wire."),
            V("{meter} सीलबंद है, कोई भी आकर देख {g_sakta} है।",
              "{meter} seelband hai, koi bhi aakar dekh {g_sakta} hai.",
              "{meter} is sealed; anybody may come and look."),
        ),
        OPT(
            V("{locality} में और लोगों के बिल भी बढ़े हुए आए हैं।",
              "{locality} mein aur logon ke bill bhi badhe hue aaye hain.",
              "Other people's bills in {locality} have come inflated as well."),
            V("सबने मिलकर {d2} को शिकायत भी दी थी।",
              "Sabne milkar {d2} ko shikaayat bhi di thi.",
              "We all gave a complaint together on {d2}."),
        ),
        OPT(
            V("मीटर की जाँच करवा लीजिए, मुझे कोई आपत्ति नहीं।",
              "Meter ki jaanch karva lijiye, mujhe koi aapatti nahin.",
              "Have the meter tested; I have no objection."),
            V("अगर जाँच में सही निकला, तो मैं पूरा बिल भर {g_dunga}।",
              "Agar jaanch mein sahi nikla, to main poora bill bhar {g_dunga}.",
              "If it comes out correct, I will pay the whole bill."),
        ),
        OPT(
            V("{bill} एक साथ भरना मेरे बस का नहीं है।",
              "{bill} ek saath bharna mere bas ka nahin hai.",
              "Paying {bill} in one go is beyond me."),
            V("अगर किस्तों में हो सके, तो वह भी बता दीजिए।",
              "Agar kiston mein ho sake, to wah bhi bata dijiye.",
              "If it can be paid in instalments, do tell me that too."),
        ),
        L(
            V("अगर {days} दिन में जाँच नहीं हुई, तो मैं ऊपर शिकायत कर {g_dunga}।",
              "Agar {days} din mein jaanch nahin hui, to main oopar shikaayat kar {g_dunga}.",
              "If it is not tested within {days} days, I will complain higher up."),
            V("अगर बिल {usual} के आसपास बन जाए, तो मैं उसी दिन भर {g_dunga}।",
              "Agar bill {usual} ke aaspaas ban jaaye, to main usi din bhar {g_dunga}.",
              "If the bill comes to around {usual}, I will pay it that very day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("जाँच का समय तय हो तो {phone} पर बता दीजिए।",
              "Jaanch ka samay tay ho to {phone} par bata dijiye.",
              "If a time for testing is fixed, tell me on {phone}."),
        ),
    ])


def b_load(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), appliance=S.pick(rng, E.APPLIANCE),
        fee=rupees(rng.choice([2500, 4000, 6500, 9000])),
        old_kw=small(rng.choice([2, 3, 4])),
        new_kw=small(rng.choice([6, 8, 10])),
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_load = Scenario(
    "load_enhancement", "Asking for more sanctioned load for a shop",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_load,
    [
        L(
            V("{greet}, {name} {g_bol}, बिजली का भार बढ़वाना है।",
              "{greet}, {name} {g_bol}, bijli ka bhaar badhvaana hai.",
              "{greet}, this is {name}; I need the electrical load increased."),
            V("{greet}, मैं {name} {g_bol} {shop} से, {locality} में दुकान है।",
              "{greet}, main {name} {g_bol} {shop} se, {locality} mein dukaan hai.",
              "{greet}, this is {name} from {shop}; the shop is in {locality}."),
            V("अभी {old_kw} किलोवाट है, {new_kw} करवाना है।",
              "Abhi {old_kw} kilowatt hai, {new_kw} karvaana hai.",
              "It is {old_kw} kilowatts now, and I want {new_kw}."),
            V("{name} {g_bol}, आवेदन {app} डाले {months} महीने हो गए।",
              "{name} {g_bol}, aavedan {app} daale {months} mahine ho gaye.",
              "This is {name}; it has been {months} months since I filed {app}."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} जमा हो चुके हैं।",
              "Aavedan sankhya {app} hai aur {fee} jama ho chuke hain.",
              "The application number is {app} and {fee} has been paid."),
            V("{old_kw} से {new_kw} किलोवाट करवाना है, और कुछ नहीं।",
              "{old_kw} se {new_kw} kilowatt karvaana hai, aur kuch nahin.",
              "It is to go from {old_kw} to {new_kw} kilowatts, nothing else."),
        ),
        L(
            V("दुकान में नया {appliance} लगाया है, भार कम पड़ रहा है।",
              "Dukaan mein naya {appliance} lagaaya hai, bhaar kam pad raha hai.",
              "A new {appliance} has been installed at the shop and the load falls short."),
            V("दिन में तीन-चार बार बिजली कट जाती है।",
              "Din mein teen-chaar baar bijli kat jaati hai.",
              "The power trips three or four times a day."),
        ),
        OPT(
            V("ग्राहक लौट जाते हैं, कारोबार का नुक़सान होता है।",
              "Graahak laut jaate hain, kaarobaar ka nuksaan hota hai.",
              "Customers go away, and the business suffers."),
            V("{d2} से त्योहार का मौसम शुरू हो रहा है।",
              "{d2} se tyohaar ka mausam shuru ho raha hai.",
              "The festival season starts from {d2}."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई बकाया है।",
              "{app} mein na koi kaagaz kam hai, na koi bakaaya hai.",
              "On {app} no paper is missing, and nothing is outstanding."),
            V("मैंने कहीं से सीधा कनेक्शन नहीं लिया, जाँच लीजिए।",
              "Maine kahin se seedha connection nahin liya, jaanch lijiye.",
              "I have taken no direct connection from anywhere; please check."),
        ),
        OPT(
            V("{locality} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{locality} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the {locality} office twice."),
            V("हर बार कहा जाता है कि ट्रांसफ़ॉर्मर की क्षमता देखनी है।",
              "Har baar kaha jaata hai ki transformer ki kshamta dekhni hai.",
              "Every time I am told the transformer capacity has to be checked."),
        ),
        OPT(
            V("अगर ट्रांसफ़ॉर्मर बदलना हो, तो उसका ख़र्च भी बता दीजिए।",
              "Agar transformer badalna ho, to uska kharch bhi bata dijiye.",
              "If the transformer has to be changed, tell me that cost too."),
            V("{fee} से ऊपर जो लगे, मैं देने को तैयार हूँ।",
              "{fee} se oopar jo lage, main dene ko taiyaar hoon.",
              "Whatever is payable above {fee}, I am ready to pay."),
        ),
        OPT(
            V("{city} में बाक़ी दुकानों का भार पहले ही बढ़ चुका है।",
              "{city} mein baaki dukaanon ka bhaar pehle hi badh chuka hai.",
              "The load for other shops in {city} has already been increased."),
            V("मेरा ही आवेदन क्यों रुका है, कोई बताता नहीं।",
              "Mera hi aavedan kyon ruka hai, koi bataata nahin.",
              "Why only my application is held up, nobody says."),
        ),
        L(
            V("अगर {days} दिन में भार नहीं बढ़ा, तो त्योहार पर नुक़सान होगा।",
              "Agar {days} din mein bhaar nahin badha, to tyohaar par nuksaan hoga.",
              "If the load is not increased within {days} days, the festival will bring losses."),
            V("अगर {d2} तक काम हो जाए, तो मैं पूरा {fee} भर {g_dunga}।",
              "Agar {d2} tak kaam ho jaaye, to main poora {fee} bhar {g_dunga}.",
              "If the work is done by {d2}, I will pay the whole {fee}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब काम होगा।",
              "Kripya {phone} par bata dijiye ki {app} par kab kaam hoga.",
              "Please tell me on {phone} when work on {app} will happen."),
            V("आदमी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending men, let me know on {phone}."),
        ),
    ])


def b_nametransfer(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        seller=S.person(rng), city=S.pick(rng, E.CITY),
        fee=rupees(rng.choice([600, 1200, 2000])),
        dues=rupees(rng.choice([3000, 6000, 11000])),
        meter=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 14)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_nametransfer = Scenario(
    "meter_name_change", "An electricity meter still in the previous owner's name",
    ["names", "amounts", "places", "digits", "negation", "condition"],
    b_nametransfer,
    [
        L(
            V("{greet}, {name} {g_bol}, बिजली का मीटर अपने नाम करवाना है।",
              "{greet}, {name} {g_bol}, bijli ka meter apne naam karvaana hai.",
              "{greet}, this is {name}; I need the electricity meter put in my name."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, मीटर {meter} है।",
              "{greet}, main {name} {g_bol} {apartment} se, meter {meter} hai.",
              "{greet}, this is {name} from {apartment}; the meter is {meter}."),
            V("{d1} को मकान ख़रीदा था, अब तक नाम नहीं बदला।",
              "{d1} ko makaan khareeda tha, ab tak naam nahin badla.",
              "I bought the house on {d1}, and the name has still not changed."),
            V("{name} {g_bol}, बिल अब भी {seller} के नाम आता है।",
              "{name} {g_bol}, bill ab bhi {seller} ke naam aata hai.",
              "This is {name}; the bill still comes in {seller}'s name."),
        ),
        L(
            V("मीटर संख्या {meter} है और आवेदन {app} पर दर्ज है।",
              "Meter sankhya {meter} hai aur aavedan {app} par darj hai.",
              "The meter number is {meter} and it is recorded under {app}."),
            V("{fee} शुल्क भी जमा कर {g_chuka} हूँ, रसीद मेरे पास है।",
              "{fee} shulk bhi jama kar {g_chuka} hoon, raseed mere paas hai.",
              "I have paid the {fee} as well, and I have the receipt."),
        ),
        L(
            V("{seller} पर {dues} का पुराना बक़ाया दिखाया जा रहा है।",
              "{seller} par {dues} ka puraana bakaaya dikhaaya ja raha hai.",
              "An old due of {dues} is being shown against {seller}."),
            V("वह रक़म {d1} से पहले की है, मेरी नहीं बनती।",
              "Wah rakam {d1} se pehle ki hai, meri nahin banti.",
              "That amount is from before {d1} and is not mine to pay."),
        ),
        OPT(
            V("{seller} अब {city} में नहीं रहते, संपर्क नहीं हो पा रहा।",
              "{seller} ab {city} mein nahin rehte, sampark nahin ho pa raha.",
              "{seller} no longer lives in {city}, and cannot be contacted."),
            V("रजिस्ट्री में बक़ाया चुकाने की ज़िम्मेदारी साफ़ लिखी है।",
              "Registry mein bakaaya chukaane ki zimmedaari saaf likhi hai.",
              "The registry clearly says who is responsible for the dues."),
        ),
        L(
            V("{d1} के बाद का हर बिल मैंने समय पर भरा है।",
              "{d1} ke baad ka har bill maine samay par bhara hai.",
              "I have paid every bill since {d1} on time."),
            V("न कोई बिल छूटा, न कभी जुर्माना लगा।",
              "Na koi bill chhoota, na kabhi jurmaana laga.",
              "No bill was missed, and no penalty was ever charged."),
        ),
        OPT(
            V("बिना नाम बदले सब्सिडी भी नहीं मिल पा रही।",
              "Bina naam badle subsidy bhi nahin mil pa rahi.",
              "Without the name change, even the subsidy cannot be claimed."),
            V("{months} महीने से यही चक्कर चल रहा है।",
              "{months} mahine se yahi chakkar chal raha hai.",
              "This running around has gone on for {months} months."),
        ),
        OPT(
            V("{locality} के दफ़्तर में हर बार नया काग़ज़ माँगा जाता है।",
              "{locality} ke daftar mein har baar naya kaagaz maanga jaata hai.",
              "At the {locality} office a new paper is asked for every time."),
            V("रजिस्ट्री, पहचान पत्र, सब जमा कर {g_chuka} हूँ।",
              "Registry, pehchaan patra, sab jama kar {g_chuka} hoon.",
              "The registry, the identity card, I have submitted everything."),
        ),
        OPT(
            V("अगर {dues} मुझे ही भरना पड़े, तो काग़ज़ पर लिख दीजिए।",
              "Agar {dues} mujhe hi bharna pade, to kaagaz par likh dijiye.",
              "If {dues} has to be paid by me, put it in writing."),
            V("मैं भर {g_dunga} और {seller} से वसूल {g_lunga}।",
              "Main bhar {g_dunga} aur {seller} se vasool {g_lunga}.",
              "I will pay it and recover it from {seller}."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं बदला, तो मैं शिकायत दर्ज करवा {g_dunga}।",
              "Agar {days} din mein naam nahin badla, to main shikaayat darj karva {g_dunga}.",
              "If the name is not changed within {days} days, I will register a complaint."),
            V("अगर {app} पर कुछ और चाहिए, तो {d2} से पहले बता दीजिए।",
              "Agar {app} par kuch aur chaahiye, to {d2} se pehle bata dijiye.",
              "If anything more is needed on {app}, tell me before {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {meter} पर नाम कब चढ़ेगा।",
              "Kripya {phone} par bata dijiye ki {meter} par naam kab chadhega.",
              "Please tell me on {phone} when the name will go on {meter}."),
            V("नाम बदलते ही {phone} पर ख़बर कर दीजिए।",
              "Naam badalte hi {phone} par khabar kar dijiye.",
              "As soon as the name changes, let me know on {phone}."),
        ),
    ])


def b_pipedgas(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        company=S.pick(rng, E.COMPANY),
        fee=rupees(rng.choice([5000, 7500, 11000])),
        cylinder=rupees(rng.choice([900, 1100, 1300])),
        app=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        months=small(rng.randrange(3, 16)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_pipedgas = Scenario(
    "piped_gas", "A piped gas connection paid for and never laid",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_pipedgas,
    [
        L(
            V("{greet}, {name} {g_bol}, पाइप वाली गैस का कनेक्शन लेना था।",
              "{greet}, {name} {g_bol}, pipe waali gas ka connection lena tha.",
              "{greet}, this is {name}; I wanted a piped gas connection."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, आवेदन {app} है।",
              "{greet}, main {name} {g_bol} {apartment} se, aavedan {app} hai.",
              "{greet}, this is {name} from {apartment}; the application is {app}."),
            V("{d1} को {fee} जमा किए थे, {months} महीने हो गए।",
              "{d1} ko {fee} jama kiye the, {months} mahine ho gaye.",
              "I deposited {fee} on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, अब तक न पाइप आया, न कोई देखने आया।",
              "{name} {g_bol}, ab tak na pipe aaya, na koi dekhne aaya.",
              "This is {name}; no pipe has come and nobody has come to look."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} पूरे जमा हो चुके हैं।",
              "Aavedan sankhya {app} hai aur {fee} poore jama ho chuke hain.",
              "The application number is {app} and the full {fee} has been paid."),
            V("{apartment} में बाक़ी घरों में लाइन पहले से आ चुकी है।",
              "{apartment} mein baaki gharon mein line pehle se aa chuki hai.",
              "The line has already reached the other homes in {apartment}."),
        ),
        L(
            V("अभी हर महीने {cylinder} का सिलेंडर लेना पड़ता है।",
              "Abhi har mahine {cylinder} ka cylinder lena padta hai.",
              "At present I have to buy a cylinder at {cylinder} every month."),
            V("पाइप आ जाए तो यह ख़र्च काफ़ी कम हो जाएगा।",
              "Pipe aa jaaye to yah kharch kaafi kam ho jaayega.",
              "If the pipe comes, this expense will fall a good deal."),
        ),
        OPT(
            V("रसोई में जगह भी बना {g_chuka} हूँ, सब तैयार है।",
              "Rasoi mein jagah bhi bana {g_chuka} hoon, sab taiyaar hai.",
              "I have even made space in the kitchen; everything is ready."),
            V("{time} के बाद घर पर कोई न कोई हमेशा रहता है।",
              "{time} ke baad ghar par koi na koi hamesha rehta hai.",
              "After {time} somebody is always at home."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई अनुमति बाक़ी है।",
              "{app} mein na koi kaagaz kam hai, na koi anumati baaki hai.",
              "On {app} no paper is missing, and no permission is pending."),
            V("सोसायटी ने भी लिखित में हामी दे दी है।",
              "Society ne bhi likhit mein haami de di hai.",
              "The society has given its consent in writing as well."),
        ),
        OPT(
            V("{company} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{company} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the {company} office twice."),
            V("हर बार कहा जाता है कि सामग्री का इंतज़ार है।",
              "Har baar kaha jaata hai ki saamagri ka intazaar hai.",
              "Every time I am told they are waiting for materials."),
        ),
        OPT(
            V("{locality} में खुदाई भी हो चुकी है, पाइप बिछा हुआ है।",
              "{locality} mein khudaai bhi ho chuki hai, pipe bichha hua hai.",
              "The digging in {locality} is done and the pipe is already laid."),
            V("बस घर तक जोड़ना बाक़ी है, और कुछ नहीं।",
              "Bas ghar tak jodna baaki hai, aur kuch nahin.",
              "Only the connection to the house remains, nothing else."),
        ),
        OPT(
            V("अगर नहीं लग सकता, तो {fee} लौटा दीजिए।",
              "Agar nahin lag sakta, to {fee} lauta dijiye.",
              "If it cannot be installed, return {fee}."),
            V("मैं सिलेंडर पर ही काम चला {g_lunga}, कोई बात नहीं।",
              "Main cylinder par hi kaam chala {g_lunga}, koi baat nahin.",
              "I will manage on cylinders; it is no matter."),
        ),
        L(
            V("अगर {days} दिन में काम नहीं हुआ, तो मैं पैसा वापस माँग {g_lunga}।",
              "Agar {days} din mein kaam nahin hua, to main paisa waapas maang {g_lunga}.",
              "If the work is not done within {days} days, I will ask for the money back."),
            V("अगर {d2} तक लाइन आ जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar {d2} tak line aa jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If the line comes by {d2}, I will have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {app} par kab aayenge.",
              "Please tell me on {phone} when you will come for {app}."),
            V("आदमी भेजने से पहले {phone} पर समय बता दीजिए।",
              "Aadmi bhejne se pehle {phone} par samay bata dijiye.",
              "Before sending men, tell me the time on {phone}."),
        ),
    ])


SCENARIOS = [sc_smartmeter, sc_load, sc_nametransfer, sc_pipedgas]
