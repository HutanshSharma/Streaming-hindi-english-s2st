# Care at home: attendants, creche, home tests, teleconsultation, medicine refills.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_attendant(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, company=S.pick(rng, E.COMPANY), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY), relation=S.pick(rng, E.RELATION_F),
        hospital=S.pick(rng, E.HOSPITAL),
        monthly=rupees(rng.choice([14000, 18000, 24000, 30000])),
        daily=rupees(rng.choice([600, 800, 1100])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "subah"),
        hours=small(rng.choice([8, 10, 12])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_attendant = Scenario(
    "home_attendant", "Arranging an attendant for an elderly patient at home",
    ["times", "amounts", "numbers", "names", "negation", "condition"],
    b_attendant,
    [
        L(
            V("{greet}, {name} {g_bol}, घर के लिए एक अटेंडेंट चाहिए।",
              "{greet}, {name} {g_bol}, ghar ke liye ek attendant chaahiye.",
              "{greet}, this is {name}; I need an attendant for the house."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, {d1} से ज़रूरत है।",
              "{greet}, main {name} {g_bol} {apartment} se, {d1} se zaroorat hai.",
              "{greet}, this is {name} from {apartment}; it is needed from {d1}."),
            V("घर में मेरी {relation} बीमार हैं, उन्हें देखभाल चाहिए।",
              "Ghar mein meri {relation} beemaar hain, unhen dekhbhaal chaahiye.",
              "My {relation} at home is unwell and needs looking after."),
            V("{name} {g_bol}, {hospital} से {d1} को छुट्टी मिल रही है।",
              "{name} {g_bol}, {hospital} se {d1} ko chhutti mil rahi hai.",
              "This is {name}; discharge from {hospital} is due on {d1}."),
        ),
        L(
            V("{d1} से रोज़ {hours} घंटे के लिए किसी की ज़रूरत है।",
              "{d1} se roz {hours} ghante ke liye kisi ki zaroorat hai.",
              "From {d1} somebody is needed for {hours} hours a day."),
            V("महीने का {monthly} सुना है, या रोज़ का {daily} लगेगा?",
              "Maheene ka {monthly} suna hai, ya roz ka {daily} lagega?",
              "I hear it is {monthly} a month, or will it be {daily} a day?"),
        ),
        L(
            V("{time} से काम शुरू हो जाए तो सबसे ठीक रहेगा।",
              "{time} se kaam shuru ho jaaye to sabse theek rahega.",
              "It would suit best if the work began at {time}."),
            V("खाना बनाना नहीं है, सिर्फ़ दवा और देखभाल करनी है।",
              "Khaana banaana nahin hai, sirf dawa aur dekhbhaal karni hai.",
              "There is no cooking; only the medicines and the care."),
        ),
        OPT(
            V("{relation} को चलने में मदद चाहिए, बाक़ी सब ठीक है।",
              "{relation} ko chalne mein madad chaahiye, baaki sab theek hai.",
              "My {relation} needs help walking; everything else is fine."),
            V("{hospital} ने भी यही सलाह दी है कि कोई साथ रहे।",
              "{hospital} ne bhi yahi salaah di hai ki koi saath rahe.",
              "{hospital} has advised the same, that somebody should be with her."),
        ),
        L(
            V("रात को रुकने की ज़रूरत नहीं, न कोई भारी काम है।",
              "Raat ko rukne ki zaroorat nahin, na koi bhaari kaam hai.",
              "There is no need to stay the night, and there is no heavy work."),
            V("{apartment} में लिफ़्ट है, आने-जाने में दिक़्क़त नहीं होगी।",
              "{apartment} mein lift hai, aane-jaane mein dikkat nahin hogi.",
              "There is a lift in {apartment}, so coming and going will be no trouble."),
        ),
        OPT(
            V("कोई अनुभवी व्यक्ति हो तो बेहतर, उम्र का ख़याल रखना होता है।",
              "Koi anubhavi vyakti ho to behtar, umar ka khayaal rakhna hota hai.",
              "Somebody experienced would be better; age needs careful handling."),
            V("{locality} के आसपास का हो तो समय पर पहुँच पाएगा।",
              "{locality} ke aaspaas ka ho to samay par pahunch paayega.",
              "If they live near {locality}, they will be able to reach on time."),
        ),
        OPT(
            V("{company} का नाम किसी ने बताया था, इसलिए फ़ोन किया।",
              "{company} ka naam kisi ne bataaya tha, isliye phone kiya.",
              "Somebody mentioned {company}'s name, which is why I rang."),
            V("पहचान पत्र और पता, दोनों की कॉपी चाहिए होगी।",
              "Pehchaan patra aur pata, donon ki copy chaahiye hogi.",
              "A copy of both the identity card and the address will be needed."),
        ),
        OPT(
            V("{daily} के हिसाब से शुरू कर लें, बाद में महीने का कर देंगे।",
              "{daily} ke hisaab se shuru kar len, baad mein maheene ka kar denge.",
              "Let us begin on a {daily} basis and make it monthly later."),
            V("अगर काम ठीक रहा तो {d2} के बाद भी जारी रखेंगे।",
              "Agar kaam theek raha to {d2} ke baad bhi jaari rakhenge.",
              "If the work goes well, we will continue past {d2} as well."),
        ),
        L(
            V("अगर {days} दिन में कोई नहीं मिला, तो मुझे कहीं और देखना पड़ेगा।",
              "Agar {days} din mein koi nahin mila, to mujhe kahin aur dekhna padega.",
              "If nobody is found within {days} days, I will have to look elsewhere."),
            V("अगर {time} का समय तय हो जाए, तो मैं {monthly} पर राज़ी हूँ।",
              "Agar {time} ka samay tay ho jaaye, to main {monthly} par raazi hoon.",
              "If the timing of {time} is agreed, I am willing at {monthly}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} से कोई आ पाएगा या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} se koi aa paayega ya nahin.",
              "Please tell me on {phone} whether anybody can come from {d1}."),
            V("तय होते ही {phone} पर नाम और नंबर भिजवा दीजिए।",
              "Tay hote hi {phone} par naam aur number bhijva dijiye.",
              "Once it is settled, send the name and number to {phone}."),
        ),
    ])


def b_creche(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), company=S.pick(rng, E.COMPANY),
        locality=S.pick(rng, E.LOCALITY), child=S.person(rng),
        monthly=rupees(rng.choice([4500, 6000, 8500, 11000])),
        admission=rupees(rng.choice([2000, 3000, 5000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        start=clock(rng.choice([8, 9]), rng.choice([0, 30]), "subah"),
        end=clock(rng.choice([5, 6]), rng.choice([0, 30]), "shaam"),
        years=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_creche = Scenario(
    "creche_admission", "Putting a small child into day care before going back to work",
    ["times", "amounts", "numbers", "organisations", "negation", "condition"],
    b_creche,
    [
        L(
            V("{greet}, {name} {g_bol}, बच्चे के लिए डे-केयर देख {g_raha} हूँ।",
              "{greet}, {name} {g_bol}, bachche ke liye day-care dekh {g_raha} hoon.",
              "{greet}, this is {name}; I am looking for day care for my child."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {child} {years} साल की है।",
              "{greet}, main {name} {g_bol} {locality} se, {child} {years} saal ki hai.",
              "{greet}, this is {name} from {locality}; {child} is {years} years old."),
            V("{d1} से मुझे {company} में वापस काम पर जाना है।",
              "{d1} se mujhe {company} mein waapas kaam par jaana hai.",
              "From {d1} I have to go back to work at {company}."),
            V("{name} {g_bol}, महीने का {monthly} सुना है, यही सही है?",
              "{name} {g_bol}, maheene ka {monthly} suna hai, yahi sahi hai?",
              "This is {name}; I hear it is {monthly} a month — is that right?"),
        ),
        L(
            V("{child} को {start} से {end} तक रखना होगा।",
              "{child} ko {start} se {end} tak rakhna hoga.",
              "{child} will need to stay from {start} to {end}."),
            V("महीने का {monthly} और दाख़िले का {admission}, यही हिसाब है?",
              "Maheene ka {monthly} aur daakhile ka {admission}, yahi hisaab hai?",
              "{monthly} a month and {admission} for admission — is that the reckoning?"),
        ),
        L(
            V("{d1} से शुरू करना है, उससे पहले एक बार देखने आ {g_jaunga}।",
              "{d1} se shuru karna hai, usse pehle ek baar dekhne aa {g_jaunga}.",
              "It has to start from {d1}, and I will come and look around before that."),
            V("{locality} से आपके यहाँ तक पास ही पड़ता है।",
              "{locality} se aapke yahaan tak paas hi padta hai.",
              "It is quite close from {locality} to your place."),
        ),
        OPT(
            V("{child} अभी {school} नहीं जाती, घर पर ही रहती है।",
              "{child} abhi {school} nahin jaati, ghar par hi rehti hai.",
              "{child} does not go to {school} yet and stays at home."),
            V("पहली बार घर से अलग रहेगी, इसलिए थोड़ी चिंता है।",
              "Pehli baar ghar se alag rahegi, isliye thodi chinta hai.",
              "It will be the first time away from home, so there is some worry."),
        ),
        L(
            V("खाना घर से भेज {g_dunga}, वहाँ से कुछ नहीं चाहिए।",
              "Khaana ghar se bhej {g_dunga}, wahaan se kuch nahin chaahiye.",
              "I will send food from home; nothing is needed from there."),
            V("न कोई दवा चल रही है, न कोई एलर्जी है।",
              "Na koi dawa chal rahi hai, na koi allergy hai.",
              "No medicine is being given, and there is no allergy."),
        ),
        OPT(
            V("एक बच्चे पर कितने लोग रहते हैं, यह भी बता दीजिए।",
              "Ek bachche par kitne log rehte hain, yah bhi bata dijiye.",
              "Do also tell me how many staff there are per child."),
            V("सीसीटीवी लगा है या नहीं, यह भी जानना {g_chahta}।",
              "CCTV laga hai ya nahin, yah bhi jaanna {g_chahta}.",
              "I also want to know whether there is CCTV."),
        ),
        OPT(
            V("{end} के बाद अगर देर हो जाए, तो क्या व्यवस्था है?",
              "{end} ke baad agar der ho jaaye, to kya vyavastha hai?",
              "If I am late past {end}, what arrangement is there?"),
            V("{company} से निकलने में कभी-कभी देर हो जाती है।",
              "{company} se nikalne mein kabhi-kabhi der ho jaati hai.",
              "Leaving {company} sometimes gets delayed."),
        ),
        OPT(
            V("{admission} एक बार का है या हर साल देना होगा?",
              "{admission} ek baar ka hai ya har saal dena hoga?",
              "Is {admission} a one-time payment, or is it due every year?"),
            V("अगर {d2} तक छोड़ना पड़े, तो पैसा वापस होता है क्या?",
              "Agar {d2} tak chhodna pade, to paisa waapas hota hai kya?",
              "If we have to leave by {d2}, is the money refunded?"),
        ),
        L(
            V("अगर {d1} से जगह नहीं है, तो मुझे अभी बता दीजिए।",
              "Agar {d1} se jagah nahin hai, to mujhe abhi bata dijiye.",
              "If there is no place from {d1}, please tell me now."),
            V("अगर {start} से लिया जा सके, तो मैं {days} दिन में काग़ज़ दे {g_dunga}।",
              "Agar {start} se liya ja sake, to main {days} din mein kaagaz de {g_dunga}.",
              "If she can be taken from {start}, I will give the papers within {days} days."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} से जगह मिलेगी या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} se jagah milegi ya nahin.",
              "Please tell me on {phone} whether a place will be available from {d1}."),
            V("तय होते ही {phone} पर काग़ज़ों की सूची भेज दीजिए।",
              "Tay hote hi {phone} par kaagazon ki soochi bhej dijiye.",
              "Once it is settled, send the list of papers to {phone}."),
        ),
    ])


def b_hometest(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, hospital=S.pick(rng, E.HOSPITAL), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY), relation=S.pick(rng, E.RELATION_M),
        charge=rupees(rng.choice([900, 1400, 2200, 3200])),
        extra=rupees(rng.choice([200, 300, 500])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7, 8]), rng.choice([0, 30]), "subah"),
        tests=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_hometest = Scenario(
    "home_blood_test", "A home sample collection that did not turn up",
    ["times", "amounts", "numbers", "digits", "negation", "self-correction"],
    b_hometest,
    [
        L(
            V("{greet}, {name} {g_bol}, घर से जाँच का नमूना लेने कोई नहीं आया।",
              "{greet}, {name} {g_bol}, ghar se jaanch ka namoona lene koi nahin aaya.",
              "{greet}, this is {name}; nobody came to collect the test sample from home."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, बुकिंग {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, booking {ref} hai.",
              "{greet}, this is {name} from {apartment}; the booking is {ref}."),
            V("{d1} को {time} का समय दिया गया था, कोई नहीं पहुँचा।",
              "{d1} ko {time} ka samay diya gaya tha, koi nahin pahuncha.",
              "A time of {time} was given for {d1}, and nobody turned up."),
            V("{name} {g_bol}, {tests} जाँचें करवानी थीं, {charge} भी भर {g_chuka} हूँ।",
              "{name} {g_bol}, {tests} jaanchen karvaani theen, {charge} bhi bhar {g_chuka} hoon.",
              "This is {name}; {tests} tests were to be done and I have paid {charge}."),
        ),
        L(
            V("बुकिंग संख्या {ref} है और {charge} ऑनलाइन जा चुके हैं।",
              "Booking sankhya {ref} hai aur {charge} online ja chuke hain.",
              "The booking number is {ref} and {charge} has gone online."),
            V("{tests} जाँचें थीं, सब खाली पेट वाली थीं।",
              "{tests} jaanchen theen, sab khaali pet waali theen.",
              "There were {tests} tests, all of them fasting ones."),
        ),
        L(
            V("मेरे {relation} सुबह से भूखे बैठे रहे, {time} तक इंतज़ार किया।",
              "Mere {relation} subah se bhookhe baithe rahe, {time} tak intazaar kiya.",
              "My {relation} sat hungry from the morning, waiting until {time}."),
            V("{time} कहा था, नहीं, सॉरी, उससे भी पहले का समय दिया गया था।",
              "{time} kaha tha, nahin, sorry, usse bhi pehle ka samay diya gaya tha.",
              "{time} was said — no, sorry, an even earlier time had been given."),
        ),
        OPT(
            V("{hospital} के डॉक्टर ने {d2} को रिपोर्ट माँगी है।",
              "{hospital} ke doctor ne {d2} ko report maangi hai.",
              "The doctor at {hospital} has asked for the report on {d2}."),
            V("अब दोबारा खाली पेट बैठना पड़ेगा, यही तकलीफ़ है।",
              "Ab dobaara khaali pet baithna padega, yahi takleef hai.",
              "Now the fasting will have to be done again, and that is the hardship."),
        ),
        L(
            V("पता पूरा लिखवाया था, न फ़ोन बंद था, न कोई कॉल आई।",
              "Pata poora likhvaaya tha, na phone band tha, na koi call aayi.",
              "I gave the full address; the phone was not off, and no call came."),
            V("{apartment} के गेट पर नाम भी लिखा है, ढूँढना मुश्किल नहीं।",
              "{apartment} ke gate par naam bhi likha hai, dhoondhna mushkil nahin.",
              "The name is written at the gate of {apartment}; it is not hard to find."),
        ),
        OPT(
            V("ऐप पर स्थिति अब भी वही दिख रही है, कुछ बदला नहीं।",
              "App par sthiti ab bhi wahi dikh rahi hai, kuch badla nahin.",
              "The status on the app still shows the same; nothing has changed."),
            V("कॉल सेंटर पर फ़ोन किया तो शिकायत संख्या दे दी गई।",
              "Call centre par phone kiya to shikaayat sankhya de di gayi.",
              "When I rang the call centre, I was simply given a complaint number."),
        ),
        OPT(
            V("{locality} में आपके लोग रोज़ आते हैं, यह मुझे पता है।",
              "{locality} mein aapke log roz aate hain, yah mujhe pata hai.",
              "I know your people come to {locality} every day."),
            V("फिर मेरे यहाँ क्यों नहीं आ सके, यह समझ नहीं आया।",
              "Phir mere yahaan kyon nahin aa sake, yah samajh nahin aaya.",
              "Why they could not come to me, I do not understand."),
        ),
        OPT(
            V("{extra} और लगे तो भी ठीक है, बस आज हो जाए।",
              "{extra} aur lage to bhi theek hai, bas aaj ho jaaye.",
              "Even if {extra} more is charged that is fine, so long as it happens today."),
            V("{charge} वापस नहीं चाहिए, जाँच हो जानी चाहिए।",
              "{charge} waapas nahin chaahiye, jaanch ho jaani chaahiye.",
              "I do not want {charge} back; the tests just need to be done."),
        ),
        L(
            V("अगर {days} दिन में नमूना नहीं लिया गया, तो मैं कहीं और करवा {g_lunga}।",
              "Agar {days} din mein namoona nahin liya gaya, to main kahin aur karva {g_lunga}.",
              "If the sample is not taken within {days} days, I will get it done elsewhere."),
            V("अगर कल {time} तक कोई आ जाए, तो बात बन जाएगी।",
              "Agar kal {time} tak koi aa jaaye, to baat ban jaayegi.",
              "If somebody comes by {time} tomorrow, it will work out."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी चलते ही {phone} पर एक कॉल कर दीजिए।",
              "Aadmi chalte hi {phone} par ek call kar dijiye.",
              "As soon as the man sets off, give me a call on {phone}."),
        ),
    ])


def b_refill(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), medicine=S.pick(rng, E.MEDICINE),
        hospital=S.pick(rng, E.HOSPITAL), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_M),
        cost=rupees(rng.choice([1200, 1900, 2800, 4200])),
        paid=rupees(rng.choice([400, 700, 1100])),
        order=S.alpha_code(rng, 2, 7, [2, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        strips=small(rng.choice([4, 6, 9, 12])),
        days=small(rng.choice([2, 3, 5])),
        months=small(rng.randrange(4, 30)), **g)


sc_refill = Scenario(
    "medicine_refill", "A monthly medicine order delivered incomplete",
    ["products", "amounts", "numbers", "digits", "negation", "condition"],
    b_refill,
    [
        L(
            V("{greet}, {name} {g_bol}, दवा के ऑर्डर में कमी निकली है।",
              "{greet}, {name} {g_bol}, dawa ke order mein kami nikli hai.",
              "{greet}, this is {name}; a medicine order has come up short."),
            V("{greet}, मैं {name} {g_bol} {locality} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {locality} se, order {order} hai.",
              "{greet}, this is {name} from {locality}; the order is {order}."),
            V("{d1} को {strips} पत्ते {medicine} मँगवाए थे।",
              "{d1} ko {strips} patte {medicine} mangvaae the.",
              "On {d1} I ordered {strips} strips of {medicine}."),
            V("{name} {g_bol}, आधी दवा ही आई है, बाक़ी नहीं आई।",
              "{name} {g_bol}, aadhi dawa hi aayi hai, baaki nahin aayi.",
              "This is {name}; only half the medicine has come and the rest has not."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {cost} का भुगतान हो चुका है।",
              "Order sankhya {order} hai aur {cost} ka bhugtaan ho chuka hai.",
              "The order number is {order} and {cost} has been paid."),
            V("{strips} पत्ते माँगे थे, आए उससे कहीं कम।",
              "{strips} patte maange the, aaye usse kahin kam.",
              "I asked for {strips} strips, and far fewer came."),
        ),
        L(
            V("मेरे {relation} को यह दवा रोज़ लेनी होती है, नागा नहीं हो सकता।",
              "Mere {relation} ko yah dawa roz leni hoti hai, naaga nahin ho sakta.",
              "My {relation} has to take this medicine daily; it cannot be missed."),
            V("{months} महीने से यही दवा चल रही है, पर्चा भी लगा {g_chuka} हूँ।",
              "{months} mahine se yahi dawa chal rahi hai, parcha bhi laga {g_chuka} hoon.",
              "This medicine has been going for {months} months, and I have attached the prescription."),
        ),
        OPT(
            V("{hospital} के डॉक्टर ने यही लिखी है, बदल नहीं {g_sakta}।",
              "{hospital} ke doctor ne yahi likhi hai, badal nahin {g_sakta}.",
              "The doctor at {hospital} has prescribed this one; I cannot change it."),
            V("{d2} को दोबारा दिखाना है, तब तक दवा चलनी चाहिए।",
              "{d2} ko dobaara dikhaana hai, tab tak dawa chalni chaahiye.",
              "We have to see the doctor again on {d2}, and the medicine must last till then."),
        ),
        L(
            V("डिब्बा मेरे सामने खोला गया, किसी ने कुछ निकाला नहीं।",
              "Dibba mere saamne khola gaya, kisi ne kuch nikaala nahin.",
              "The packet was opened in front of me; nobody took anything out."),
            V("{order} की पर्ची पर {strips} ही लिखे हैं, यह साफ़ है।",
              "{order} ki parchi par {strips} hi likhe hain, yah saaf hai.",
              "The slip for {order} clearly says {strips}."),
        ),
        OPT(
            V("{shop} पर पूछा तो कहा गया कि स्टॉक कम था।",
              "{shop} par poochha to kaha gaya ki stock kam tha.",
              "When I asked at {shop}, I was told the stock was short."),
            V("तो पहले बता देते, मैं कहीं और से ले {g_leta}।",
              "To pehle bata dete, main kahin aur se le {g_leta}.",
              "Then it should have been said earlier; I would have bought elsewhere."),
        ),
        OPT(
            V("{paid} की दवा घर के पास से लेनी पड़ी, वह महँगी पड़ी।",
              "{paid} ki dawa ghar ke paas se leni padi, wah mehngi padi.",
              "I had to buy {paid} worth near home, and it came dearer."),
            V("हर महीने यही करना पड़े तो ऑर्डर का फ़ायदा ही क्या।",
              "Har mahine yahi karna pade to order ka faayda hi kya.",
              "If this has to be done every month, what is the use of ordering."),
        ),
        OPT(
            V("बाक़ी पत्ते आज ही भिजवा दीजिए, मैं घर पर ही हूँ।",
              "Baaki patte aaj hi bhijva dijiye, main ghar par hi hoon.",
              "Please send the remaining strips today; I am at home."),
            V("या फिर {cost} में से कम करके बाक़ी लौटा दीजिए।",
              "Ya phir {cost} mein se kam karke baaki lauta dijiye.",
              "Or else deduct from {cost} and return the difference."),
        ),
        L(
            V("अगर {days} दिन में दवा नहीं आई, तो मैं ऑर्डर बंद करवा {g_dunga}।",
              "Agar {days} din mein dawa nahin aayi, to main order band karva {g_dunga}.",
              "If the medicine does not come within {days} days, I will have the order stopped."),
            V("अगर {strips} पूरे मिल जाएँ, तो कोई शिकायत नहीं रहेगी।",
              "Agar {strips} poore mil jaayen, to koi shikaayat nahin rahegi.",
              "If I get all {strips}, there will be no complaint left."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {order} par kya karenge.",
              "Please tell me on {phone} what you will do about {order}."),
            V("दवा चलते ही {phone} पर ख़बर कर दीजिए।",
              "Dawa chalte hi {phone} par khabar kar dijiye.",
              "As soon as the medicine is despatched, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_attendant, sc_creche, sc_hometest, sc_refill]
