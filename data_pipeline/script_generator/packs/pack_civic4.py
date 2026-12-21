# Municipal counters, fourth set: property tax, birth records, fire NOC, hawkers.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_proptax(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY),
        tax=rupees(rng.choice([4200, 7800, 12500, 19000])),
        usual=rupees(rng.choice([2200, 3600, 5500])),
        area=small(rng.choice([80, 110, 150, 220])),
        ward=small(rng.randrange(2, 55)),
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([10, 15, 21])), **g)


sc_proptax = Scenario(
    "property_tax2", "A property tax demand based on the wrong built-up area",
    ["places", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_proptax,
    [
        L(
            V("{greet}, {name} {g_bol}, संपत्ति कर का बिल ग़लत आया है।",
              "{greet}, {name} {g_bol}, sampatti kar ka bill galat aaya hai.",
              "{greet}, this is {name}; a property tax bill has come out wrong."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, वार्ड {ward} में है।",
              "{greet}, main {name} {g_bol} {apartment} se, ward {ward} mein hai.",
              "{greet}, this is {name} from {apartment}, which is in ward {ward}."),
            V("इस बार {tax} का बिल आया है, पहले {usual} आता था।",
              "Is baar {tax} ka bill aaya hai, pehle {usual} aata tha.",
              "This time a bill of {tax} has come; earlier it was {usual}."),
            V("{name} {g_bol}, क्षेत्रफल ग़लत चढ़ा हुआ लगता है।",
              "{name} {g_bol}, kshetrafal galat chadha hua lagta hai.",
              "This is {name}; the area seems to have been entered wrongly."),
        ),
        L(
            V("आवेदन संख्या {app} है और मकान वार्ड {ward} में है।",
              "Aavedan sankhya {app} hai aur makaan ward {ward} mein hai.",
              "The application number is {app} and the house is in ward {ward}."),
            V("मकान {area} वर्ग गज़ का है, काग़ज़ में यही लिखा है।",
              "Makaan {area} varg gaz ka hai, kaagaz mein yahi likha hai.",
              "The house is {area} square yards; that is what the papers say."),
        ),
        L(
            V("बिल में उससे कहीं ज़्यादा क्षेत्रफल दिखाया गया है।",
              "Bill mein usse kahin zyaada kshetrafal dikhaaya gaya hai.",
              "The bill shows a far larger area than that."),
            V("{usual} आता था, नहीं, सॉरी, उससे भी कम आता था।",
              "{usual} aata tha, nahin, sorry, usse bhi kam aata tha.",
              "It used to be {usual} — no, sorry, even less than that."),
        ),
        OPT(
            V("मकान में कोई नया निर्माण नहीं हुआ है।",
              "Makaan mein koi naya nirmaan nahin hua hai.",
              "No new construction has been done on the house."),
            V("न कोई मंज़िल जोड़ी, न कोई कमरा बढ़ाया।",
              "Na koi manzil jodi, na koi kamra badhaaya.",
              "No floor was added and no room extended."),
        ),
        L(
            V("{app} में न कोई जानकारी छिपाई, न कुछ ग़लत भरा।",
              "{app} mein na koi jaankaari chhupaai, na kuch galat bhara.",
              "On {app} nothing was concealed and nothing filled wrongly."),
            V("पिछले साल का कर भी समय पर भर {g_chuka} हूँ।",
              "Pichhle saal ka kar bhi samay par bhar {g_chuka} hoon.",
              "I paid last year's tax on time as well."),
        ),
        OPT(
            V("{locality} में बाक़ी मकानों का बिल इतना नहीं बढ़ा।",
              "{locality} mein baaki makaanon ka bill itna nahin badha.",
              "The bills for other houses in {locality} have not risen this much."),
            V("सबका क्षेत्रफल हमारे जितना ही है।",
              "Sabka kshetrafal hamaare jitna hi hai.",
              "Their areas are the same as ours."),
        ),
        OPT(
            V("अगर नाप करवा ली जाए, तो सब साफ़ हो जाएगा।",
              "Agar naap karva li jaaye, to sab saaf ho jaayega.",
              "If a measurement is taken, everything will be clear."),
            V("मैं {d2} को घर पर मिल {g_jaunga}।",
              "Main {d2} ko ghar par mil {g_jaunga}.",
              "I will be at home on {d2}."),
        ),
        OPT(
            V("{city} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{city} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the office in {city} twice."),
            V("हर बार ऑनलाइन आपत्ति डालने को कहा जाता है।",
              "Har baar online aapatti daalne ko kaha jaata hai.",
              "Every time I am told to file an objection online."),
        ),
        L(
            V("अगर {days} दिन में सुधार नहीं हुआ, तो मुझे आपत्ति दर्ज करवानी पड़ेगी।",
              "Agar {days} din mein sudhaar nahin hua, to mujhe aapatti darj karvaani padegi.",
              "If it is not corrected within {days} days, I will have to file an objection."),
            V("अगर {area} गज़ पर हिसाब बने, तो मैं उसी दिन भर {g_dunga}।",
              "Agar {area} gaz par hisaab bane, to main usi din bhar {g_dunga}.",
              "If the figure is made on {area} yards, I will pay that very day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {app} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {app}."),
            V("नाप की तारीख़ तय हो तो {phone} पर बता दीजिए।",
              "Naap ki taareekh tay ho to {phone} par bata dijiye.",
              "If a date for measurement is fixed, tell me on {phone}."),
        ),
    ])


def b_deathcert(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), bank=S.pick(rng, E.BANK),
        locality=S.pick(rng, E.LOCALITY), relation=S.pick(rng, E.RELATION_M),
        fee=rupees(rng.choice([20, 50, 100])),
        reg=S.numeric_code(rng, 8, [4, 4], style=st),
        ward=small(rng.randrange(2, 55)),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_deathcert = Scenario(
    "death_certificate", "A certificate needed to close a bank account",
    ["documents", "organisations", "numbers", "digits", "negation", "condition"],
    b_deathcert,
    [
        L(
            V("{greet}, {name} {g_bol}, मृत्यु प्रमाणपत्र बनवाना है।",
              "{greet}, {name} {g_bol}, mrityu pramaanpatra banvaana hai.",
              "{greet}, this is {name}; I need a death certificate made."),
            V("{greet}, मैं {name} {g_bol} {locality} से, वार्ड {ward} में हूँ।",
              "{greet}, main {name} {g_bol} {locality} se, ward {ward} mein hoon.",
              "{greet}, this is {name} from {locality}, in ward {ward}."),
            V("मेरे {relation} का {d1} को निधन हो गया था।",
              "Mere {relation} ka {d1} ko nidhan ho gaya tha.",
              "My {relation} passed away on {d1}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, प्रमाणपत्र नहीं मिला।",
              "{name} {g_bol}, {weeks} hafte ho gaye, pramaanpatra nahin mila.",
              "This is {name}; {weeks} weeks have passed and the certificate has not come."),
        ),
        L(
            V("पंजीकरण संख्या {reg} है और {fee} भी जमा कर {g_chuka} हूँ।",
              "Panjeekaran sankhya {reg} hai aur {fee} bhi jama kar {g_chuka} hoon.",
              "The registration number is {reg} and I have paid {fee} as well."),
            V("{hospital} ने ही काग़ज़ भेजे थे, यह उन्होंने बताया।",
              "{hospital} ne hi kaagaz bheje the, yah unhone bataaya.",
              "{hospital} sent the papers; they told me so."),
        ),
        L(
            V("{bank} में खाता बंद करवाना है, वहाँ यही माँगा जा रहा है।",
              "{bank} mein khaata band karvaana hai, wahaan yahi maanga ja raha hai.",
              "An account has to be closed at {bank}, and this is what they ask for."),
            V("बिना इसके कोई काग़ज़ आगे नहीं बढ़ेगा।",
              "Bina iske koi kaagaz aage nahin badhega.",
              "Without it no paper will move forward."),
        ),
        OPT(
            V("बीमे का दावा भी {d2} तक जमा करना है।",
              "Beeme ka daava bhi {d2} tak jama karna hai.",
              "The insurance claim also has to be filed by {d2}."),
            V("उसके बाद दावा बंद हो जाएगा।",
              "Uske baad daava band ho jaayega.",
              "After that the claim will close."),
        ),
        L(
            V("{reg} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत है।",
              "{reg} mein na koi kaagaz kam hai, na koi jaankaari galat hai.",
              "On {reg} no paper is missing and no information is wrong."),
            V("नाम और तारीख़, दोनों सही दर्ज हैं।",
              "Naam aur taareekh, donon sahi darj hain.",
              "Both the name and the date are correctly recorded."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में तीन बार जा {g_chuka} हूँ।",
              "Ward {ward} ke daftar mein teen baar ja {g_chuka} hoon.",
              "I have been to the ward {ward} office three times."),
            V("हर बार कहा जाता है कि फ़ाइल आगे भेज दी गई है।",
              "Har baar kaha jaata hai ki file aage bhej di gayi hai.",
              "Every time I am told the file has been sent onward."),
        ),
        OPT(
            V("घर में सब परेशान हैं, बार-बार जाना मुश्किल है।",
              "Ghar mein sab pareshaan hain, baar-baar jaana mushkil hai.",
              "Everyone at home is distressed, and going again and again is hard."),
            V("अगर ऑनलाइन निकल सकता है, तो {phone} पर भेज दीजिए।",
              "Agar online nikal sakta hai, to {phone} par bhej dijiye.",
              "If it can be issued online, send it to {phone}."),
        ),
        OPT(
            V("जितनी प्रतियाँ चाहिए, उसका शुल्क मैं दे {g_dunga}।",
              "Jitni pratiyaan chaahiye, uska shulk main de {g_dunga}.",
              "Whatever the fee for the copies, I will pay it."),
            V("तीन प्रतियाँ चाहिए होंगी, अलग-अलग जगह के लिए।",
              "Teen pratiyaan chaahiye hongi, alag-alag jagah ke liye.",
              "Three copies will be needed, for different places."),
        ),
        L(
            V("अगर {days} दिन में प्रमाणपत्र नहीं मिला, तो दावा छूट जाएगा।",
              "Agar {days} din mein pramaanpatra nahin mila, to daava chhoot jaayega.",
              "If the certificate does not come within {days} days, the claim will be lost."),
            V("अगर {reg} पर कुछ और चाहिए, तो {phone} पर बता दीजिए।",
              "Agar {reg} par kuch aur chaahiye, to {phone} par bata dijiye.",
              "If anything more is needed on {reg}, tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {reg} कब तक बनेगा।",
              "Kripya {phone} par bata dijiye ki {reg} kab tak banega.",
              "Please tell me on {phone} by when {reg} will be made."),
            V("बन जाए तो {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Ban jaaye to {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "Once it is made, let me know on {phone} and I will collect it."),
        ),
    ])


def b_firenoc(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([4000, 7000, 12000])),
        sqft=small(rng.choice([400, 800, 1500, 2500])),
        app=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_firenoc = Scenario(
    "fire_noc", "A fire safety clearance stuck before a shop can open",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_firenoc,
    [
        L(
            V("{greet}, {name} {g_bol}, अग्निशमन की अनापत्ति चाहिए।",
              "{greet}, {name} {g_bol}, agnishaman ki anaapatti chaahiye.",
              "{greet}, this is {name}; I need a fire safety clearance."),
            V("{greet}, मैं {name} {g_bol} {shop} से, {locality} में दुकान है।",
              "{greet}, main {name} {g_bol} {shop} se, {locality} mein dukaan hai.",
              "{greet}, this is {name} from {shop}; the shop is in {locality}."),
            V("{d1} को आवेदन {app} दिया था, {months} महीने हो गए।",
              "{d1} ko aavedan {app} diya tha, {months} mahine ho gaye.",
              "I gave application {app} on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, {fee} भी जमा कर {g_chuka} हूँ।",
              "{name} {g_bol}, {fee} bhi jama kar {g_chuka} hoon.",
              "This is {name}; I have paid {fee} as well."),
        ),
        L(
            V("आवेदन संख्या {app} है और दुकान {sqft} वर्ग फ़ुट की है।",
              "Aavedan sankhya {app} hai aur dukaan {sqft} varg foot ki hai.",
              "The application number is {app} and the shop is {sqft} square feet."),
            V("{fee} {d1} को ही जमा हो गए थे, रसीद मेरे पास है।",
              "{fee} {d1} ko hi jama ho gaye the, raseed mere paas hai.",
              "{fee} was paid on {d1} itself, and I have the receipt."),
        ),
        L(
            V("सारे उपकरण लगवा {g_chuka} हूँ, कुछ बाक़ी नहीं है।",
              "Saare upkaran lagva {g_chuka} hoon, kuch baaki nahin hai.",
              "I have had all the equipment installed; nothing is left."),
            V("बिना अनापत्ति के दुकान खोल नहीं {g_sakta}।",
              "Bina anaapatti ke dukaan khol nahin {g_sakta}.",
              "Without the clearance I cannot open the shop."),
        ),
        OPT(
            V("किराया {months} महीने से बिना कमाई के जा रहा है।",
              "Kiraaya {months} mahine se bina kamaai ke ja raha hai.",
              "Rent has been going for {months} months with no earnings."),
            V("{d2} तक नहीं खुली, तो दुकान छोड़नी पड़ेगी।",
              "{d2} tak nahin khuli, to dukaan chhodni padegi.",
              "If it does not open by {d2}, I will have to give up the shop."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई नियम तोड़ा है।",
              "{app} mein na koi kaagaz kam hai, na koi niyam toda hai.",
              "On {app} no paper is missing, and no rule has been broken."),
            V("निकास का रास्ता भी नियम के हिसाब से रखा है।",
              "Nikaas ka raasta bhi niyam ke hisaab se rakha hai.",
              "The exit route has also been kept as the rules require."),
        ),
        OPT(
            V("{city} के दफ़्तर में हर बार निरीक्षण की बात होती है।",
              "{city} ke daftar mein har baar nireekshan ki baat hoti hai.",
              "At the office in {city} there is talk of an inspection every time."),
            V("पर निरीक्षक कभी आया ही नहीं।",
              "Par nireekshak kabhi aaya hi nahin.",
              "But the inspector has never come."),
        ),
        OPT(
            V("अगर निरीक्षण करना हो, तो दुकान हमेशा खुली मिलेगी।",
              "Agar nireekshan karna ho, to dukaan hamesha khuli milegi.",
              "If an inspection is needed, the shop will always be open."),
            V("मैं {d2} को पूरे दिन वहीं रहूँगा।",
              "Main {d2} ko poore din wahin rahoonga.",
              "I will be there all day on {d2}."),
        ),
        OPT(
            V("{sqft} वर्ग फ़ुट पर जो भी नियम लगता है, मैंने माना है।",
              "{sqft} varg foot par jo bhi niyam lagta hai, maine maana hai.",
              "Whatever rule applies to {sqft} square feet, I have followed it."),
            V("अगर कुछ और लगाना हो, तो बता दीजिए।",
              "Agar kuch aur lagaana ho, to bata dijiye.",
              "If anything more has to be installed, tell me."),
        ),
        L(
            V("अगर {days} दिन में अनापत्ति नहीं मिली, तो मुझे दुकान छोड़नी पड़ेगी।",
              "Agar {days} din mein anaapatti nahin mili, to mujhe dukaan chhodni padegi.",
              "If the clearance does not come within {days} days, I will have to give up the shop."),
            V("अगर {d2} तक मिल जाए, तो मैं उसी दिन खोल {g_dunga}।",
              "Agar {d2} tak mil jaaye, to main usi din khol {g_dunga}.",
              "If it comes by {d2}, I will open the same day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब निरीक्षण होगा।",
              "Kripya {phone} par bata dijiye ki {app} par kab nireekshan hoga.",
              "Please tell me on {phone} when the inspection for {app} will happen."),
            V("निरीक्षक भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Nireekshak bhejne se pehle {phone} par khabar kar dijiye.",
              "Before sending an inspector, let me know on {phone}."),
        ),
    ])


def b_hawker(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        shop=S.pick(rng, E.SHOP),
        fee=rupees(rng.choice([600, 1200, 2000])),
        ward=small(rng.randrange(2, 55)),
        years=small(rng.randrange(3, 18)),
        app=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_hawker = Scenario(
    "vending_licence", "A street vending licence not renewed while fines pile up",
    ["places", "amounts", "numbers", "digits", "negation", "condition"],
    b_hawker,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, रेहड़ी का लाइसेंस चाहिए।",
              "{greet}, {name} {g_bol} {locality} se, rehdi ka licence chaahiye.",
              "{greet}, this is {name} from {locality}; I need a vending licence."),
            V("{greet}, मैं {name} {g_bol}, वार्ड {ward} में {g_lagata} हूँ।",
              "{greet}, main {name} {g_bol}, ward {ward} mein {g_lagata} hoon.",
              "{greet}, this is {name}; I set up in ward {ward}."),
            V("{d1} को नवीनीकरण का आवेदन {app} दिया था।",
              "{d1} ko naveeneekaran ka aavedan {app} diya tha.",
              "On {d1} I gave renewal application {app}."),
            V("{name} {g_bol}, {years} साल से यहीं काम कर {g_raha} हूँ।",
              "{name} {g_bol}, {years} saal se yahin kaam kar {g_raha} hoon.",
              "This is {name}; I have worked here for {years} years."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} भी जमा कर {g_chuka} हूँ।",
              "Aavedan sankhya {app} hai aur {fee} bhi jama kar {g_chuka} hoon.",
              "The application number is {app} and I have paid {fee} as well."),
            V("{months} महीने से कोई जवाब नहीं आया।",
              "{months} mahine se koi jawaab nahin aaya.",
              "No reply has come for {months} months."),
        ),
        L(
            V("बिना लाइसेंस के हर हफ़्ते जुर्माना लग जाता है।",
              "Bina licence ke har hafte jurmaana lag jaata hai.",
              "Without a licence a fine is imposed every week."),
            V("कमाई से ज़्यादा जुर्माने में चला जाता है।",
              "Kamaai se zyaada jurmaane mein chala jaata hai.",
              "More goes in fines than is earned."),
        ),
        OPT(
            V("{locality} में यही एक जगह है जहाँ ग्राहक आते हैं।",
              "{locality} mein yahi ek jagah hai jahaan graahak aate hain.",
              "This is the one spot in {locality} where customers come."),
            V("जगह बदलने पर कमाई आधी रह जाएगी।",
              "Jagah badalne par kamaai aadhi reh jaayegi.",
              "Changing the spot would halve the earnings."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई शिकायत दर्ज है।",
              "{app} mein na koi kaagaz kam hai, na koi shikaayat darj hai.",
              "On {app} no paper is missing, and no complaint is recorded."),
            V("न मैंने रास्ता रोका, न किसी दुकान के आगे लगाया।",
              "Na maine raasta roka, na kisi dukaan ke aage lagaaya.",
              "I have not blocked the road, nor set up in front of any shop."),
        ),
        OPT(
            V("{shop} वाले भी गवाही दे सकते हैं।",
              "{shop} waale bhi gawaahi de sakte hain.",
              "The people at {shop} can also vouch for it."),
            V("{years} साल में कभी कोई झगड़ा नहीं हुआ।",
              "{years} saal mein kabhi koi jhagda nahin hua.",
              "In {years} years there has never been a quarrel."),
        ),
        OPT(
            V("वार्ड {ward} के दफ़्तर में हर बार कल कहा जाता है।",
              "Ward {ward} ke daftar mein har baar kal kaha jaata hai.",
              "At the ward {ward} office I am told tomorrow every time."),
            V("{city} में बाक़ी लोगों के लाइसेंस बन चुके हैं।",
              "{city} mein baaki logon ke licence ban chuke hain.",
              "Other people's licences in {city} have been made."),
        ),
        OPT(
            V("अगर {fee} और लगे, तो भी मैं देने को तैयार हूँ।",
              "Agar {fee} aur lage, to bhi main dene ko taiyaar hoon.",
              "Even if {fee} more is payable, I am willing."),
            V("बस काम चलता रहे, घर उसी से चलता है।",
              "Bas kaam chalta rahe, ghar usi se chalta hai.",
              "The work just has to go on; the house runs on it."),
        ),
        L(
            V("अगर {days} दिन में लाइसेंस नहीं बना, तो जुर्माना भरना मुश्किल हो जाएगा।",
              "Agar {days} din mein licence nahin bana, to jurmaana bharna mushkil ho jaayega.",
              "If the licence is not made within {days} days, paying fines will become impossible."),
            V("अगर {d2} तक बन जाए, तो मैं चैन से काम कर {g_lunga}।",
              "Agar {d2} tak ban jaaye, to main chain se kaam kar {g_lunga}.",
              "If it is made by {d2}, I can work in peace."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कहाँ अटकी है।",
              "Kripya {phone} par bata dijiye ki {app} kahaan atki hai.",
              "Please tell me on {phone} where {app} is held up."),
            V("बन जाए तो {phone} पर ख़बर कर दीजिए।",
              "Ban jaaye to {phone} par khabar kar dijiye.",
              "Once it is made, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_proptax, sc_deathcert, sc_firenoc, sc_hawker]
