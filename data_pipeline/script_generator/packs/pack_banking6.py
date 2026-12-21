# Banking, sixth set: cash deposit machine, overdraft, joint account, passbook.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_cdm(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, city=S.pick(rng, E.CITY), bank=S.pick(rng, E.BANK),
        locality=S.pick(rng, E.LOCALITY),
        amount=rupees(rng.choice([15000, 25000, 40000])),
        stuck=rupees(rng.choice([2000, 5000, 10000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([4, 5]), rng.choice([0, 15, 30]), "shaam"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_cdm = Scenario(
    "cash_deposit_machine", "Notes swallowed by a cash deposit machine",
    ["amounts", "times", "organisations", "digits", "negation", "condition"],
    b_cdm,
    [
        L(
            V("{greet}, {name} {g_bol}, जमा मशीन ने नोट अंदर ले लिए।",
              "{greet}, {name} {g_bol}, jama machine ne note andar le liye.",
              "{greet}, this is {name}; the deposit machine took the notes inside."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को {time} पर {amount} जमा कर {g_raha} था।",
              "{d1} ko {time} par {amount} jama kar {g_raha} tha.",
              "At {time} on {d1} I was depositing {amount}."),
            V("{name} {g_bol}, {stuck} खाते में नहीं चढ़े।",
              "{name} {g_bol}, {stuck} khaate mein nahin chadhe.",
              "This is {name}; {stuck} did not get credited to the account."),
        ),
        L(
            V("खाता संख्या {acct} है और संदर्भ {ref} मिला था।",
              "Khaata sankhya {acct} hai aur sandarbh {ref} mila tha.",
              "The account number is {acct} and the reference was {ref}."),
            V("{locality} वाली शाखा की मशीन थी।",
              "{locality} waali shaakha ki machine thi.",
              "It was the machine at the {locality} branch."),
        ),
        L(
            V("पर्ची में {amount} में से कम रक़म छपी है।",
              "Parchi mein {amount} mein se kam rakam chhapi hai.",
              "The slip shows less than {amount}."),
            V("बाक़ी {stuck} का कहीं कोई ज़िक्र नहीं है।",
              "Baaki {stuck} ka kahin koi zikr nahin hai.",
              "There is no mention anywhere of the remaining {stuck}."),
        ),
        OPT(
            V("मशीन के पास गार्ड खड़ा था, उसने भी देखा।",
              "Machine ke paas guard khada tha, usne bhi dekha.",
              "A guard was standing by the machine and he saw it too."),
            V("उसी ने शाखा में बताने को कहा।",
              "Usi ne shaakha mein bataane ko kaha.",
              "It was he who told me to report it at the branch."),
        ),
        L(
            V("न नोट कटे-फटे थे, न पुराने।",
              "Na note kate-phate the, na puraane.",
              "The notes were neither torn nor old."),
            V("सब बैंक से ही निकाले थे।",
              "Sab bank se hi nikaale the.",
              "All of them had been withdrawn from the bank itself."),
        ),
        OPT(
            V("शाखा में अर्ज़ी भी दे {g_chuka} हूँ।",
              "Shaakha mein arzi bhi de {g_chuka} hoon.",
              "I have also submitted an application at the branch."),
            V("वहाँ कहा गया कि मशीन खुलने पर गिनती होगी।",
              "Wahaan kaha gaya ki machine khulne par ginti hogi.",
              "There I was told the count will happen when the machine is opened."),
        ),
        OPT(
            V("{stuck} की किस्त {d2} को जानी है।",
              "{stuck} ki kist {d2} ko jaani hai.",
              "An instalment of {stuck} has to go out on {d2}."),
            V("खाते में पैसा कम रह गया है।",
              "Khaate mein paisa kam reh gaya hai.",
              "The balance in the account has fallen short."),
        ),
        OPT(
            V("मशीन में कैमरा लगा है, रिकॉर्डिंग देख लीजिए।",
              "Machine mein camera laga hai, recording dekh lijiye.",
              "There is a camera on the machine; please look at the recording."),
            V("{time} का समय साफ़ दिख जाएगा।",
              "{time} ka samay saaf dikh jaayega.",
              "The time of {time} will show clearly."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं चढ़ा, तो मैं लोकपाल जा {g_jaunga}।",
              "Agar {days} din mein paisa nahin chadha, to main lokpaal ja {g_jaunga}.",
              "If the money is not credited within {days} days, I will go to the ombudsman."),
            V("अगर {ref} पर जाँच हो जाए, तो सब साफ़ हो जाएगा।",
              "Agar {ref} par jaanch ho jaaye, to sab saaf ho jaayega.",
              "If {ref} is looked into, everything will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि गिनती कब होगी।",
              "Kripya {phone} par bata dijiye ki ginti kab hogi.",
              "Please tell me on {phone} when the count will happen."),
            V("पैसा चढ़ते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa chadhte hi {phone} par khabar kar dijiye.",
              "As soon as the money is credited, let me know on {phone}."),
        ),
    ])


def b_od(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), bank=S.pick(rng, E.BANK),
        shop=S.pick(rng, E.SHOP),
        limit=S.lakh_amount(rng, 2, 8)[0],
        rate=percent(rng.choice([11, 12, 14])),
        charge=rupees(rng.choice([1200, 2400, 3600])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([5, 7, 10])), **g)


sc_od = Scenario(
    "overdraft_limit", "Asking for an overdraft limit against a shop account",
    ["amounts", "percentages", "organisations", "digits", "negation", "condition"],
    b_od,
    [
        L(
            V("{greet}, {name} {g_bol}, खाते पर ओवरड्राफ़्ट के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, khaate par overdraft ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about an overdraft on my account."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को शाखा में बात की थी, कुछ साफ़ नहीं हुआ।",
              "{d1} ko shaakha mein baat ki thi, kuch saaf nahin hua.",
              "On {d1} I spoke at the branch and nothing became clear."),
            V("{name} {g_bol}, {shop} चलाता हूँ, {limit} की ज़रूरत है।",
              "{name} {g_bol}, {shop} chalaata hoon, {limit} ki zaroorat hai.",
              "This is {name}; I run {shop} and need {limit}."),
        ),
        L(
            V("खाता संख्या {acct} है और {bank} में चार साल से चल रहा है।",
              "Khaata sankhya {acct} hai aur {bank} mein chaar saal se chal raha hai.",
              "The account number is {acct} and it has run at {bank} for four years."),
            V("महीने का लेन-देन अच्छा-ख़ासा रहता है।",
              "Maheene ka len-den achchha-khaasa rehta hai.",
              "The monthly turnover is fairly good."),
        ),
        L(
            V("ब्याज {rate} बताया गया था।",
              "Byaaj {rate} bataaya gaya tha.",
              "The interest was quoted at {rate}."),
            V("ऊपर से {charge} का शुल्क भी लगेगा, ऐसा सुना था।",
              "Oopar se {charge} ka shulk bhi lagega, aisa suna tha.",
              "I had heard a charge of {charge} would also apply."),
        ),
        OPT(
            V("ज़मानत में दुकान के काग़ज़ दे {g_sakta}।",
              "Zamaanat mein dukaan ke kaagaz de {g_sakta}.",
              "I can give the shop papers as security."),
            V("घर के काग़ज़ नहीं दे {g_paunga}।",
              "Ghar ke kaagaz nahin de {g_paunga}.",
              "I will not be able to give the house papers."),
        ),
        L(
            V("न कोई क़र्ज़ा बाक़ी है, न कोई चेक लौटा है।",
              "Na koi karza baaki hai, na koi cheque lauta hai.",
              "No loan is outstanding and no cheque has bounced."),
            V("{acct} पर सब साफ़ है।",
              "{acct} par sab saaf hai.",
              "Everything on {acct} is clean."),
        ),
        OPT(
            V("त्योहार से पहले माल ख़रीदना पड़ता है।",
              "Tyohaar se pehle maal khareedna padta hai.",
              "Goods have to be bought before the festival."),
            V("पैसा बाद में ग्राहकों से आता है।",
              "Paisa baad mein graahakon se aata hai.",
              "The money comes in later from customers."),
        ),
        OPT(
            V("अगर {limit} ज़्यादा लगे, तो आधी सीमा भी चल जाएगी।",
              "Agar {limit} zyaada lage, to aadhi seema bhi chal jaayegi.",
              "If {limit} seems too much, even half the limit will do."),
            V("पर ब्याज {rate} से ज़्यादा नहीं होना चाहिए।",
              "Par byaaj {rate} se zyaada nahin hona chaahiye.",
              "But the interest should not go above {rate}."),
        ),
        OPT(
            V("काग़ज़ों की सूची {phone} पर भेज दीजिए।",
              "Kaagazon ki soochi {phone} par bhej dijiye.",
              "Send the list of papers to {phone}."),
            V("मैं {d2} तक सब तैयार कर {g_dunga}।",
              "Main {d2} tak sab taiyaar kar {g_dunga}.",
              "I will get everything ready by {d2}."),
        ),
        L(
            V("अगर {days} दिन में मंज़ूरी नहीं मिली, तो मुझे कहीं और देखना पड़ेगा।",
              "Agar {days} din mein manzoori nahin mili, to mujhe kahin aur dekhna padega.",
              "If approval does not come within {days} days, I will have to look elsewhere."),
            V("अगर {charge} माफ़ हो जाए, तो मैं आज ही काग़ज़ भर {g_dunga}।",
              "Agar {charge} maaf ho jaaye, to main aaj hi kaagaz bhar {g_dunga}.",
              "If {charge} is waived, I will fill the papers today itself."),
        ),
        L(
            V("कृपया {phone} पर पूरी शर्तें भेज दीजिए।",
              "Kripya {phone} par poori shartein bhej dijiye.",
              "Please send the full terms to {phone}."),
            V("{phone} पर बता दीजिए कि कब आना है।",
              "{phone} par bata dijiye ki kab aana hai.",
              "Tell me on {phone} when to come."),
        ),
    ])


def b_joint(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), bank=S.pick(rng, E.BANK),
        relation=S.pick(rng, E.RELATION_F),
        balance=S.lakh_amount(rng, 1, 6)[0],
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        visits=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_joint = Scenario(
    "joint_account", "Adding a second holder to an existing account",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_joint,
    [
        L(
            V("{greet}, {name} {g_bol}, खाते में दूसरा नाम जोड़वाना है।",
              "{greet}, {name} {g_bol}, khaate mein doosra naam judvaana hai.",
              "{greet}, this is {name}; I want a second name added to my account."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को शाखा में काग़ज़ भरे थे।",
              "{d1} ko shaakha mein kaagaz bhare the.",
              "On {d1} I filled the forms at the branch."),
            V("{name} {g_bol}, अपनी {relation} का नाम जोड़ना {g_chahta}।",
              "{name} {g_bol}, apni {relation} ka naam jodna {g_chahta}.",
              "This is {name}; I want to add my {relation} name."),
        ),
        L(
            V("खाता संख्या {acct} है और {bank} में है।",
              "Khaata sankhya {acct} hai aur {bank} mein hai.",
              "The account number is {acct} and it is at {bank}."),
            V("उसमें क़रीब {balance} पड़े हैं।",
              "Usmein kareeb {balance} pade hain.",
              "There is about {balance} lying in it."),
        ),
        L(
            V("{visits} बार शाखा जा {g_chuka} हूँ, काम नहीं हुआ।",
              "{visits} baar shaakha ja {g_chuka} hoon, kaam nahin hua.",
              "I have been to the branch {visits} times and the work is not done."),
            V("हर बार कोई नया काग़ज़ माँग लिया जाता है।",
              "Har baar koi naya kaagaz maang liya jaata hai.",
              "Each time some new paper is asked for."),
        ),
        OPT(
            V("मेरी उम्र हो चली है, अकेले आना मुश्किल है।",
              "Meri umar ho chali hai, akele aana mushkil hai.",
              "I am getting on in years and coming alone is hard."),
            V("इसीलिए नाम जुड़वाना {g_chahta}।",
              "Isiliye naam judvaana {g_chahta}.",
              "That is exactly why I want the name added."),
        ),
        L(
            V("न मैं खाता बंद करवाना {g_chahta}, न पैसा निकालना।",
              "Na main khaata band karvaana {g_chahta}, na paisa nikaalna.",
              "I neither want to close the account nor withdraw the money."),
            V("{acct} वैसा ही चलता रहे।",
              "{acct} waisa hi chalta rahe.",
              "Let {acct} carry on as it is."),
        ),
        OPT(
            V("उनकी पहचान और पते का काग़ज़ दोनों दे {g_chuka} हूँ।",
              "Unki pehchaan aur pate ka kaagaz donon de {g_chuka} hoon.",
              "I have already given both their identity and address papers."),
            V("फ़ोटो भी लगा दी थी।",
              "Photo bhi laga di thi.",
              "The photograph was attached too."),
        ),
        OPT(
            V("अगर दोनों को साथ आना पड़े, तो हम आ जाएँगे।",
              "Agar donon ko saath aana pade, to hum aa jaayenge.",
              "If both of us have to come together, we will come."),
            V("पर तारीख़ पहले बता दीजिए।",
              "Par taareekh pehle bata dijiye.",
              "But tell me the date in advance."),
        ),
        OPT(
            V("{d2} के बाद मैं बाहर चला {g_jaunga}।",
              "{d2} ke baad main baahar chala {g_jaunga}.",
              "After {d2} I will be travelling out."),
            V("उससे पहले काम हो जाना चाहिए।",
              "Usse pehle kaam ho jaana chaahiye.",
              "The work should be done before that."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं जुड़ा, तो मैं लिखकर शिकायत कर {g_dunga}।",
              "Agar {days} din mein naam nahin juda, to main likhkar shikaayat kar {g_dunga}.",
              "If the name is not added within {days} days, I will complain in writing."),
            V("अगर {acct} पर काम हो जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {acct} par kaam ho jaaye, to mujhe koi shikaayat nahin.",
              "If the work on {acct} is done, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि अब क्या बाक़ी है।",
              "Kripya {phone} par bata dijiye ki ab kya baaki hai.",
              "Please tell me on {phone} what is still pending."),
            V("तारीख़ तय हो जाए तो {phone} पर भेज दीजिए।",
              "Taareekh tay ho jaaye to {phone} par bhej dijiye.",
              "Once a date is fixed, send it to {phone}."),
        ),
    ])


def b_passbook(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), bank=S.pick(rng, E.BANK),
        dept=S.pick(rng, E.DEPARTMENT),
        charge=rupees(rng.choice([100, 150, 250])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([6, 9, 14])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_passbook = Scenario(
    "passbook_entries", "A passbook not updated for months and a charge for printing",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_passbook,
    [
        L(
            V("{greet}, {name} {g_bol}, पासबुक में एंट्री नहीं चढ़ रही।",
              "{greet}, {name} {g_bol}, passbook mein entry nahin chadh rahi.",
              "{greet}, this is {name}; the passbook entries are not being printed."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को शाखा गया था, मशीन ख़राब बताई गई।",
              "{d1} ko shaakha gaya tha, machine kharaab bataayi gayi.",
              "On {d1} I went to the branch and was told the machine was out of order."),
            V("{name} {g_bol}, {months} महीने की एंट्री बाक़ी है।",
              "{name} {g_bol}, {months} maheene ki entry baaki hai.",
              "This is {name}; {months} months of entries are pending."),
        ),
        L(
            V("खाता संख्या {acct} है और {bank} में है।",
              "Khaata sankhya {acct} hai aur {bank} mein hai.",
              "The account number is {acct} and it is at {bank}."),
            V("अब छपाई का {charge} शुल्क भी माँगा जा रहा है।",
              "Ab chhapaai ka {charge} shulk bhi maanga ja raha hai.",
              "Now a printing charge of {charge} is also being asked for."),
        ),
        L(
            V("{dept} में काग़ज़ जमा करने हैं, पासबुक की नक़ल चाहिए।",
              "{dept} mein kaagaz jama karne hain, passbook ki naqal chaahiye.",
              "Papers have to be filed at {dept} and a copy of the passbook is needed."),
            V("इसलिए एंट्री ज़रूरी है।",
              "Isliye entry zaroori hai.",
              "That is why the entries matter."),
        ),
        OPT(
            V("मोबाइल पर ब्योरा आता है, पर उससे काम नहीं चलता।",
              "Mobile par byora aata hai, par usse kaam nahin chalta.",
              "The statement comes on the mobile, but that does not serve."),
            V("वहाँ मोहर वाली नक़ल माँगते हैं।",
              "Wahaan mohar waali naqal maangte hain.",
              "There they ask for a stamped copy."),
        ),
        L(
            V("न पासबुक फटी है, न खोई है।",
              "Na passbook phati hai, na khoyi hai.",
              "The passbook is neither torn nor lost."),
            V("{acct} की पासबुक मेरे पास ही है।",
              "{acct} ki passbook mere paas hi hai.",
              "The passbook for {acct} is with me."),
        ),
        OPT(
            V("शाखा में दो बार लाइन में लगा {g_chuka} हूँ।",
              "Shaakha mein do baar line mein laga {g_chuka} hoon.",
              "I have stood in the queue at the branch twice."),
            V("हर बार दो घंटे लग जाते हैं।",
              "Har baar do ghante lag jaate hain.",
              "It takes two hours each time."),
        ),
        OPT(
            V("अगर {charge} बनता है, तो नियम दिखा दीजिए।",
              "Agar {charge} banta hai, to niyam dikha dijiye.",
              "If {charge} is payable, show me the rule."),
            V("दिख जाए तो मैं दे {g_dunga}।",
              "Dikh jaaye to main de {g_dunga}.",
              "If it is shown, I will pay it."),
        ),
        OPT(
            V("{d2} तक काग़ज़ जमा करना है।",
              "{d2} tak kaagaz jama karna hai.",
              "The papers have to be filed by {d2}."),
            V("उसके बाद आवेदन रद्द हो जाएगा।",
              "Uske baad aavedan radd ho jaayega.",
              "After that the application will lapse."),
        ),
        L(
            V("अगर {days} दिन में एंट्री नहीं चढ़ी, तो मुझे शिकायत करनी पड़ेगी।",
              "Agar {days} din mein entry nahin chadhi, to mujhe shikaayat karni padegi.",
              "If the entries are not printed within {days} days, I will have to complain."),
            V("अगर {acct} का मोहर वाला ब्योरा मिल जाए, तो काम चल जाएगा।",
              "Agar {acct} ka mohar waala byora mil jaaye, to kaam chal jaayega.",
              "If a stamped statement for {acct} is given, that will serve."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि मशीन कब ठीक होगी।",
              "Kripya {phone} par bata dijiye ki machine kab theek hogi.",
              "Please tell me on {phone} when the machine will be fixed."),
            V("ठीक हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Theek ho jaaye to {phone} par khabar kar dijiye.",
              "Once it is fixed, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_cdm, sc_od, sc_joint, sc_passbook]
