# Work, fifth set: internship stipend, apprentice registration, contract labour, night allowance.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_stipend(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        job=S.pick(rng, E.JOB_TITLE),
        stipend=rupees(rng.choice([8000, 12000, 15000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_stipend = Scenario(
    "internship_stipend", "An internship stipend unpaid for months",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_stipend,
    [
        L(
            V("{greet}, {name} {g_bol}, इंटर्नशिप का वज़ीफ़ा नहीं आया।",
              "{greet}, {name} {g_bol}, internship ka wazeefa nahin aaya.",
              "{greet}, this is {name}; the internship stipend has not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, पत्र {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, patra {ref} mera hai.",
              "{greet}, this is {name} from {city}; letter {ref} is mine."),
            V("{d1} से {company} में {job} के तौर पर काम कर {g_raha} हूँ।",
              "{d1} se {company} mein {job} ke taur par kaam kar {g_raha} hoon.",
              "Since {d1} I have been working at {company} as a {job}."),
            V("{name} {g_bol}, {months} महीने का {stipend} बाक़ी है।",
              "{name} {g_bol}, {months} maheene ka {stipend} baaki hai.",
              "This is {name}; {stipend} for {months} months is outstanding."),
        ),
        L(
            V("पत्र संख्या {ref} है और उसमें {stipend} लिखा है।",
              "Patra sankhya {ref} hai aur usmein {stipend} likha hai.",
              "The letter number is {ref} and it states {stipend}."),
            V("खाता संख्या {acct} दफ़्तर में दे {g_chuka} हूँ।",
              "Khaata sankhya {acct} daftar mein de {g_chuka} hoon.",
              "I have already given account number {acct} at the office."),
        ),
        L(
            V("रोज़ हाज़िरी लगती है, एक दिन भी नहीं छोड़ा।",
              "Roz haazri lagti hai, ek din bhi nahin chhoda.",
              "Attendance is marked daily and I have not missed a day."),
            V("काम का ब्योरा भी हर हफ़्ते जमा {g_karta} हूँ।",
              "Kaam ka byora bhi har hafte jama {g_karta} hoon.",
              "I also submit a weekly work report."),
        ),
        OPT(
            V("कॉलेज में भी यही काग़ज़ दिखाना है।",
              "College mein bhi yahi kaagaz dikhaana hai.",
              "The same paper has to be shown at college too."),
            V("बिना भुगतान के वे नहीं मानेंगे।",
              "Bina bhugtaan ke ve nahin maanenge.",
              "Without payment they will not accept it."),
        ),
        L(
            V("न मैंने छुट्टी ली, न काम छोड़ा।",
              "Na maine chhutti li, na kaam chhoda.",
              "I took no leave and left no work undone."),
            V("{ref} में कहीं नहीं लिखा कि पैसा बाद में मिलेगा।",
              "{ref} mein kahin nahin likha ki paisa baad mein milega.",
              "Nowhere in {ref} does it say the money will come later."),
        ),
        OPT(
            V("लेखा विभाग में दो बार पूछ {g_chuka} हूँ।",
              "Lekha vibhaag mein do baar poochh {g_chuka} hoon.",
              "I have asked at the accounts department twice."),
            V("वहाँ कहा जाता है कि मंज़ूरी बाक़ी है।",
              "Wahaan kaha jaata hai ki manzoori baaki hai.",
              "There I am told the approval is pending."),
        ),
        OPT(
            V("आने-जाने का ख़र्च भी अपनी जेब से कर {g_raha} हूँ।",
              "Aane-jaane ka kharch bhi apni jeb se kar {g_raha} hoon.",
              "I am also paying the travel cost from my own pocket."),
            V("महीने का यह बड़ा बोझ बन जाता है।",
              "Maheene ka yah bada bojh ban jaata hai.",
              "It becomes a big load each month."),
        ),
        OPT(
            V("अगर एक महीने का भी आ जाए, तो राहत हो जाएगी।",
              "Agar ek maheene ka bhi aa jaaye, to raahat ho jaayegi.",
              "If even one month comes through, it will be a relief."),
            V("बाक़ी बाद में ले {g_lunga}।",
              "Baaki baad mein le {g_lunga}.",
              "I will take the rest later."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो मैं कॉलेज में बता {g_dunga}।",
              "Agar {days} din mein paisa nahin aaya, to main college mein bata {g_dunga}.",
              "If the money does not come within {days} days, I will report it at college."),
            V("अगर {d2} तक {acct} में आ जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {d2} tak {acct} mein aa jaaye, to mujhe koi shikaayat nahin.",
              "If it reaches {acct} by {d2}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि मंज़ूरी किसके पास है।",
              "Kripya {phone} par bata dijiye ki manzoori kiske paas hai.",
              "Please tell me on {phone} who is holding the approval."),
            V("पैसा जाते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa jaate hi {phone} par khabar kar dijiye.",
              "As soon as the money goes out, let me know on {phone}."),
        ),
    ])


def b_apprentice(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        dept=S.pick(rng, E.DEPARTMENT),
        ref=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([12, 18, 24])),
        weeks=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_apprentice = Scenario(
    "apprentice_registration", "An apprentice registration not showing on the portal",
    ["organisations", "dates", "numbers", "digits", "negation", "condition"],
    b_apprentice,
    [
        L(
            V("{greet}, {name} {g_bol}, प्रशिक्षु पंजीकरण पोर्टल पर नहीं दिख रहा।",
              "{greet}, {name} {g_bol}, prashikshu panjeekaran portal par nahin dikh raha.",
              "{greet}, this is {name}; my apprentice registration does not show on the portal."),
            V("{greet}, मैं {name} {g_bol} {city} से, पंजीकरण {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, panjeekaran {ref} mera hai.",
              "{greet}, this is {name} from {city}; registration {ref} is mine."),
            V("{d1} को {company} में जुड़ा था।",
              "{d1} ko {company} mein juda tha.",
              "On {d1} I joined {company}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, नाम नहीं चढ़ा।",
              "{name} {g_bol}, {weeks} hafte ho gaye, naam nahin chadha.",
              "This is {name}; {weeks} weeks have passed and the name is not entered."),
        ),
        L(
            V("पंजीकरण संख्या {ref} है और {dept} के पोर्टल पर है।",
              "Panjeekaran sankhya {ref} hai aur {dept} ke portal par hai.",
              "The registration number is {ref} and it is on the {dept} portal."),
            V("प्रशिक्षण {months} महीने का है।",
              "Prashikshan {months} maheene ka hai.",
              "The training is for {months} months."),
        ),
        L(
            V("कंपनी कहती है कि उसने अपनी तरफ़ से भेज दिया है।",
              "Company kehti hai ki usne apni taraf se bhej diya hai.",
              "The company says it has sent it from their side."),
            V("पोर्टल पर कुछ नहीं दिखता, यही दिक़्क़त है।",
              "Portal par kuch nahin dikhta, yahi diqqat hai.",
              "Nothing shows on the portal, and that is the problem."),
        ),
        OPT(
            V("बिना पंजीकरण के वज़ीफ़ा भी नहीं आएगा।",
              "Bina panjeekaran ke wazeefa bhi nahin aayega.",
              "Without the registration the stipend will not come either."),
            V("प्रमाणपत्र भी बाद में नहीं मिलेगा।",
              "Pramaanpatra bhi baad mein nahin milega.",
              "The certificate will not come later either."),
        ),
        L(
            V("न आधार में कोई ग़लती है, न अंक-पत्र में।",
              "Na aadhaar mein koi galti hai, na ank-patra mein.",
              "There is no error in the identity card nor in the marksheet."),
            V("{ref} में सब सही भरा था।",
              "{ref} mein sab sahi bhara tha.",
              "Everything in {ref} was filled correctly."),
        ),
        OPT(
            V("साथ के दो लड़कों का नाम चढ़ चुका है।",
              "Saath ke do ladkon ka naam chadh chuka hai.",
              "Two other lads with me have already been entered."),
            V("उनका काग़ज़ उसी दिन गया था।",
              "Unka kaagaz usi din gaya tha.",
              "Their paper went on the same day."),
        ),
        OPT(
            V("अगर दोबारा भरना पड़े, तो मैं भर {g_dunga}।",
              "Agar dobaara bharna pade, to main bhar {g_dunga}.",
              "If it has to be filled again, I will fill it."),
            V("बस बता दीजिए कि कहाँ से शुरू करूँ।",
              "Bas bata dijiye ki kahaan se shuru karoon.",
              "Just tell me where to start."),
        ),
        OPT(
            V("{d2} तक पंजीकरण की सीमा है।",
              "{d2} tak panjeekaran ki seema hai.",
              "The registration window is open till {d2}."),
            V("उसके बाद यह साल निकल जाएगा।",
              "Uske baad yah saal nikal jaayega.",
              "After that this year will be lost."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं चढ़ा, तो मुझे शिकायत दर्ज करानी पड़ेगी।",
              "Agar {days} din mein naam nahin chadha, to mujhe shikaayat darj karaani padegi.",
              "If the name is not entered within {days} days, I will have to register a complaint."),
            V("अगर {ref} पोर्टल पर दिख जाए, तो मेरा काम बन जाएगा।",
              "Agar {ref} portal par dikh jaaye, to mera kaam ban jaayega.",
              "If {ref} shows on the portal, my work is done."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} कहाँ अटका है।",
              "Kripya {phone} par bata dijiye ki {ref} kahaan atka hai.",
              "Please tell me on {phone} where {ref} is stuck."),
            V("चढ़ जाए तो {phone} पर ख़बर कर दीजिए।",
              "Chadh jaaye to {phone} par khabar kar dijiye.",
              "Once it is entered, let me know on {phone}."),
        ),
    ])


def b_contract(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        job=S.pick(rng, E.JOB_TITLE),
        wage=rupees(rng.choice([480, 560, 640])),
        paid=rupees(rng.choice([380, 420, 480])),
        workers=small(rng.choice([8, 12, 15])),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days_worked=small(rng.choice([18, 22, 26])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_contract = Scenario(
    "contract_wages", "Contract workers paid below the notified daily wage",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_contract,
    [
        L(
            V("{greet}, {name} {g_bol}, ठेके पर तय दिहाड़ी से कम मिल रहा है।",
              "{greet}, {name} {g_bol}, theke par tay dihaadi se kam mil raha hai.",
              "{greet}, this is {name}; on contract we are getting less than the fixed daily wage."),
            V("{greet}, मैं {name} {g_bol} {city} से शिकायत कर {g_raha} हूँ।",
              "{greet}, main {name} {g_bol} {city} se shikaayat kar {g_raha} hoon.",
              "{greet}, this is {name} from {city} making a complaint."),
            V("{d1} से {company} के काम पर {workers} लोग लगे हैं।",
              "{d1} se {company} ke kaam par {workers} log lage hain.",
              "Since {d1} there are {workers} people on {company} work."),
            V("{name} {g_bol}, {job} का काम है, {wage} बनता है, {paid} मिलता है।",
              "{name} {g_bol}, {job} ka kaam hai, {wage} banta hai, {paid} milta hai.",
              "This is {name}; the work is as a {job}, {wage} is due and {paid} is paid."),
        ),
        L(
            V("ठेके की संख्या {ref} है और {company} का काम है।",
              "Theke ki sankhya {ref} hai aur {company} ka kaam hai.",
              "The contract number is {ref} and the work is {company}."),
            V("पिछले महीने {days_worked} दिन काम हुआ था।",
              "Pichhle maheene {days_worked} din kaam hua tha.",
              "Last month there were {days_worked} days of work."),
        ),
        L(
            V("हाज़िरी का रजिस्टर ठेकेदार अपने पास रखता है।",
              "Haazri ka register thekedaar apne paas rakhta hai.",
              "The contractor keeps the attendance register with him."),
            V("पर्ची किसी को नहीं दी जाती।",
              "Parchi kisi ko nahin di jaati.",
              "No slip is given to anybody."),
        ),
        OPT(
            V("सब {workers} लोग एक ही बात कह रहे हैं।",
              "Sab {workers} log ek hi baat keh rahe hain.",
              "All {workers} people are saying the same thing."),
            V("किसी को पूरा पैसा नहीं मिला।",
              "Kisi ko poora paisa nahin mila.",
              "Nobody got the full amount."),
        ),
        L(
            V("न काम में कोई कमी रही, न कोई दिन छूटा।",
              "Na kaam mein koi kami rahi, na koi din chhoota.",
              "There was no shortfall in the work and no day was missed."),
            V("{ref} में दिहाड़ी {wage} ही लिखी है।",
              "{ref} mein dihaadi {wage} hi likhi hai.",
              "In {ref} the daily wage is written as {wage} itself."),
        ),
        OPT(
            V("पैसा नक़द दिया जाता है, खाते में नहीं।",
              "Paisa nakad diya jaata hai, khaate mein nahin.",
              "The money is paid in cash, not into the account."),
            V("इसलिए कोई सबूत नहीं रहता।",
              "Isliye koi saboot nahin rehta.",
              "So no proof is left behind."),
        ),
        OPT(
            V("अगर जाँच करने आना हो, तो काम के समय आइए।",
              "Agar jaanch karne aana ho, to kaam ke samay aaiye.",
              "If you come to inspect, come during work hours."),
            V("सब लोग वहीं मिल जाएँगे।",
              "Sab log wahin mil jaayenge.",
              "Everybody will be found right there."),
        ),
        OPT(
            V("हमारा नाम ज़ाहिर मत कीजिए।",
              "Hamaara naam zaahir mat kijiye.",
              "Please do not disclose our names."),
            V("वरना काम से हटा दिया जाएगा।",
              "Warna kaam se hata diya jaayega.",
              "Otherwise we will be removed from the work."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो हम श्रम दफ़्तर जाएँगे।",
              "Agar {days} din mein kuch nahin hua, to hum shram daftar jaayenge.",
              "If nothing happens within {days} days, we will go to the labour office."),
            V("अगर {wage} मिलने लगे, तो कोई शिकायत नहीं रहेगी।",
              "Agar {wage} milne lage, to koi shikaayat nahin rahegi.",
              "If {wage} starts being paid, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि शिकायत दर्ज हुई या नहीं।",
              "Kripya {phone} par bata dijiye ki shikaayat darj hui ya nahin.",
              "Please tell me on {phone} whether the complaint was registered."),
            V("{d2} तक {phone} पर ख़बर कर दीजिए।",
              "{d2} tak {phone} par khabar kar dijiye.",
              "Let me know on {phone} by {d2}."),
        ),
    ])


def b_nightall(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        job=S.pick(rng, E.JOB_TITLE),
        rate=rupees(rng.choice([150, 200, 250])),
        total=rupees(rng.choice([2400, 3600, 5000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "raat"),
        nights=small(rng.choice([12, 16, 20])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_nightall = Scenario(
    "night_allowance", "A night shift allowance missing from the salary",
    ["amounts", "times", "numbers", "organisations", "digits", "negation"],
    b_nightall,
    [
        L(
            V("{greet}, {name} {g_bol}, रात की पाली का भत्ता नहीं जुड़ा।",
              "{greet}, {name} {g_bol}, raat ki paali ka bhatta nahin juda.",
              "{greet}, this is {name}; the night shift allowance was not included."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को वेतन आया, उसमें भत्ता नहीं था।",
              "{d1} ko vetan aaya, usmein bhatta nahin tha.",
              "The salary came on {d1} and the allowance was not in it."),
            V("{name} {g_bol}, {company} में {job} हूँ, {nights} रात काम किया।",
              "{name} {g_bol}, {company} mein {job} hoon, {nights} raat kaam kiya.",
              "This is {name}; I am a {job} at {company} and worked {nights} nights."),
        ),
        L(
            V("खाता संख्या {acct} है और वेतन उसी में आता है।",
              "Khaata sankhya {acct} hai aur vetan usi mein aata hai.",
              "The account number is {acct} and the salary comes into it."),
            V("एक रात का {rate} बनता है, नियम में यही लिखा है।",
              "Ek raat ka {rate} banta hai, niyam mein yahi likha hai.",
              "{rate} a night is due; that is what the rule says."),
        ),
        L(
            V("{nights} रात का कुल {total} बनता है।",
              "{nights} raat ka kul {total} banta hai.",
              "For {nights} nights the total comes to {total}."),
            V("पर्ची में एक पैसा नहीं दिख रहा।",
              "Parchi mein ek paisa nahin dikh raha.",
              "Not a rupee of it shows on the slip."),
        ),
        OPT(
            V("पाली {time} से शुरू होती है।",
              "Paali {time} se shuru hoti hai.",
              "The shift starts at {time}."),
            V("सुबह तक खड़े रहना पड़ता है।",
              "Subah tak khade rehna padta hai.",
              "We have to stay on our feet till morning."),
        ),
        L(
            V("न कोई रात छोड़ी, न देर से पहुँचा।",
              "Na koi raat chhodi, na der se pahuncha.",
              "I missed no night and never reported late."),
            V("हाज़िरी मशीन में सब दर्ज है।",
              "Haazri machine mein sab darj hai.",
              "Everything is recorded on the attendance machine."),
        ),
        OPT(
            V("पिछले महीने भत्ता ठीक जुड़ा था।",
              "Pichhle maheene bhatta theek juda tha.",
              "Last month the allowance was included correctly."),
            V("इस महीने क्यों छूटा, यह समझ नहीं आया।",
              "Is maheene kyon chhoota, yah samajh nahin aaya.",
              "Why it was left out this month, I do not understand."),
        ),
        OPT(
            V("घर में सब सो जाते हैं, तब निकलना पड़ता है।",
              "Ghar mein sab so jaate hain, tab nikalna padta hai.",
              "Everyone at home is asleep when I have to leave."),
            V("इसीलिए यह भत्ता दिया जाता है।",
              "Isiliye yah bhatta diya jaata hai.",
              "That is exactly why this allowance is paid."),
        ),
        OPT(
            V("अगर अगले महीने के साथ जुड़ जाए, तो चल जाएगा।",
              "Agar agle maheene ke saath jud jaaye, to chal jaayega.",
              "If it is added with next month, that will do."),
            V("पर लिखकर दे दीजिए।",
              "Par likhkar de dijiye.",
              "But give it in writing."),
        ),
        L(
            V("अगर {days} दिन में {total} नहीं आया, तो मैं संघ से बात कर {g_dunga}।",
              "Agar {days} din mein {total} nahin aaya, to main sangh se baat kar {g_dunga}.",
              "If {total} does not come within {days} days, I will talk to the union."),
            V("अगर {d2} तक {acct} में आ जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {d2} tak {acct} mein aa jaaye, to mujhe koi shikaayat nahin.",
              "If it reaches {acct} by {d2}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि हिसाब कौन देखेगा।",
              "Kripya {phone} par bata dijiye ki hisaab kaun dekhega.",
              "Please tell me on {phone} who will look at the figures."),
            V("सुधार हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Sudhaar ho jaaye to {phone} par khabar kar dijiye.",
              "Once it is corrected, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_stipend, sc_apprentice, sc_contract, sc_nightall]
