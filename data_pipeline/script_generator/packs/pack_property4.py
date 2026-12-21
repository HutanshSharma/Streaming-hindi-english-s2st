# Property, fourth set: society NOC, tenant verification, broker listing, parking rights.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_noc(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), apartment=S.pick(rng, E.APARTMENT),
        bank=S.pick(rng, E.BANK),
        dues=rupees(rng.choice([4800, 7200, 9600])),
        fee=rupees(rng.choice([500, 1000, 2000])),
        flat=S.alpha_code(rng, 1, 3, style=st),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        weeks=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_noc = Scenario(
    "society_noc", "A housing society NOC withheld before a sale",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_noc,
    [
        L(
            V("{greet}, {name} {g_bol}, सोसाइटी का अनापत्ति पत्र नहीं मिल रहा।",
              "{greet}, {name} {g_bol}, society ka anaapatti patra nahin mil raha.",
              "{greet}, this is {name}; I cannot get the society no-objection letter."),
            V("{greet}, मैं {name} {g_bol} {city} से, फ़्लैट {flat} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, flat {flat} mera hai.",
              "{greet}, this is {name} from {city}; flat {flat} is mine."),
            V("{d1} को अर्ज़ी दी थी, {weeks} हफ़्ते हो गए।",
              "{d1} ko arzi di thi, {weeks} hafte ho gaye.",
              "I applied on {d1} and {weeks} weeks have passed."),
            V("{name} {g_bol}, {apartment} में {g_rehta} हूँ, फ़्लैट बेचना है।",
              "{name} {g_bol}, {apartment} mein {g_rehta} hoon, flat bechna hai.",
              "This is {name}; I live in {apartment} and want to sell the flat."),
        ),
        L(
            V("अर्ज़ी संख्या {ref} है और फ़्लैट {flat} की है।",
              "Arzi sankhya {ref} hai aur flat {flat} ki hai.",
              "The application number is {ref} and it is for flat {flat}."),
            V("{bank} को यही काग़ज़ देना है।",
              "{bank} ko yahi kaagaz dena hai.",
              "This very paper has to be given to {bank}."),
        ),
        L(
            V("कहा जाता है कि {dues} बकाया है।",
              "Kaha jaata hai ki {dues} bakaaya hai.",
              "I am told {dues} is outstanding."),
            V("जबकि हर महीने का पैसा मैं समय पर {g_deta} हूँ।",
              "Jabki har maheene ka paisa main samay par {g_deta} hoon.",
              "Whereas I pay every month on time."),
        ),
        OPT(
            V("सब रसीदें मेरे पास हैं।",
              "Sab raseeden mere paas hain.",
              "I have all the receipts."),
            V("चाहें तो मिलान करवा लीजिए।",
              "Chaahen to milaan karvaa lijiye.",
              "If you like, have them reconciled."),
        ),
        L(
            V("न मैंने कोई किस्त छोड़ी, न कोई जुर्माना बाक़ी है।",
              "Na maine koi kist chhodi, na koi jurmaana baaki hai.",
              "I missed no instalment and no penalty is pending."),
            V("{flat} पर कोई शिकायत भी दर्ज नहीं है।",
              "{flat} par koi shikaayat bhi darj nahin hai.",
              "No complaint is recorded against {flat} either."),
        ),
        OPT(
            V("ख़रीदार {d2} तक इंतज़ार करेगा।",
              "Khareedaar {d2} tak intezaar karega.",
              "The buyer will wait till {d2}."),
            V("उसके बाद सौदा टूट जाएगा।",
              "Uske baad sauda toot jaayega.",
              "After that the deal will fall through."),
        ),
        OPT(
            V("अगर {fee} शुल्क बनता है, तो मैं दे {g_dunga}।",
              "Agar {fee} shulk banta hai, to main de {g_dunga}.",
              "If a fee of {fee} is payable, I will pay it."),
            V("बस रसीद दे दीजिए।",
              "Bas raseed de dijiye.",
              "Just give me a receipt."),
        ),
        OPT(
            V("बैठक में यह बात रख {g_sakta}।",
              "Baithak mein yah baat rakh {g_sakta}.",
              "I can raise this at the meeting."),
            V("पर तब तक देर हो जाएगी।",
              "Par tab tak der ho jaayegi.",
              "But by then it will be too late."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ नहीं मिला, तो मुझे रजिस्ट्रार के पास जाना पड़ेगा।",
              "Agar {days} din mein kaagaz nahin mila, to mujhe registrar ke paas jaana padega.",
              "If the paper does not come within {days} days, I will have to go to the registrar."),
            V("अगर {ref} पर काग़ज़ बन जाए, तो सौदा हो जाएगा।",
              "Agar {ref} par kaagaz ban jaaye, to sauda ho jaayega.",
              "If the paper is issued on {ref}, the sale will go through."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या बाक़ी है।",
              "Kripya {phone} par bata dijiye ki kya baaki hai.",
              "Please tell me on {phone} what is pending."),
            V("हिसाब {phone} पर भेज दीजिए तो मैं देख {g_lunga}।",
              "Hisaab {phone} par bhej dijiye to main dekh {g_lunga}.",
              "Send the account to {phone} and I will look at it."),
        ),
    ])


def b_tenantver(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        dept=S.pick(rng, E.DEPARTMENT),
        rent=rupees(rng.choice([8000, 12000, 16000])),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        weeks=small(rng.choice([2, 3, 5])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_tenantver = Scenario(
    "tenant_verification", "Police verification of a tenant pending for weeks",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_tenantver,
    [
        L(
            V("{greet}, {name} {g_bol}, किरायेदार का सत्यापन अब तक नहीं हुआ।",
              "{greet}, {name} {g_bol}, kiraayedaar ka satyaapan ab tak nahin hua.",
              "{greet}, this is {name}; the tenant verification has still not been done."),
            V("{greet}, मैं {name} {g_bol} {locality} से, अर्ज़ी {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {locality} se, arzi {ref} meri hai.",
              "{greet}, this is {name} from {locality}; application {ref} is mine."),
            V("{d1} को {dept} में काग़ज़ जमा किए थे।",
              "{d1} ko {dept} mein kaagaz jama kiye the.",
              "On {d1} I submitted the papers at {dept}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, कोई नहीं आया।",
              "{name} {g_bol}, {weeks} hafte ho gaye, koi nahin aaya.",
              "This is {name}; {weeks} weeks have passed and nobody has come."),
        ),
        L(
            V("अर्ज़ी संख्या {ref} है और मकान {locality} में है।",
              "Arzi sankhya {ref} hai aur makaan {locality} mein hai.",
              "The application number is {ref} and the house is in {locality}."),
            V("किराया {rent} महीने का तय हुआ है।",
              "Kiraaya {rent} maheene ka tay hua hai.",
              "The rent agreed is {rent} a month."),
        ),
        L(
            V("किरायेदार के पहचान और पते के काग़ज़ दोनों लगा दिए थे।",
              "Kiraayedaar ke pehchaan aur pate ke kaagaz donon laga diye the.",
              "I attached both the tenant identity and address papers."),
            V("फ़ोटो भी साथ दी थी।",
              "Photo bhi saath di thi.",
              "A photograph was given along with it."),
        ),
        OPT(
            V("सोसाइटी वाले सत्यापन के बिना रहने नहीं देंगे।",
              "Society waale satyaapan ke bina rehne nahin denge.",
              "The society will not allow them to stay without the verification."),
            V("यह उनका नियम है।",
              "Yah unka niyam hai.",
              "That is their rule."),
        ),
        L(
            V("न मैंने कोई काग़ज़ छिपाया, न ग़लत भरा।",
              "Na maine koi kaagaz chhipaaya, na galat bhara.",
              "I hid no paper and filled nothing wrong."),
            V("{ref} पर सब सही दर्ज है।",
              "{ref} par sab sahi darj hai.",
              "Everything is recorded correctly on {ref}."),
        ),
        OPT(
            V("किरायेदार परिवार के साथ रहता है।",
              "Kiraayedaar parivaar ke saath rehta hai.",
              "The tenant lives with his family."),
            V("दफ़्तर का पत्र भी उसके पास है।",
              "Daftar ka patra bhi uske paas hai.",
              "He has his office letter too."),
        ),
        OPT(
            V("अगर किसी को आकर देखना हो, तो आ जाए।",
              "Agar kisi ko aakar dekhna ho, to aa jaaye.",
              "If somebody wants to come and check, let them come."),
            V("हम दोनों घर पर मिल जाएँगे।",
              "Hum donon ghar par mil jaayenge.",
              "Both of us will be found at home."),
        ),
        OPT(
            V("{rent} का करार {d2} से शुरू होता है।",
              "{rent} ka karaar {d2} se shuru hota hai.",
              "The {rent} agreement starts from {d2}."),
            V("उससे पहले काग़ज़ चाहिए।",
              "Usse pehle kaagaz chaahiye.",
              "The paper is needed before that."),
        ),
        L(
            V("अगर {days} दिन में सत्यापन नहीं हुआ, तो किरायेदार चला जाएगा।",
              "Agar {days} din mein satyaapan nahin hua, to kiraayedaar chala jaayega.",
              "If the verification is not done within {days} days, the tenant will leave."),
            V("अगर {ref} पर काग़ज़ निकल जाए, तो दोनों का काम बन जाएगा।",
              "Agar {ref} par kaagaz nikal jaaye, to donon ka kaam ban jaayega.",
              "If the paper is issued on {ref}, it serves us both."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि किससे मिलना है।",
              "Kripya {phone} par bata dijiye ki kisse milna hai.",
              "Please tell me on {phone} whom to meet."),
            V("काग़ज़ तैयार हो तो {phone} पर ख़बर कर दीजिए।",
              "Kaagaz taiyaar ho to {phone} par khabar kar dijiye.",
              "Once the paper is ready, let me know on {phone}."),
        ),
    ])


def b_listing(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        company=S.pick(rng, E.COMPANY),
        price=S.lakh_amount(rng, 30, 70)[0],
        fee=rupees(rng.choice([2000, 3500, 5000])),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        calls=small(rng.choice([15, 25, 40])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_listing = Scenario(
    "property_listing", "A paid property listing bringing only nuisance calls",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_listing,
    [
        L(
            V("{greet}, {name} {g_bol}, मकान की सूचना से सिर्फ़ बेकार फ़ोन आ रहे हैं।",
              "{greet}, {name} {g_bol}, makaan ki soochna se sirf bekaar phone aa rahe hain.",
              "{greet}, this is {name}; the property listing is only bringing useless calls."),
            V("{greet}, मैं {name} {g_bol} {city} से, सूचना {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, soochna {ref} meri hai.",
              "{greet}, this is {name} from {city}; listing {ref} is mine."),
            V("{d1} को {fee} देकर सूचना डाली थी।",
              "{d1} ko {fee} dekar soochna daali thi.",
              "On {d1} I paid {fee} and put up the listing."),
            V("{name} {g_bol}, {calls} फ़ोन आए, सब दलालों के थे।",
              "{name} {g_bol}, {calls} phone aaye, sab dalaalon ke the.",
              "This is {name}; {calls} calls came and all were from brokers."),
        ),
        L(
            V("सूचना संख्या {ref} है और {company} के ज़रिए डाली थी।",
              "Soochna sankhya {ref} hai aur {company} ke zariye daali thi.",
              "The listing number is {ref} and it was placed through {company}."),
            V("मकान {locality} में है, दाम {price} रखा है।",
              "Makaan {locality} mein hai, daam {price} rakha hai.",
              "The house is in {locality} and the price is set at {price}."),
        ),
        L(
            V("वादा था कि सीधे ख़रीदार मिलेंगे।",
              "Waada tha ki seedhe khareedaar milenge.",
              "The promise was that direct buyers would come."),
            V("एक भी सीधा ख़रीदार नहीं आया।",
              "Ek bhi seedha khareedaar nahin aaya.",
              "Not one direct buyer has come."),
        ),
        OPT(
            V("कुछ लोग तो सिर्फ़ दाम गिराने के लिए फ़ोन करते हैं।",
              "Kuch log to sirf daam giraane ke liye phone karte hain.",
              "Some people ring only to push the price down."),
            V("घर आकर देखने कोई नहीं आया।",
              "Ghar aakar dekhne koi nahin aaya.",
              "Nobody came to see the house."),
        ),
        L(
            V("न मैंने दाम बदला, न तस्वीरें हटाईं।",
              "Na maine daam badla, na tasveeren hataayin.",
              "I neither changed the price nor removed the photographs."),
            V("{ref} पर सब वैसा ही है।",
              "{ref} par sab waisa hi hai.",
              "Everything on {ref} is as it was."),
        ),
        OPT(
            V("मेरा नंबर सबके पास पहुँच गया है।",
              "Mera number sabke paas pahunch gaya hai.",
              "My number has reached everybody."),
            V("दिन भर फ़ोन बजता रहता है।",
              "Din bhar phone bajta rehta hai.",
              "The phone rings all day."),
        ),
        OPT(
            V("अगर नंबर छिपाने का विकल्प हो, तो लगा दीजिए।",
              "Agar number chhipaane ka vikalp ho, to laga dijiye.",
              "If there is an option to hide the number, apply it."),
            V("बात आपके ज़रिए हो जाए तो ठीक है।",
              "Baat aapke zariye ho jaaye to theek hai.",
              "If enquiries come through you, that is fine."),
        ),
        OPT(
            V("{price} बाज़ार के हिसाब से ही रखा है।",
              "{price} baazaar ke hisaab se hi rakha hai.",
              "{price} is set according to the market."),
            V("कम करने का सवाल नहीं है।",
              "Kam karne ka sawaal nahin hai.",
              "There is no question of reducing it."),
        ),
        L(
            V("अगर {days} दिन में कोई सीधा ख़रीदार नहीं आया, तो मैं {fee} वापस माँग {g_lunga}।",
              "Agar {days} din mein koi seedha khareedaar nahin aaya, to main {fee} waapas maang {g_lunga}.",
              "If no direct buyer comes within {days} days, I will ask for {fee} back."),
            V("अगर {ref} पर सेवा सुधर जाए, तो मैं बना रह {g_jaunga}।",
              "Agar {ref} par seva sudhar jaaye, to main bana reh {g_jaunga}.",
              "If the service on {ref} improves, I will stay on."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या किया जा सकता है।",
              "Kripya {phone} par bata dijiye ki kya kiya ja sakta hai.",
              "Please tell me on {phone} what can be done."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_parkright(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), apartment=S.pick(rng, E.APARTMENT),
        charge=rupees(rng.choice([600, 900, 1200])),
        flat=S.alpha_code(rng, 1, 3, style=st),
        reg=S.vehicle_reg(rng, st),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([3, 5, 7])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_parkright = Scenario(
    "parking_rights", "An allotted parking space taken over by another resident",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_parkright,
    [
        L(
            V("{greet}, {name} {g_bol}, मेरी पार्किंग की जगह कोई और इस्तेमाल कर {g_raha} है।",
              "{greet}, {name} {g_bol}, meri parking ki jagah koi aur istemaal kar {g_raha} hai.",
              "{greet}, this is {name}; somebody else is using my parking space."),
            V("{greet}, मैं {name} {g_bol} {city} से, फ़्लैट {flat} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, flat {flat} mera hai.",
              "{greet}, this is {name} from {city}; flat {flat} is mine."),
            V("{d1} को सोसाइटी में शिकायत दी थी।",
              "{d1} ko society mein shikaayat di thi.",
              "On {d1} I gave a complaint to the society."),
            V("{name} {g_bol}, {months} महीने से यही चल रहा है।",
              "{name} {g_bol}, {months} maheene se yahi chal raha hai.",
              "This is {name}; it has been going on for {months} months."),
        ),
        L(
            V("शिकायत संख्या {ref} है और फ़्लैट {flat} की है।",
              "Shikaayat sankhya {ref} hai aur flat {flat} ki hai.",
              "The complaint number is {ref} and it is for flat {flat}."),
            V("मेरी गाड़ी {reg} है, {apartment} में खड़ी होती है।",
              "Meri gaadi {reg} hai, {apartment} mein khadi hoti hai.",
              "My vehicle is {reg} and it parks in {apartment}."),
        ),
        L(
            V("हर महीने {charge} पार्किंग का {g_deta} हूँ।",
              "Har maheene {charge} parking ka {g_deta} hoon.",
              "I pay {charge} every month for the parking."),
            V("फिर भी गाड़ी बाहर सड़क पर खड़ी करनी पड़ती है।",
              "Phir bhi gaadi baahar sadak par khadi karni padti hai.",
              "Still I have to park on the road outside."),
        ),
        OPT(
            V("सड़क पर खड़ी गाड़ी पर दो बार चालान लग चुका है।",
              "Sadak par khadi gaadi par do baar chaalaan lag chuka hai.",
              "The car parked on the road has been fined twice."),
            V("वह पैसा भी मेरा गया।",
              "Wah paisa bhi mera gaya.",
              "That money came out of my pocket too."),
        ),
        L(
            V("न मैंने जगह किसी को दी, न बदली।",
              "Na maine jagah kisi ko di, na badli.",
              "I neither gave the space to anyone nor exchanged it."),
            V("{flat} के साथ वही जगह दर्ज है।",
              "{flat} ke saath wahi jagah darj hai.",
              "That same space is recorded with {flat}."),
        ),
        OPT(
            V("उनसे ख़ुद भी कहा था, पर बात नहीं बनी।",
              "Unse khud bhi kaha tha, par baat nahin bani.",
              "I had spoken to them myself, but it did not help."),
            V("रोज़ झगड़ा नहीं करना चाहता।",
              "Roz jhagda nahin karna chaahta.",
              "I do not want a quarrel every day."),
        ),
        OPT(
            V("अगर नंबर लिखवा दिया जाए, तो दिक़्क़त ख़त्म हो जाएगी।",
              "Agar number likhvaa diya jaaye, to diqqat khatm ho jaayegi.",
              "If the number is painted on the space, the problem will end."),
            V("रंग का ख़र्च मैं दे {g_dunga}।",
              "Rang ka kharch main de {g_dunga}.",
              "I will pay for the paint."),
        ),
        OPT(
            V("{d2} को सोसाइटी की बैठक है।",
              "{d2} ko society ki baithak hai.",
              "There is a society meeting on {d2}."),
            V("वहाँ भी यह बात रखी जाएगी।",
              "Wahaan bhi yah baat rakhi jaayegi.",
              "This will be raised there as well."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं {charge} देना बंद कर {g_dunga}।",
              "Agar {days} din mein kuch nahin hua, to main {charge} dena band kar {g_dunga}.",
              "If nothing happens within {days} days, I will stop paying {charge}."),
            V("अगर {ref} पर जगह ख़ाली हो जाए, तो मामला ख़त्म।",
              "Agar {ref} par jagah khaali ho jaaye, to maamla khatm.",
              "If the space is vacated on {ref}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what was decided on {ref}."),
            V("बैठक के बाद {phone} पर ख़बर कर दीजिए।",
              "Baithak ke baad {phone} par khabar kar dijiye.",
              "After the meeting, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_noc, sc_tenantver, sc_listing, sc_parkright]
