# Time off: gym membership, coaching, music class, temple booking, trips, tickets.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_gym(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY),
        fee=rupees(rng.choice([6000, 9000, 14000, 18000])),
        refund=rupees(rng.choice([2000, 3500, 6000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.choice([3, 6, 12])),
        used=small(rng.randrange(1, 4)),
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([7, 10, 15])), **g)


sc_gym = Scenario(
    "gym_membership", "A gym membership cut short by an injury",
    ["amounts", "numbers", "times", "digits", "negation", "condition"],
    b_gym,
    [
        L(
            V("{greet}, {name} {g_bol}, जिम की सदस्यता को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, gym ki sadasyata ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a gym membership."),
            V("{greet}, मैं {name} {g_bol} {locality} से, रसीद {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {locality} se, raseed {ref} meri hai.",
              "{greet}, this is {name} from {locality}; receipt {ref} is mine."),
            V("{d1} को {months} महीने की सदस्यता ली थी, {fee} भरे थी।",
              "{d1} ko {months} mahine ki sadasyata li thi, {fee} bhare the.",
              "On {d1} I took a {months} month membership and paid {fee}."),
            V("{name} {g_bol}, चोट लगने से अब आना बंद हो गया है।",
              "{name} {g_bol}, chot lagne se ab aana band ho gaya hai.",
              "This is {name}; since an injury I have had to stop coming."),
        ),
        L(
            V("रसीद संख्या {ref} है और {fee} एक साथ जमा किए थे।",
              "Raseed sankhya {ref} hai aur {fee} ek saath jama kiye the.",
              "The receipt number is {ref} and {fee} was paid in one go."),
            V("{months} महीने में से सिर्फ़ {used} महीने आ {g_chuka} हूँ।",
              "{months} mahine mein se sirf {used} mahine aa {g_chuka} hoon.",
              "Of the {months} months I have come for only {used}."),
        ),
        L(
            V("बाक़ी महीनों के हिसाब से {refund} बनते हैं, यही माँग रहा हूँ।",
              "Baaki maheenon ke hisaab se {refund} bante hain, yahi maang raha hoon.",
              "For the remaining months it works out to {refund}, and that is what I am asking for."),
            V("डॉक्टर ने {d2} तक कसरत बंद करने को कहा है।",
              "Doctor ne {d2} tak kasrat band karne ko kaha hai.",
              "The doctor has told me to stop exercising until {d2}."),
        ),
        OPT(
            V("{time} वाले बैच में ही आता था, कभी नागा नहीं किया।",
              "{time} waale batch mein hi aata tha, kabhi naaga nahin kiya.",
              "I used to come in the {time} batch and never missed a day."),
            V("चोट भी वहीं लगी थी, यह आपके ट्रेनर को पता है।",
              "Chot bhi wahin lagi thi, yah aapke trainer ko pata hai.",
              "The injury happened right there, as your trainer knows."),
        ),
        L(
            V("मैंने न कोई नियम तोड़ा, न किसी से कोई झगड़ा किया।",
              "Maine na koi niyam toda, na kisi se koi jhagda kiya.",
              "I broke no rule and quarrelled with nobody."),
            V("{ref} पर कहीं नहीं लिखा कि पैसा वापस नहीं होगा।",
              "{ref} par kahin nahin likha ki paisa waapas nahin hoga.",
              "Nowhere on {ref} does it say the money will not be refunded."),
        ),
        OPT(
            V("पूरा {fee} नहीं चाहिए, सिर्फ़ बाक़ी महीनों का हिस्सा चाहिए।",
              "Poora {fee} nahin chaahiye, sirf baaki maheenon ka hissa chaahiye.",
              "I do not want the whole {fee}, only the share for the remaining months."),
            V("अगर पैसा न लौटे, तो सदस्यता {d2} के बाद आगे बढ़ा दीजिए।",
              "Agar paisa na laute, to sadasyata {d2} ke baad aage badha dijiye.",
              "If the money cannot come back, extend the membership past {d2}."),
        ),
        OPT(
            V("{city} के बाक़ी जिम ऐसे मामलों में समय बढ़ा देते हैं।",
              "{city} ke baaki gym aise maamlon mein samay badha dete hain.",
              "Other gyms in {city} extend the time in such cases."),
            V("{shop} का नाम अच्छा है, इसीलिए यहीं आया था।",
              "{shop} ka naam achchha hai, isiliye yahin aaya tha.",
              "{shop} has a good name, which is why I came here."),
        ),
        OPT(
            V("डॉक्टर का पर्चा {phone} पर भेज {g_sakta}।",
              "Doctor ka parcha {phone} par bhej {g_sakta}.",
              "I can send the doctor's note to {phone}."),
            V("अगर जाँच करवानी हो तो मैं तैयार हूँ।",
              "Agar jaanch karvaani ho to main taiyaar hoon.",
              "If you want it verified, I am willing."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein kuch tay nahin hua, to main shikaayat kar {g_dunga}.",
              "If nothing is settled within {days} days, I will complain."),
            V("अगर समय {d2} तक बढ़ा दिया जाए, तो {refund} छोड़ {g_dunga}।",
              "Agar samay {d2} tak badha diya jaaye, to {refund} chhod {g_dunga}.",
              "If the time is extended to {d2}, I will drop the claim for {refund}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {ref} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done about {ref}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_music(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, school=S.pick(rng, E.SCHOOL), locality=S.pick(rng, E.LOCALITY),
        child=S.person(rng), city=S.pick(rng, E.CITY),
        fee=rupees(rng.choice([1200, 1800, 2500, 3200])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([4, 5, 6]), rng.choice([0, 30]), "shaam"),
        classes=small(rng.choice([8, 12, 16])),
        days=small(rng.choice([3, 5, 7])),
        months=small(rng.randrange(2, 9)), **g)


sc_music = Scenario(
    "music_class", "Enrolling a child in music classes and fixing the timing",
    ["times", "amounts", "numbers", "names", "negation", "condition"],
    b_music,
    [
        L(
            V("{greet}, {name} {g_bol}, संगीत की कक्षा के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, sangeet ki kaksha ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about music classes."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {child} को सिखाना है।",
              "{greet}, main {name} {g_bol} {locality} se, {child} ko sikhaana hai.",
              "{greet}, this is {name} from {locality}; it is for {child} to learn."),
            V("{d1} से शुरू करवाना {g_chahta}, जगह मिल जाएगी?",
              "{d1} se shuru karvaana {g_chahta}, jagah mil jaayegi?",
              "I want to start from {d1}; will there be a place?"),
            V("{name} {g_bol}, महीने की {fee} सुनी है, यही सही है?",
              "{name} {g_bol}, maheene ki {fee} suni hai, yahi sahi hai?",
              "This is {name}; I hear it is {fee} a month — is that right?"),
        ),
        L(
            V("महीने में {classes} कक्षाएँ होती हैं, {fee} में यही शामिल है?",
              "Maheene mein {classes} kakshaayen hoti hain, {fee} mein yahi shaamil hai?",
              "There are {classes} classes a month; is that what {fee} covers?"),
            V("{fee} हर महीने देनी होगी या एक साथ {months} महीने की?",
              "{fee} har mahine deni hogi ya ek saath {months} mahine ki?",
              "Is {fee} to be paid monthly, or {months} months together?"),
        ),
        L(
            V("{child} {school} में पढ़ती है, {time} के बाद ही आ सकती है।",
              "{child} {school} mein padhti hai, {time} ke baad hi aa sakti hai.",
              "{child} studies at {school} and can only come after {time}."),
            V("{time} वाला बैच हो तो सबसे ठीक रहेगा।",
              "{time} waala batch ho to sabse theek rahega.",
              "A batch at {time} would suit best."),
        ),
        OPT(
            V("{locality} से आपके यहाँ तक पहुँचने में बीस मिनट लगते हैं।",
              "{locality} se aapke yahaan tak pahunchne mein bees minute lagte hain.",
              "It takes twenty minutes to reach you from {locality}."),
            V("कोई लेने-छोड़ने की सुविधा हो तो और अच्छा।",
              "Koi lene-chhodne ki suvidha ho to aur achchha.",
              "If there is any pick-up and drop facility, so much the better."),
        ),
        L(
            V("{child} ने पहले कभी नहीं सीखा, बिलकुल शुरू से शुरू करना होगा।",
              "{child} ne pehle kabhi nahin seekha, bilkul shuru se shuru karna hoga.",
              "{child} has never learned before, so it must start from the very beginning."),
            V("न घर में कोई वाद्य है, न किसी ने पहले सिखाया है।",
              "Na ghar mein koi vaadya hai, na kisi ne pehle sikhaaya hai.",
              "There is no instrument at home, and nobody has taught her before."),
        ),
        OPT(
            V("वाद्य आपके यहाँ मिलेगा या हमें ख़रीदना पड़ेगा?",
              "Vaadya aapke yahaan milega ya hamein khareedna padega?",
              "Will the instrument be available there, or will we have to buy one?"),
            V("अगर ख़रीदना हो तो {d2} तक ले आ {g_jaunga}।",
              "Agar khareedna ho to {d2} tak le aa {g_jaunga}.",
              "If it has to be bought, I will bring it by {d2}."),
        ),
        OPT(
            V("{city} में और भी जगह देखी थीं, पर आपकी बात अच्छी लगी।",
              "{city} mein aur bhi jagah dekhi theen, par aapki baat achchhi lagi.",
              "I looked at other places in {city}, but what you say sounds good."),
            V("{classes} कक्षाओं में कितना आ जाएगा, यह भी बता दीजिए।",
              "{classes} kakshaaon mein kitna aa jaayega, yah bhi bata dijiye.",
              "Also tell me how much will be covered in {classes} classes."),
        ),
        OPT(
            V("परीक्षा के दिनों में छुट्टी मिल जाएगी न?",
              "Pareeksha ke dinon mein chhutti mil jaayegi na?",
              "Leave will be allowed during the exam days, will it not?"),
            V("{fee} उन महीनों में कम हो जाती है या पूरी ही लगती है?",
              "{fee} un maheenon mein kam ho jaati hai ya poori hi lagti hai?",
              "Does {fee} reduce in those months, or is the full amount charged?"),
        ),
        L(
            V("अगर {time} का बैच न हो, तो उससे पहले का कोई समय दे दीजिए।",
              "Agar {time} ka batch na ho, to usse pehle ka koi samay de dijiye.",
              "If there is no batch at {time}, give me any time before that."),
            V("अगर {d1} से जगह मिल जाए, तो मैं {days} दिन में {fee} भेज {g_dunga}।",
              "Agar {d1} se jagah mil jaaye, to main {days} din mein {fee} bhej {g_dunga}.",
              "If a place is available from {d1}, I will send {fee} within {days} days."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d1} से शुरू हो सकता है या नहीं।",
              "Kripya {phone} par bata dijiye ki {d1} se shuru ho sakta hai ya nahin.",
              "Please tell me on {phone} whether it can start from {d1}."),
            V("बैच तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Batch tay hote hi {phone} par khabar kar dijiye.",
              "As soon as the batch is fixed, let me know on {phone}."),
        ),
    ])


def b_darshan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, city=S.pick(rng, E.CITY), other=S.pick(rng, E.CITY),
        village=S.pick(rng, E.VILLAGE), relation=S.pick(rng, E.RELATION_F),
        people=small(rng.choice([4, 6, 8, 11])),
        fee=rupees(rng.choice([300, 500, 800, 1200])),
        room=rupees(rng.choice([600, 900, 1400])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([4, 5, 6]), rng.choice([0, 30]), "subah"),
        nights=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_darshan = Scenario(
    "pilgrimage_booking", "Booking darshan slots and rooms for a family trip",
    ["places", "times", "amounts", "numbers", "negation", "condition"],
    b_darshan,
    [
        L(
            V("{greet}, {name} {g_bol}, दर्शन की बुकिंग करवानी है।",
              "{greet}, {name} {g_bol}, darshan ki booking karvaani hai.",
              "{greet}, this is {name}; I need to make a darshan booking."),
            V("{greet}, मैं {name} {g_bol} {village} से, {people} लोग आ रहे हैं।",
              "{greet}, main {name} {g_bol} {village} se, {people} log aa rahe hain.",
              "{greet}, this is {name} from {village}; {people} people are coming."),
            V("{d1} को पहुँचेंगे और {nights} रात रुकना है।",
              "{d1} ko pahunchenge aur {nights} raat rukna hai.",
              "We will arrive on {d1} and need to stay {nights} nights."),
            V("{name} {g_bol}, {time} वाले दर्शन का समय मिल सकता है?",
              "{name} {g_bol}, {time} waale darshan ka samay mil sakta hai?",
              "This is {name}; can we get the darshan slot at {time}?"),
        ),
        L(
            V("{people} लोगों के लिए {d1} से {nights} रात की जगह चाहिए।",
              "{people} logon ke liye {d1} se {nights} raat ki jagah chaahiye.",
              "We need room for {people} people for {nights} nights from {d1}."),
            V("दर्शन का {fee} और कमरे का {room} सुना है, यही सही है?",
              "Darshan ka {fee} aur kamre ka {room} suna hai, yahi sahi hai?",
              "I hear darshan is {fee} and the room {room}; is that right?"),
        ),
        L(
            V("घर की {relation} बुज़ुर्ग हैं, ज़्यादा चलना मुश्किल है।",
              "Ghar ki {relation} buzurg hain, zyaada chalna mushkil hai.",
              "My {relation} at home is elderly and cannot walk much."),
            V("कमरा मंदिर के पास मिल जाए तो बहुत मदद होगी।",
              "Kamra mandir ke paas mil jaaye to bahut madad hogi.",
              "If the room can be near the temple, it would help greatly."),
        ),
        OPT(
            V("{village} से {other} तक गाड़ी से आएँगे, फिर आगे बस लेंगे।",
              "{village} se {other} tak gaadi se aayenge, phir aage bus lenge.",
              "We will come by car from {village} up to {other} and take a bus onward."),
            V("{d1} की सुबह तक पहुँच जाएँगे, देर नहीं होगी।",
              "{d1} ki subah tak pahunch jaayenge, der nahin hogi.",
              "We will arrive by the morning of {d1}; there will be no delay."),
        ),
        L(
            V("{people} से ज़्यादा लोग नहीं होंगे, यह पक्का है।",
              "{people} se zyaada log nahin honge, yah pakka hai.",
              "There will not be more than {people} people; that is certain."),
            V("न कोई बच्चा साथ है, न किसी को अलग कमरा चाहिए।",
              "Na koi bachcha saath hai, na kisi ko alag kamra chaahiye.",
              "There is no child along, and nobody needs a separate room."),
        ),
        OPT(
            V("{time} के दर्शन में भीड़ कम रहती है, ऐसा सुना है।",
              "{time} ke darshan mein bheed kam rehti hai, aisa suna hai.",
              "I hear the {time} darshan is less crowded."),
            V("अगर वह समय न मिले, तो शाम का भी चल जाएगा।",
              "Agar wah samay na mile, to shaam ka bhi chal jaayega.",
              "If that slot is not available, an evening one will do."),
        ),
        OPT(
            V("खाने की व्यवस्था वहीं हो जाती है या बाहर से लेना होगा?",
              "Khaane ki vyavastha wahin ho jaati hai ya baahar se lena hoga?",
              "Is food arranged there, or will we have to get it outside?"),
            V("{fee} में प्रसाद भी शामिल रहता है क्या?",
              "{fee} mein prasaad bhi shaamil rehta hai kya?",
              "Does {fee} include the prasad as well?"),
        ),
        OPT(
            V("{city} से आने वाले कुछ और लोग भी साथ हो सकते हैं।",
              "{city} se aane waale kuch aur log bhi saath ho sakte hain.",
              "Some others coming from {city} may join us too."),
            V("अगर संख्या बढ़ी, तो {d2} तक बता {g_dunga}।",
              "Agar sankhya badhi, to {d2} tak bata {g_dunga}.",
              "If the number goes up, I will tell you by {d2}."),
        ),
        L(
            V("अगर {d1} को जगह नहीं है, तो उसके बाद की तारीख़ दे दीजिए।",
              "Agar {d1} ko jagah nahin hai, to uske baad ki taareekh de dijiye.",
              "If there is no room on {d1}, please give a date after it."),
            V("अगर {room} में कमरा मिल जाए, तो मैं आज ही पक्का कर {g_dunga}।",
              "Agar {room} mein kamra mil jaaye, to main aaj hi pakka kar {g_dunga}.",
              "If a room is available at {room}, I will confirm today itself."),
        ),
        L(
            V("कृपया {phone} पर बुकिंग संख्या {ref} भिजवा दीजिए।",
              "Kripya {phone} par booking sankhya {ref} bhijva dijiye.",
              "Please have the booking number {ref} sent to {phone}."),
            V("पक्का होते ही {phone} पर मैसेज कर दीजिए।",
              "Pakka hote hi {phone} par message kar dijiye.",
              "Once it is confirmed, please send a message to {phone}."),
        ),
    ])


def b_tickets(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY),
        seats=small(rng.choice([3, 4, 5, 6])),
        price=rupees(rng.choice([280, 420, 650, 900])),
        total=rupees(rng.choice([1400, 2200, 3600])),
        ref=S.alpha_code(rng, 2, 6, [2, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7, 9]), rng.choice([0, 15, 30]), "raat"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_tickets = Scenario(
    "show_tickets", "Tickets booked online with the money taken twice",
    ["amounts", "numbers", "times", "digits", "negation", "self-correction"],
    b_tickets,
    [
        L(
            V("{greet}, {name} {g_bol}, टिकट की बुकिंग में गड़बड़ हो गई है।",
              "{greet}, {name} {g_bol}, ticket ki booking mein gadbad ho gayi hai.",
              "{greet}, this is {name}; something has gone wrong with a ticket booking."),
            V("{greet}, मैं {name} {g_bol} {locality} से, बुकिंग {ref} है।",
              "{greet}, main {name} {g_bol} {locality} se, booking {ref} hai.",
              "{greet}, this is {name} from {locality}; the booking is {ref}."),
            V("{d1} को {seats} टिकट लिए थे, पर पैसा दो बार कटा।",
              "{d1} ko {seats} ticket liye the, par paisa do baar kata.",
              "I took {seats} tickets on {d1}, but the money was taken twice."),
            V("{name} {g_bol}, {total} की जगह दुगुना कट गया है।",
              "{name} {g_bol}, {total} ki jagah duguna kat gaya hai.",
              "This is {name}; double of {total} has been deducted."),
        ),
        L(
            V("बुकिंग संख्या {ref} है और {seats} टिकट की थी।",
              "Booking sankhya {ref} hai aur {seats} ticket ki thi.",
              "The booking number is {ref} and it was for {seats} tickets."),
            V("एक टिकट {price} का था, कुल {total} बनना चाहिए था।",
              "Ek ticket {price} ka tha, kul {total} banna chaahiye tha.",
              "Each ticket was {price}, so the total should have been {total}."),
        ),
        L(
            V("पहली बार पैसा कटा पर टिकट नहीं मिला, दूसरी बार मिल गया।",
              "Pehli baar paisa kata par ticket nahin mila, doosri baar mil gaya.",
              "The first time the money went but no ticket came; the second time it did."),
            V("{total} कटा था, नहीं, सॉरी, दोनों बार मिलाकर उससे ज़्यादा गया।",
              "{total} kata tha, nahin, sorry, donon baar milaakar usse zyaada gaya.",
              "{total} was taken — no, sorry, between the two it came to more than that."),
        ),
        OPT(
            V("{d1} को {time} का शो था, सब पहुँच भी गए था।",
              "{d1} ko {time} ka show tha, sab pahunch bhi gaye the.",
              "The show on {d1} was at {time}, and everyone did get there."),
            V("वहाँ जाकर पता चला कि एक बुकिंग रद्द दिख रही है।",
              "Wahaan jaakar pata chala ki ek booking radd dikh rahi hai.",
              "On reaching there we found one booking showing as cancelled."),
        ),
        L(
            V("मैंने दो बार बुकिंग नहीं की, एक ही बार कोशिश की थी।",
              "Maine do baar booking nahin ki, ek hi baar koshish ki thi.",
              "I did not book twice; I tried only once."),
            V("{ref} के अलावा कोई दूसरी बुकिंग मेरे नाम पर नहीं है।",
              "{ref} ke alaawa koi doosri booking mere naam par nahin hai.",
              "There is no booking in my name other than {ref}."),
        ),
        OPT(
            V("ऐप पर पहली बार कुछ दिखा ही नहीं, इसलिए दोबारा दबाया था।",
              "App par pehli baar kuch dikha hi nahin, isliye dobaara dabaaya tha.",
              "The first time nothing showed on the app, so I pressed again."),
            V("बैंक का संदेश दोनों बार आया है, वह दिखा {g_sakta}।",
              "Bank ka sandesh donon baar aaya hai, wah dikha {g_sakta}.",
              "The bank's message came both times, and I can show it."),
        ),
        OPT(
            V("{shop} के काउंटर पर भी पूछा, उन्होंने ऐप पर भेज दिया।",
              "{shop} ke counter par bhi poochha, unhone app par bhej diya.",
              "I asked at the {shop} counter too, and they sent me to the app."),
            V("ऐप पर शिकायत दर्ज की, अब तक जवाब नहीं आया।",
              "App par shikaayat darj ki, ab tak jawaab nahin aaya.",
              "I registered a complaint on the app and have had no reply yet."),
        ),
        OPT(
            V("{price} की टिकट पर इतना झंझट ठीक नहीं लगता।",
              "{price} ki ticket par itna jhanjhat theek nahin lagta.",
              "This much trouble over a ticket of {price} does not seem right."),
            V("{city} में सब अब ऐप से ही लेते हैं, भरोसा टूटता है।",
              "{city} mein sab ab app se hi lete hain, bharosa tootta hai.",
              "In {city} everyone books through the app now, and this shakes one's trust."),
        ),
        L(
            V("अगर {days} दिन में {total} वापस नहीं आया, तो बैंक में शिकायत कर {g_dunga}।",
              "Agar {days} din mein {total} waapas nahin aaya, to bank mein shikaayat kar {g_dunga}.",
              "If {total} does not come back within {days} days, I will complain to the bank."),
            V("अगर {ref} की जाँच हो जाए, तो सब साफ़ हो जाएगा।",
              "Agar {ref} ki jaanch ho jaaye, to sab saaf ho jaayega.",
              "If {ref} is looked into, everything will become clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened with {ref}."),
            V("पैसा लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa lautte hi {phone} par khabar kar dijiye.",
              "As soon as the money is returned, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_gym, sc_music, sc_darshan, sc_tickets]
