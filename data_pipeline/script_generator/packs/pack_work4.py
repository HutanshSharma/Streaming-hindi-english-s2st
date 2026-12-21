# Work, fourth set: contract renewals, transfers, training bonds, attendance.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_contract(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        job=S.pick(rng, E.JOB_TITLE),
        salary=rupees(rng.choice([19000, 26000, 34000, 45000])),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(2, 9)),
        months=small(rng.choice([6, 11, 12])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_contract = Scenario(
    "contract_renewal", "A contract ending with no word on renewal",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_contract,
    [
        L(
            V("{greet}, {name} {g_bol}, अपने अनुबंध के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, apne anubandh ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about my contract."),
            V("{greet}, मैं {name} {g_bol} {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein {job} hoon.",
              "{greet}, this is {name}; I am {job} at {company}."),
            V("कर्मचारी संख्या {emp} है, अनुबंध {d1} को ख़त्म हो रहा है।",
              "Karmchaari sankhya {emp} hai, anubandh {d1} ko khatm ho raha hai.",
              "My employee number is {emp}, and the contract ends on {d1}."),
            V("{name} {g_bol}, अब तक कोई ख़बर नहीं मिली।",
              "{name} {g_bol}, ab tak koi khabar nahin mili.",
              "This is {name}; no word has come so far."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और {years} साल से काम कर {g_raha} हूँ।",
              "Karmchaari sankhya {emp} hai aur {years} saal se kaam kar {g_raha} hoon.",
              "The employee number is {emp} and I have worked here {years} years."),
            V("हर बार {months} महीने का अनुबंध बनता आया है।",
              "Har baar {months} mahine ka anubandh banta aaya hai.",
              "Each time a {months} month contract has been made."),
        ),
        L(
            V("वेतन {salary} महीना है, उसी पर घर चलता है।",
              "Vetan {salary} maheena hai, usi par ghar chalta hai.",
              "The salary is {salary} a month, and the house runs on it."),
            V("{d1} के बाद क्या होगा, यह जानना ज़रूरी है।",
              "{d1} ke baad kya hoga, yah jaanna zaroori hai.",
              "What happens after {d1} is something I need to know."),
        ),
        OPT(
            V("{years} साल में कभी कोई शिकायत नहीं रही।",
              "{years} saal mein kabhi koi shikaayat nahin rahi.",
              "In {years} years there has never been a complaint."),
            V("न कोई चेतावनी मिली, न कोई काम छूटा।",
              "Na koi chetaavni mili, na koi kaam chhoota.",
              "No warning came, and no work was left undone."),
        ),
        L(
            V("{emp} पर कोई वसूली या जाँच दर्ज नहीं है।",
              "{emp} par koi vasooli ya jaanch darj nahin hai.",
              "No recovery or inquiry is recorded against {emp}."),
            V("न मैंने कभी बिना बताए छुट्टी ली।",
              "Na maine kabhi bina bataaye chhutti li.",
              "Nor have I ever taken leave without informing."),
        ),
        OPT(
            V("{city} में दूसरी जगह भी बात चल रही है।",
              "{city} mein doosri jagah bhi baat chal rahi hai.",
              "Talks are going on elsewhere in {city} as well."),
            V("पर मैं यहीं रहना {g_chahta}, अगर अनुबंध बढ़ जाए।",
              "Par main yahin rehna {g_chahta}, agar anubandh badh jaaye.",
              "But I want to stay here if the contract is extended."),
        ),
        OPT(
            V("अगर वेतन वही रहे, तो भी मुझे मंज़ूर है।",
              "Agar vetan wahi rahe, to bhi mujhe manzoor hai.",
              "Even if the salary stays the same, that is acceptable."),
            V("{salary} पर ही आगे काम कर {g_sakta}।",
              "{salary} par hi aage kaam kar {g_sakta}.",
              "I can go on working at {salary}."),
        ),
        OPT(
            V("घर में सब पूछ रहे हैं, जवाब नहीं बनता।",
              "Ghar mein sab poochh rahe hain, jawaab nahin banta.",
              "Everyone at home is asking, and I have no answer."),
            V("{d2} तक कुछ पता चल जाए, तो योजना बन जाए।",
              "{d2} tak kuch pata chal jaaye, to yojana ban jaaye.",
              "If something is known by {d2}, I can plan."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो मुझे दूसरा देखना पड़ेगा।",
              "Agar {days} din mein kuch tay nahin hua, to mujhe doosra dekhna padega.",
              "If nothing is settled within {days} days, I will have to look elsewhere."),
            V("अगर अनुबंध बढ़ जाए, तो मैं {d1} से ही जारी रख {g_lunga}।",
              "Agar anubandh badh jaaye, to main {d1} se hi jaari rakh {g_lunga}.",
              "If the contract is extended, I will carry on from {d1}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} पर क्या फ़ैसला हुआ।",
              "Kripya {phone} par bata dijiye ki {emp} par kya faisla hua.",
              "Please tell me on {phone} what has been decided on {emp}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_transfer(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY), school=S.pick(rng, E.SCHOOL),
        relation=S.pick(rng, E.RELATION_F),
        allowance=rupees(rng.choice([8000, 14000, 22000])),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(3, 14)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_transfer = Scenario(
    "job_transfer", "Asking to defer a transfer for family reasons",
    ["places", "organisations", "amounts", "digits", "negation", "condition"],
    b_transfer,
    [
        L(
            V("{greet}, {name} {g_bol}, तबादले को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, tabaadle ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a transfer."),
            V("{greet}, मैं {name} {g_bol} {company} में हूँ, संख्या {emp} है।",
              "{greet}, main {name} {g_bol} {company} mein hoon, sankhya {emp} hai.",
              "{greet}, this is {name} at {company}; the number is {emp}."),
            V("{d1} को {other} का आदेश आया है।",
              "{d1} ko {other} ka aadesh aaya hai.",
              "On {d1} an order for {other} came."),
            V("{name} {g_bol}, {years} साल से {city} में ही हूँ।",
              "{name} {g_bol}, {years} saal se {city} mein hi hoon.",
              "This is {name}; I have been in {city} for {years} years."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और आदेश {other} का है।",
              "Karmchaari sankhya {emp} hai aur aadesh {other} ka hai.",
              "The employee number is {emp} and the order is for {other}."),
            V("{allowance} भत्ता मिलेगा, यह बताया गया है।",
              "{allowance} bhatta milega, yah bataaya gaya hai.",
              "I am told an allowance of {allowance} will be given."),
        ),
        L(
            V("मेरी {relation} बीमार रहती हैं, इलाज {city} में ही चल रहा है।",
              "Meri {relation} beemaar rehti hain, ilaaj {city} mein hi chal raha hai.",
              "My {relation} is unwell, and the treatment is here in {city}."),
            V("बच्चों का {school} में सत्र भी बीच में है।",
              "Bachchon ka {school} mein satra bhi beech mein hai.",
              "The children's term at {school} is also halfway through."),
        ),
        OPT(
            V("{d2} को सत्र पूरा हो जाएगा, उसके बाद जाना आसान रहेगा।",
              "{d2} ko satra poora ho jaayega, uske baad jaana aasaan rahega.",
              "The term ends on {d2}, and going after that would be easier."),
            V("तब तक मैं यहीं से काम संभाल {g_sakta}।",
              "Tab tak main yahin se kaam sambhaal {g_sakta}.",
              "Until then I can handle the work from here."),
        ),
        L(
            V("मैं तबादले से मना नहीं कर {g_raha}, सिर्फ़ समय माँग {g_raha} हूँ।",
              "Main tabaadle se mana nahin kar {g_raha}, sirf samay maang {g_raha} hoon.",
              "I am not refusing the transfer; I am only asking for time."),
            V("न मैंने कभी आदेश टाला, न कोई शिकायत की।",
              "Na maine kabhi aadesh taala, na koi shikaayat ki.",
              "I have never put off an order, nor complained."),
        ),
        OPT(
            V("{other} में रहने का इंतज़ाम भी करना पड़ेगा।",
              "{other} mein rehne ka intazaam bhi karna padega.",
              "Accommodation in {other} would also have to be arranged."),
            V("{allowance} में वहाँ का किराया नहीं निकलेगा।",
              "{allowance} mein wahaan ka kiraaya nahin niklega.",
              "{allowance} will not cover the rent there."),
        ),
        OPT(
            V("{company} में और भी लोग जाने को तैयार हैं।",
              "{company} mein aur bhi log jaane ko taiyaar hain.",
              "Others at {company} are willing to go."),
            V("मैंने दो लोगों से बात भी कर ली है।",
              "Maine do logon se baat bhi kar li hai.",
              "I have already spoken to two of them."),
        ),
        OPT(
            V("अगर {d2} के बाद का आदेश हो, तो मैं तुरंत चला {g_jaunga}।",
              "Agar {d2} ke baad ka aadesh ho, to main turant chala {g_jaunga}.",
              "If the order is for after {d2}, I will go at once."),
            V("इस बीच सारा काम सौंप {g_dunga}।",
              "Is beech saara kaam saunp {g_dunga}.",
              "In the meantime I will hand over all the work."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो मुझे फ़ैसला लेना पड़ेगा।",
              "Agar {days} din mein kuch tay nahin hua, to mujhe faisla lena padega.",
              "If nothing is settled within {days} days, I will have to make a decision."),
            V("अगर {d2} तक रुकने दिया जाए, तो मैं ख़ुशी से जा {g_jaunga}।",
              "Agar {d2} tak rukne diya jaaye, to main khushi se ja {g_jaunga}.",
              "If I am allowed to stay until {d2}, I will go gladly."),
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


def b_bond(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), other=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY), job=S.pick(rng, E.JOB_TITLE),
        bond=S.lakh_amount(rng, 1, 5)[0],
        salary=rupees(rng.choice([22000, 32000, 44000])),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([18, 24, 36])),
        served=small(rng.randrange(10, 30)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_bond = Scenario(
    "training_bond", "A training bond invoked when leaving early",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_bond,
    [
        L(
            V("{greet}, {name} {g_bol}, बॉन्ड की रक़म को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, bond ki rakam ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a bond amount."),
            V("{greet}, मैं {name} {g_bol} {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein {job} hoon.",
              "{greet}, this is {name}; I am {job} at {company}."),
            V("कर्मचारी संख्या {emp} है, {d1} को इस्तीफ़ा दिया था।",
              "Karmchaari sankhya {emp} hai, {d1} ko isteefa diya tha.",
              "My employee number is {emp}; I resigned on {d1}."),
            V("{name} {g_bol}, अब {bond} माँगे जा रहे हैं।",
              "{name} {g_bol}, ab {bond} maange ja rahe hain.",
              "This is {name}; now {bond} is being demanded."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और बॉन्ड {months} महीने का था।",
              "Karmchaari sankhya {emp} hai aur bond {months} mahine ka tha.",
              "The employee number is {emp} and the bond was for {months} months."),
            V("उसमें से {served} महीने मैं पूरे कर {g_chuka} हूँ।",
              "Usmein se {served} mahine main poore kar {g_chuka} hoon.",
              "Of those I have completed {served} months."),
        ),
        L(
            V("बाक़ी महीनों के हिसाब से रक़म कम बननी चाहिए।",
              "Baaki maheenon ke hisaab se rakam kam banni chaahiye.",
              "Going by the remaining months, the amount should be less."),
            V("पूरा {bond} माँगना ठीक नहीं लगता।",
              "Poora {bond} maangna theek nahin lagta.",
              "Demanding the whole {bond} does not seem right."),
        ),
        OPT(
            V("{other} में {d2} से काम शुरू करना है।",
              "{other} mein {d2} se kaam shuru karna hai.",
              "Work at {other} is to start from {d2}."),
            V("वहाँ वेतन {salary} से कहीं ज़्यादा है।",
              "Wahaan vetan {salary} se kahin zyaada hai.",
              "The salary there is well above {salary}."),
        ),
        L(
            V("{served} महीने में मैंने कोई काम अधूरा नहीं छोड़ा।",
              "{served} mahine mein maine koi kaam adhoora nahin chhoda.",
              "In {served} months I left no work unfinished."),
            V("न कोई शिकायत दर्ज है, न कोई चेतावनी मिली।",
              "Na koi shikaayat darj hai, na koi chetaavni mili.",
              "No complaint is recorded and no warning was given."),
        ),
        OPT(
            V("प्रशिक्षण भी सिर्फ़ दो हफ़्ते का था।",
              "Prashikshan bhi sirf do hafte ka tha.",
              "The training was only two weeks long."),
            V("उस पर {bond} की रक़म बहुत ज़्यादा लगती है।",
              "Us par {bond} ki rakam bahut zyaada lagti hai.",
              "Against that, {bond} seems a very large sum."),
        ),
        OPT(
            V("अगर अनुपात से हिसाब बने, तो मैं देने को तैयार हूँ।",
              "Agar anupaat se hisaab bane, to main dene ko taiyaar hoon.",
              "If the amount is worked out proportionally, I am willing to pay."),
            V("पूरा नहीं दे {g_sakta}, यह मेरी हैसियत से बाहर है।",
              "Poora nahin de {g_sakta}, yah meri haisiyat se baahar hai.",
              "I cannot pay the whole; it is beyond my means."),
        ),
        OPT(
            V("काग़ज़ और अनापत्ति पत्र भी रुके हुए हैं।",
              "Kaagaz aur anaapatti patra bhi ruke hue hain.",
              "The papers and the no-objection letter are being held up too."),
            V("उनके बिना {other} में जुड़ नहीं पाऊँगा।",
              "Unke bina {other} mein jud nahin paaoonga.",
              "Without them I cannot join {other}."),
        ),
        L(
            V("अगर {days} दिन में हिसाब साफ़ नहीं हुआ, तो मुझे सलाह लेनी पड़ेगी।",
              "Agar {days} din mein hisaab saaf nahin hua, to mujhe salaah leni padegi.",
              "If the account is not cleared within {days} days, I will have to take advice."),
            V("अगर अनुपात से बन जाए, तो मैं {d2} से पहले चुका {g_dunga}।",
              "Agar anupaat se ban jaaye, to main {d2} se pehle chuka {g_dunga}.",
              "If it is worked out proportionally, I will pay before {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} पर कितना बनता है।",
              "Kripya {phone} par bata dijiye ki {emp} par kitna banta hai.",
              "Please tell me on {phone} what is due on {emp}."),
            V("हिसाब तैयार हो तो {phone} पर भिजवा दीजिए।",
              "Hisaab taiyaar ho to {phone} par bhijva dijiye.",
              "If the figures are ready, send them to {phone}."),
        ),
    ])


def b_attendance(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        job=S.pick(rng, E.JOB_TITLE),
        salary=rupees(rng.choice([18000, 25000, 34000])),
        cut=rupees(rng.choice([1800, 3200, 5000])),
        emp=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        marked=small(rng.choice([3, 5, 8])),
        start=clock(rng.choice([9, 10]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([5, 7, 10])), **g)


sc_attendance = Scenario(
    "attendance_cut", "Salary cut for days the attendance machine missed",
    ["organisations", "amounts", "times", "digits", "negation", "self-correction"],
    b_attendance,
    [
        L(
            V("{greet}, {name} {g_bol}, वेतन में कटौती हो गई है।",
              "{greet}, {name} {g_bol}, vetan mein katauti ho gayi hai.",
              "{greet}, this is {name}; there has been a deduction from my salary."),
            V("{greet}, मैं {name} {g_bol} {company} में {job} हूँ।",
              "{greet}, main {name} {g_bol} {company} mein {job} hoon.",
              "{greet}, this is {name}; I am {job} at {company}."),
            V("कर्मचारी संख्या {emp} है, {marked} दिन अनुपस्थित दिखाए गए हैं।",
              "Karmchaari sankhya {emp} hai, {marked} din anupasthit dikhaae gaye hain.",
              "My employee number is {emp}; {marked} days are shown as absent."),
            V("{name} {g_bol}, उन दिनों मैं दफ़्तर में ही था।",
              "{name} {g_bol}, un dinon main daftar mein hi tha.",
              "This is {name}; on those days I was at the office."),
        ),
        L(
            V("कर्मचारी संख्या {emp} है और वेतन {salary} महीना है।",
              "Karmchaari sankhya {emp} hai aur vetan {salary} maheena hai.",
              "The employee number is {emp} and the salary is {salary} a month."),
            V("{marked} दिन का {cut} काट लिया गया है।",
              "{marked} din ka {cut} kaat liya gaya hai.",
              "{cut} has been deducted for {marked} days."),
        ),
        L(
            V("{d1} से मशीन ठीक से काम नहीं कर रही थी।",
              "{d1} se machine theek se kaam nahin kar rahi thi.",
              "The machine was not working properly from {d1}."),
            V("{cut} कटा, नहीं, सॉरी, उससे भी कुछ ज़्यादा कटा था।",
              "{cut} kata, nahin, sorry, usse bhi kuch zyaada kata tha.",
              "{cut} was deducted — no, sorry, somewhat more than that."),
        ),
        OPT(
            V("उन दिनों के मेल और काम, दोनों रिकॉर्ड में हैं।",
              "Un dinon ke mail aur kaam, donon record mein hain.",
              "The emails and the work from those days are both on record."),
            V("मेरे साथी भी गवाह हैं कि मैं मौजूद था।",
              "Mere saathi bhi gawaah hain ki main maujood tha.",
              "My colleagues can also vouch that I was present."),
        ),
        L(
            V("{start} से पहले ही पहुँच {g_jata} हूँ, कभी देर नहीं की।",
              "{start} se pehle hi pahunch {g_jata} hoon, kabhi der nahin ki.",
              "I reach before {start} and have never been late."),
            V("न कोई छुट्टी बिना बताए ली, न कोई दिन छोड़ा।",
              "Na koi chhutti bina bataaye li, na koi din chhoda.",
              "I took no leave without informing, and missed no day."),
        ),
        OPT(
            V("और लोगों के साथ भी यही हुआ है।",
              "Aur logon ke saath bhi yahi hua hai.",
              "The same has happened to others as well."),
            V("सबने मिलकर {d2} को बात की थी।",
              "Sabne milkar {d2} ko baat ki thi.",
              "We all spoke about it together on {d2}."),
        ),
        OPT(
            V("मशीन की जगह रजिस्टर देख लिया जाए।",
              "Machine ki jagah register dekh liya jaaye.",
              "Let the register be looked at instead of the machine."),
            V("गेट पर भी एंट्री दर्ज होती है, वह भी देख लीजिए।",
              "Gate par bhi entry darj hoti hai, wah bhi dekh lijiye.",
              "Entries are recorded at the gate too; please look at those."),
        ),
        OPT(
            V("{cut} मेरे लिए बड़ी रक़म है, महीने का हिसाब बिगड़ जाता है।",
              "{cut} mere liye badi rakam hai, maheene ka hisaab bigad jaata hai.",
              "{cut} is a large sum for me and throws the month out."),
            V("अगली बार से मशीन ठीक करवा दीजिए।",
              "Agli baar se machine theek karva dijiye.",
              "Please have the machine fixed from next time."),
        ),
        L(
            V("अगर {days} दिन में {cut} वापस नहीं हुआ, तो मैं लिखित शिकायत दे {g_dunga}।",
              "Agar {days} din mein {cut} waapas nahin hua, to main likhit shikaayat de {g_dunga}.",
              "If {cut} is not refunded within {days} days, I will give a written complaint."),
            V("अगर रजिस्टर देख लिया जाए, तो सब साफ़ हो जाएगा।",
              "Agar register dekh liya jaaye, to sab saaf ho jaayega.",
              "If the register is looked at, everything will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {emp} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {emp} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {emp}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_contract, sc_transfer, sc_bond, sc_attendance]
