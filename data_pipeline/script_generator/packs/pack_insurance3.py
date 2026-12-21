# Insurance, third set: term cover, portability, surrender, premium mode, riders.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_term(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_F), job=S.pick(rng, E.JOB_TITLE),
        cover=S.lakh_amount(rng, 25, 100)[0],
        premium=rupees(rng.choice([9000, 14000, 21000, 32000])),
        age=small(rng.randrange(28, 48)),
        years=small(rng.choice([20, 25, 30])),
        app=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([7, 10, 15])), **g)


sc_term = Scenario(
    "term_cover", "Asking about a term policy and what it will cost",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_term,
    [
        L(
            V("{greet}, {name} {g_bol}, एक बीमा पॉलिसी के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, ek beema policy ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about an insurance policy."),
            V("{greet}, मैं {name} {g_bol} {city} से, उम्र {age} साल है।",
              "{greet}, main {name} {g_bol} {city} se, umar {age} saal hai.",
              "{greet}, this is {name} from {city}; my age is {age}."),
            V("{cover} का कवर चाहिए, {years} साल के लिए।",
              "{cover} ka cover chaahiye, {years} saal ke liye.",
              "I want a cover of {cover}, for {years} years."),
            V("{name} {g_bol}, {premium} सालाना सुना है, यही सही है?",
              "{name} {g_bol}, {premium} saalaana suna hai, yahi sahi hai?",
              "This is {name}; I hear it is {premium} a year — is that right?"),
        ),
        L(
            V("उम्र {age} साल है और {years} साल का कवर चाहिए।",
              "Umar {age} saal hai aur {years} saal ka cover chaahiye.",
              "My age is {age} and I want a cover for {years} years."),
            V("{cover} का बीमा हो, तो सालाना कितना पड़ेगा?",
              "{cover} ka beema ho, to saalaana kitna padega?",
              "For a cover of {cover}, what will it come to a year?"),
        ),
        L(
            V("मैं {job} का काम {g_karta} हूँ, आमदनी नियमित है।",
              "Main {job} ka kaam {g_karta} hoon, aamdani niyamit hai.",
              "I work as {job}, and the income is regular."),
            V("घर में मेरी {relation} और दो बच्चे हैं, उन्हीं के लिए चाहिए।",
              "Ghar mein meri {relation} aur do bachche hain, unhin ke liye chaahiye.",
              "At home there is my {relation} and two children; it is for them."),
        ),
        OPT(
            V("{d1} तक फ़ैसला कर लेना {g_chahta}, देर नहीं करनी।",
              "{d1} tak faisla kar lena {g_chahta}, der nahin karni.",
              "I want to decide by {d1} and not delay."),
            V("{insurer} का नाम किसी ने बताया था, इसलिए फ़ोन किया।",
              "{insurer} ka naam kisi ne bataaya tha, isliye phone kiya.",
              "Somebody mentioned {insurer}'s name, which is why I rang."),
        ),
        L(
            V("न मुझे कोई बीमारी है, न कभी अस्पताल में भर्ती हुआ था।",
              "Na mujhe koi beemaari hai, na kabhi aspataal mein bharti hua tha.",
              "I have no illness, and have never been admitted to hospital."),
            V("न सिगरेट {g_peeta} हूँ, न कोई और आदत है।",
              "Na cigarette {g_peeta} hoon, na koi aur aadat hai.",
              "I do not smoke, and have no other habit."),
        ),
        OPT(
            V("जाँच करवानी हो तो {d2} को करवा {g_sakta}।",
              "Jaanch karvaani ho to {d2} ko karva {g_sakta}.",
              "If a medical is needed, I can have it done on {d2}."),
            V("{city} में आपका केंद्र कहाँ है, वह भी बता दीजिए।",
              "{city} mein aapka kendra kahaan hai, wah bhi bata dijiye.",
              "Do tell me where your centre in {city} is as well."),
        ),
        OPT(
            V("प्रीमियम सालाना भरूँ या महीने का, किसमें कम पड़ेगा?",
              "Premium saalaana bharoon ya maheene ka, kismein kam padega?",
              "Should I pay the premium yearly or monthly — which comes to less?"),
            V("{premium} से ऊपर जाना मेरे लिए मुश्किल होगा।",
              "{premium} se oopar jaana mere liye mushkil hoga.",
              "Going above {premium} would be difficult for me."),
        ),
        OPT(
            V("दुर्घटना का कवर भी इसी में जुड़ सकता है क्या?",
              "Durghatna ka cover bhi isi mein jud sakta hai kya?",
              "Can accident cover be added into the same policy?"),
            V("अगर जुड़े तो {cover} के ऊपर कितना और लगेगा?",
              "Agar jude to {cover} ke oopar kitna aur lagega?",
              "If it is added, how much more will it cost above {cover}?"),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ तैयार हो जाएँ, तो मैं {premium} भर {g_dunga}।",
              "Agar {days} din mein kaagaz taiyaar ho jaayen, to main {premium} bhar {g_dunga}.",
              "If the papers are ready within {days} days, I will pay {premium}."),
            V("अगर {cover} पर प्रीमियम ज़्यादा बैठे, तो कवर कम कर {g_lunga}।",
              "Agar {cover} par premium zyaada baithe, to cover kam kar {g_lunga}.",
              "If the premium on {cover} comes out high, I will reduce the cover."),
        ),
        L(
            V("कृपया {phone} पर {app} का ब्योरा भिजवा दीजिए।",
              "Kripya {phone} par {app} ka byora bhijva dijiye.",
              "Please send the details for {app} to {phone}."),
            V("हिसाब बन जाए तो {phone} पर बता दीजिए।",
              "Hisaab ban jaaye to {phone} par bata dijiye.",
              "Once the figures are worked out, tell me on {phone}."),
        ),
    ])


def b_port(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), other=S.pick(rng, E.INSURER),
        city=S.pick(rng, E.CITY), hospital=S.pick(rng, E.HOSPITAL),
        cover=S.lakh_amount(rng, 3, 15)[0],
        premium=rupees(rng.choice([12000, 18000, 26000, 38000])),
        policy=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(3, 12)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_port = Scenario(
    "policy_portability", "Moving a health policy to another company without losing benefits",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_port,
    [
        L(
            V("{greet}, {name} {g_bol}, पॉलिसी दूसरी कंपनी में ले जानी है।",
              "{greet}, {name} {g_bol}, policy doosri company mein le jaani hai.",
              "{greet}, this is {name}; I want to move a policy to another company."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} hai.",
              "{greet}, this is {name} from {city}; the policy is {policy}."),
            V("{years} साल से {other} के साथ हूँ, अब बदलना {g_chahta}।",
              "{years} saal se {other} ke saath hoon, ab badalna {g_chahta}.",
              "I have been with {other} for {years} years and now want to change."),
            V("{name} {g_bol}, {d1} को नवीनीकरण है, उससे पहले करना है।",
              "{name} {g_bol}, {d1} ko naveeneekaran hai, usse pehle karna hai.",
              "This is {name}; renewal is on {d1}, and it has to be done before that."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और कवर {cover} का है।",
              "Policy sankhya {policy} hai aur cover {cover} ka hai.",
              "The policy number is {policy} and the cover is {cover}."),
            V("प्रीमियम {premium} सालाना जाता है, {years} साल से बिना नागा।",
              "Premium {premium} saalaana jaata hai, {years} saal se bina naaga.",
              "The premium is {premium} a year, paid for {years} years without a break."),
        ),
        L(
            V("{years} साल का इंतज़ार काल पूरा हो चुका है, वह नहीं जाना चाहिए।",
              "{years} saal ka intazaar kaal poora ho chuka hai, wah nahin jaana chaahiye.",
              "The {years} year waiting period is complete, and that should not be lost."),
            V("{other} की सेवा से मैं ख़ुश नहीं था, इसलिए बदल {g_raha} हूँ।",
              "{other} ki seva se main khush nahin tha, isliye badal {g_raha} hoon.",
              "I was not happy with {other}'s service, which is why I am changing."),
        ),
        OPT(
            V("{hospital} में पिछली बार दावा मंज़ूर ही नहीं हुआ था।",
              "{hospital} mein pichhli baar daava manzoor hi nahin hua tha.",
              "Last time at {hospital} the claim was simply not approved."),
            V("उसी के बाद से बदलने का मन बना था।",
              "Usi ke baad se badalne ka man bana tha.",
              "Since then I had made up my mind to change."),
        ),
        L(
            V("{policy} पर कभी कोई दावा ग़लत नहीं किया।",
              "{policy} par kabhi koi daava galat nahin kiya.",
              "No false claim has ever been made on {policy}."),
            V("न कोई प्रीमियम छूटा, न कोई जानकारी छिपाई।",
              "Na koi premium chhoota, na koi jaankaari chhupaai.",
              "No premium was missed, and no information concealed."),
        ),
        OPT(
            V("{insurer} में उतना ही कवर चाहिए, {cover} का।",
              "{insurer} mein utna hi cover chaahiye, {cover} ka.",
              "I want the same cover at {insurer}, of {cover}."),
            V("अगर प्रीमियम थोड़ा ज़्यादा भी हो, तो चल जाएगा।",
              "Agar premium thoda zyaada bhi ho, to chal jaayega.",
              "Even if the premium is a little higher, that will do."),
        ),
        OPT(
            V("काग़ज़ कब तक भरने होंगे, यह बता दीजिए।",
              "Kaagaz kab tak bharne honge, yah bata dijiye.",
              "Tell me by when the papers have to be filled."),
            V("{d1} से {days} दिन पहले देना होता है, ऐसा सुना है।",
              "{d1} se {days} din pehle dena hota hai, aisa suna hai.",
              "I hear it has to be given {days} days before {d1}."),
        ),
        OPT(
            V("परिवार के सब लोग उसी पॉलिसी में हैं।",
              "Parivaar ke sab log usi policy mein hain.",
              "The whole family is on that same policy."),
            V("सबका नाम {policy} में पहले से दर्ज है।",
              "Sabka naam {policy} mein pehle se darj hai.",
              "Everyone's name is already recorded on {policy}."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ नहीं बने, तो {d1} निकल जाएगी।",
              "Agar {days} din mein kaagaz nahin bane, to {d1} nikal jaayegi.",
              "If the papers are not made within {days} days, {d1} will go past."),
            V("अगर इंतज़ार काल बना रहे, तो मैं {d2} को ही भर {g_dunga}।",
              "Agar intazaar kaal bana rahe, to main {d2} ko hi bhar {g_dunga}.",
              "If the waiting period carries over, I will pay on {d2} itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} कैसे बदलेगी।",
              "Kripya {phone} par bata dijiye ki {policy} kaise badlegi.",
              "Please tell me on {phone} how {policy} will be transferred."),
            V("फ़ॉर्म भेजना हो तो {phone} पर भिजवा दीजिए।",
              "Form bhejna ho to {phone} par bhijva dijiye.",
              "If a form has to be sent, send it to {phone}."),
        ),
    ])


def b_surrender(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), bank=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_M),
        paid=S.lakh_amount(rng, 2, 10)[0],
        value=rupees(rng.choice([68000, 95000, 140000, 190000])),
        premium=rupees(rng.choice([12000, 20000, 30000])),
        policy=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(5, 16)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_surrender = Scenario(
    "policy_surrender", "Closing an old policy early and asking what it pays",
    ["amounts", "organisations", "numbers", "digits", "negation", "self-correction"],
    b_surrender,
    [
        L(
            V("{greet}, {name} {g_bol}, एक पुरानी पॉलिसी बंद करवानी है।",
              "{greet}, {name} {g_bol}, ek puraani policy band karvaani hai.",
              "{greet}, this is {name}; I want to close an old policy."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} hai.",
              "{greet}, this is {name} from {city}; the policy is {policy}."),
            V("{years} साल से {premium} सालाना भर {g_raha} हूँ।",
              "{years} saal se {premium} saalaana bhar {g_raha} hoon.",
              "I have been paying {premium} a year for {years} years."),
            V("{name} {g_bol}, अब आगे भरना मुश्किल हो गया है।",
              "{name} {g_bol}, ab aage bharna mushkil ho gaya hai.",
              "This is {name}; paying any further has become difficult."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और अब तक {paid} भर {g_chuka} हूँ।",
              "Policy sankhya {policy} hai aur ab tak {paid} bhar {g_chuka} hoon.",
              "The policy number is {policy} and I have paid {paid} so far."),
            V("{years} साल पूरे हो चुके हैं, एक भी किस्त नहीं छूटी।",
              "{years} saal poore ho chuke hain, ek bhi kist nahin chhooti.",
              "{years} full years have passed and not one instalment was missed."),
        ),
        L(
            V("बंद करने पर {value} मिलने की बात कही जा रही है।",
              "Band karne par {value} milne ki baat kahi ja rahi hai.",
              "I am told {value} will be paid on closing it."),
            V("{value} बताया था, नहीं, सॉरी, उससे भी कम बताया गया।",
              "{value} bataaya tha, nahin, sorry, usse bhi kam bataaya gaya.",
              "{value} was quoted — no, sorry, even less than that was quoted."),
        ),
        OPT(
            V("मेरे {relation} के इलाज में पैसा लग रहा है।",
              "Mere {relation} ke ilaaj mein paisa lag raha hai.",
              "Money is going into my {relation}'s treatment."),
            V("{d2} तक कुछ रक़म चाहिए, इसीलिए सोच {g_raha} हूँ।",
              "{d2} tak kuch rakam chaahiye, isiliye soch {g_raha} hoon.",
              "I need some money by {d2}, which is why I am considering it."),
        ),
        L(
            V("{policy} पर कभी कोई दावा नहीं किया, न कोई कर्ज़ लिया।",
              "{policy} par kabhi koi daava nahin kiya, na koi karz liya.",
              "I have never made a claim on {policy}, nor taken a loan against it."),
            V("{paid} पूरे का पूरा मेरे ही खाते से गया है।",
              "{paid} poore ka poora mere hi khaate se gaya hai.",
              "The whole of {paid} has gone from my own account."),
        ),
        OPT(
            V("{paid} भरने के बाद {value} मिलना कम लगता है।",
              "{paid} bharne ke baad {value} milna kam lagta hai.",
              "After paying {paid}, getting {value} seems low."),
            V("हिसाब कैसे बना, यह काग़ज़ पर दिखा दीजिए।",
              "Hisaab kaise bana, yah kaagaz par dikha dijiye.",
              "Show me on paper how the figure was arrived at."),
        ),
        OPT(
            V("अगर पॉलिसी पर कर्ज़ मिल सके, तो बंद नहीं करूँगा।",
              "Agar policy par karz mil sake, to band nahin karoonga.",
              "If a loan can be had against the policy, I will not close it."),
            V("{bank} से भी पूछ {g_chuka} हूँ, वहाँ ब्याज ज़्यादा है।",
              "{bank} se bhi poochh {g_chuka} hoon, wahaan byaaj zyaada hai.",
              "I have asked {bank} too, and the interest there is higher."),
        ),
        OPT(
            V("प्रीमियम घटाकर भी चल सकता है क्या?",
              "Premium ghataakar bhi chal sakta hai kya?",
              "Could it carry on with a reduced premium?"),
            V("{premium} से आधा हो जाए, तो मैं जारी रख {g_lunga}।",
              "{premium} se aadha ho jaaye, to main jaari rakh {g_lunga}.",
              "If it halves from {premium}, I will keep it going."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं मिला, तो मैं फ़ॉर्म भर {g_dunga}।",
              "Agar {days} din mein jawaab nahin mila, to main form bhar {g_dunga}.",
              "If no answer comes within {days} days, I will fill the form."),
            V("अगर {value} से ज़्यादा बन जाए, तो मैं {d1} को ही बंद करवा {g_dunga}।",
              "Agar {value} se zyaada ban jaaye, to main {d1} ko hi band karva {g_dunga}.",
              "If it works out to more than {value}, I will close it on {d1} itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर कितना बनेगा।",
              "Kripya {phone} par bata dijiye ki {policy} par kitna banega.",
              "Please tell me on {phone} what {policy} will pay out."),
            V("हिसाब तैयार हो तो {phone} पर भिजवा दीजिए।",
              "Hisaab taiyaar ho to {phone} par bhijva dijiye.",
              "If the figures are ready, send them to {phone}."),
        ),
    ])


def b_premium_mode(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), bank=S.pick(rng, E.BANK),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        yearly=rupees(rng.choice([24000, 36000, 48000])),
        monthly=rupees(rng.choice([2200, 3300, 4400])),
        policy=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_premium_mode = Scenario(
    "premium_mode", "Changing a yearly premium to monthly instalments",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_premium_mode,
    [
        L(
            V("{greet}, {name} {g_bol}, प्रीमियम भरने का तरीक़ा बदलवाना है।",
              "{greet}, {name} {g_bol}, premium bharne ka tareeka badalvaana hai.",
              "{greet}, this is {name}; I want to change how the premium is paid."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} hai.",
              "{greet}, this is {name} from {city}; the policy is {policy}."),
            V("अभी सालाना {yearly} जाता है, अब महीने का करवाना है।",
              "Abhi saalaana {yearly} jaata hai, ab maheene ka karvaana hai.",
              "At present {yearly} goes annually; I want it made monthly."),
            V("{name} {g_bol}, एक साथ इतनी रक़म निकालना मुश्किल होता है।",
              "{name} {g_bol}, ek saath itni rakam nikaalna mushkil hota hai.",
              "This is {name}; taking out that much at once is difficult."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और सालाना {yearly} जाता है।",
              "Policy sankhya {policy} hai aur saalaana {yearly} jaata hai.",
              "The policy number is {policy} and {yearly} goes annually."),
            V("महीने का {monthly} हो जाए, तो मेरे लिए आसान रहेगा।",
              "Maheene ka {monthly} ho jaaye, to mere liye aasaan rahega.",
              "If it becomes {monthly} a month, it will be easier for me."),
        ),
        L(
            V("मैं {job} का काम {g_karta} हूँ, आमदनी महीने की है।",
              "Main {job} ka kaam {g_karta} hoon, aamdani maheene ki hai.",
              "I work as {job}, and the income comes monthly."),
            V("{bank} के खाते {acct} से सीधे कटवा {g_sakta}।",
              "{bank} ke khaate {acct} se seedha katva {g_sakta}.",
              "I can have it deducted directly from account {acct} at {bank}."),
        ),
        OPT(
            V("{d1} को अगला प्रीमियम जाना है, उससे पहले बदल जाए।",
              "{d1} ko agla premium jaana hai, usse pehle badal jaaye.",
              "The next premium is due on {d1}; let it be changed before then."),
            V("{months} महीने से यही सोच {g_raha} था, अब फ़ोन किया।",
              "{months} mahine se yahi soch {g_raha} tha, ab phone kiya.",
              "I had been thinking of this for {months} months, and have rung now."),
        ),
        L(
            V("{policy} पर कभी कोई किस्त नहीं छूटी, रिकॉर्ड साफ़ है।",
              "{policy} par kabhi koi kist nahin chhooti, record saaf hai.",
              "No instalment has ever been missed on {policy}; the record is clean."),
            V("न पॉलिसी बंद करवानी है, न कवर घटाना है।",
              "Na policy band karvaani hai, na cover ghataana hai.",
              "I do not want to close the policy, nor reduce the cover."),
        ),
        OPT(
            V("महीने का करने पर कुल कितना ज़्यादा पड़ेगा?",
              "Maheene ka karne par kul kitna zyaada padega?",
              "If it is made monthly, how much more will it come to in all?"),
            V("अगर {yearly} से बहुत ज़्यादा बैठे, तो सोचना पड़ेगा।",
              "Agar {yearly} se bahut zyaada baithe, to sochna padega.",
              "If it works out much above {yearly}, I will have to think again."),
        ),
        OPT(
            V("फ़ॉर्म भरना हो तो {phone} पर भिजवा दीजिए।",
              "Form bharna ho to {phone} par bhijva dijiye.",
              "If a form has to be filled, send it to {phone}."),
            V("{acct} का विवरण भी साथ भेज {g_dunga}।",
              "{acct} ka vivaran bhi saath bhej {g_dunga}.",
              "I will send the details of {acct} along with it."),
        ),
        OPT(
            V("{insurer} के दफ़्तर आना पड़े तो {d2} को आ {g_sakta}।",
              "{insurer} ke daftar aana pade to {d2} ko aa {g_sakta}.",
              "If I have to come to {insurer}'s office, I can come on {d2}."),
            V("{city} में आपकी शाखा कहाँ है, वह भी बता दीजिए।",
              "{city} mein aapki shaakha kahaan hai, wah bhi bata dijiye.",
              "Do tell me where your branch in {city} is as well."),
        ),
        L(
            V("अगर {days} दिन में बदलाव नहीं हुआ, तो {d1} को पूरा भरना पड़ेगा।",
              "Agar {days} din mein badlaav nahin hua, to {d1} ko poora bharna padega.",
              "If the change is not made within {days} days, I will have to pay the whole on {d1}."),
            V("अगर {monthly} पर तय हो जाए, तो मैं आज ही फ़ॉर्म भर {g_dunga}।",
              "Agar {monthly} par tay ho jaaye, to main aaj hi form bhar {g_dunga}.",
              "If it is settled at {monthly}, I will fill the form today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {policy} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {policy}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_term, sc_port, sc_surrender, sc_premium_mode]
