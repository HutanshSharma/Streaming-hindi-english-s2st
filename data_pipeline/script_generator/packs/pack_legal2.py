# Legal errands, second set: consumer forum, right-to-information, affidavits, power of attorney.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_consumer(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 6, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        amount=rupees(rng.choice([18000, 27000, 42000])),
        fee=rupees(rng.choice([200, 500, 1000])),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([4, 6, 8])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_consumer = Scenario(
    "consumer_case", "Asking how a consumer forum case has moved",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_consumer,
    [
        L(
            V("{greet}, {name} {g_bol}, उपभोक्ता मंच में दर्ज मामले के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, upbhokta manch mein darj maamle ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about a case filed at the consumer forum."),
            V("{greet}, मैं {name} {g_bol} {city} से, मामला {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, maamla {ref} mera hai.",
              "{greet}, this is {name} from {city}; case {ref} is mine."),
            V("{d1} को {company} के ख़िलाफ़ शिकायत दर्ज करवाई थी।",
              "{d1} ko {company} ke khilaaf shikaayat darj karvaayi thi.",
              "On {d1} I filed a complaint against {company}."),
            V("{name} {g_bol}, {months} महीने हो गए, कोई तारीख़ नहीं मिली।",
              "{name} {g_bol}, {months} maheene ho gaye, koi taareekh nahin mili.",
              "This is {name}; {months} months have passed and no date has been given."),
        ),
        L(
            V("मामला संख्या {ref} है और रक़म {amount} की है।",
              "Maamla sankhya {ref} hai aur rakam {amount} ki hai.",
              "The case number is {ref} and the amount is {amount}."),
            V("{fee} का शुल्क भी जमा कर दिया था।",
              "{fee} ka shulk bhi jama kar diya tha.",
              "I had also paid the fee of {fee}."),
        ),
        L(
            V("सारे काग़ज़ और बिल साथ लगा दिए थे।",
              "Saare kaagaz aur bill saath laga diye the.",
              "I had attached all the papers and bills."),
            V("{company} को नोटिस गया या नहीं, यह जानना है।",
              "{company} ko notice gaya ya nahin, yah jaanna hai.",
              "I want to know whether notice went to {company} or not."),
        ),
        OPT(
            V("वकील नहीं रखा, मैं ख़ुद पैरवी कर {g_raha} हूँ।",
              "Wakeel nahin rakha, main khud pairvi kar {g_raha} hoon.",
              "I have not engaged a lawyer; I am pleading it myself."),
            V("इसलिए हर बात पूछनी पड़ती है।",
              "Isliye har baat poochhni padti hai.",
              "So I have to ask about everything."),
        ),
        L(
            V("न मैंने कोई काग़ज़ वापस लिया, न शिकायत बदली।",
              "Na maine koi kaagaz waapas liya, na shikaayat badli.",
              "I neither took back any paper nor changed the complaint."),
            V("{ref} वैसा ही लंबित है।",
              "{ref} waisa hi lambit hai.",
              "{ref} is pending just as it was."),
        ),
        OPT(
            V("वेबसाइट पर स्थिति दिखती ही नहीं।",
              "Website par sthiti dikhti hi nahin.",
              "The status does not show on the website at all."),
            V("नंबर डालने पर कुछ नहीं आता।",
              "Number daalne par kuch nahin aata.",
              "Entering the number brings up nothing."),
        ),
        OPT(
            V("{amount} मेरे लिए बड़ी रक़म है।",
              "{amount} mere liye badi rakam hai.",
              "{amount} is a large sum for me."),
            V("इसीलिए यहाँ तक आना पड़ा।",
              "Isiliye yahaan tak aana pada.",
              "That is why I had to come this far."),
        ),
        OPT(
            V("अगर सुनवाई की तारीख़ तय हो गई है, तो बता दीजिए।",
              "Agar sunvaai ki taareekh tay ho gayi hai, to bata dijiye.",
              "If a hearing date has been fixed, do tell me."),
            V("मैं उस दिन ज़रूर आ {g_jaunga}।",
              "Main us din zaroor aa {g_jaunga}.",
              "I will definitely come that day."),
        ),
        L(
            V("अगर {days} दिन में तारीख़ नहीं मिली, तो मुझे अर्ज़ी देनी पड़ेगी।",
              "Agar {days} din mein taareekh nahin mili, to mujhe arzi deni padegi.",
              "If no date comes within {days} days, I will have to file an application."),
            V("अगर {ref} पर सुनवाई {d2} को लग जाए, तो मैं तैयार {g_milunga}।",
              "Agar {ref} par sunvaai {d2} ko lag jaaye, to main taiyaar {g_milunga}.",
              "If the hearing on {ref} is listed for {d2}, you will find me ready."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} की स्थिति क्या है।",
              "Kripya {phone} par bata dijiye ki {ref} ki sthiti kya hai.",
              "Please tell me on {phone} what the status of {ref} is."),
            V("तारीख़ लगते ही {phone} पर ख़बर कर दीजिए।",
              "Taareekh lagte hi {phone} par khabar kar dijiye.",
              "As soon as a date is listed, let me know on {phone}."),
        ),
    ])


def b_rti(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, city=S.pick(rng, E.CITY), dept=S.pick(rng, E.DEPARTMENT),
        fee=rupees(rng.choice([10, 20, 50])),
        ref=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days_limit=small(rng.choice([30, 45])),
        pages=small(rng.choice([8, 12, 20])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_rti = Scenario(
    "information_request", "An information request not answered inside the time limit",
    ["organisations", "dates", "numbers", "digits", "negation", "condition"],
    b_rti,
    [
        L(
            V("{greet}, {name} {g_bol}, सूचना के अधिकार वाला जवाब नहीं आया।",
              "{greet}, {name} {g_bol}, soochna ke adhikaar waala jawaab nahin aaya.",
              "{greet}, this is {name}; the reply to my information request has not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {ref} mera hai.",
              "{greet}, this is {name} from {city}; application {ref} is mine."),
            V("{d1} को {dept} में अर्ज़ी दी थी।",
              "{d1} ko {dept} mein arzi di thi.",
              "On {d1} I filed the application at {dept}."),
            V("{name} {g_bol}, {days_limit} दिन की सीमा निकल चुकी है।",
              "{name} {g_bol}, {days_limit} din ki seema nikal chuki hai.",
              "This is {name}; the {days_limit}-day limit has already passed."),
        ),
        L(
            V("आवेदन संख्या {ref} है और {dept} को भेजा था।",
              "Aavedan sankhya {ref} hai aur {dept} ko bheja tha.",
              "The application number is {ref} and it was sent to {dept}."),
            V("{fee} का शुल्क पोस्टल ऑर्डर से भेजा था।",
              "{fee} ka shulk postal order se bheja tha.",
              "I sent the {fee} fee by postal order."),
        ),
        L(
            V("मैंने क़रीब {pages} पन्ने की जानकारी माँगी थी।",
              "Maine kareeb {pages} panne ki jaankaari maangi thi.",
              "I had asked for about {pages} pages of information."),
            V("न जवाब आया, न यह बताया गया कि मना क्यों किया।",
              "Na jawaab aaya, na yah bataaya gaya ki mana kyon kiya.",
              "No reply came, nor was I told why it was refused."),
        ),
        OPT(
            V("डाक की रसीद मेरे पास है।",
              "Daak ki raseed mere paas hai.",
              "I have the postal receipt."),
            V("उस पर {d1} की मोहर लगी है।",
              "Us par {d1} ki mohar lagi hai.",
              "It carries the stamp of {d1}."),
        ),
        L(
            V("न मैंने अर्ज़ी वापस ली, न पता बदला।",
              "Na maine arzi waapas li, na pata badla.",
              "I neither withdrew the application nor changed my address."),
            V("{ref} पर वही पता लिखा है।",
              "{ref} par wahi pata likha hai.",
              "The same address is written on {ref}."),
        ),
        OPT(
            V("जानकारी किसी निजी मामले की नहीं है।",
              "Jaankaari kisi niji maamle ki nahin hai.",
              "The information is not about anybody private matter."),
            V("सड़क के काम का हिसाब माँगा था।",
              "Sadak ke kaam ka hisaab maanga tha.",
              "I had asked for the accounts of the road work."),
        ),
        OPT(
            V("अगर पन्ने ज़्यादा हैं, तो शुल्क बता दीजिए।",
              "Agar panne zyaada hain, to shulk bata dijiye.",
              "If the pages are many, do tell me the charge."),
            V("मैं जमा कर {g_dunga}।",
              "Main jama kar {g_dunga}.",
              "I will pay it."),
        ),
        OPT(
            V("अगर यह विभाग का काम नहीं है, तो आगे भेज दीजिए।",
              "Agar yah vibhaag ka kaam nahin hai, to aage bhej dijiye.",
              "If this is not this department matter, forward it onward."),
            V("कहीं न कहीं से जवाब आ जाए।",
              "Kahin na kahin se jawaab aa jaaye.",
              "Let an answer come from somewhere."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं आया, तो मैं अपील कर {g_dunga}।",
              "Agar {days} din mein jawaab nahin aaya, to main appeal kar {g_dunga}.",
              "If no reply comes within {days} days, I will file an appeal."),
            V("अगर {ref} पर काग़ज़ {d2} तक मिल जाएँ, तो मामला ख़त्म।",
              "Agar {ref} par kaagaz {d2} tak mil jaayen, to maamla khatm.",
              "If the papers for {ref} come by {d2}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} किसके पास है।",
              "Kripya {phone} par bata dijiye ki {ref} kiske paas hai.",
              "Please tell me on {phone} who is holding {ref}."),
            V("भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Bhejne se pehle {phone} par khabar kar dijiye.",
              "Let me know on {phone} before sending it."),
        ),
    ])


def b_affidavit(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        school=S.pick(rng, E.SCHOOL),
        fee=rupees(rng.choice([150, 250, 400])),
        stamp=rupees(rng.choice([10, 20, 50])),
        ref=S.numeric_code(rng, 6, [6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 4])), **g)


sc_affidavit = Scenario(
    "affidavit_error", "An affidavit typed with the wrong parent name",
    ["organisations", "amounts", "digits", "times", "negation", "self-correction"],
    b_affidavit,
    [
        L(
            V("{greet}, {name} {g_bol}, शपथ-पत्र में नाम ग़लत टाइप हो गया।",
              "{greet}, {name} {g_bol}, shapath-patra mein naam galat type ho gaya.",
              "{greet}, this is {name}; a name has been typed wrong on the affidavit."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {locality} वाले दफ़्तर से बनवाया था।",
              "{d1} ko {locality} waale daftar se banvaaya tha.",
              "On {d1} I had it made at the office in {locality}."),
            V("{name} {g_bol}, {fee} लिए गए, फिर भी ग़लती रह गई।",
              "{name} {g_bol}, {fee} liye gaye, phir bhi galti reh gayi.",
              "This is {name}; {fee} was charged and still a mistake remained."),
        ),
        L(
            V("पर्ची संख्या {ref} है और {stamp} का टिकट लगा था।",
              "Parchi sankhya {ref} hai aur {stamp} ka ticket laga tha.",
              "The slip number is {ref} and a {stamp} stamp was affixed."),
            V("पिता के नाम में एक अक्षर अलग लिखा है।",
              "Pita ke naam mein ek akshar alag likha hai.",
              "One letter in my father name is written differently."),
        ),
        L(
            V("{school} में यही काग़ज़ लगाना है।",
              "{school} mein yahi kaagaz lagaana hai.",
              "This very paper has to be filed at {school}."),
            V("वहाँ नाम मेल नहीं खाएगा, तो लौटा देंगे।",
              "Wahaan naam mel nahin khaayega, to lautaa denge.",
              "If the name does not match there, they will send it back."),
        ),
        OPT(
            V("मैंने लिखकर दिया था, बोलकर नहीं।",
              "Maine likhkar diya tha, bolkar nahin.",
              "I had given it in writing, not by speaking."),
            V("नहीं, सॉरी, पहले बोला था, फिर लिखकर भी दिया था।",
              "Nahin, sorry, pehle bola tha, phir likhkar bhi diya tha.",
              "No, sorry, I first said it and then also gave it in writing."),
        ),
        L(
            V("न आधार में ऐसा लिखा है, न अंक-पत्र में।",
              "Na aadhaar mein aisa likha hai, na ank-patra mein.",
              "It is written like that neither on the identity card nor on the marksheet."),
            V("सब जगह वही सही नाम है।",
              "Sab jagah wahi sahi naam hai.",
              "Everywhere it is the same correct name."),
        ),
        OPT(
            V("दफ़्तर में भीड़ बहुत थी, जल्दी में छपा दिया।",
              "Daftar mein bheed bahut thi, jaldi mein chhapa diya.",
              "There was a big crowd at the office and it was printed in a hurry."),
            V("मैंने वहीं पढ़ लेना चाहिए था।",
              "Maine wahin padh lena chaahiye tha.",
              "I should have read it right there."),
        ),
        OPT(
            V("अगर नया बनाना पड़े, तो मैं बनवा {g_lunga}।",
              "Agar naya banaana pade, to main banvaa {g_lunga}.",
              "If a new one has to be made, I will get it made."),
            V("पर {fee} दोबारा नहीं देना चाहता।",
              "Par {fee} dobaara nahin dena chaahta.",
              "But I do not want to pay {fee} again."),
        ),
        OPT(
            V("{d2} तक {school} में जमा करना है।",
              "{d2} tak {school} mein jama karna hai.",
              "It has to be submitted at {school} by {d2}."),
            V("उसके बाद नाम कट जाएगा।",
              "Uske baad naam kat jaayega.",
              "After that the name will be struck off."),
        ),
        L(
            V("अगर {days} दिन में सुधार नहीं हुआ, तो काग़ज़ बेकार हो जाएगा।",
              "Agar {days} din mein sudhaar nahin hua, to kaagaz bekaar ho jaayega.",
              "If it is not corrected within {days} days, the paper will be useless."),
            V("अगर {time} तक आ {g_sakta}, तो आज ही आ {g_jaunga}।",
              "Agar {time} tak aa {g_sakta}, to aaj hi aa {g_jaunga}.",
              "If I can come by {time}, I will come today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब आना है।",
              "Kripya {phone} par bata dijiye ki kab aana hai.",
              "Please tell me on {phone} when to come."),
            V("तैयार हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Taiyaar ho jaaye to {phone} par khabar kar dijiye.",
              "Once it is ready, let me know on {phone}."),
        ),
    ])


def b_poa(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), village=S.pick(rng, E.VILLAGE),
        relation=S.pick(rng, E.RELATION_M),
        fee=rupees(rng.choice([1500, 2500, 4000])),
        value=S.lakh_amount(rng, 2, 9)[0],
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([5, 7, 10])), **g)


sc_poa = Scenario(
    "power_of_attorney", "Asking what a power of attorney for land needs",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_poa,
    [
        L(
            V("{greet}, {name} {g_bol}, मुख्तारनामा बनवाने के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, mukhtaarnaama banvaane ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about getting a power of attorney made."),
            V("{greet}, मैं {name} {g_bol} {city} से बोल {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {city} se bol {g_raha} hoon.",
              "{greet}, this is {name} speaking from {city}."),
            V("{village} में ज़मीन है, मुझे वहाँ जाना मुश्किल है।",
              "{village} mein zameen hai, mujhe wahaan jaana mushkil hai.",
              "There is land in {village} and going there is hard for me."),
            V("{name} {g_bol}, मेरे {relation} को अधिकार देना {g_chahta}।",
              "{name} {g_bol}, mere {relation} ko adhikaar dena {g_chahta}.",
              "This is {name}; I want to give the authority to my {relation}."),
        ),
        L(
            V("पहले आपने संदर्भ {ref} पर बात की थी।",
              "Pehle aapne sandarbh {ref} par baat ki thi.",
              "You had spoken earlier under reference {ref}."),
            V("ज़मीन की क़ीमत क़रीब {value} है।",
              "Zameen ki keemat kareeb {value} hai.",
              "The land is worth about {value}."),
        ),
        L(
            V("बनवाने का {fee} बताया गया था।",
              "Banvaane ka {fee} bataaya gaya tha.",
              "{fee} was quoted for getting it made."),
            V("उसमें मुद्रांक और पंजीकरण दोनों जुड़े हैं या अलग?",
              "Usmein mudraank aur panjeekaran donon jude hain ya alag?",
              "Does that include both the stamp duty and the registration, or are they separate?"),
        ),
        OPT(
            V("सिर्फ़ खेती सँभालने का अधिकार देना है।",
              "Sirf kheti sanbhaalne ka adhikaar dena hai.",
              "Only the authority to manage the farming is to be given."),
            V("बेचने का अधिकार नहीं देना।",
              "Bechne ka adhikaar nahin dena.",
              "The power to sell is not to be given."),
        ),
        L(
            V("न ज़मीन पर कोई मुक़दमा है, न कोई क़र्ज़ा।",
              "Na zameen par koi muqadma hai, na koi karza.",
              "There is neither a case nor a loan on the land."),
            V("सारे काग़ज़ मेरे नाम ही हैं।",
              "Saare kaagaz mere naam hi hain.",
              "All the papers are in my own name."),
        ),
        OPT(
            V("मैं {city} में नौकरी {g_karta} हूँ, छुट्टी कम मिलती है।",
              "Main {city} mein naukri {g_karta} hoon, chhutti kam milti hai.",
              "I work in {city} and get little leave."),
            V("इसलिए यह काग़ज़ ज़रूरी हो गया है।",
              "Isliye yah kaagaz zaroori ho gaya hai.",
              "So this paper has become necessary."),
        ),
        OPT(
            V("गवाह कितने चाहिए, यह भी बता दीजिए।",
              "Gawaah kitne chaahiye, yah bhi bata dijiye.",
              "Do tell me how many witnesses are needed."),
            V("मैं गाँव से ही ले आ {g_jaunga}।",
              "Main gaanv se hi le aa {g_jaunga}.",
              "I will bring them from the village itself."),
        ),
        OPT(
            V("अगर बाद में रद्द करना हो, तो वह कैसे होता है?",
              "Agar baad mein radd karna ho, to wah kaise hota hai?",
              "If it has to be cancelled later, how is that done?"),
            V("यह पहले से जान लेना {g_chahta}।",
              "Yah pehle se jaan lena {g_chahta}.",
              "I want to know that in advance."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ तैयार हो जाए, तो मैं {d1} को आ {g_jaunga}।",
              "Agar {days} din mein kaagaz taiyaar ho jaaye, to main {d1} ko aa {g_jaunga}.",
              "If the paper is ready within {days} days, I will come on {d1}."),
            V("अगर {fee} से ज़्यादा लगे, तो मुझे पहले बता दीजिए।",
              "Agar {fee} se zyaada lage, to mujhe pehle bata dijiye.",
              "If it costs more than {fee}, tell me beforehand."),
        ),
        L(
            V("कृपया {phone} पर काग़ज़ों की सूची भेज दीजिए।",
              "Kripya {phone} par kaagazon ki soochi bhej dijiye.",
              "Please send the list of papers to {phone}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


SCENARIOS = [sc_consumer, sc_rti, sc_affidavit, sc_poa]
