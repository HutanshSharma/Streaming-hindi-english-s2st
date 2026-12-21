# Vehicles: learner's licence, ownership transfer, fitness, challans, scrapping.
#
# Registration numbers and challan numbers are read out constantly in these
# calls, which is what makes them worth having: they put long digit strings in
# the middle of ordinary sentences, in all three of the ways a speaker says them.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_learner(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([150, 200, 350])), d1=d1, d2=d2,
        app=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        phone=S.phone(rng, st), days=small(rng.choice([7, 10, 15])),
        school=S.pick(rng, E.SCHOOL), relation=S.pick(rng, E.RELATION_M), **g)


sc_learner = Scenario(
    "learner_licence", "Booking the test for a learner's licence",
    ["documents", "times", "amounts", "digits", "negation", "condition"],
    b_learner,
    [
        L(
            V("{greet}, {name} {g_bol}, लर्निंग लाइसेंस का टेस्ट बुक करवाना है।",
              "{greet}, {name} {g_bol}, learning licence ka test book karvaana hai.",
              "{greet}, this is {name}; I need to book the test for a learner's licence."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {d1} का स्लॉट चाहिए था।",
              "{greet}, main {name} {g_bol} {locality} se, {d1} ka slot chaahiye tha.",
              "{greet}, this is {name} from {locality}; I wanted a slot on {d1}."),
            V("आवेदन {app} भर {g_chuka} हूँ, पर टेस्ट की तारीख़ नहीं मिली।",
              "Aavedan {app} bhar {g_chuka} hoon, par test ki taareekh nahin mili.",
              "I have filled application {app}, but no test date has come."),
            V("{name} {g_bol}, {fee} जमा हो चुके हैं, आगे क्या करना है?",
              "{name} {g_bol}, {fee} jama ho chuke hain, aage kya karna hai?",
              "This is {name}; {fee} has been paid, so what do I do next?"),
        ),
        L(
            V("आवेदन संख्या {app} है और फ़ीस {fee} ऑनलाइन भर दी गई है।",
              "Aavedan sankhya {app} hai aur fees {fee} online bhar di gayi hai.",
              "The application number is {app} and the fee of {fee} has been paid online."),
            V("{app} पर {d1} को फ़ॉर्म गया था, {fee} उसी दिन कट गए।",
              "{app} par {d1} ko form gaya tha, {fee} usi din kat gaye.",
              "The form went in on {d1} under {app}, and {fee} was deducted that day."),
        ),
        L(
            V("{locality} वाले केंद्र पर {time} का समय मिल जाए तो ठीक रहेगा।",
              "{locality} waale kendra par {time} ka samay mil jaaye to theek rahega.",
              "It would suit me to get a time of {time} at the centre in {locality}."),
            V("{time} से पहले का कोई स्लॉट हो तो दे दीजिए, दूर से आना है।",
              "{time} se pehle ka koi slot ho to de dijiye, door se aana hai.",
              "If there is any slot before {time}, please give it; I have to come from far."),
        ),
        OPT(
            V("{school} में पढ़ाई के साथ ड्राइविंग सीख {g_raha} हूँ।",
              "{school} mein padhaai ke saath driving seekh {g_raha} hoon.",
              "I am learning to drive alongside my studies at {school}."),
            V("मेरे {relation} गाड़ी सिखा रहे हैं, उन्हीं के साथ आ {g_jaunga}।",
              "Mere {relation} gaadi sikha rahe hain, unhin ke saath aa {g_jaunga}.",
              "My {relation} is teaching me to drive, and I will come with them."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न जन्मतिथि ग़लत भरी है।",
              "{app} mein na koi kaagaz kam hai, na janmatithi galat bhari hai.",
              "On {app} no paper is missing, and the date of birth is not wrongly filled."),
            V("मैंने पहले कभी लाइसेंस नहीं बनवाया, {app} ही पहला आवेदन है।",
              "Maine pehle kabhi licence nahin banvaaya, {app} hi pehla aavedan hai.",
              "I have never had a licence made before; {app} is my first application."),
        ),
        OPT(
            V("{city} के केंद्र पर भीड़ सुनी है, इसलिए पहले से पूछ {g_raha} हूँ।",
              "{city} ke kendra par bheed suni hai, isliye pehle se poochh {g_raha} hoon.",
              "I hear the centre in {city} is crowded, so I am asking in advance."),
            V("टेस्ट ऑनलाइन होता है या वहीं जाकर देना पड़ता है?",
              "Test online hota hai ya wahin jaakar dena padta hai?",
              "Is the test taken online, or does one have to go there and sit it?"),
        ),
        OPT(
            V("{d1} को अगर जगह न हो तो {d2} का भी चल जाएगा।",
              "{d1} ko agar jagah na ho to {d2} ka bhi chal jaayega.",
              "If there is no room on {d1}, {d2} will do as well."),
            V("साथ में क्या-क्या लाना है, {phone} पर भिजवा दीजिए।",
              "Saath mein kya-kya laana hai, {phone} par bhijva dijiye.",
              "Please send to {phone} a list of what I have to bring."),
        ),
        OPT(
            V("आँखों की जाँच की रिपोर्ट भी {d1} से पहले बनवा {g_lunga}।",
              "Aankhon ki jaanch ki report bhi {d1} se pehle banva {g_lunga}.",
              "I will get the eye test report done before {d1} as well."),
            V("{fee} की रसीद का प्रिंट साथ ले {g_jaunga}, अगर माँगी जाए।",
              "{fee} ki raseed ka print saath le {g_jaunga}, agar maangi jaaye.",
              "I will carry a print of the receipt for {fee}, in case it is asked for."),
        ),
        L(
            V("अगर {days} दिन में टेस्ट नहीं हुआ, तो {fee} दोबारा भरनी पड़ेगी।",
              "Agar {days} din mein test nahin hua, to {fee} dobaara bharni padegi.",
              "If the test does not happen within {days} days, {fee} will have to be paid again."),
            V("अगर {app} पर कुछ और चाहिए तो बता दीजिए, आज ही लगा {g_dunga}।",
              "Agar {app} par kuch aur chaahiye to bata dijiye, aaj hi laga {g_dunga}.",
              "If anything more is needed for {app}, tell me and I will attach it today."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब आना है।",
              "Kripya {phone} par bata dijiye ki {app} par kab aana hai.",
              "Please tell me on {phone} when I am to come for {app}."),
            V("तारीख़ तय होते ही {phone} पर मैसेज करवा दीजिए।",
              "Taareekh tay hote hi {phone} par message karva dijiye.",
              "As soon as the date is fixed, please have a message sent to {phone}."),
        ),
    ])


def b_rc(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, seller=S.person(rng), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        reg=S.vehicle_reg(rng, st), price=rupees(rng.choice([42000, 58000, 75000, 96000])),
        fee=rupees(rng.choice([300, 500, 650])), d1=d1, d2=d2,
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), days=small(rng.choice([15, 21, 30, 45])),
        months=small(rng.randrange(2, 10)), insurer=S.pick(rng, E.INSURER), **g)


sc_rc = Scenario(
    "rc_transfer", "Transferring a vehicle into the buyer's name",
    ["documents", "amounts", "digits", "names", "negation", "condition"],
    b_rc,
    [
        L(
            V("{greet}, {name} {g_bol}, गाड़ी अपने नाम करवानी है।",
              "{greet}, {name} {g_bol}, gaadi apne naam karvaani hai.",
              "{greet}, this is {name}; I need the vehicle put in my name."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {reg} के बारे में बात करनी है।",
              "{greet}, main {name} {g_bol} {locality} se, {reg} ke baare mein baat karni hai.",
              "{greet}, this is {name} from {locality}; I need to talk about {reg}."),
            V("गाड़ी {reg} मैंने {d1} को {price} में ख़रीदी थी।",
              "Gaadi {reg} maine {d1} ko {price} mein khareedi thi.",
              "I bought the vehicle {reg} on {d1} for {price}."),
            V("{name} {g_bol}, आवेदन {app} डाले {months} महीने हो गए।",
              "{name} {g_bol}, aavedan {app} daale {months} mahine ho gaye.",
              "This is {name}; it has been {months} months since I put in application {app}."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और आवेदन {app} पर दर्ज है।",
              "Gaadi ka number {reg} hai aur aavedan {app} par darj hai.",
              "The vehicle number is {reg} and it is recorded under application {app}."),
            V("{app} पर {fee} जमा हो चुके हैं, रसीद मेरे पास है।",
              "{app} par {fee} jama ho chuke hain, raseed mere paas hai.",
              "{fee} has been paid against {app}, and I have the receipt."),
        ),
        L(
            V("बेचने वाले {seller} ने सारे काग़ज़ {d1} को ही दे दिए थे।",
              "Bechne waale {seller} ne saare kaagaz {d1} ko hi de diye the.",
              "The seller, {seller}, handed over all the papers on {d1} itself."),
            V("{seller} के दस्तख़त हो चुके हैं, {price} का भुगतान भी हो गया।",
              "{seller} ke dastakhat ho chuke hain, {price} ka bhugtaan bhi ho gaya.",
              "{seller} has signed, and the payment of {price} has been made as well."),
        ),
        OPT(
            V("{insurer} वाले कहते हैं कि बीमा नाम बदले बिना नहीं बढ़ेगा।",
              "{insurer} waale kehte hain ki beema naam badle bina nahin badhega.",
              "The people at {insurer} say the insurance cannot be renewed until the name changes."),
            V("{d2} को बीमा ख़त्म हो रहा है, उससे पहले काम होना चाहिए।",
              "{d2} ko beema khatm ho raha hai, usse pehle kaam hona chaahiye.",
              "The insurance expires on {d2}, so it has to be done before then."),
        ),
        L(
            V("{reg} पर न कोई चालान बक़ाया है, न कोई लोन चढ़ा हुआ है।",
              "{reg} par na koi chaalaan bakaaya hai, na koi loan chadha hua hai.",
              "There is no pending challan on {reg}, and no loan marked against it."),
            V("{app} में कोई काग़ज़ कम नहीं है, यह मुझे वहीं बता दिया गया था।",
              "{app} mein koi kaagaz kam nahin hai, yah mujhe wahin bata diya gaya tha.",
              "No paper is missing from {app}; I was told so right there."),
        ),
        OPT(
            V("{city} के दफ़्तर में तीन बार चक्कर लगा {g_chuka} हूँ।",
              "{city} ke daftar mein teen baar chakkar laga {g_chuka} hoon.",
              "I have already made three trips to the office in {city}."),
            V("हर बार कहा जाता है कि फ़ाइल आगे भेज दी गई है।",
              "Har baar kaha jaata hai ki file aage bhej di gayi hai.",
              "Every time I am told the file has been sent onward."),
        ),
        OPT(
            V("गाड़ी {months} महीने से खड़ी है, चला भी नहीं {g_sakta}।",
              "Gaadi {months} mahine se khadi hai, chala bhi nahin {g_sakta}.",
              "The vehicle has been standing for {months} months and I cannot even drive it."),
            V("{price} देकर भी गाड़ी मेरे नाम पर नहीं है, यही दुख है।",
              "{price} dekar bhi gaadi mere naam par nahin hai, yahi dukh hai.",
              "Even after paying {price} the vehicle is not in my name, and that is the trouble."),
        ),
        OPT(
            V("{seller} अब {city} में नहीं रहते, दोबारा दस्तख़त मुश्किल होंगे।",
              "{seller} ab {city} mein nahin rehte, dobaara dastakhat mushkil honge.",
              "{seller} no longer lives in {city}, so getting signatures again would be hard."),
            V("अगर कुछ और चाहिए तो {phone} पर बता दीजिए, आज ही भेज {g_dunga}।",
              "Agar kuch aur chaahiye to {phone} par bata dijiye, aaj hi bhej {g_dunga}.",
              "If anything more is needed, tell me on {phone} and I will send it today."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं बदला, तो बीमा और चालान दोनों अटकेंगे।",
              "Agar {days} din mein naam nahin badla, to beema aur chaalaan donon atkenge.",
              "If the name is not changed within {days} days, both the insurance and the challans will be stuck."),
            V("अगर {app} पर कोई आपत्ति है तो {d2} से पहले बता दीजिए।",
              "Agar {app} par koi aapatti hai to {d2} se pehle bata dijiye.",
              "If there is any objection on {app}, please tell me before {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {reg} की फ़ाइल कहाँ तक पहुँची।",
              "Kripya {phone} par bata dijiye ki {reg} ki file kahaan tak pahunchi.",
              "Please tell me on {phone} how far the file for {reg} has got."),
            V("नया कार्ड बनते ही {phone} पर ख़बर कर दीजिए।",
              "Naya card bante hi {phone} par khabar kar dijiye.",
              "As soon as the new card is made, let me know on {phone}."),
        ),
    ])


def b_challan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), other=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), reg=S.vehicle_reg(rng, st),
        amount=rupees(rng.choice([500, 1000, 2000, 5000])),
        wrong=rupees(rng.choice([200, 300, 700])), d1=d1, d2=d2,
        challan=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        time=clock(rng.choice([4, 5, 6]), rng.choice([0, 15, 30, 45]), "shaam"),
        phone=S.phone(rng, st), days=small(rng.choice([7, 10, 15])),
        company=S.pick(rng, E.COMPANY), **g)


sc_challan = Scenario(
    "challan_dispute", "A traffic fine for a vehicle that was elsewhere",
    ["amounts", "times", "places", "digits", "negation", "self-correction"],
    b_challan,
    [
        L(
            V("{greet}, {name} {g_bol}, एक चालान को लेकर शिकायत करनी है।",
              "{greet}, {name} {g_bol}, ek chaalaan ko lekar shikaayat karni hai.",
              "{greet}, this is {name}; I need to complain about a challan."),
            V("{greet}, मैं {name} {g_bol}, गाड़ी {reg} पर ग़लत चालान कट गया है।",
              "{greet}, main {name} {g_bol}, gaadi {reg} par galat chaalaan kat gaya hai.",
              "{greet}, this is {name}; a wrong challan has been issued against vehicle {reg}."),
            V("चालान नंबर {challan} है और उसमें {amount} माँगे गए हैं।",
              "Chaalaan number {challan} hai aur usmein {amount} maange gaye hain.",
              "The challan number is {challan} and {amount} has been demanded on it."),
            V("{d1} को {time} का चालान दिखा रहा है, पर गाड़ी वहाँ थी ही नहीं।",
              "{d1} ko {time} ka chaalaan dikha raha hai, par gaadi wahaan thi hi nahin.",
              "It shows a challan at {time} on {d1}, but the vehicle was not there at all."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और चालान {challan} पर कटा है।",
              "Gaadi ka number {reg} hai aur chaalaan {challan} par kata hai.",
              "The vehicle number is {reg} and the challan is issued under {challan}."),
            V("{challan} में जुर्माना {amount} लिखा है, जो मुझे मंज़ूर नहीं।",
              "{challan} mein jurmaana {amount} likha hai, jo mujhe manzoor nahin.",
              "The fine written on {challan} is {amount}, which I do not accept."),
        ),
        L(
            V("उस दिन गाड़ी {other} में थी, {city} में थी ही नहीं।",
              "Us din gaadi {other} mein thi, {city} mein thi hi nahin.",
              "That day the vehicle was in {other}; it was not in {city} at all."),
            V("जुर्माना {wrong} दिख रहा था, नहीं, सॉरी, {amount} लिखा है।",
              "Jurmaana {wrong} dikh raha tha, nahin, sorry, {amount} likha hai.",
              "The fine showed as {wrong} — no, sorry, it reads {amount}."),
        ),
        OPT(
            V("{d1} को मैं {company} के काम से {other} गया {g_tha}।",
              "{d1} ko main {company} ke kaam se {other} gaya {g_tha}.",
              "On {d1} I had gone to {other} for work for {company}."),
            V("टोल की रसीद से साबित हो जाएगा कि गाड़ी {other} में थी।",
              "Toll ki raseed se saabit ho jaayega ki gaadi {other} mein thi.",
              "The toll receipt will prove the vehicle was in {other}."),
        ),
        L(
            V("{reg} पर इससे पहले कभी कोई चालान नहीं कटा।",
              "{reg} par isse pehle kabhi koi chaalaan nahin kata.",
              "No challan has ever been issued against {reg} before this."),
            V("न मैंने सिग्नल तोड़ा, न {challan} वाली जगह मैं कभी गया।",
              "Na maine signal toda, na {challan} waali jagah main kabhi gaya.",
              "I did not jump a signal, and I have never been to the place on {challan}."),
        ),
        OPT(
            V("फ़ोटो में गाड़ी का रंग भी मेरी गाड़ी से नहीं मिलता।",
              "Photo mein gaadi ka rang bhi meri gaadi se nahin milta.",
              "Even the colour of the vehicle in the photograph does not match mine."),
            V("नंबर प्लेट में शायद एक अक्षर ग़लत पढ़ा गया है।",
              "Number plate mein shaayad ek akshar galat padha gaya hai.",
              "Perhaps one letter on the number plate has been read wrongly."),
        ),
        OPT(
            V("{locality} थाने में भी {d2} को लिखित शिकायत दे {g_chuka} हूँ।",
              "{locality} thaane mein bhi {d2} ko likhit shikaayat de {g_chuka} hoon.",
              "I have also given a written complaint at the {locality} police station on {d2}."),
            V("वहाँ से कहा गया कि ऑनलाइन ही आपत्ति दर्ज करवाइए।",
              "Wahaan se kaha gaya ki online hi aapatti darj karvaaiye.",
              "There I was told to register the objection online instead."),
        ),
        OPT(
            V("{amount} भरने को तैयार नहीं हूँ जब ग़लती मेरी है ही नहीं।",
              "{amount} bharne ko taiyaar nahin hoon jab galti meri hai hi nahin.",
              "I am not willing to pay {amount} when the fault is not mine at all."),
            V("अगर जाँच में मैं ग़लत निकला तो {amount} उसी दिन भर {g_dunga}।",
              "Agar jaanch mein main galat nikla to {amount} usi din bhar {g_dunga}.",
              "If the inquiry finds me wrong, I will pay {amount} that very day."),
        ),
        L(
            V("अगर {days} दिन में {challan} रद्द नहीं हुआ, तो मुझे अदालत जाना पड़ेगा।",
              "Agar {days} din mein {challan} radd nahin hua, to mujhe adaalat jaana padega.",
              "If {challan} is not cancelled within {days} days, I will have to go to court."),
            V("अगर फ़ोटो दोबारा देख ली जाए, तो {reg} साफ़ पढ़ा जा सकता है।",
              "Agar photo dobaara dekh li jaaye, to {reg} saaf padha ja sakta hai.",
              "If the photograph is looked at again, {reg} can be read clearly."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {challan} पर क्या फ़ैसला हुआ।",
              "Kripya {phone} par bata dijiye ki {challan} par kya faisla hua.",
              "Please tell me on {phone} what has been decided on {challan}."),
            V("जाँच पूरी होते ही {phone} पर ख़बर कर दीजिए।",
              "Jaanch poori hote hi {phone} par khabar kar dijiye.",
              "As soon as the inquiry is complete, let me know on {phone}."),
        ),
    ])


def b_fitness(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 28)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        reg=S.vehicle_reg(rng, st),
        fee=rupees(rng.choice([600, 900, 1200, 1500])),
        loss=rupees(rng.choice([3000, 5000, 8000])), d1=d1, d2=d2,
        app=S.numeric_code(rng, 9, [3, 3, 3], style=st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        phone=S.phone(rng, st), days=small(rng.choice([5, 7, 10, 15])),
        company=S.pick(rng, E.COMPANY), **g)


sc_fitness = Scenario(
    "fitness_certificate", "A fitness certificate for a goods vehicle",
    ["documents", "amounts", "times", "digits", "negation", "condition"],
    b_fitness,
    [
        L(
            V("{greet}, {name} {g_bol}, गाड़ी का फ़िटनेस करवाना है।",
              "{greet}, {name} {g_bol}, gaadi ka fitness karvaana hai.",
              "{greet}, this is {name}; I need to get the vehicle's fitness done."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {reg} का फ़िटनेस {d1} को ख़त्म हो रहा है।",
              "{greet}, main {name} {g_bol} {locality} se, {reg} ka fitness {d1} ko khatm ho raha hai.",
              "{greet}, this is {name} from {locality}; the fitness for {reg} expires on {d1}."),
            V("आवेदन {app} पर {fee} भर {g_chuka} हूँ, तारीख़ नहीं मिल रही।",
              "Aavedan {app} par {fee} bhar {g_chuka} hoon, taareekh nahin mil rahi.",
              "I have paid {fee} against application {app}, but cannot get a date."),
            V("{name} {g_bol}, गाड़ी {reg} {days} दिन से खड़ी है।",
              "{name} {g_bol}, gaadi {reg} {days} din se khadi hai.",
              "This is {name}; the vehicle {reg} has been standing for {days} days."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और आवेदन {app} पर चढ़ चुका है।",
              "Gaadi ka number {reg} hai aur aavedan {app} par chadh chuka hai.",
              "The vehicle number is {reg} and it has gone on under application {app}."),
            V("{app} पर {fee} कट चुके हैं, पर निरीक्षण की तारीख़ नहीं आई।",
              "{app} par {fee} kat chuke hain, par nireekshan ki taareekh nahin aayi.",
              "{fee} has been deducted against {app}, but no inspection date has come."),
        ),
        L(
            V("{time} तक गाड़ी {locality} वाले यार्ड में पहुँचा {g_dunga}।",
              "{time} tak gaadi {locality} waale yard mein pahuncha {g_dunga}.",
              "I will have the vehicle at the yard in {locality} by {time}."),
            V("{d2} को निरीक्षण रख लीजिए, गाड़ी तैयार मिलेगी।",
              "{d2} ko nireekshan rakh lijiye, gaadi taiyaar milegi.",
              "Please set the inspection for {d2}; the vehicle will be ready."),
        ),
        OPT(
            V("{company} का माल रुका पड़ा है, रोज़ का नुक़सान हो रहा है।",
              "{company} ka maal ruka pada hai, roz ka nuksaan ho raha hai.",
              "{company}'s goods are lying held up, and there is a loss every day."),
            V("हर दिन का क़रीब {loss} का नुक़सान बैठ रहा है।",
              "Har din ka kareeb {loss} ka nuksaan baith raha hai.",
              "The loss works out to about {loss} a day."),
        ),
        L(
            V("{reg} पर न कोई चालान है, न बीमा में कोई कमी है।",
              "{reg} par na koi chaalaan hai, na beema mein koi kami hai.",
              "There is no challan on {reg}, and nothing lacking in the insurance."),
            V("{app} में सारे काग़ज़ पूरे हैं, कुछ भी बाक़ी नहीं है।",
              "{app} mein saare kaagaz poore hain, kuch bhi baaki nahin hai.",
              "All the papers on {app} are complete; nothing at all is left."),
        ),
        OPT(
            V("{city} वाले केंद्र पर रोज़ जाकर पूछ {g_raha} हूँ।",
              "{city} waale kendra par roz jaakar poochh {g_raha} hoon.",
              "I go to the centre in {city} every day and ask."),
            V("वहाँ कहते हैं कि निरीक्षक की छुट्टी चल रही है।",
              "Wahaan kehte hain ki nireekshak ki chhutti chal rahi hai.",
              "There they say the inspector is on leave."),
        ),
        OPT(
            V("गाड़ी की मरम्मत {d1} से पहले ही करवा {g_chuka} हूँ।",
              "Gaadi ki marammat {d1} se pehle hi karva {g_chuka} hoon.",
              "I had the vehicle repaired before {d1} itself."),
            V("ब्रेक, लाइट, सब दुरुस्त हैं, कहीं कोई कमी नहीं मिलेगी।",
              "Brake, light, sab durust hain, kahin koi kami nahin milegi.",
              "Brakes, lights, everything is in order; no fault will be found anywhere."),
        ),
        OPT(
            V("अगर {time} का समय न हो तो दोपहर का दे दीजिए।",
              "Agar {time} ka samay na ho to dopahar ka de dijiye.",
              "If {time} is not possible, please give me an afternoon slot."),
            V("{fee} की रसीद और काग़ज़ सब साथ ले {g_jaunga}।",
              "{fee} ki raseed aur kaagaz sab saath le {g_jaunga}.",
              "I will bring the receipt for {fee} and all the papers."),
        ),
        L(
            V("अगर {days} दिन में फ़िटनेस नहीं हुआ, तो गाड़ी सड़क पर नहीं उतर पाएगी।",
              "Agar {days} din mein fitness nahin hua, to gaadi sadak par nahin utar paayegi.",
              "If the fitness is not done within {days} days, the vehicle cannot go on the road."),
            V("अगर {d2} को जगह नहीं है, तो उससे पहले की कोई तारीख़ दे दीजिए।",
              "Agar {d2} ko jagah nahin hai, to usse pehle ki koi taareekh de dijiye.",
              "If there is no room on {d2}, please give me any date before it."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} पर कब बुलाया जाएगा।",
              "Kripya {phone} par bata dijiye ki {app} par kab bulaaya jaayega.",
              "Please tell me on {phone} when I will be called for {app}."),
            V("तारीख़ मिलते ही {phone} पर मैसेज भिजवा दीजिए।",
              "Taareekh milte hi {phone} par message bhijva dijiye.",
              "As soon as a date comes, please have a message sent to {phone}."),
        ),
    ])


def b_scrap(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        reg=S.vehicle_reg(rng, st), years=small(rng.randrange(12, 22)),
        price=rupees(rng.choice([12000, 18000, 25000, 34000])),
        fee=rupees(rng.choice([200, 400, 600])), d1=d1, d2=d2,
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), days=small(rng.choice([10, 15, 21, 30])),
        shop=S.pick(rng, E.SHOP), **g)


sc_scrap = Scenario(
    "vehicle_scrap", "Taking an old vehicle off the register",
    ["documents", "amounts", "digits", "numbers", "negation", "condition"],
    b_scrap,
    [
        L(
            V("{greet}, {name} {g_bol}, पुरानी गाड़ी का पंजीकरण रद्द करवाना है।",
              "{greet}, {name} {g_bol}, puraani gaadi ka panjeekaran radd karvaana hai.",
              "{greet}, this is {name}; I need an old vehicle's registration cancelled."),
            V("{greet}, मैं {name} {g_bol} {locality} से, गाड़ी {reg} {years} साल पुरानी है।",
              "{greet}, main {name} {g_bol} {locality} se, gaadi {reg} {years} saal puraani hai.",
              "{greet}, this is {name} from {locality}; the vehicle {reg} is {years} years old."),
            V("गाड़ी {reg} {d1} को कबाड़ में दे {g_chuka} हूँ।",
              "Gaadi {reg} {d1} ko kabaad mein de {g_chuka} hoon.",
              "I handed the vehicle {reg} over for scrap on {d1}."),
            V("{name} {g_bol}, आवेदन {app} पर अब तक कुछ नहीं हुआ।",
              "{name} {g_bol}, aavedan {app} par ab tak kuch nahin hua.",
              "This is {name}; nothing has happened on application {app} so far."),
        ),
        L(
            V("गाड़ी का नंबर {reg} है और आवेदन {app} पर दर्ज करवाया है।",
              "Gaadi ka number {reg} hai aur aavedan {app} par darj karvaaya hai.",
              "The vehicle number is {reg} and I have had it recorded under application {app}."),
            V("{app} पर {fee} भी जमा कर दिए हैं, रसीद साथ है।",
              "{app} par {fee} bhi jama kar diye hain, raseed saath hai.",
              "I have paid {fee} against {app} as well, and I have the receipt."),
        ),
        L(
            V("कबाड़ी ने गाड़ी के {price} दिए थे, और प्रमाणपत्र भी दिया है।",
              "Kabaadi ne gaadi ke {price} diye the, aur pramaanpatra bhi diya hai.",
              "The scrap dealer paid {price} for the vehicle and gave a certificate too."),
            V("{shop} से {price} में सौदा हुआ था, काग़ज़ वहीं बने थे।",
              "{shop} se {price} mein sauda hua tha, kaagaz wahin bane the.",
              "The deal was done with {shop} for {price}, and the papers were made there."),
        ),
        OPT(
            V("जब तक नाम नहीं हटता, टैक्स की नोटिस आती रहेगी।",
              "Jab tak naam nahin hatta, tax ki notice aati rahegi.",
              "Until the name is removed, the tax notices will keep coming."),
            V("{d2} को भी एक नोटिस आई है, जबकि गाड़ी है ही नहीं।",
              "{d2} ko bhi ek notice aayi hai, jabki gaadi hai hi nahin.",
              "Another notice came on {d2}, even though the vehicle no longer exists."),
        ),
        L(
            V("{reg} पर न कोई चालान बाक़ी है, न कोई लोन चढ़ा था।",
              "{reg} par na koi chaalaan baaki hai, na koi loan chadha tha.",
              "No challan is outstanding on {reg}, and no loan was ever marked on it."),
            V("{app} में कोई काग़ज़ कम नहीं है, सब {d1} को ही लगा दिए थे।",
              "{app} mein koi kaagaz kam nahin hai, sab {d1} ko hi laga diye the.",
              "No paper is missing from {app}; I attached everything on {d1} itself."),
        ),
        OPT(
            V("{city} के दफ़्तर में हर बार अलग काग़ज़ माँगा जाता है।",
              "{city} ke daftar mein har baar alag kaagaz maanga jaata hai.",
              "At the office in {city} a different paper is asked for every time."),
            V("नंबर प्लेट भी जमा करवा {g_chuka} हूँ, उसकी रसीद भी है।",
              "Number plate bhi jama karva {g_chuka} hoon, uski raseed bhi hai.",
              "I have deposited the number plate as well, and I have that receipt too."),
        ),
        OPT(
            V("गाड़ी {years} साल चली, अब उसका कोई हिस्सा बचा ही नहीं।",
              "Gaadi {years} saal chali, ab uska koi hissa bacha hi nahin.",
              "The vehicle ran for {years} years; no part of it is left now."),
            V("नई गाड़ी लेने पर छूट मिलनी है, पर यही काग़ज़ चाहिए।",
              "Nayi gaadi lene par chhoot milni hai, par yahi kaagaz chaahiye.",
              "There is a discount on buying a new vehicle, but this paper is needed for it."),
        ),
        OPT(
            V("अगर दफ़्तर आना पड़े तो {phone} पर बता दीजिए, आ {g_jaunga}।",
              "Agar daftar aana pade to {phone} par bata dijiye, aa {g_jaunga}.",
              "If I have to come to the office, tell me on {phone} and I will come."),
            V("{fee} दोबारा लगे तो भी ठीक है, बस काम हो जाए।",
              "{fee} dobaara lage to bhi theek hai, bas kaam ho jaaye.",
              "Even if {fee} has to be paid again that is fine; the work just needs doing."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं हटा, तो टैक्स मेरे ऊपर चढ़ता रहेगा।",
              "Agar {days} din mein naam nahin hata, to tax mere oopar chadhta rahega.",
              "If the name is not removed within {days} days, the tax will keep mounting on me."),
            V("अगर {app} में कोई कमी है तो {phone} पर बता दीजिए।",
              "Agar {app} mein koi kami hai to {phone} par bata dijiye.",
              "If anything is lacking in {app}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {reg} कब तक रिकॉर्ड से हटेगी।",
              "Kripya {phone} par bata dijiye ki {reg} kab tak record se hategi.",
              "Please tell me on {phone} by when {reg} will come off the record."),
            V("काम होते ही {phone} पर ख़बर कर दीजिए, मैं काग़ज़ ले {g_jaunga}।",
              "Kaam hote hi {phone} par khabar kar dijiye, main kaagaz le {g_jaunga}.",
              "As soon as it is done, let me know on {phone} and I will collect the papers."),
        ),
    ])


SCENARIOS = [sc_learner, sc_rc, sc_challan, sc_fitness, sc_scrap]
