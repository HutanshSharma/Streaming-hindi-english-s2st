# Work, third set: provident fund transfers, shift changes, bonuses, references.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_pf(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), other=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), bank=S.pick(rng, E.BANK),
        balance=S.lakh_amount(rng, 1, 8)[0],
        uan=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(3, 18)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_pf = Scenario(
    "pf_transfer", "A provident fund balance not moved after changing jobs",
    ["organisations", "amounts", "digits", "numbers", "negation", "condition"],
    b_pf,
    [
        L(
            V("{greet}, {name} {g_bol}, भविष्य निधि का पैसा नहीं आया।",
              "{greet}, {name} {g_bol}, bhavishya nidhi ka paisa nahin aaya.",
              "{greet}, this is {name}; the provident fund money has not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, यूएएन {uan} है।",
              "{greet}, main {name} {g_bol} {city} se, UAN {uan} hai.",
              "{greet}, this is {name} from {city}; the UAN is {uan}."),
            V("{d1} को {other} से {company} आ गया था।",
              "{d1} ko {other} se {company} aa gaya tha.",
              "On {d1} I moved from {other} to {company}."),
            V("{name} {g_bol}, {months} महीने से तबादला अटका हुआ है।",
              "{name} {g_bol}, {months} mahine se tabaadla atka hua hai.",
              "This is {name}; the transfer has been stuck for {months} months."),
        ),
        L(
            V("यूएएन संख्या {uan} है और दोनों नौकरियाँ उसी पर दर्ज हैं।",
              "UAN sankhya {uan} hai aur donon naukriyaan usi par darj hain.",
              "The UAN number is {uan} and both jobs are recorded under it."),
            V("पुराने खाते में क़रीब {balance} जमा हैं।",
              "Puraane khaate mein kareeb {balance} jama hain.",
              "There is about {balance} in the old account."),
        ),
        L(
            V("{other} ने {d1} को ही हिसाब बंद कर दिया था।",
              "{other} ne {d1} ko hi hisaab band kar diya tha.",
              "{other} closed the account on {d1} itself."),
            V("{company} कहता है कि उनके पास कुछ नहीं आया।",
              "{company} kehta hai ki unke paas kuch nahin aaya.",
              "{company} says nothing has reached them."),
        ),
        OPT(
            V("ऑनलाइन आवेदन {d1} के बाद ही डाल दिया था।",
              "Online aavedan {d1} ke baad hi daal diya tha.",
              "I filed the online application right after {d1}."),
            V("स्थिति अब भी लंबित दिख रही है, कुछ बदला नहीं।",
              "Sthiti ab bhi lambit dikh rahi hai, kuch badla nahin.",
              "The status still shows as pending; nothing has changed."),
        ),
        L(
            V("{uan} पर न कोई दूसरा खाता है, न कोई दावा किया था।",
              "{uan} par na koi doosra khaata hai, na koi daava kiya tha.",
              "There is no second account on {uan}, and no claim was made."),
            V("सारी जानकारी एक जैसी है, नाम और जन्मतिथि भी।",
              "Saari jaankaari ek jaisi hai, naam aur janmatithi bhi.",
              "All the details match, including the name and date of birth."),
        ),
        OPT(
            V("{bank} का खाता {acct} भी जुड़ा हुआ है।",
              "{bank} ka khaata {acct} bhi juda hua hai.",
              "The {bank} account {acct} is linked as well."),
            V("आधार भी उसी से जुड़ा है, सब सत्यापित है।",
              "Aadhaar bhi usi se juda hai, sab satyaapit hai.",
              "The Aadhaar is linked to it too, and everything is verified."),
        ),
        OPT(
            V("{city} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{city} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the office in {city} twice."),
            V("हर बार कहा जाता है कि नियोक्ता से सत्यापन बाक़ी है।",
              "Har baar kaha jaata hai ki niyokta se satyaapan baaki hai.",
              "Every time I am told the employer's verification is pending."),
        ),
        OPT(
            V("{balance} मेरी बरसों की बचत है।",
              "{balance} meri barson ki bachat hai.",
              "{balance} is years of my savings."),
            V("ब्याज भी रुका हुआ है, नुक़सान बढ़ता जा रहा है।",
              "Byaaj bhi ruka hua hai, nuksaan badhta ja raha hai.",
              "The interest is held up too, and the loss keeps growing."),
        ),
        L(
            V("अगर {days} दिन में तबादला नहीं हुआ, तो मैं शिकायत दर्ज करवा {g_dunga}।",
              "Agar {days} din mein tabaadla nahin hua, to main shikaayat darj karva {g_dunga}.",
              "If the transfer is not done within {days} days, I will register a complaint."),
            V("अगर {uan} पर कुछ और चाहिए, तो {phone} पर बता दीजिए।",
              "Agar {uan} par kuch aur chaahiye, to {phone} par bata dijiye.",
              "If anything more is needed on {uan}, tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {uan} पर क्या अड़चन है।",
              "Kripya {phone} par bata dijiye ki {uan} par kya adchan hai.",
              "Please tell me on {phone} what the obstacle on {uan} is."),
            V("तबादला होते ही {phone} पर ख़बर कर दीजिए।",
              "Tabaadla hote hi {phone} par khabar kar dijiye.",
              "As soon as the transfer is done, let me know on {phone}."),
        ),
    ])


def b_shift(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        job=S.pick(rng, E.JOB_TITLE), relation=S.pick(rng, E.RELATION_F),
        salary=rupees(rng.choice([22000, 30000, 42000])),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        night=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "raat"),
        morning=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "subah"),
        months=small(rng.randrange(4, 30)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_shift = Scenario(
    "shift_change", "Asking to move off a night shift for family reasons",
    ["organisations", "times", "amounts", "digits", "negation", "condition"],
    b_shift,
    [
        L(
            V("{greet}, {name} {g_bol}, अपनी शिफ़्ट बदलवानी है।",
              "{greet}, {name} {g_bol}, apni shift badalvaani hai.",
              "{greet}, this is {name}; I want my shift changed."),
            V("{greet}, मैं {name} {g_bol} {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein {job} hoon.",
              "{greet}, this is {name}; I am {job} at {company}."),
            V("कर्मचारी संख्या {emp} है, {months} महीने से रात की शिफ़्ट है।",
              "Karmchaari sankhya {emp} hai, {months} mahine se raat ki shift hai.",
              "My employee number is {emp}; I have been on nights for {months} months."),
            V("{name} {g_bol}, घर में हालात बदल गए हैं।",
              "{name} {g_bol}, ghar mein haalaat badal gaye hain.",
              "This is {name}; things at home have changed."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और {night} की शिफ़्ट चल रही है।",
              "Karmchaari sankhya {emp} hai aur {night} ki shift chal rahi hai.",
              "The employee number is {emp} and the shift is at {night}."),
            V("{morning} वाली शिफ़्ट मिल जाए, तो बहुत मदद होगी।",
              "{morning} waali shift mil jaaye, to bahut madad hogi.",
              "If I could get the {morning} shift, it would help a great deal."),
        ),
        L(
            V("मेरी {relation} बीमार रहती हैं, रात में कोई नहीं रहता।",
              "Meri {relation} beemaar rehti hain, raat mein koi nahin rehta.",
              "My {relation} is unwell, and there is nobody at home at night."),
            V("{d1} से हालत और बिगड़ गई है, डॉक्टर ने भी कहा है।",
              "{d1} se haalat aur bigad gayi hai, doctor ne bhi kaha hai.",
              "Since {d1} the condition has worsened, and the doctor has said so too."),
        ),
        OPT(
            V("{months} महीने में एक भी छुट्टी नहीं ली।",
              "{months} mahine mein ek bhi chhutti nahin li.",
              "In {months} months I have not taken a single day's leave."),
            V("रात की शिफ़्ट में कभी देर से नहीं पहुँचा।",
              "Raat ki shift mein kabhi der se nahin pahuncha.",
              "I have never been late for a night shift."),
        ),
        L(
            V("न मुझे वेतन से शिकायत है, न काम से।",
              "Na mujhe vetan se shikaayat hai, na kaam se.",
              "I have no complaint about the salary or the work."),
            V("{salary} ठीक है, सिर्फ़ समय की बात है।",
              "{salary} theek hai, sirf samay ki baat hai.",
              "{salary} is fine; it is only a matter of timing."),
        ),
        OPT(
            V("अगर रात की शिफ़्ट का भत्ता कम हो जाए, तो भी मंज़ूर है।",
              "Agar raat ki shift ka bhatta kam ho jaaye, to bhi manzoor hai.",
              "Even if the night allowance is lost, that is acceptable."),
            V("पैसे से ज़्यादा घर देखना ज़रूरी है।",
              "Paise se zyaada ghar dekhna zaroori hai.",
              "Looking after the house matters more than the money."),
        ),
        OPT(
            V("{company} में और लोग रात में आने को तैयार हैं।",
              "{company} mein aur log raat mein aane ko taiyaar hain.",
              "Others at {company} are willing to come at night."),
            V("मैंने दो लोगों से बात भी कर ली है।",
              "Maine do logon se baat bhi kar li hai.",
              "I have already spoken to two of them."),
        ),
        OPT(
            V("अगर स्थायी न हो सके, तो कुछ महीनों के लिए ही कर दीजिए।",
              "Agar sthaayi na ho sake, to kuch maheenon ke liye hi kar dijiye.",
              "If it cannot be permanent, do it for a few months at least."),
            V("{d2} के बाद हालात सुधर जाएँ, तो मैं वापस आ {g_jaunga}।",
              "{d2} ke baad haalaat sudhar jaayen, to main waapas aa {g_jaunga}.",
              "If things improve after {d2}, I will go back."),
        ),
        L(
            V("अगर {days} दिन में शिफ़्ट नहीं बदली, तो मुझे नौकरी छोड़नी पड़ेगी।",
              "Agar {days} din mein shift nahin badli, to mujhe naukri chhodni padegi.",
              "If the shift is not changed within {days} days, I will have to leave the job."),
            V("अगर {morning} वाली मिल जाए, तो मैं {d2} से शुरू कर {g_dunga}।",
              "Agar {morning} waali mil jaaye, to main {d2} se shuru kar {g_dunga}.",
              "If I get the {morning} one, I will start from {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {emp} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {emp}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_bonus(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    amt = rng.choice([18000, 28000, 42000, 60000])
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        job=S.pick(rng, E.JOB_TITLE),
        bonus=rupees(amt), paid=rupees(amt - rng.choice([4000, 8000, 14000])),
        salary=rupees(rng.choice([26000, 38000, 52000])),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(10, 30)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_bonus = Scenario(
    "festival_bonus", "A festival bonus paid short of what was announced",
    ["amounts", "organisations", "numbers", "digits", "negation", "self-correction"],
    b_bonus,
    [
        L(
            V("{greet}, {name} {g_bol}, बोनस के हिसाब में गड़बड़ है।",
              "{greet}, {name} {g_bol}, bonus ke hisaab mein gadbad hai.",
              "{greet}, this is {name}; there is an error in the bonus."),
            V("{greet}, मैं {name} {g_bol} {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein {job} hoon.",
              "{greet}, this is {name}; I am {job} at {company}."),
            V("कर्मचारी संख्या {emp} है, {d1} को बोनस आया था।",
              "Karmchaari sankhya {emp} hai, {d1} ko bonus aaya tha.",
              "My employee number is {emp}; the bonus came on {d1}."),
            V("{name} {g_bol}, {bonus} की घोषणा हुई थी, मिले {paid}।",
              "{name} {g_bol}, {bonus} ki ghoshna hui thi, mile {paid}.",
              "This is {name}; {bonus} was announced, and {paid} came."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और वेतन {salary} महीने का है।",
              "Karmchaari sankhya {emp} hai aur vetan {salary} maheene ka hai.",
              "The employee number is {emp} and the salary is {salary} a month."),
            V("सूचना में साफ़ {bonus} लिखा था, मेरे पास कॉपी है।",
              "Soochna mein saaf {bonus} likha tha, mere paas copy hai.",
              "The notice clearly said {bonus}, and I have a copy."),
        ),
        L(
            V("खाते में सिर्फ़ {paid} आए हैं, बाक़ी का पता नहीं।",
              "Khaate mein sirf {paid} aaye hain, baaki ka pata nahin.",
              "Only {paid} has come into the account; of the rest there is no word."),
            V("{paid} आए, नहीं, सॉरी, उससे भी कुछ कम आए थे।",
              "{paid} aaye, nahin, sorry, usse bhi kuch kam aaye the.",
              "{paid} came — no, sorry, even less than that had come."),
        ),
        OPT(
            V("{months} महीने से लगातार काम कर {g_raha} हूँ।",
              "{months} mahine se lagaataar kaam kar {g_raha} hoon.",
              "I have been working continuously for {months} months."),
            V("एक भी दिन बिना बताए छुट्टी नहीं ली।",
              "Ek bhi din bina bataaye chhutti nahin li.",
              "Not one day's leave was taken without informing."),
        ),
        L(
            V("{emp} पर न कोई वसूली है, न कोई चेतावनी दर्ज है।",
              "{emp} par na koi vasooli hai, na koi chetaavni darj hai.",
              "There is no recovery against {emp}, and no warning on record."),
            V("न मैंने कोई अग्रिम लिया, न कुछ बाक़ी है।",
              "Na maine koi agrim liya, na kuch baaki hai.",
              "I took no advance, and nothing is outstanding."),
        ),
        OPT(
            V("बाक़ी साथियों को पूरा {bonus} मिला है।",
              "Baaki saathiyon ko poora {bonus} mila hai.",
              "The other colleagues have got the full {bonus}."),
            V("मेरे ही हिसाब में कटौती क्यों हुई, कोई बताता नहीं।",
              "Mere hi hisaab mein katauti kyon hui, koi bataata nahin.",
              "Why only my amount was cut, nobody says."),
        ),
        OPT(
            V("{d2} को त्योहार है, उसी के लिए यह पैसा था।",
              "{d2} ko tyohaar hai, usi ke liye yah paisa tha.",
              "The festival is on {d2}, and this money was for it."),
            V("घर में सब इंतज़ार कर रहे हैं।",
              "Ghar mein sab intazaar kar rahe hain.",
              "Everyone at home is waiting."),
        ),
        OPT(
            V("अगर कटौती जायज़ है, तो पर्ची पर दिखा दीजिए।",
              "Agar katauti jaayaz hai, to parchi par dikha dijiye.",
              "If the deduction is legitimate, show it on the slip."),
            V("दिख जाए तो मैं कुछ नहीं कहूँगा।",
              "Dikh jaaye to main kuch nahin kahoonga.",
              "If it is shown, I will say nothing more."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी नहीं मिला, तो मैं श्रम विभाग जा {g_jaunga}।",
              "Agar {days} din mein baaki nahin mila, to main shram vibhaag ja {g_jaunga}.",
              "If the rest does not come within {days} days, I will go to the labour department."),
            V("अगर पूरा {bonus} मिल जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar poora {bonus} mil jaaye, to koi shikaayat nahin rahegi.",
              "If the full {bonus} comes, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {emp} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {emp}."),
            V("पैसा आते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa aate hi {phone} par khabar kar dijiye.",
              "As soon as the money comes, let me know on {phone}."),
        ),
    ])


def b_reference(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), other=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(2, 10)),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_reference = Scenario(
    "reference_check", "An old employer not responding to a background check",
    ["organisations", "numbers", "digits", "dates", "negation", "condition"],
    b_reference,
    [
        L(
            V("{greet}, {name} {g_bol}, एक सत्यापन को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, ek satyaapan ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a verification."),
            V("{greet}, मैं {name} {g_bol}, {company} में {job} था।",
              "{greet}, main {name} {g_bol}, {company} mein {job} tha.",
              "{greet}, this is {name}; I was {job} at {company}."),
            V("कर्मचारी संख्या {emp} थी, {years} साल काम किया था।",
              "Karmchaari sankhya {emp} thi, {years} saal kaam kiya tha.",
              "The employee number was {emp}, and I worked there {years} years."),
            V("{name} {g_bol}, {other} ने सत्यापन के लिए मेल भेजा था।",
              "{name} {g_bol}, {other} ne satyaapan ke liye mail bheja tha.",
              "This is {name}; {other} sent an email for verification."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और {d1} को नौकरी छोड़ी थी।",
              "Karmchaari sankhya {emp} hai aur {d1} ko naukri chhodi thi.",
              "The employee number is {emp} and I left the job on {d1}."),
            V("{weeks} हफ़्ते से {other} जवाब का इंतज़ार कर रहा है।",
              "{weeks} hafte se {other} jawaab ka intazaar kar raha hai.",
              "{other} has been waiting for a reply for {weeks} weeks."),
        ),
        L(
            V("{years} साल में कभी कोई शिकायत नहीं रही।",
              "{years} saal mein kabhi koi shikaayat nahin rahi.",
              "In {years} years there was never any complaint."),
            V("कार्यमुक्ति पत्र भी {d1} को ही मिल गया था।",
              "Kaaryamukti patra bhi {d1} ko hi mil gaya tha.",
              "The relieving letter also came on {d1} itself."),
        ),
        OPT(
            V("{other} में {d2} से काम शुरू करना है।",
              "{other} mein {d2} se kaam shuru karna hai.",
              "Work at {other} is to start from {d2}."),
            V("सत्यापन के बिना वे नियुक्ति नहीं कर सकते।",
              "Satyaapan ke bina we niyukti nahin kar sakte.",
              "Without the verification they cannot take me on."),
        ),
        L(
            V("मेरे ऊपर न कोई वसूली थी, न कोई जाँच चल रही थी।",
              "Mere oopar na koi vasooli thi, na koi jaanch chal rahi thi.",
              "There was no recovery against me, and no inquiry running."),
            V("{emp} का रिकॉर्ड बिलकुल साफ़ है।",
              "{emp} ka record bilkul saaf hai.",
              "The record on {emp} is entirely clean."),
        ),
        OPT(
            V("मानव संसाधन विभाग को {weeks} हफ़्ते से मेल जा रहा है।",
              "Maanav sansaadhan vibhaag ko {weeks} hafte se mail ja raha hai.",
              "Emails have been going to the HR department for {weeks} weeks."),
            V("किसी का कोई जवाब नहीं आ रहा।",
              "Kisi ka koi jawaab nahin aa raha.",
              "No reply is coming from anybody."),
        ),
        OPT(
            V("{city} के दफ़्तर में फ़ोन भी कर {g_chuka} हूँ।",
              "{city} ke daftar mein phone bhi kar {g_chuka} hoon.",
              "I have rung the office in {city} as well."),
            V("वहाँ से कहा गया कि मेल का इंतज़ार कीजिए।",
              "Wahaan se kaha gaya ki mail ka intazaar kijiye.",
              "There I was told to wait for an email."),
        ),
        OPT(
            V("अगर कोई काग़ज़ चाहिए, तो मैं {phone} पर भेज {g_dunga}।",
              "Agar koi kaagaz chaahiye, to main {phone} par bhej {g_dunga}.",
              "If any paper is needed, I will send it to {phone}."),
            V("पर्ची और पत्र, दोनों मेरे पास हैं।",
              "Parchi aur patra, donon mere paas hain.",
              "I have both the slips and the letter."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं गया, तो मेरी नौकरी चली जाएगी।",
              "Agar {days} din mein jawaab nahin gaya, to meri naukri chali jaayegi.",
              "If no reply goes within {days} days, I will lose the job."),
            V("अगर {d2} से पहले हो जाए, तो मैं समय पर जुड़ जा {g_jaunga}।",
              "Agar {d2} se pehle ho jaaye, to main samay par jud ja {g_jaunga}.",
              "If it is done before {d2}, I will join on time."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} पर जवाब कब जाएगा।",
              "Kripya {phone} par bata dijiye ki {emp} par jawaab kab jaayega.",
              "Please tell me on {phone} when the reply on {emp} will go."),
            V("भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Bhejte hi {phone} par khabar kar dijiye.",
              "As soon as it is sent, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_pf, sc_shift, sc_bonus, sc_reference]
