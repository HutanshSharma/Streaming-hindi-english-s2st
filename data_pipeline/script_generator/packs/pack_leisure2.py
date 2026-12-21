# Time off, second set: sports coaching, library dues, trek bookings, club dues.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_coaching_sport(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), locality=S.pick(rng, E.LOCALITY),
        child=S.person(rng), city=S.pick(rng, E.CITY),
        monthly=rupees(rng.choice([1500, 2200, 3000, 4000])),
        kit=rupees(rng.choice([2500, 4000, 6500])),
        cls=small(rng.randrange(6, 12)),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([5, 6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])), **g)


sc_coaching_sport = Scenario(
    "sports_coaching", "Enrolling a child in sports coaching before a selection",
    ["times", "amounts", "numbers", "names", "negation", "condition"],
    b_coaching_sport,
    [
        L(
            V("{greet}, {name} {g_bol}, खेल की कोचिंग के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, khel ki coaching ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about sports coaching."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {child} कक्षा {cls} में है।",
              "{greet}, main {name} {g_bol} {locality} se, {child} kaksha {cls} mein hai.",
              "{greet}, this is {name} from {locality}; {child} is in class {cls}."),
            V("{d1} से शुरू करवाना है, जगह मिल जाएगी?",
              "{d1} se shuru karvaana hai, jagah mil jaayegi?",
              "I want to start from {d1}; will there be a place?"),
            V("{name} {g_bol}, महीने का {monthly} सुना है।",
              "{name} {g_bol}, maheene ka {monthly} suna hai.",
              "This is {name}; I hear it is {monthly} a month."),
        ),
        L(
            V("{time} वाले बैच में जगह चाहिए, स्कूल से पहले का समय है।",
              "{time} waale batch mein jagah chaahiye, school se pehle ka samay hai.",
              "I want a place in the {time} batch, which is before school."),
            V("महीने का {monthly} और सामान का {kit}, यही हिसाब है?",
              "Maheene ka {monthly} aur saamaan ka {kit}, yahi hisaab hai?",
              "{monthly} a month and {kit} for the kit — is that the reckoning?"),
        ),
        L(
            V("{child} {school} में पढ़ती है, {time} के बाद स्कूल जाती है।",
              "{child} {school} mein padhti hai, {time} ke baad school jaati hai.",
              "{child} studies at {school} and goes there after {time}."),
            V("{d2} को ज़िले का चयन है, उसी की तैयारी करवानी है।",
              "{d2} ko zile ka chayan hai, usi ki taiyaari karvaani hai.",
              "The district selection is on {d2}, and that is what she must prepare for."),
        ),
        OPT(
            V("सामान हम ख़ुद ले आएँगे, अगर सूची दे दीजिए।",
              "Saamaan hum khud le aayenge, agar soochi de dijiye.",
              "We will buy the kit ourselves if you give a list."),
            V("{kit} एक साथ देना थोड़ा भारी पड़ेगा।",
              "{kit} ek saath dena thoda bhaari padega.",
              "Paying {kit} all at once would be a little heavy."),
        ),
        L(
            V("{child} ने पहले कभी कोचिंग नहीं ली, शुरू से सिखाना होगा।",
              "{child} ne pehle kabhi coaching nahin li, shuru se sikhaana hoga.",
              "{child} has never had coaching before, so it must start from the beginning."),
            V("न कोई चोट लगी है, न कोई दवा चल रही है।",
              "Na koi chot lagi hai, na koi dawa chal rahi hai.",
              "There is no injury, and no medicine is being taken."),
        ),
        OPT(
            V("{locality} से मैदान तक पहुँचने में पंद्रह मिनट लगते हैं।",
              "{locality} se maidaan tak pahunchne mein pandrah minute lagte hain.",
              "It takes fifteen minutes to reach the ground from {locality}."),
            V("{time} से पहले निकलना पड़ेगा, वह हम कर लेंगे।",
              "{time} se pehle nikalna padega, wah hum kar lenge.",
              "We will have to leave before {time}, and we will manage that."),
        ),
        OPT(
            V("{city} में और भी जगह हैं, पर आपका नाम सुना था।",
              "{city} mein aur bhi jagah hain, par aapka naam suna tha.",
              "There are other places in {city}, but I had heard your name."),
            V("कितने बच्चों पर एक कोच रहता है, यह भी बता दीजिए।",
              "Kitne bachchon par ek coach rehta hai, yah bhi bata dijiye.",
              "Do tell me how many children there are per coach."),
        ),
        OPT(
            V("परीक्षा के दिनों में छुट्टी मिल जाएगी न?",
              "Pareeksha ke dinon mein chhutti mil jaayegi na?",
              "Leave will be allowed during the examinations, will it not?"),
            V("उन महीनों का {monthly} कम हो जाता है क्या?",
              "Un maheenon ka {monthly} kam ho jaata hai kya?",
              "Does {monthly} reduce in those months?"),
        ),
        L(
            V("अगर {days} दिन में जगह नहीं मिली, तो {d2} की तैयारी नहीं हो पाएगी।",
              "Agar {days} din mein jagah nahin mili, to {d2} ki taiyaari nahin ho paayegi.",
              "If a place does not come within {days} days, there will be no preparing for {d2}."),
            V("अगर {d1} से शुरू हो जाए, तो मैं {monthly} पहले ही दे {g_dunga}।",
              "Agar {d1} se shuru ho jaaye, to main {monthly} pehle hi de {g_dunga}.",
              "If it starts from {d1}, I will pay {monthly} in advance."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} से जगह है या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} se jagah hai ya nahin.",
              "Please tell me on {phone} whether there is a place from {d1}."),
            V("बैच तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Batch tay hote hi {phone} par khabar kar dijiye.",
              "As soon as the batch is fixed, let me know on {phone}."),
        ),
    ])


def b_library(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), city=S.pick(rng, E.CITY),
        fine=rupees(rng.choice([180, 320, 540, 820])),
        deposit=rupees(rng.choice([500, 1000, 1500])),
        books=small(rng.choice([2, 3, 4])),
        card=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([3, 5, 7])), **g)


sc_library = Scenario(
    "library_fine", "A library fine for books that were returned on time",
    ["organisations", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_library,
    [
        L(
            V("{greet}, {name} {g_bol}, पुस्तकालय के जुर्माने की बात है।",
              "{greet}, {name} {g_bol}, pustakaalay ke jurmaane ki baat hai.",
              "{greet}, this is {name}; this is about a library fine."),
            V("{greet}, मैं {name} {g_bol} {school} से, कार्ड {card} मेरा है।",
              "{greet}, main {name} {g_bol} {school} se, card {card} mera hai.",
              "{greet}, this is {name} from {school}; card {card} is mine."),
            V("{d1} को {books} किताबें लौटा {g_chuka} हूँ।",
              "{d1} ko {books} kitaaben lauta {g_chuka} hoon.",
              "I returned {books} books on {d1}."),
            V("{name} {g_bol}, फिर भी {fine} जुर्माना दिख रहा है।",
              "{name} {g_bol}, phir bhi {fine} jurmaana dikh raha hai.",
              "This is {name}; and still a fine of {fine} is showing."),
        ),
        L(
            V("कार्ड संख्या {card} है और {books} किताबें ली थीं।",
              "Card sankhya {card} hai aur {books} kitaaben li theen.",
              "The card number is {card} and {books} books were taken."),
            V("{deposit} जमानत के तौर पर पहले से जमा है।",
              "{deposit} zamaanat ke taur par pehle se jama hai.",
              "{deposit} is already lying as a deposit."),
        ),
        L(
            V("{d1} को ही काउंटर पर लौटाई थीं, रसीद भी मिली थी।",
              "{d1} ko hi counter par lautaai theen, raseed bhi mili thi.",
              "They were returned at the counter on {d1}, and a receipt was given."),
            V("{fine} दिखा, नहीं, सॉरी, उससे भी कुछ ज़्यादा दिख रहा है।",
              "{fine} dikha, nahin, sorry, usse bhi kuch zyaada dikh raha hai.",
              "{fine} showed — no, sorry, somewhat more than that is showing."),
        ),
        OPT(
            V("अंक पत्र बिना जुर्माना चुकाए नहीं मिलेगा।",
              "Ank patra bina jurmaana chukaaye nahin milega.",
              "The marksheet will not be given until the fine is paid."),
            V("{d2} तक काग़ज़ जमा करने हैं, समय कम है।",
              "{d2} tak kaagaz jama karne hain, samay kam hai.",
              "The papers have to be submitted by {d2}; there is little time."),
        ),
        L(
            V("{card} पर कभी कोई किताब देर से नहीं लौटाई।",
              "{card} par kabhi koi kitaab der se nahin lautaai.",
              "No book has ever been returned late on {card}."),
            V("न कोई किताब खोई, न कहीं फाड़ी गई।",
              "Na koi kitaab khoi, na kahin phaadi gayi.",
              "No book was lost, and none was torn."),
        ),
        OPT(
            V("रसीद अब भी मेरे पास है, दिखा {g_sakta}।",
              "Raseed ab bhi mere paas hai, dikha {g_sakta}.",
              "I still have the receipt and can show it."),
            V("उस पर {d1} की तारीख़ साफ़ लिखी है।",
              "Us par {d1} ki taareekh saaf likhi hai.",
              "The date of {d1} is clearly written on it."),
        ),
        OPT(
            V("{weeks} हफ़्ते से यही बात समझाने की कोशिश कर {g_raha} हूँ।",
              "{weeks} hafte se yahi baat samjhaane ki koshish kar {g_raha} hoon.",
              "For {weeks} weeks I have been trying to explain this."),
            V("हर बार कहा जाता है कि सिस्टम में यही दिख रहा है।",
              "Har baar kaha jaata hai ki system mein yahi dikh raha hai.",
              "Every time I am told this is what the system shows."),
        ),
        OPT(
            V("अगर एंट्री छूट गई है, तो रजिस्टर देख लीजिए।",
              "Agar entry chhoot gayi hai, to register dekh lijiye.",
              "If an entry has been missed, please look at the register."),
            V("{books} किताबें अलमारी में ही लगी होंगी।",
              "{books} kitaaben almaari mein hi lagi hongi.",
              "The {books} books will be sitting on the shelf."),
        ),
        L(
            V("अगर {days} दिन में जुर्माना नहीं हटा, तो काग़ज़ रुक जाएँगे।",
              "Agar {days} din mein jurmaana nahin hata, to kaagaz ruk jaayenge.",
              "If the fine is not removed within {days} days, the papers will be held up."),
            V("अगर {fine} हट जाए, तो {deposit} भी वापस मिल जाएगा।",
              "Agar {fine} hat jaaye, to {deposit} bhi waapas mil jaayega.",
              "If {fine} is removed, {deposit} will come back as well."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {card} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {card} par kya hua.",
              "Please tell me on {phone} what has happened on {card}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


def b_trek(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), city=S.pick(rng, E.CITY),
        other=S.pick(rng, E.CITY),
        per=rupees(rng.choice([6500, 9000, 12500, 16000])),
        advance=rupees(rng.choice([2000, 3500, 5000])),
        people=small(rng.choice([3, 4, 6])),
        days_trip=small(rng.choice([4, 5, 7])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10])), **g)


sc_trek = Scenario(
    "trek_booking", "Booking a group trek and settling what is covered",
    ["organisations", "amounts", "numbers", "places", "negation", "condition"],
    b_trek,
    [
        L(
            V("{greet}, {name} {g_bol}, एक ट्रेक की बुकिंग करवानी है।",
              "{greet}, {name} {g_bol}, ek trek ki booking karvaani hai.",
              "{greet}, this is {name}; I want to book a trek."),
            V("{greet}, मैं {name} {g_bol} {city} से, {people} लोग जाएँगे।",
              "{greet}, main {name} {g_bol} {city} se, {people} log jaayenge.",
              "{greet}, this is {name} from {city}; {people} people will go."),
            V("{d1} से {days_trip} दिन का कार्यक्रम देखा था।",
              "{d1} se {days_trip} din ka kaaryakram dekha tha.",
              "I looked at the {days_trip} day programme starting {d1}."),
            V("{name} {g_bol}, {per} प्रति व्यक्ति बताया गया था।",
              "{name} {g_bol}, {per} prati vyakti bataaya gaya tha.",
              "This is {name}; {per} a head was quoted."),
        ),
        L(
            V("{people} लोगों के लिए {d1} से जगह चाहिए।",
              "{people} logon ke liye {d1} se jagah chaahiye.",
              "I need places for {people} people from {d1}."),
            V("{per} में खाना और तंबू, दोनों शामिल हैं क्या?",
              "{per} mein khaana aur tamboo, donon shaamil hain kya?",
              "Does {per} include both food and tents?"),
        ),
        L(
            V("{other} तक हम ख़ुद पहुँच जाएँगे, वहाँ से आगे आपका इंतज़ाम।",
              "{other} tak hum khud pahunch jaayenge, wahaan se aage aapka intazaam.",
              "We will reach {other} ourselves; from there onward it is your arrangement."),
            V("वापसी भी {other} तक ही करवा दीजिए।",
              "Waapsi bhi {other} tak hi karva dijiye.",
              "Please arrange the return as far as {other} too."),
        ),
        OPT(
            V("हममें से किसी ने पहले ट्रेक नहीं किया था।",
              "Hummein se kisi ne pehle trek nahin kiya tha.",
              "None of us has trekked before."),
            V("कठिनाई कितनी रहेगी, यह भी बता दीजिए।",
              "Kathinaai kitni rahegi, yah bhi bata dijiye.",
              "Do tell me how difficult it will be."),
        ),
        L(
            V("{people} से ज़्यादा लोग नहीं होंगे, यह पक्का है।",
              "{people} se zyaada log nahin honge, yah pakka hai.",
              "There will not be more than {people} people; that is certain."),
            V("न किसी को कोई बीमारी है, न कोई दवा चल रही है।",
              "Na kisi ko koi beemaari hai, na koi dawa chal rahi hai.",
              "Nobody has any illness, and nobody is on medication."),
        ),
        OPT(
            V("{advance} अभी भेज {g_dunga}, बाक़ी पहुँचकर।",
              "{advance} abhi bhej {g_dunga}, baaki pahunchkar.",
              "I will send {advance} now and the rest on arrival."),
            V("सामान किराए पर मिल जाएगा या अपना लाना होगा?",
              "Saamaan kiraaye par mil jaayega ya apna laana hoga?",
              "Will gear be available on hire, or must we bring our own?"),
        ),
        OPT(
            V("अगर मौसम ख़राब हुआ, तो पैसा वापस होगा क्या?",
              "Agar mausam kharaab hua, to paisa waapas hoga kya?",
              "If the weather turns bad, will the money be refunded?"),
            V("यह बात पहले साफ़ हो जाए तो अच्छा रहेगा।",
              "Yah baat pehle saaf ho jaaye to achchha rahega.",
              "It would be good to have this clear beforehand."),
        ),
        OPT(
            V("{company} के बारे में अच्छा सुना था, इसलिए फ़ोन किया।",
              "{company} ke baare mein achchha suna tha, isliye phone kiya.",
              "I had heard good things about {company}, which is why I rang."),
            V("कार्यक्रम लिखकर {phone} पर भेज दीजिए।",
              "Kaaryakram likhkar {phone} par bhej dijiye.",
              "Please write out the programme and send it to {phone}."),
        ),
        L(
            V("अगर {days} दिन में जगह पक्की नहीं हुई, तो हम कहीं और देखेंगे।",
              "Agar {days} din mein jagah pakki nahin hui, to hum kahin aur dekhenge.",
              "If places are not confirmed within {days} days, we will look elsewhere."),
            V("अगर {per} में सब आ जाए, तो मैं आज ही {advance} भेज {g_dunga}।",
              "Agar {per} mein sab aa jaaye, to main aaj hi {advance} bhej {g_dunga}.",
              "If everything is covered within {per}, I will send {advance} today."),
        ),
        L(
            V("कृपया {phone} पर बुकिंग संख्या {ref} भिजवा दीजिए।",
              "Kripya {phone} par booking sankhya {ref} bhijva dijiye.",
              "Please have the booking number {ref} sent to {phone}."),
            V("पक्का होते ही {phone} पर मैसेज कर दीजिए।",
              "Pakka hote hi {phone} par message kar dijiye.",
              "Once it is confirmed, send a message to {phone}."),
        ),
    ])


def b_club(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        yearly=rupees(rng.choice([8000, 14000, 22000, 32000])),
        fine=rupees(rng.choice([500, 900, 1500])),
        member=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(3, 16)),
        months=small(rng.randrange(2, 11)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_club = Scenario(
    "club_dues", "A club membership suspended over dues already paid",
    ["amounts", "numbers", "places", "digits", "negation", "condition"],
    b_club,
    [
        L(
            V("{greet}, {name} {g_bol}, सदस्यता रोक दी गई है।",
              "{greet}, {name} {g_bol}, sadasyata rok di gayi hai.",
              "{greet}, this is {name}; my membership has been suspended."),
            V("{greet}, मैं {name} {g_bol} {locality} से, सदस्य संख्या {member} है।",
              "{greet}, main {name} {g_bol} {locality} se, sadasya sankhya {member} hai.",
              "{greet}, this is {name} from {locality}; the membership number is {member}."),
            V("{d1} को सालाना {yearly} भर {g_chuka} हूँ।",
              "{d1} ko saalaana {yearly} bhar {g_chuka} hoon.",
              "I paid the annual {yearly} on {d1}."),
            V("{name} {g_bol}, फिर भी बकाया दिखाया जा रहा है।",
              "{name} {g_bol}, phir bhi bakaaya dikhaaya ja raha hai.",
              "This is {name}; and still dues are being shown."),
        ),
        L(
            V("सदस्य संख्या {member} है और {years} साल से सदस्य हूँ।",
              "Sadasya sankhya {member} hai aur {years} saal se sadasya hoon.",
              "The membership number is {member} and I have been a member for {years} years."),
            V("सालाना {yearly} जाता है, हर बार समय पर भरा है।",
              "Saalaana {yearly} jaata hai, har baar samay par bhara hai.",
              "{yearly} goes annually, and it has always been paid on time."),
        ),
        L(
            V("ऊपर से {fine} का जुर्माना भी जोड़ दिया गया है।",
              "Oopar se {fine} ka jurmaana bhi jod diya gaya hai.",
              "On top of that a fine of {fine} has been added."),
            V("{d1} की रसीद मेरे पास है, कभी भी दिखा {g_sakta}।",
              "{d1} ki raseed mere paas hai, kabhi bhi dikha {g_sakta}.",
              "I have the receipt dated {d1} and can show it any time."),
        ),
        OPT(
            V("{months} महीने से अंदर जाने नहीं दिया जा रहा।",
              "{months} mahine se andar jaane nahin diya ja raha.",
              "For {months} months I have not been let in."),
            V("बच्चों की तैराकी भी उसी वजह से रुक गई है।",
              "Bachchon ki tairaaki bhi usi wajah se ruk gayi hai.",
              "The children's swimming has stopped for the same reason."),
        ),
        L(
            V("{member} पर कभी कोई शिकायत दर्ज नहीं हुई।",
              "{member} par kabhi koi shikaayat darj nahin hui.",
              "No complaint has ever been recorded against {member}."),
            V("न मैंने कोई नियम तोड़ा, न कभी देर से भरा।",
              "Na maine koi niyam toda, na kabhi der se bhara.",
              "I broke no rule, and never paid late."),
        ),
        OPT(
            V("{city} के दफ़्तर में दो बार जा {g_chuka} हूँ।",
              "{city} ke daftar mein do baar ja {g_chuka} hoon.",
              "I have been to the office in {city} twice."),
            V("हर बार कहा जाता है कि हिसाब देखा जा रहा है।",
              "Har baar kaha jaata hai ki hisaab dekha ja raha hai.",
              "Every time I am told the accounts are being looked at."),
        ),
        OPT(
            V("बैंक का विवरण भी दिखा {g_chuka} हूँ।",
              "Bank ka vivaran bhi dikha {g_chuka} hoon.",
              "I have shown the bank statement as well."),
            V("उसमें {yearly} जाते हुए साफ़ दिख रहा है।",
              "Usmein {yearly} jaate hue saaf dikh raha hai.",
              "It clearly shows {yearly} going out."),
        ),
        OPT(
            V("अगर एंट्री छूट गई है, तो सुधार दीजिए।",
              "Agar entry chhoot gayi hai, to sudhaar dijiye.",
              "If an entry has been missed, please correct it."),
            V("{fine} का तो कोई सवाल ही नहीं बनता।",
              "{fine} ka to koi sawaal hi nahin banta.",
              "As for {fine}, the question does not arise at all."),
        ),
        L(
            V("अगर {days} दिन में सदस्यता चालू नहीं हुई, तो मैं छोड़ {g_dunga}।",
              "Agar {days} din mein sadasyata chaalu nahin hui, to main chhod {g_dunga}.",
              "If the membership is not restored within {days} days, I will leave."),
            V("अगर {fine} हट जाए, तो मैं {d2} को अगली किस्त भर {g_dunga}।",
              "Agar {fine} hat jaaye, to main {d2} ko agli kist bhar {g_dunga}.",
              "If {fine} is removed, I will pay the next instalment on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {member} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {member} par kya hua.",
              "Please tell me on {phone} what has happened on {member}."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_coaching_sport, sc_library, sc_trek, sc_club]
