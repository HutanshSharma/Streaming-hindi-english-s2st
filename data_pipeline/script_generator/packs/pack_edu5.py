# Education, fifth set: library membership, lab fee, olympiad entry, hostel fee refund.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_library(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([300, 500, 800])),
        deposit=rupees(rng.choice([500, 1000, 1500])),
        card=S.alpha_code(rng, 2, 5, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "shaam"),
        books=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_library = Scenario(
    "library_membership", "A library card not issued after the fee was paid",
    ["amounts", "times", "numbers", "digits", "negation", "condition"],
    b_library,
    [
        L(
            V("{greet}, {name} {g_bol}, पुस्तकालय का कार्ड अब तक नहीं मिला।",
              "{greet}, {name} {g_bol}, pustakaalay ka card ab tak nahin mila.",
              "{greet}, this is {name}; I have still not received the library card."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {card} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {card} meri hai.",
              "{greet}, this is {name} from {city}; slip {card} is mine."),
            V("{d1} को {fee} शुल्क और {deposit} जमा दिया था।",
              "{d1} ko {fee} shulk aur {deposit} jama diya tha.",
              "On {d1} I paid the {fee} fee and the {deposit} deposit."),
            V("{name} {g_bol}, {locality} वाले पुस्तकालय की बात कर {g_raha} हूँ।",
              "{name} {g_bol}, {locality} waale pustakaalay ki baat kar {g_raha} hoon.",
              "This is {name}; I am talking about the library in {locality}."),
        ),
        L(
            V("पर्ची संख्या {card} है और उस पर {fee} लिखा है।",
              "Parchi sankhya {card} hai aur us par {fee} likha hai.",
              "The slip number is {card} and {fee} is written on it."),
            V("एक बार में {books} किताबें मिलनी चाहिए, ऐसा बताया था।",
              "Ek baar mein {books} kitaaben milni chaahiye, aisa bataaya tha.",
              "I was told {books} books are allowed at a time."),
        ),
        L(
            V("कार्ड के बिना किताब नहीं दी जाती।",
              "Card ke bina kitaab nahin di jaati.",
              "Without the card no book is issued."),
            V("पढ़ने के लिए वहीं बैठना पड़ता है।",
              "Padhne ke liye wahin baithna padta hai.",
              "To read, one has to sit there itself."),
        ),
        OPT(
            V("शाम {time} के बाद ही समय मिलता है।",
              "Shaam {time} ke baad hi samay milta hai.",
              "I only get time after {time} in the evening."),
            V("तब तक खिड़की बंद हो जाती है।",
              "Tab tak khidki band ho jaati hai.",
              "By then the counter is shut."),
        ),
        L(
            V("न मैंने कोई किताब देर से लौटाई, न खोई।",
              "Na maine koi kitaab der se lautaayi, na khoyi.",
              "I never returned a book late, nor lost one."),
            V("{card} पर कोई जुर्माना नहीं चढ़ा है।",
              "{card} par koi jurmaana nahin chadha hai.",
              "No fine stands against {card}."),
        ),
        OPT(
            V("फ़ोटो और पते का काग़ज़ दोनों दे {g_chuka} हूँ।",
              "Photo aur pate ka kaagaz donon de {g_chuka} hoon.",
              "I have already given both the photo and the address paper."),
            V("फिर देर किस बात की है?",
              "Phir der kis baat ki hai?",
              "So what is the delay for?"),
        ),
        OPT(
            V("परीक्षा की तैयारी करनी है।",
              "Pareeksha ki taiyaari karni hai.",
              "I have to prepare for an examination."),
            V("इसीलिए किताबें घर ले जाना {g_chahta}।",
              "Isiliye kitaaben ghar le jaana {g_chahta}.",
              "That is exactly why I want to take books home."),
        ),
        OPT(
            V("अगर कार्ड बनने में देर है, तो अस्थायी पर्ची दे दीजिए।",
              "Agar card banne mein der hai, to asthaayi parchi de dijiye.",
              "If the card will take time, give me a temporary slip."),
            V("उससे भी काम चल जाएगा।",
              "Usse bhi kaam chal jaayega.",
              "That will serve as well."),
        ),
        L(
            V("अगर {days} दिन में कार्ड नहीं बना, तो मैं {deposit} वापस माँग {g_lunga}।",
              "Agar {days} din mein card nahin bana, to main {deposit} waapas maang {g_lunga}.",
              "If the card is not made within {days} days, I will ask for {deposit} back."),
            V("अगर {d2} तक मिल जाए, तो मैं चुप रह {g_jaunga}।",
              "Agar {d2} tak mil jaaye, to main chup reh {g_jaunga}.",
              "If it comes by {d2}, I will say nothing more."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब आना है।",
              "Kripya {phone} par bata dijiye ki kab aana hai.",
              "Please tell me on {phone} when to come."),
            V("कार्ड बन जाए तो {phone} पर ख़बर कर दीजिए।",
              "Card ban jaaye to {phone} par khabar kar dijiye.",
              "Once the card is made, let me know on {phone}."),
        ),
    ])


def b_labfee(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), school=S.pick(rng, E.SCHOOL),
        relation=S.pick(rng, E.RELATION_M),
        fee=rupees(rng.choice([1800, 2500, 3200])),
        total=rupees(rng.choice([14000, 19000, 26000])),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_labfee = Scenario(
    "lab_fee", "A laboratory fee charged although the lab was never used",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_labfee,
    [
        L(
            V("{greet}, {name} {g_bol}, प्रयोगशाला का शुल्क बेवजह लगा है।",
              "{greet}, {name} {g_bol}, prayogshaala ka shulk bewajah laga hai.",
              "{greet}, this is {name}; a laboratory fee has been charged without reason."),
            V("{greet}, मैं {name} {g_bol} {city} से, रसीद {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, raseed {ref} meri hai.",
              "{greet}, this is {name} from {city}; receipt {ref} is mine."),
            V("{d1} को {school} में {total} जमा किया था।",
              "{d1} ko {school} mein {total} jama kiya tha.",
              "On {d1} I paid {total} at {school}."),
            V("{name} {g_bol}, उसमें {fee} प्रयोगशाला का जुड़ा है।",
              "{name} {g_bol}, usmein {fee} prayogshaala ka juda hai.",
              "This is {name}; {fee} for the laboratory is included in it."),
        ),
        L(
            V("रसीद संख्या {ref} है और {school} की है।",
              "Raseed sankhya {ref} hai aur {school} ki hai.",
              "The receipt number is {ref} and it is from {school}."),
            V("मेरे {relation} उसी कक्षा में पढ़ते हैं।",
              "Mere {relation} usi kaksha mein padhte hain.",
              "My {relation} studies in that very class."),
        ),
        L(
            V("{months} महीने में एक भी प्रयोग नहीं करवाया गया।",
              "{months} maheene mein ek bhi prayog nahin karvaaya gaya.",
              "In {months} months not one experiment was conducted."),
            V("कमरे पर ताला ही लगा रहता है।",
              "Kamre par taala hi laga rehta hai.",
              "The room stays locked."),
        ),
        OPT(
            V("बच्चों ने कई बार शिक्षक से कहा था।",
              "Bachchon ne kai baar shikshak se kaha tha.",
              "The children had told the teacher several times."),
            V("जवाब मिला कि सामान नहीं आया।",
              "Jawaab mila ki saamaan nahin aaya.",
              "The answer was that the equipment had not come."),
        ),
        L(
            V("न मैंने शुल्क रोका, न देर से दिया।",
              "Na maine shulk roka, na der se diya.",
              "I neither withheld the fee nor paid it late."),
            V("{total} पूरा एक साथ जमा किया था।",
              "{total} poora ek saath jama kiya tha.",
              "I paid the whole {total} in one go."),
        ),
        OPT(
            V("कक्षा में चालीस से ज़्यादा बच्चे हैं।",
              "Kaksha mein chaalees se zyaada bachche hain.",
              "There are more than forty children in the class."),
            V("सबसे यही शुल्क लिया गया है।",
              "Sabse yahi shulk liya gaya hai.",
              "The same fee has been taken from all of them."),
        ),
        OPT(
            V("अगर प्रयोग करवा दिए जाएँ, तो शुल्क वापस नहीं चाहिए।",
              "Agar prayog karvaa diye jaayen, to shulk waapas nahin chaahiye.",
              "If the experiments are conducted, I do not want the fee back."),
            V("पढ़ाई ज़्यादा ज़रूरी है।",
              "Padhaai zyaada zaroori hai.",
              "The learning matters more."),
        ),
        OPT(
            V("{d2} को अभिभावकों की बैठक है।",
              "{d2} ko abhibhaavakon ki baithak hai.",
              "There is a parents meeting on {d2}."),
            V("वहाँ भी यह बात रख {g_dunga}।",
              "Wahaan bhi yah baat rakh {g_dunga}.",
              "I will raise this there as well."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं मिला, तो मैं शिक्षा विभाग को लिख {g_dunga}।",
              "Agar {days} din mein jawaab nahin mila, to main shiksha vibhaag ko likh {g_dunga}.",
              "If no answer comes within {days} days, I will write to the education department."),
            V("अगर {fee} का हिसाब दिखा दिया जाए, तो मामला ख़त्म।",
              "Agar {fee} ka hisaab dikha diya jaaye, to maamla khatm.",
              "If the accounts for {fee} are shown, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what was decided on {ref}."),
            V("{phone} पर लिखकर भेज दीजिए तो अच्छा रहेगा।",
              "{phone} par likhkar bhej dijiye to achchha rahega.",
              "It would be good if you sent it in writing to {phone}."),
        ),
    ])


def b_olympiad(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), school=S.pick(rng, E.SCHOOL),
        relation=S.pick(rng, E.RELATION_F),
        fee=rupees(rng.choice([250, 400, 600])),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        time=clock(rng.choice([9, 10]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])), **g)


sc_olympiad = Scenario(
    "olympiad_entry", "An olympiad entry paid for but no roll number issued",
    ["organisations", "amounts", "times", "digits", "negation", "condition"],
    b_olympiad,
    [
        L(
            V("{greet}, {name} {g_bol}, ओलंपियाड का अनुक्रमांक नहीं आया।",
              "{greet}, {name} {g_bol}, olympiad ka anukramaank nahin aaya.",
              "{greet}, this is {name}; the olympiad roll number has not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, आवेदन {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, aavedan {ref} mera hai.",
              "{greet}, this is {name} from {city}; application {ref} is mine."),
            V("{d1} को {school} के ज़रिए {fee} जमा किया था।",
              "{d1} ko {school} ke zariye {fee} jama kiya tha.",
              "On {d1} I paid {fee} through {school}."),
            V("{name} {g_bol}, मेरी {relation} को परीक्षा देनी है।",
              "{name} {g_bol}, meri {relation} ko pareeksha deni hai.",
              "This is {name}; my {relation} has to sit the examination."),
        ),
        L(
            V("आवेदन संख्या {ref} है और {school} से भेजा गया था।",
              "Aavedan sankhya {ref} hai aur {school} se bheja gaya tha.",
              "The application number is {ref} and it was sent through {school}."),
            V("शुल्क {fee} की रसीद भी मेरे पास है।",
              "Shulk {fee} ki raseed bhi mere paas hai.",
              "I also have the receipt for the {fee} fee."),
        ),
        L(
            V("परीक्षा {d2} को सुबह {time} पर है।",
              "Pareeksha {d2} ko subah {time} par hai.",
              "The examination is at {time} on the morning of {d2}."),
            V("अनुक्रमांक के बिना बैठने नहीं देंगे।",
              "Anukramaank ke bina baithne nahin denge.",
              "Without the roll number they will not let her sit."),
        ),
        OPT(
            V("स्कूल कहता है कि सूची भेज दी गई है।",
              "School kehta hai ki soochi bhej di gayi hai.",
              "The school says the list has been sent."),
            V("वेबसाइट पर नाम नहीं दिखता।",
              "Website par naam nahin dikhta.",
              "The name does not show on the website."),
        ),
        L(
            V("न नाम की वर्तनी ग़लत है, न कक्षा।",
              "Na naam ki vartani galat hai, na kaksha.",
              "Neither the spelling of the name nor the class is wrong."),
            V("{ref} में सब सही भरा था।",
              "{ref} mein sab sahi bhara tha.",
              "Everything in {ref} was filled correctly."),
        ),
        OPT(
            V("तैयारी महीनों से चल रही है।",
              "Taiyaari maheenon se chal rahi hai.",
              "The preparation has been going on for months."),
            V("एक मौक़ा छूट जाएगा।",
              "Ek mauka chhoot jaayega.",
              "One chance will be lost."),
        ),
        OPT(
            V("अगर केंद्र बदलना पड़े, तो चल जाएगा।",
              "Agar kendra badalna pade, to chal jaayega.",
              "If the centre has to be changed, that is fine."),
            V("बस परीक्षा में बैठने दीजिए।",
              "Bas pareeksha mein baithne dijiye.",
              "Just let her sit the examination."),
        ),
        OPT(
            V("{school} के दफ़्तर में दो बार पूछ {g_chuka} हूँ।",
              "{school} ke daftar mein do baar poochh {g_chuka} hoon.",
              "I have asked at the {school} office twice."),
            V("वहाँ से यहाँ भेज दिया जाता है।",
              "Wahaan se yahaan bhej diya jaata hai.",
              "From there I am sent here."),
        ),
        L(
            V("अगर {days} दिन में अनुक्रमांक नहीं आया, तो परीक्षा छूट जाएगी।",
              "Agar {days} din mein anukramaank nahin aaya, to pareeksha chhoot jaayegi.",
              "If the roll number does not come within {days} days, the examination will be missed."),
            V("अगर {ref} पर काग़ज़ निकल जाए, तो हम {d2} को पहुँच जाएँगे।",
              "Agar {ref} par kaagaz nikal jaaye, to hum {d2} ko pahunch jaayenge.",
              "If the paper is issued on {ref}, we will be there on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि नाम सूची में है या नहीं।",
              "Kripya {phone} par bata dijiye ki naam soochi mein hai ya nahin.",
              "Please tell me on {phone} whether the name is on the list."),
            V("अनुक्रमांक {phone} पर भेज दीजिए।",
              "Anukramaank {phone} par bhej dijiye.",
              "Send the roll number to {phone}."),
        ),
    ])


def b_hostelref(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), school=S.pick(rng, E.SCHOOL),
        bank=S.pick(rng, E.BANK),
        fee=rupees(rng.choice([24000, 36000, 48000])),
        refund=rupees(rng.choice([12000, 18000, 24000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_hostelref = Scenario(
    "hostel_fee_refund", "A hostel fee refund pending after leaving early",
    ["amounts", "organisations", "dates", "digits", "negation", "condition"],
    b_hostelref,
    [
        L(
            V("{greet}, {name} {g_bol}, छात्रावास की फ़ीस की वापसी नहीं आई।",
              "{greet}, {name} {g_bol}, chhaatraavaas ki fees ki waapsi nahin aayi.",
              "{greet}, this is {name}; the hostel fee refund has not come."),
            V("{greet}, मैं {name} {g_bol} {city} से, अर्ज़ी {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, arzi {ref} meri hai.",
              "{greet}, this is {name} from {city}; application {ref} is mine."),
            V("{d1} को कमरा ख़ाली कर दिया था।",
              "{d1} ko kamra khaali kar diya tha.",
              "On {d1} I had vacated the room."),
            V("{name} {g_bol}, {school} में पूरे साल का {fee} जमा था।",
              "{name} {g_bol}, {school} mein poore saal ka {fee} jama tha.",
              "This is {name}; {fee} for the whole year was paid at {school}."),
        ),
        L(
            V("अर्ज़ी संख्या {ref} है और वापसी {refund} की बनती है।",
              "Arzi sankhya {ref} hai aur waapsi {refund} ki banti hai.",
              "The application number is {ref} and the refund due is {refund}."),
            V("खाता संख्या {acct} है, {bank} में।",
              "Khaata sankhya {acct} hai, {bank} mein.",
              "The account number is {acct}, at {bank}."),
        ),
        L(
            V("{months} महीने ही रहा, बाक़ी का पैसा लौटना चाहिए।",
              "{months} maheene hi raha, baaki ka paisa lautna chaahiye.",
              "I stayed only {months} months, so the rest should come back."),
            V("कमरा और सामान दोनों सौंप दिए थे।",
              "Kamra aur saamaan donon saunp diye the.",
              "I handed over both the room and the fittings."),
        ),
        OPT(
            V("वार्डन से अनापत्ति पत्र भी ले लिया था।",
              "Warden se anaapatti patra bhi le liya tha.",
              "I had also taken the no-objection letter from the warden."),
            V("उसकी नक़ल अर्ज़ी के साथ लगी है।",
              "Uski naqal arzi ke saath lagi hai.",
              "A copy of it is attached with the application."),
        ),
        L(
            V("न कमरे में कोई नुक़सान किया, न बिजली का बिल बाक़ी है।",
              "Na kamre mein koi nuqsaan kiya, na bijli ka bill baaki hai.",
              "I caused no damage in the room and no electricity bill is pending."),
            V("{ref} में यह सब दर्ज है।",
              "{ref} mein yah sab darj hai.",
              "All of this is recorded in {ref}."),
        ),
        OPT(
            V("घर से दूर पढ़ना मुश्किल हो गया था।",
              "Ghar se door padhna mushkil ho gaya tha.",
              "Studying far from home had become difficult."),
            V("इसीलिए बीच में छोड़ना पड़ा।",
              "Isiliye beech mein chhodna pada.",
              "That is why I had to leave midway."),
        ),
        OPT(
            V("अगर कुछ कटौती बनती है, तो काट लीजिए।",
              "Agar kuch katauti banti hai, to kaat lijiye.",
              "If some deduction is due, take it."),
            V("पर बाक़ी पैसा लौटा दीजिए।",
              "Par baaki paisa lautaa dijiye.",
              "But return the rest of the money."),
        ),
        OPT(
            V("{d2} तक अगली जगह की फ़ीस देनी है।",
              "{d2} tak agli jagah ki fees deni hai.",
              "The fee at the next place has to be paid by {d2}."),
            V("इसी पैसे से देनी थी।",
              "Isi paise se deni thi.",
              "It was to be paid from this very money."),
        ),
        L(
            V("अगर {days} दिन में {refund} नहीं आया, तो मुझे लिखकर देना पड़ेगा।",
              "Agar {days} din mein {refund} nahin aaya, to mujhe likhkar dena padega.",
              "If {refund} does not come within {days} days, I will have to put it in writing."),
            V("अगर {acct} में पैसा आ जाए, तो मामला ख़त्म।",
              "Agar {acct} mein paisa aa jaaye, to maamla khatm.",
              "If the money reaches {acct}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} कहाँ तक पहुँचा है।",
              "Kripya {phone} par bata dijiye ki {ref} kahaan tak pahuncha hai.",
              "Please tell me on {phone} how far {ref} has got."),
            V("पैसा जाते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa jaate hi {phone} par khabar kar dijiye.",
              "As soon as the money goes out, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_library, sc_labfee, sc_olympiad, sc_hostelref]
