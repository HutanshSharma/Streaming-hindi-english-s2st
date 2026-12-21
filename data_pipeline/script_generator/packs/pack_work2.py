# Work, second set: gratuity, medical cover, notice period, invoices, wages.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_gratuity(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 15, 60)
    amt = rng.choice([84000, 126000, 175000, 240000])
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        job=S.pick(rng, E.JOB_TITLE),
        gratuity=rupees(amt), wrong=rupees(amt - rng.choice([6000, 12000, 20000])),
        salary=rupees(rng.choice([24000, 32000, 45000])),
        emp=S.numeric_code(rng, 7, [3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(6, 24)),
        months=small(rng.randrange(2, 11)),
        days=small(rng.choice([15, 21, 30])), **g)


sc_gratuity = Scenario(
    "gratuity_claim", "Gratuity not paid months after retirement",
    ["amounts", "organisations", "numbers", "digits", "negation", "self-correction"],
    b_gratuity,
    [
        L(
            V("{greet}, {name} {g_bol}, उपदान की रक़म को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, updaan ki rakam ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about my gratuity."),
            V("{greet}, मैं {name} {g_bol} {city} से, {company} में {job} {g_tha}।",
              "{greet}, main {name} {g_bol} {city} se, {company} mein {job} {g_tha}.",
              "{greet}, this is {name} from {city}; I was {job} at {company}."),
            V("कर्मचारी संख्या {emp} है, {d1} को सेवा पूरी हुई थी।",
              "Karmchaari sankhya {emp} hai, {d1} ko seva poori hui thi.",
              "My employee number is {emp}, and my service ended on {d1}."),
            V("{name} {g_bol}, {years} साल काम करने के बाद भी पैसा नहीं मिला।",
              "{name} {g_bol}, {years} saal kaam karne ke baad bhi paisa nahin mila.",
              "This is {name}; even after {years} years of work the money has not come."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और {years} साल की सेवा रही है।",
              "Karmchaari sankhya {emp} hai aur {years} saal ki seva rahi hai.",
              "The employee number is {emp} and the service was {years} years."),
            V("आख़िरी वेतन {salary} था, उसी पर हिसाब बनना है।",
              "Aakhiri vetan {salary} tha, usi par hisaab banna hai.",
              "The last salary was {salary}, and the calculation has to be on that."),
        ),
        L(
            V("हिसाब से {gratuity} बनते हैं, यह मैंने ख़ुद जोड़ा है।",
              "Hisaab se {gratuity} bante hain, yah maine khud joda hai.",
              "By my calculation it comes to {gratuity}; I have worked it out myself."),
            V("{wrong} बताया गया था, नहीं, सॉरी, {gratuity} बनना चाहिए।",
              "{wrong} bataaya gaya tha, nahin, sorry, {gratuity} banna chaahiye.",
              "{wrong} was quoted — no, sorry, it should come to {gratuity}."),
        ),
        OPT(
            V("{months} महीने हो गए, दफ़्तर से कोई जवाब नहीं आता।",
              "{months} mahine ho gaye, daftar se koi jawaab nahin aata.",
              "{months} months have passed and no answer comes from the office."),
            V("{d2} को भी लिखकर दिया था, उसकी भी पावती नहीं मिली।",
              "{d2} ko bhi likhkar diya tha, uski bhi paavti nahin mili.",
              "I gave it in writing on {d2} as well, and got no acknowledgement."),
        ),
        L(
            V("मेरे ऊपर न कोई वसूली है, न कंपनी का कोई सामान बाक़ी है।",
              "Mere oopar na koi vasooli hai, na company ka koi saamaan baaki hai.",
              "There is no recovery against me, and no company property is left with me."),
            V("{emp} पर कभी कोई शिकायत दर्ज नहीं हुई, रिकॉर्ड साफ़ है।",
              "{emp} par kabhi koi shikaayat darj nahin hui, record saaf hai.",
              "No complaint was ever recorded against {emp}; the record is clean."),
        ),
        OPT(
            V("{company} में {years} साल बिना छुट्टी लिए काम किया।",
              "{company} mein {years} saal bina chhutti liye kaam kiya.",
              "I worked {years} years at {company} without taking leave."),
            V("आख़िरी दिन तक पूरी ड्यूटी दी, यह रिकॉर्ड में है।",
              "Aakhiri din tak poori duty di, yah record mein hai.",
              "I gave full duty until the last day, and that is on record."),
        ),
        OPT(
            V("घर में दवा का ख़र्च चल रहा है, {gratuity} की ज़रूरत है।",
              "Ghar mein dawa ka kharch chal raha hai, {gratuity} ki zaroorat hai.",
              "There are medical expenses at home, and {gratuity} is needed."),
            V("और कोई आमदनी अब बची नहीं है।",
              "Aur koi aamdani ab bachi nahin hai.",
              "There is no other income left now."),
        ),
        OPT(
            V("अगर हिसाब {wrong} ही बनता है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar hisaab {wrong} hi banta hai, to kaagaz par dikha dijiye.",
              "If the calculation really is {wrong}, show it to me on paper."),
            V("{salary} पर कैसे जोड़ा गया, वह भी बता दीजिए।",
              "{salary} par kaise joda gaya, wah bhi bata dijiye.",
              "Also tell me how it was worked out on {salary}."),
        ),
        L(
            V("अगर {days} दिन में भुगतान नहीं हुआ, तो मुझे श्रम विभाग जाना पड़ेगा।",
              "Agar {days} din mein bhugtaan nahin hua, to mujhe shram vibhaag jaana padega.",
              "If payment is not made within {days} days, I will have to go to the labour department."),
            V("अगर {gratuity} पर सहमति हो जाए, तो मैं और कुछ नहीं माँग {g_dunga}।",
              "Agar {gratuity} par sehmati ho jaaye, to main aur kuch nahin maang {g_dunga}.",
              "If {gratuity} is agreed, I will ask for nothing more."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {emp} par kya hisaab bana.",
              "Please tell me on {phone} what calculation has been made on {emp}."),
            V("भुगतान होते ही {phone} पर ख़बर कर दीजिए।",
              "Bhugtaan hote hi {phone} par khabar kar dijiye.",
              "As soon as payment is made, let me know on {phone}."),
        ),
    ])


def b_esi(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), hospital=S.pick(rng, E.HOSPITAL),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        bill=rupees(rng.choice([18000, 32000, 54000, 76000])),
        paid=rupees(rng.choice([6000, 12000, 20000])),
        ins=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([7, 10, 15])),
        months=small(rng.randrange(6, 40)),
        relation=S.pick(rng, E.RELATION_F), **g)


sc_esi = Scenario(
    "medical_cover", "A workplace medical cover that refused a hospital bill",
    ["amounts", "organisations", "digits", "dates", "negation", "condition"],
    b_esi,
    [
        L(
            V("{greet}, {name} {g_bol}, इलाज के ख़र्च को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, ilaaj ke kharch ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about treatment expenses."),
            V("{greet}, मैं {name} {g_bol} {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein {job} hoon.",
              "{greet}, this is {name}; I am {job} at {company}."),
            V("बीमा संख्या {ins} है, {d1} को भर्ती होना पड़ा था।",
              "Beema sankhya {ins} hai, {d1} ko bharti hona pada tha.",
              "The insurance number is {ins}; I had to be admitted on {d1}."),
            V("{name} {g_bol}, {hospital} का {bill} का बिल बना है।",
              "{name} {g_bol}, {hospital} ka {bill} ka bill bana hai.",
              "This is {name}; a bill of {bill} has been made at {hospital}."),
        ),
        L(
            V("बीमा संख्या {ins} है और {months} महीने से कटौती हो रही है।",
              "Beema sankhya {ins} hai aur {months} mahine se katauti ho rahi hai.",
              "The insurance number is {ins} and deductions have been made for {months} months."),
            V("{hospital} में {d1} को भर्ती {g_hua} {g_tha}, पर्चा मेरे पास है।",
              "{hospital} mein {d1} ko bharti {g_hua} {g_tha}, parcha mere paas hai.",
              "I was admitted at {hospital} on {d1}, and I have the slip."),
        ),
        L(
            V("कुल बिल {bill} का है, जिसमें से सिर्फ़ {paid} मिला है।",
              "Kul bill {bill} ka hai, jismein se sirf {paid} mila hai.",
              "The total bill is {bill}, of which only {paid} has been given."),
            V("बाक़ी रक़म किस आधार पर काटी गई, कोई बताता नहीं।",
              "Baaki rakam kis aadhaar par kaati gayi, koi bataata nahin.",
              "Nobody says on what basis the rest was cut."),
        ),
        OPT(
            V("मेरी {relation} को भी इसी में शामिल बताया गया था।",
              "Meri {relation} ko bhi isi mein shaamil bataaya gaya tha.",
              "My {relation} was said to be covered under this as well."),
            V("{d2} को दोबारा जाँच करवानी है, ख़र्च फिर लगेगा।",
              "{d2} ko dobaara jaanch karvaani hai, kharch phir lagega.",
              "Another test is due on {d2}, and there will be expense again."),
        ),
        L(
            V("मैंने न कोई जानकारी छिपाई, न पहले से कोई बीमारी थी।",
              "Maine na koi jaankaari chhupaai, na pehle se koi beemaari thi.",
              "I concealed no information, and there was no pre-existing illness."),
            V("{ins} पर पहले कभी कोई दावा नहीं किया था।",
              "{ins} par pehle kabhi koi daava nahin kiya tha.",
              "I had never made a claim on {ins} before."),
        ),
        OPT(
            V("{company} का दफ़्तर कहता है कि यह उनका काम नहीं।",
              "{company} ka daftar kehta hai ki yah unka kaam nahin.",
              "The office at {company} says this is not their job."),
            V("{hospital} कहता है कि पैसा सीधे उन्हें आना था।",
              "{hospital} kehta hai ki paisa seedha unhen aana tha.",
              "{hospital} says the money was to come directly to them."),
        ),
        OPT(
            V("{bill} में से ज़्यादातर दवा और जाँच का ही ख़र्च है।",
              "{bill} mein se zyaadatar dawa aur jaanch ka hi kharch hai.",
              "Most of {bill} is the cost of medicine and tests."),
            V("कमरे का किराया भी तय दर से ज़्यादा नहीं लिया गया।",
              "Kamre ka kiraaya bhi tay dar se zyaada nahin liya gaya.",
              "The room charge was not above the fixed rate either."),
        ),
        OPT(
            V("सारे बिल और पर्चे {phone} पर भेज {g_sakta}।",
              "Saare bill aur parche {phone} par bhej {g_sakta}.",
              "I can send all the bills and slips to {phone}."),
            V("अगर कोई काग़ज़ कम है, तो आज ही पूरा कर {g_dunga}।",
              "Agar koi kaagaz kam hai, to aaj hi poora kar {g_dunga}.",
              "If any paper is missing, I will complete it today itself."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी रक़म नहीं आई, तो मुझे शिकायत करनी पड़ेगी।",
              "Agar {days} din mein baaki rakam nahin aayi, to mujhe shikaayat karni padegi.",
              "If the rest of the amount does not come within {days} days, I will have to complain."),
            V("अगर {bill} का पूरा हिसाब मिल जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {bill} ka poora hisaab mil jaaye, to baat yahin khatm ho jaayegi.",
              "If I get the full accounting for {bill}, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ins} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ins} par kya tay hua.",
              "Please tell me on {phone} what has been decided on {ins}."),
            V("रक़म आते ही {phone} पर ख़बर कर दीजिए।",
              "Rakam aate hi {phone} par khabar kar dijiye.",
              "As soon as the amount comes, let me know on {phone}."),
        ),
    ])


def b_notice(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 45)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), other=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        salary=rupees(rng.choice([38000, 52000, 68000, 90000])),
        cut=rupees(rng.choice([18000, 26000, 40000])),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([30, 45, 60, 90])),
        weeks=small(rng.randrange(2, 8)), **g)


sc_notice = Scenario(
    "notice_period", "A notice period being counted differently by the employer",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_notice,
    [
        L(
            V("{greet}, {name} {g_bol}, नोटिस अवधि को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, notice avadhi ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about the notice period."),
            V("{greet}, मैं {name} {g_bol} {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein {job} hoon.",
              "{greet}, this is {name}; I am {job} at {company}."),
            V("{d1} को इस्तीफ़ा दिया था, कर्मचारी संख्या {emp} है।",
              "{d1} ko isteefa diya tha, karmchaari sankhya {emp} hai.",
              "I resigned on {d1}; my employee number is {emp}."),
            V("{name} {g_bol}, {days} दिन की अवधि बताई गई थी।",
              "{name} {g_bol}, {days} din ki avadhi bataayi gayi thi.",
              "This is {name}; a period of {days} days was stated."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और इस्तीफ़ा {d1} को दिया था।",
              "Karmchaari sankhya {emp} hai aur isteefa {d1} ko diya tha.",
              "The employee number is {emp} and the resignation was given on {d1}."),
            V("अनुबंध में {days} दिन लिखे हैं, उससे ज़्यादा नहीं।",
              "Anubandh mein {days} din likhe hain, usse zyaada nahin.",
              "The contract says {days} days, and no more."),
        ),
        L(
            V("अब {cut} काटने की बात हो रही है, जो मुझे समझ नहीं आ रहा।",
              "Ab {cut} kaatne ki baat ho rahi hai, jo mujhe samajh nahin aa raha.",
              "Now there is talk of deducting {cut}, which I do not follow."),
            V("वेतन {salary} है, उस पर {cut} कैसे बनता है?",
              "Vetan {salary} hai, us par {cut} kaise banta hai?",
              "The salary is {salary}; how does {cut} work out on that?"),
        ),
        OPT(
            V("{other} में {d2} से काम शुरू करना है, तारीख़ तय हो चुकी है।",
              "{other} mein {d2} se kaam shuru karna hai, taareekh tay ho chuki hai.",
              "I have to start at {other} from {d2}, and the date is fixed."),
            V("अगर काग़ज़ देर से मिले, तो वह मौक़ा भी चला जाएगा।",
              "Agar kaagaz der se mile, to wah mauka bhi chala jaayega.",
              "If the papers come late, that chance will be lost too."),
        ),
        L(
            V("मैंने न कोई छुट्टी बाक़ी रखी, न कोई काम अधूरा छोड़ा।",
              "Maine na koi chhutti baaki rakhi, na koi kaam adhoora chhoda.",
              "I have left no leave outstanding and no work unfinished."),
            V("{emp} पर कोई वसूली या शिकायत दर्ज नहीं है।",
              "{emp} par koi vasooli ya shikaayat darj nahin hai.",
              "There is no recovery or complaint recorded against {emp}."),
        ),
        OPT(
            V("{weeks} हफ़्ते से मानव संसाधन विभाग जवाब नहीं दे रहा।",
              "{weeks} hafte se maanav sansaadhan vibhaag jawaab nahin de raha.",
              "The human resources department has not replied for {weeks} weeks."),
            V("हर बार कहा जाता है कि ऊपर से मंज़ूरी बाक़ी है।",
              "Har baar kaha jaata hai ki oopar se manzoori baaki hai.",
              "Every time I am told approval from above is pending."),
        ),
        OPT(
            V("{company} में मैंने पूरी ज़िम्मेदारी सौंप दी है।",
              "{company} mein maine poori zimmedaari saunp di hai.",
              "I have handed over all my responsibilities at {company}."),
            V("जिसे काम दिया है, वह {d1} से ही संभाल रहा है।",
              "Jise kaam diya hai, wah {d1} se hi sambhaal raha hai.",
              "The person I handed over to has been managing since {d1}."),
        ),
        OPT(
            V("अगर {cut} सच में बनता है, तो गणना दिखा दीजिए।",
              "Agar {cut} sach mein banta hai, to ganana dikha dijiye.",
              "If {cut} really is due, please show me the calculation."),
            V("दिख जाए तो मैं {salary} में से कटवा {g_lunga}।",
              "Dikh jaaye to main {salary} mein se katva {g_lunga}.",
              "If it is shown, I will have it deducted from {salary}."),
        ),
        L(
            V("अगर {days} दिन पूरे हो चुके हैं, तो काग़ज़ रोकना ठीक नहीं।",
              "Agar {days} din poore ho chuke hain, to kaagaz rokna theek nahin.",
              "If {days} days are complete, holding the papers is not right."),
            V("अगर {d2} तक काग़ज़ मिल जाएँ, तो कोई विवाद नहीं रहेगा।",
              "Agar {d2} tak kaagaz mil jaayen, to koi vivaad nahin rahega.",
              "If the papers come by {d2}, there will be no dispute left."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} का हिसाब कब बनेगा।",
              "Kripya {phone} par bata dijiye ki {emp} ka hisaab kab banega.",
              "Please tell me on {phone} when the settlement for {emp} will be made."),
            V("काग़ज़ तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Kaagaz taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as the papers are ready, let me know on {phone}."),
        ),
    ])


def b_invoice(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 15, 60)
    amt = rng.choice([32000, 48000, 72000, 95000])
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        job=S.pick(rng, E.JOB_TITLE),
        amount=rupees(amt), part=rupees(amt // 2),
        rate=percent(rng.choice([10, 20])),
        inv=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 8)),
        days=small(rng.choice([15, 21, 30, 45])), **g)


sc_invoice = Scenario(
    "freelance_invoice", "A freelance invoice unpaid for months",
    ["amounts", "organisations", "digits", "dates", "negation", "condition"],
    b_invoice,
    [
        L(
            V("{greet}, {name} {g_bol}, एक बिल के भुगतान के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, ek bill ke bhugtaan ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about payment of an invoice."),
            V("{greet}, मैं {name} {g_bol}, {company} के लिए काम किया था।",
              "{greet}, main {name} {g_bol}, {company} ke liye kaam kiya tha.",
              "{greet}, this is {name}; I did work for {company}."),
            V("बिल संख्या {inv} है, {d1} को भेजा था।",
              "Bill sankhya {inv} hai, {d1} ko bheja tha.",
              "The invoice number is {inv}; I sent it on {d1}."),
            V("{name} {g_bol}, {months} महीने से {amount} बाक़ी पड़े हैं।",
              "{name} {g_bol}, {months} mahine se {amount} baaki pade hain.",
              "This is {name}; {amount} has been outstanding for {months} months."),
        ),
        L(
            V("बिल {inv} है और रक़म {amount} की है।",
              "Bill {inv} hai aur rakam {amount} ki hai.",
              "The invoice is {inv} and the amount is {amount}."),
            V("{d1} को भेजा था, पावती भी मिल गई थी।",
              "{d1} ko bheja tha, paavti bhi mil gayi thi.",
              "I sent it on {d1}, and I did get an acknowledgement."),
        ),
        L(
            V("काम {d1} से पहले पूरा हो चुका था, कुछ बाक़ी नहीं था।",
              "Kaam {d1} se pehle poora ho chuka tha, kuch baaki nahin tha.",
              "The work was complete before {d1}; nothing was left."),
            V("{company} ने काम पर कोई आपत्ति नहीं जताई थी।",
              "{company} ne kaam par koi aapatti nahin jataai thi.",
              "{company} raised no objection to the work."),
        ),
        OPT(
            V("{rate} कर भी काट लीजिए, उस पर मुझे कोई एतराज़ नहीं।",
              "{rate} kar bhi kaat lijiye, us par mujhe koi etraaz nahin.",
              "Deduct the tax at {rate} as well; I have no objection to that."),
            V("कम से कम {part} ही भिजवा दीजिए, बाक़ी बाद में।",
              "Kam se kam {part} hi bhijva dijiye, baaki baad mein.",
              "Please send at least {part}, and the rest later."),
        ),
        L(
            V("मैंने न काम अधूरा छोड़ा, न कभी तारीख़ टाली।",
              "Maine na kaam adhoora chhoda, na kabhi taareekh taali.",
              "I did not leave the work unfinished, and never put off a date."),
            V("{inv} में कोई रक़म बढ़ाकर नहीं लिखी गई।",
              "{inv} mein koi rakam badhaakar nahin likhi gayi.",
              "No amount has been inflated on {inv}."),
        ),
        OPT(
            V("{city} से बार-बार फ़ोन करना भी अब मुश्किल लगता है।",
              "{city} se baar-baar phone karna bhi ab mushkil lagta hai.",
              "Ringing again and again from {city} now feels difficult too."),
            V("हर बार कहा जाता है कि अगले हफ़्ते हो जाएगा।",
              "Har baar kaha jaata hai ki agle hafte ho jaayega.",
              "Every time I am told it will be done next week."),
        ),
        OPT(
            V("इसी काम के भरोसे मैंने दूसरा काम मना किया था।",
              "Isi kaam ke bharose maine doosra kaam mana kiya tha.",
              "Counting on this work, I refused another job."),
            V("{amount} मेरे लिए छोटी रक़म नहीं है।",
              "{amount} mere liye chhoti rakam nahin hai.",
              "{amount} is not a small sum for me."),
        ),
        OPT(
            V("अगर {inv} दोबारा भेजना हो तो {phone} पर बता दीजिए।",
              "Agar {inv} dobaara bhejna ho to {phone} par bata dijiye.",
              "If {inv} needs to be sent again, tell me on {phone}."),
            V("बैंक का विवरण भी दोबारा भेज {g_sakta}।",
              "Bank ka vivaran bhi dobaara bhej {g_sakta}.",
              "I can send the bank details again as well."),
        ),
        L(
            V("अगर {days} दिन में {amount} नहीं आए, तो मुझे नोटिस भेजना पड़ेगा।",
              "Agar {days} din mein {amount} nahin aaye, to mujhe notice bhejna padega.",
              "If {amount} does not come within {days} days, I will have to send a notice."),
            V("अगर {d2} तक भुगतान हो जाए, तो आगे भी काम कर {g_dunga}।",
              "Agar {d2} tak bhugtaan ho jaaye, to aage bhi kaam kar {g_dunga}.",
              "If payment is made by {d2}, I will go on working with you."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {inv} कब तक निपटेगा।",
              "Kripya {phone} par bata dijiye ki {inv} kab tak niptega.",
              "Please tell me on {phone} by when {inv} will be settled."),
            V("भुगतान होते ही {phone} पर ख़बर कर दीजिए।",
              "Bhugtaan hote hi {phone} par khabar kar dijiye.",
              "As soon as payment is made, let me know on {phone}."),
        ),
    ])


def b_wages(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        village=S.pick(rng, E.VILLAGE),
        daily=rupees(rng.choice([420, 500, 580, 650])),
        total=rupees(rng.choice([8400, 12500, 17400])),
        paid=rupees(rng.choice([3000, 5000, 8000])),
        workers=small(rng.choice([6, 9, 12, 18])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        worked=small(rng.randrange(12, 30)),
        days=small(rng.choice([3, 5, 7])),
        contractor=S.person(rng, "m"), **g)


sc_wages = Scenario(
    "labour_wages", "Site wages paid in part after the work is finished",
    ["amounts", "numbers", "names", "places", "negation", "self-correction"],
    b_wages,
    [
        L(
            V("{greet}, {name} {g_bol}, मज़दूरी के पैसे को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, mazdoori ke paise ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about wages."),
            V("{greet}, मैं {name} {g_bol} {village} से, {company} की साइट पर काम किया था।",
              "{greet}, main {name} {g_bol} {village} se, {company} ki site par kaam kiya tha.",
              "{greet}, this is {name} from {village}; I worked on {company}'s site."),
            V("{worked} दिन काम किया, पर पूरा पैसा नहीं मिला।",
              "{worked} din kaam kiya, par poora paisa nahin mila.",
              "I worked {worked} days, but did not get the full money."),
            V("{name} {g_bol}, ठेकेदार {contractor} ने {d1} को हिसाब करना था।",
              "{name} {g_bol}, thekedaar {contractor} ne {d1} ko hisaab karna tha.",
              "This is {name}; the contractor {contractor} was to settle up on {d1}."),
        ),
        L(
            V("दिन का {daily} तय हुआ था, और {worked} दिन काम हुआ।",
              "Din ka {daily} tay hua tha, aur {worked} din kaam hua.",
              "{daily} a day was settled, and {worked} days of work was done."),
            V("इस हिसाब से {total} बनते हैं, यह मैंने ख़ुद जोड़ा है।",
              "Is hisaab se {total} bante hain, yah maine khud joda hai.",
              "By this reckoning it comes to {total}; I have added it up myself."),
        ),
        L(
            V("अब तक सिर्फ़ {paid} मिले हैं, बाक़ी रुका हुआ है।",
              "Ab tak sirf {paid} mile hain, baaki ruka hua hai.",
              "So far only {paid} has come, and the rest is held up."),
            V("{paid} मिले थे, नहीं, सॉरी, उसमें से कुछ और कट गया था।",
              "{paid} mile the, nahin, sorry, usmein se kuch aur kat gaya tha.",
              "{paid} came — no, sorry, something more had been cut out of it."),
        ),
        OPT(
            V("हमारे साथ {workers} लोग थे, सबका यही हाल है।",
              "Hamaare saath {workers} log the, sabka yahi haal hai.",
              "There were {workers} of us, and it is the same for everyone."),
            V("सब {village} से रोज़ आते-जाते थे।",
              "Sab {village} se roz aate-jaate the.",
              "Everyone travelled from {village} and back each day."),
        ),
        L(
            V("हमने न कोई दिन छोड़ा, न काम में कोई कमी रखी।",
              "Humne na koi din chhoda, na kaam mein koi kami rakhi.",
              "We missed no day, and we were not careless in the work."),
            V("{contractor} ने भी काम पर कभी शिकायत नहीं की।",
              "{contractor} ne bhi kaam par kabhi shikaayat nahin ki.",
              "{contractor} never complained about the work either."),
        ),
        OPT(
            V("{d2} को फिर जाने को कहा गया, कोई नहीं मिला।",
              "{d2} ko phir jaane ko kaha gaya, koi nahin mila.",
              "We were told to come again on {d2}, and nobody was there."),
            V("अब {contractor} का फ़ोन भी नहीं लगता।",
              "Ab {contractor} ka phone bhi nahin lagta.",
              "Now {contractor}'s phone does not connect either."),
        ),
        OPT(
            V("{city} में रहना महँगा है, रोज़ का ख़र्च निकालना मुश्किल है।",
              "{city} mein rehna mehnga hai, roz ka kharch nikaalna mushkil hai.",
              "Living in {city} is expensive, and meeting daily costs is hard."),
            V("घर में सब इसी कमाई पर चलते हैं।",
              "Ghar mein sab isi kamaai par chalte hain.",
              "Everyone at home lives on these earnings."),
        ),
        OPT(
            V("हाज़िरी की कॉपी हमारे पास है, {worked} दिन दर्ज हैं।",
              "Haazri ki copy hamaare paas hai, {worked} din darj hain.",
              "We have the attendance book, and {worked} days are recorded."),
            V("{daily} की दर पर भी किसी ने एतराज़ नहीं किया था।",
              "{daily} ki dar par bhi kisi ne etraaz nahin kiya tha.",
              "Nobody had objected to the rate of {daily} either."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी पैसा नहीं मिला, तो हम श्रम दफ़्तर जाएँगे।",
              "Agar {days} din mein baaki paisa nahin mila, to hum shram daftar jaayenge.",
              "If the rest of the money does not come within {days} days, we will go to the labour office."),
            V("अगर {total} का पूरा हिसाब हो जाए, तो कोई झगड़ा नहीं रहेगा।",
              "Agar {total} ka poora hisaab ho jaaye, to koi jhagda nahin rahega.",
              "If the full account of {total} is settled, there will be no quarrel."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि बाक़ी पैसा कब मिलेगा।",
              "Kripya {phone} par bata dijiye ki baaki paisa kab milega.",
              "Please tell me on {phone} when the rest of the money will come."),
            V("{contractor} से बात करके {phone} पर ख़बर कर दीजिए।",
              "{contractor} se baat karke {phone} par khabar kar dijiye.",
              "Speak to {contractor} and let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_gratuity, sc_esi, sc_notice, sc_invoice, sc_wages]
