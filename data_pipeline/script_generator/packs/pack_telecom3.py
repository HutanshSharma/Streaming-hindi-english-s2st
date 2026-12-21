# Telecom, third set: fibre installation, roaming, plan changes, eSIM, landlines.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_fibre(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY), company=S.pick(rng, E.COMPANY),
        charge=rupees(rng.choice([1500, 2500, 4000])),
        monthly=rupees(rng.choice([700, 900, 1200, 1600])),
        ref=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        visits=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_fibre = Scenario(
    "fibre_install", "A fibre connection paid for but never installed",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_fibre,
    [
        L(
            V("{greet}, {name} {g_bol}, नया फ़ाइबर कनेक्शन लगवाना था।",
              "{greet}, {name} {g_bol}, naya fibre connection lagvaana tha.",
              "{greet}, this is {name}; I wanted a new fibre connection installed."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, अनुरोध {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, anurodh {ref} hai.",
              "{greet}, this is {name} from {apartment}; the request is {ref}."),
            V("{d1} को {charge} भर {g_chuka} हूँ, अब तक कोई नहीं आया।",
              "{d1} ko {charge} bhar {g_chuka} hoon, ab tak koi nahin aaya.",
              "I paid {charge} on {d1}, and nobody has come yet."),
            V("{name} {g_bol}, {visits} बार तारीख़ दी गई, हर बार टल गई।",
              "{name} {g_bol}, {visits} baar taareekh di gayi, har baar tal gayi.",
              "This is {name}; a date was given {visits} times and each time it slipped."),
        ),
        L(
            V("अनुरोध संख्या {ref} है और {charge} जमा हो चुके हैं।",
              "Anurodh sankhya {ref} hai aur {charge} jama ho chuke hain.",
              "The request number is {ref} and {charge} has been paid."),
            V("महीने का {monthly} वाला पैकेज लिया था।",
              "Maheene ka {monthly} waala package liya tha.",
              "I took the package at {monthly} a month."),
        ),
        L(
            V("{apartment} में तार पहले से आया हुआ है, सिर्फ़ जोड़ना है।",
              "{apartment} mein taar pehle se aaya hua hai, sirf jodna hai.",
              "The cable already comes into {apartment}; it only has to be connected."),
            V("{locality} के बाक़ी फ़्लैटों में कनेक्शन चल रहा है।",
              "{locality} ke baaki flaton mein connection chal raha hai.",
              "The other flats in {locality} already have working connections."),
        ),
        OPT(
            V("{company} का काम घर से ही करना होता है, इंटरनेट ज़रूरी है।",
              "{company} ka kaam ghar se hi karna hota hai, internet zaroori hai.",
              "My work for {company} is from home, so the internet matters."),
            V("{d2} से नई परियोजना शुरू हो रही है।",
              "{d2} se nayi pariyojana shuru ho rahi hai.",
              "A new project starts from {d2}."),
        ),
        L(
            V("मैंने न कभी तारीख़ टाली, न घर पर कोई नहीं था।",
              "Maine na kabhi taareekh taali, na ghar par koi nahin tha.",
              "I never put off a date, and somebody was always at home."),
            V("{ref} पर हर बार मैंने ही फ़ोन किया है।",
              "{ref} par har baar maine hi phone kiya hai.",
              "On {ref} it is always I who have rung."),
        ),
        OPT(
            V("{time} तक रोज़ इंतज़ार {g_karta} हूँ, फिर निकलना पड़ता है।",
              "{time} tak roz intazaar {g_karta} hoon, phir nikalna padta hai.",
              "I wait until {time} every day and then have to leave."),
            V("एक बार समय पक्का कर दीजिए, मैं छुट्टी ले {g_lunga}।",
              "Ek baar samay pakka kar dijiye, main chhutti le {g_lunga}.",
              "Fix a time once and I will take leave."),
        ),
        OPT(
            V("{telecom} के ऐप पर स्थिति अब भी लंबित दिख रही है।",
              "{telecom} ke app par sthiti ab bhi lambit dikh rahi hai.",
              "On the {telecom} app the status still shows as pending."),
            V("शिकायत संख्या हर बार नई दे दी जाती है।",
              "Shikaayat sankhya har baar nayi de di jaati hai.",
              "A new complaint number is given every time."),
        ),
        OPT(
            V("अगर नहीं लग सकता, तो {charge} लौटा दीजिए।",
              "Agar nahin lag sakta, to {charge} lauta dijiye.",
              "If it cannot be installed, return {charge}."),
            V("मैं दूसरी कंपनी से लगवा {g_lunga}, कोई बात नहीं।",
              "Main doosri company se lagva {g_lunga}, koi baat nahin.",
              "I will have it done by another company; it is no matter."),
        ),
        L(
            V("अगर {days} दिन में नहीं लगा, तो मैं पैसा वापस माँग {g_lunga}।",
              "Agar {days} din mein nahin laga, to main paisa waapas maang {g_lunga}.",
              "If it is not installed within {days} days, I will ask for the money back."),
            V("अगर {time} पर आदमी आ जाए, तो आज ही काम हो जाएगा।",
              "Agar {time} par aadmi aa jaaye, to aaj hi kaam ho jaayega.",
              "If a man comes at {time}, the work will be done today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी चलते ही {phone} पर कॉल कर दीजिए।",
              "Aadmi chalte hi {phone} par call kar dijiye.",
              "As soon as the man sets off, call me on {phone}."),
        ),
    ])


def b_roaming(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    amt = rng.choice([2800, 4600, 7800, 12000])
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        company=S.pick(rng, E.COMPANY),
        bill=rupees(amt), usual=rupees(rng.choice([400, 600, 900])),
        pack=rupees(rng.choice([1200, 1800, 2500])),
        mobile=S.phone(rng, st), phone=S.phone(rng, st),
        d1=d1, d2=d2,
        days=small(rng.choice([5, 7, 10, 14])),
        mins=small(rng.choice([20, 35, 50])), **g)


sc_roaming = Scenario(
    "roaming_bill", "A huge roaming bill despite a pack being active",
    ["amounts", "organisations", "numbers", "digits", "negation", "self-correction"],
    b_roaming,
    [
        L(
            V("{greet}, {name} {g_bol}, रोमिंग का बिल बहुत ज़्यादा आया है।",
              "{greet}, {name} {g_bol}, roaming ka bill bahut zyaada aaya hai.",
              "{greet}, this is {name}; a very large roaming bill has come."),
            V("{greet}, मैं {name} {g_bol}, नंबर {mobile} मेरा है।",
              "{greet}, main {name} {g_bol}, number {mobile} mera hai.",
              "{greet}, this is {name}; the number {mobile} is mine."),
            V("इस बार {bill} का बिल आया है, हर महीने {usual} आता था।",
              "Is baar {bill} ka bill aaya hai, har mahine {usual} aata tha.",
              "This time a bill of {bill} has come; it used to be {usual} each month."),
            V("{name} {g_bol}, {d1} को मैंने {pack} का पैक भी लिया था।",
              "{name} {g_bol}, {d1} ko maine {pack} ka pack bhi liya tha.",
              "This is {name}; on {d1} I had also taken a pack of {pack}."),
        ),
        L(
            V("नंबर {mobile} है और बिल {bill} का बना है।",
              "Number {mobile} hai aur bill {bill} ka bana hai.",
              "The number is {mobile} and the bill is {bill}."),
            V("{pack} का पैक {d1} को ही चालू हो गया था।",
              "{pack} ka pack {d1} ko hi chaalu ho gaya tha.",
              "The pack of {pack} was activated on {d1} itself."),
        ),
        L(
            V("{company} के काम से {city} से बाहर गया था।",
              "{company} ke kaam se {city} se baahar gaya tha.",
              "I had gone outside {city} for work for {company}."),
            V("कुल मिलाकर {mins} मिनट ही बात की होगी।",
              "Kul milaakar {mins} minute hi baat ki hogi.",
              "Altogether I must have spoken for only {mins} minutes."),
        ),
        OPT(
            V("{usual} आता था, नहीं, सॉरी, उससे भी कम आता था।",
              "{usual} aata tha, nahin, sorry, usse bhi kam aata tha.",
              "It used to be {usual} — no, sorry, it used to be even less."),
            V("इतना अंतर पहले कभी नहीं हुआ था।",
              "Itna antar pehle kabhi nahin hua tha.",
              "There has never been such a difference before."),
        ),
        L(
            V("मैंने न कोई नया पैक लिया, न कोई सेवा चालू करवाई।",
              "Maine na koi naya pack liya, na koi seva chaalu karvaai.",
              "I took no new pack and activated no service."),
            V("{mobile} पर कोई और इस्तेमाल भी नहीं करता।",
              "{mobile} par koi aur istemaal bhi nahin karta.",
              "Nobody else uses {mobile} either."),
        ),
        OPT(
            V("{telecom} के ऐप पर भी पैक चालू दिख रहा था।",
              "{telecom} ke app par bhi pack chaalu dikh raha tha.",
              "On the {telecom} app too the pack showed as active."),
            V("फिर अलग से पैसे क्यों काटे गए, समझ नहीं आता।",
              "Phir alag se paise kyon kaate gaye, samajh nahin aata.",
              "Why money was charged separately on top, I do not understand."),
        ),
        OPT(
            V("ब्योरा भिजवा दीजिए, मैं ख़ुद देख {g_lunga}।",
              "Byora bhijva dijiye, main khud dekh {g_lunga}.",
              "Send me the detailed statement and I will look at it myself."),
            V("{phone} पर भेज दीजिए, वह मेरा दूसरा नंबर है।",
              "{phone} par bhej dijiye, wah mera doosra number hai.",
              "Send it to {phone}; that is my other number."),
        ),
        OPT(
            V("{bill} भरना मेरे बस का नहीं है।",
              "{bill} bharna mere bas ka nahin hai.",
              "Paying {bill} is beyond me."),
            V("अगर {pack} का हिसाब जुड़ जाए, तो रक़म बहुत कम हो जाएगी।",
              "Agar {pack} ka hisaab jud jaaye, to rakam bahut kam ho jaayegi.",
              "If the pack of {pack} is accounted for, the amount will fall sharply."),
        ),
        L(
            V("अगर {days} दिन में बिल ठीक नहीं हुआ, तो मैं नंबर बंद करवा {g_dunga}।",
              "Agar {days} din mein bill theek nahin hua, to main number band karva {g_dunga}.",
              "If the bill is not corrected within {days} days, I will have the number closed."),
            V("अगर {usual} के आसपास बन जाए, तो मैं उसी दिन भर {g_dunga}।",
              "Agar {usual} ke aaspaas ban jaaye, to main usi din bhar {g_dunga}.",
              "If it comes to around {usual}, I will pay it that very day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {mobile} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {mobile} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {mobile}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


def b_plan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        old=rupees(rng.choice([399, 499, 599, 799])),
        new=rupees(rng.choice([249, 299, 349])),
        gb=small(rng.choice([2, 3, 4])),
        mobile=S.phone(rng, st), phone=S.phone(rng, st),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2,
        months=small(rng.randrange(4, 30)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_plan = Scenario(
    "plan_change", "Moving to a smaller plan that keeps being refused",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_plan,
    [
        L(
            V("{greet}, {name} {g_bol}, अपना प्लान बदलवाना है।",
              "{greet}, {name} {g_bol}, apna plan badalvaana hai.",
              "{greet}, this is {name}; I want to change my plan."),
            V("{greet}, मैं {name} {g_bol}, नंबर {mobile} पर बात कर {g_raha} हूँ।",
              "{greet}, main {name} {g_bol}, number {mobile} par baat kar {g_raha} hoon.",
              "{greet}, this is {name}; I am calling about the number {mobile}."),
            V("अभी {old} वाला प्लान है, {new} वाला चाहिए।",
              "Abhi {old} waala plan hai, {new} waala chaahiye.",
              "I am on the {old} plan now and want the {new} one."),
            V("{name} {g_bol}, {d1} से तीन बार कोशिश कर {g_chuka} हूँ।",
              "{name} {g_bol}, {d1} se teen baar koshish kar {g_chuka} hoon.",
              "This is {name}; I have tried three times since {d1}."),
        ),
        L(
            V("नंबर {mobile} है और अभी {old} का प्लान चल रहा है।",
              "Number {mobile} hai aur abhi {old} ka plan chal raha hai.",
              "The number is {mobile} and the {old} plan is running."),
            V("{new} वाले में {gb} जीबी रोज़ मिलता है, वही काफ़ी है।",
              "{new} waale mein {gb} GB roz milta hai, wahi kaafi hai.",
              "The {new} one gives {gb} GB a day, and that is enough."),
        ),
        L(
            V("{months} महीने से {old} भर {g_raha} हूँ, पर उतना इस्तेमाल नहीं होता।",
              "{months} mahine se {old} bhar {g_raha} hoon, par utna istemaal nahin hota.",
              "I have been paying {old} for {months} months, and do not use that much."),
            V("हर महीने आधा डेटा बिना इस्तेमाल के ख़त्म हो जाता है।",
              "Har mahine aadha data bina istemaal ke khatm ho jaata hai.",
              "Half the data lapses unused every month."),
        ),
        OPT(
            V("ऐप पर {new} वाला दिखता ही नहीं है।",
              "App par {new} waala dikhta hi nahin hai.",
              "The {new} one does not even show on the app."),
            V("कहा जाता है कि यह नंबर उसके लिए नहीं बना।",
              "Kaha jaata hai ki yah number uske liye nahin bana.",
              "I am told this number is not eligible for it."),
        ),
        L(
            V("{mobile} पर कोई बकाया नहीं है, न कभी देर से भरा।",
              "{mobile} par koi bakaaya nahin hai, na kabhi der se bhara.",
              "There is nothing outstanding on {mobile}, and I have never paid late."),
            V("न कोई शिकायत दर्ज है, न कोई सेवा रुकी है।",
              "Na koi shikaayat darj hai, na koi seva ruki hai.",
              "No complaint is recorded, and no service is barred."),
        ),
        OPT(
            V("{city} में बाक़ी लोगों को {new} वाला मिल रहा है।",
              "{city} mein baaki logon ko {new} waala mil raha hai.",
              "Others in {city} are getting the {new} one."),
            V("मेरे ही नंबर पर यह दिक़्क़त क्यों है, समझ नहीं आता।",
              "Mere hi number par yah dikkat kyon hai, samajh nahin aata.",
              "Why only my number has this trouble, I do not understand."),
        ),
        OPT(
            V("अगर {new} न मिले, तो उससे मिलता-जुलता कोई बता दीजिए।",
              "Agar {new} na mile, to usse milta-julta koi bata dijiye.",
              "If the {new} one is not available, suggest something close to it."),
            V("{gb} जीबी रोज़ का हो, बस इतना चाहिए।",
              "{gb} GB roz ka ho, bas itna chaahiye.",
              "{gb} GB a day is all I need."),
        ),
        OPT(
            V("{telecom} से {months} महीने से जुड़ा हुआ हूँ।",
              "{telecom} se {months} mahine se juda hua hoon.",
              "I have been with {telecom} for {months} months."),
            V("नंबर बदलना नहीं चाहता, बस ख़र्च कम करना है।",
              "Number badalna nahin chaahta, bas kharch kam karna hai.",
              "I do not want to change the number; I only want to spend less."),
        ),
        L(
            V("अगर {days} दिन में प्लान नहीं बदला, तो मैं नंबर पोर्ट करवा {g_lunga}।",
              "Agar {days} din mein plan nahin badla, to main number port karva {g_lunga}.",
              "If the plan is not changed within {days} days, I will port the number."),
            V("अगर {d2} से {new} लग जाए, तो मुझे कोई शिकायत नहीं रहेगी।",
              "Agar {d2} se {new} lag jaaye, to mujhe koi shikaayat nahin rahegi.",
              "If the {new} plan starts from {d2}, I will have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("प्लान बदलते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Plan badalte hi {phone} par message bhijva dijiye.",
              "As soon as the plan changes, have a message sent to {phone}."),
        ),
    ])


def b_landline(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        monthly=rupees(rng.choice([450, 600, 850])),
        bill=rupees(rng.choice([1800, 2600, 3600])),
        land=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2,
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_landline = Scenario(
    "landline_dead", "A shop landline dead for weeks but still billed",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_landline,
    [
        L(
            V("{greet}, {name} {g_bol}, दुकान का लैंडलाइन बंद पड़ा है।",
              "{greet}, {name} {g_bol}, dukaan ka landline band pada hai.",
              "{greet}, this is {name}; the shop landline is dead."),
            V("{greet}, मैं {name} {g_bol} {shop} से, नंबर {land} है।",
              "{greet}, main {name} {g_bol} {shop} se, number {land} hai.",
              "{greet}, this is {name} from {shop}; the number is {land}."),
            V("{weeks} हफ़्ते से कोई कॉल नहीं आ रही, न जा रही।",
              "{weeks} hafte se koi call nahin aa rahi, na ja rahi.",
              "For {weeks} weeks no call comes in or goes out."),
            V("{name} {g_bol}, फिर भी {bill} का बिल भेज दिया गया है।",
              "{name} {g_bol}, phir bhi {bill} ka bill bhej diya gaya hai.",
              "This is {name}; and still a bill of {bill} has been sent."),
        ),
        L(
            V("नंबर {land} है और शिकायत {ref} पर दर्ज है।",
              "Number {land} hai aur shikaayat {ref} par darj hai.",
              "The number is {land} and the complaint is recorded under {ref}."),
            V("महीने का {monthly} है, पर इस बार {bill} आया है।",
              "Maheene ka {monthly} hai, par is baar {bill} aaya hai.",
              "It is {monthly} a month, but this time {bill} has come."),
        ),
        L(
            V("{d1} को लाइन बंद हुई थी, उसी दिन शिकायत कर दी थी।",
              "{d1} ko line band hui thi, usi din shikaayat kar di thi.",
              "The line went dead on {d1}, and I complained the same day."),
            V("तब से कोई देखने नहीं आया, न लाइन ठीक हुई।",
              "Tab se koi dekhne nahin aaya, na line theek hui.",
              "Since then nobody has come to look, and the line is not fixed."),
        ),
        OPT(
            V("{shop} पर ग्राहक इसी नंबर पर ऑर्डर देते थे।",
              "{shop} par graahak isi number par order dete the.",
              "Customers at {shop} used to place orders on this very number."),
            V("{weeks} हफ़्ते में कारोबार आधा रह गया है।",
              "{weeks} hafte mein kaarobaar aadha reh gaya hai.",
              "In {weeks} weeks the business has halved."),
        ),
        L(
            V("मैंने न लाइन काटी, न कोई तार हटाया।",
              "Maine na line kaati, na koi taar hataaya.",
              "I did not cut the line, nor remove any wire."),
            V("{land} पर कोई बकाया भी नहीं था।",
              "{land} par koi bakaaya bhi nahin tha.",
              "There was nothing outstanding on {land} either."),
        ),
        OPT(
            V("{locality} में खुदाई चल रही थी, शायद तार कट गया।",
              "{locality} mein khudaai chal rahi thi, shaayad taar kat gaya.",
              "There was digging going on in {locality}; perhaps the cable was cut."),
            V("यह बात मैंने शिकायत में भी लिखवाई थी।",
              "Yah baat maine shikaayat mein bhi likhvaai thi.",
              "I had that written into the complaint as well."),
        ),
        OPT(
            V("{telecom} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{telecom} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the {telecom} office twice."),
            V("हर बार कहा जाता है कि आदमी भेज देंगे।",
              "Har baar kaha jaata hai ki aadmi bhej denge.",
              "Every time I am told a man will be sent."),
        ),
        OPT(
            V("जितने दिन लाइन बंद रही, उतने दिन का पैसा नहीं बनता।",
              "Jitne din line band rahi, utne din ka paisa nahin banta.",
              "For the days the line was dead, no charge is due."),
            V("{monthly} में से उन दिनों का हिस्सा काट दीजिए।",
              "{monthly} mein se un dinon ka hissa kaat dijiye.",
              "Deduct the share for those days from {monthly}."),
        ),
        L(
            V("अगर {days} दिन में लाइन ठीक नहीं हुई, तो मैं कनेक्शन कटवा {g_dunga}।",
              "Agar {days} din mein line theek nahin hui, to main connection katva {g_dunga}.",
              "If the line is not fixed within {days} days, I will have the connection cut."),
            V("अगर {bill} ठीक कर दिया जाए, तो मैं {d2} को भर {g_dunga}।",
              "Agar {bill} theek kar diya jaaye, to main {d2} ko bhar {g_dunga}.",
              "If {bill} is corrected, I will pay it on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("लाइन चालू होते ही {phone} पर ख़बर कर दीजिए।",
              "Line chaalu hote hi {phone} par khabar kar dijiye.",
              "As soon as the line is working, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_fibre, sc_roaming, sc_plan, sc_landline]
