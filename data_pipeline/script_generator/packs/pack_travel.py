# Trains, flights, buses, hotels and cabs.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small


# --------------------------------------------------------------------------
# A train ticket refund that never came in full
# --------------------------------------------------------------------------

def b_train(rng):
    name, g, _ = S.gendered(rng)
    people = rng.randrange(2, 6)
    fare = people * rng.randrange(6, 20) * 100
    got = int(fare * rng.choice([0.2, 0.25, 0.3]) // 10) * 10
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, frm=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        train=S.pick(rng, E.TRAIN), people=small(people),
        fare=num(fare), got=num(got), left=num(fare - got),
        pnr=S.numeric_code(rng, 10, [3, 3, 4]), d1=d1, d2=d2,
        phone=S.phone(rng), hours=small(rng.choice([24, 48, 72])),
        days=small(rng.choice([3, 5, 7, 10])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]), **g)


sc_train = Scenario(
    "train_refund", "A train ticket refund paid only in part",
    ["travel", "amounts", "digits", "negation", "condition", "self-correction"],
    b_train,
    [
        L(
            V("{greet}, {frm} से {to} की मेरी टिकट कैंसल हुई थी, पर रिफ़ंड पूरा नहीं आया।",
              "{greet}, {frm} se {to} ki meri ticket cancel hui thi, par refund poora nahin aaya.",
              "{greet}, my ticket from {frm} to {to} was cancelled, but the refund has not come in full."),
            V("{greet}, मैं {name} {g_bol}, टिकट रिफ़ंड के बारे में बात करनी थी।",
              "{greet}, main {name} {g_bol}, ticket refund ke baare mein baat karni thi.",
              "{greet}, this is {name}; I wanted to talk about a ticket refund."),
        ),
        L(
            V("पीएनआर नंबर है {pnr}, टिकट {name} के नाम पर है।",
              "PNR number hai {pnr}, ticket {name} ke naam par hai.",
              "The PNR number is {pnr}, and the ticket is in the name of {name}."),
            V("मेरा पीएनआर {pnr} है, आप इसी से देख लीजिए।",
              "Mera PNR {pnr} hai, aap isi se dekh lijiye.",
              "My PNR is {pnr}; please check with that."),
        ),
        L(
            V("ट्रेन {frm} से {to} की थी, तारीख़ {d1}, और हम {people} लोग थे।",
              "Train {frm} se {to} ki thi, taareekh {d1}, aur hum {people} log the.",
              "The train was from {frm} to {to} on {d1}, and there were {people} of us."),
            V("{train} थी, {frm} से {to}, और {d1} की बुकिंग थी।",
              "{train} thi, {frm} se {to}, aur {d1} ki booking thi.",
              "It was the {train}, from {frm} to {to}, booked for {d1}."),
        ),
        L(
            V("टिकट मैंने कैंसल नहीं की थी, {d1} की ट्रेन ही रेलवे ने रद्द कर दी थी।",
              "Ticket maine cancel nahin ki thi, {d1} ki train hi railway ne radd kar di thi.",
              "I did not cancel the ticket; the railway cancelled the train of {d1} itself."),
            V("न मैंने कैंसलेशन किया, न {d1} को कोई सूचना मिली थी पहले से।",
              "Na maine cancellation kiya, na {d1} ko koi soochna mili thi pehle se.",
              "I made no cancellation, and no advance information was given on {d1} either."),
        ),
        L(
            V("कुल किराया {fare} था, पर मेरे अकाउंट में सिर्फ़ {got} आए हैं।",
              "Kul kiraaya {fare} tha, par mere account mein sirf {got} aaye hain.",
              "The total fare was {fare}, but only {got} has come into my account."),
            V("किराया {got} नहीं था, {fare} था, यानी {left} अभी बाक़ी हैं।",
              "Kiraaya {got} nahin tha, {fare} tha, yaani {left} abhi baaki hain.",
              "The fare was not {got}, it was {fare}, which means {left} is still due."),
        ),
        OPT(
            V("मैंने {d2} को कस्टमर केयर पर कॉल किया था, उन्होंने {hours} घंटे कहा था।",
              "Maine {d2} ko customer care par call kiya tha, unhone {hours} ghante kaha tha.",
              "I called customer care on {d2} and they said {hours} hours."),
            V("{d2} को शिकायत दर्ज की थी, नंबर {cno} मिला था।",
              "{d2} ko shikaayat darj ki thi, number {cno} mila tha.",
              "I registered a complaint on {d2} and got number {cno}."),
        ),
        OPT(
            V("{pnr} वाली टिकट ऑनलाइन बुक हुई थी, पैसा उसी कार्ड से गया था।",
              "{pnr} waali ticket online book hui thi, paisa usi card se gaya tha.",
              "The ticket under {pnr} was booked online, and the money went from that same card."),
            V("{people} लोगों में से किसी ने भी सफ़र नहीं किया, ट्रेन चली ही नहीं।",
              "{people} logon mein se kisi ne bhi safar nahin kiya, train chali hi nahin.",
              "None of the {people} of us travelled; the train did not run at all."),
        ),
        OPT(
            V("हमें {d1} को बस से जाना पड़ा, वो ख़र्चा अलग हुआ।",
              "Humein {d1} ko bus se jaana pada, wo kharcha alag hua.",
              "We had to go by bus on {d1}, and that was a separate expense."),
            V("{to} में ज़रूरी काम था, इसलिए {d1} की टिकट बहुत पहले ली थी।",
              "{to} mein zaroori kaam tha, isliye {d1} ki ticket bahut pehle li thi.",
              "I had important work in {to}, which is why I booked the ticket for {d1} well in advance."),
        ),
        L(
            V("अगर {days} दिन में {left} नहीं आए, तो मैं लिखित शिकायत {g_karunga}।",
              "Agar {days} din mein {left} nahin aaye, to main likhit shikaayat {g_karunga}.",
              "If the {left} does not come within {days} days, I will file a written complaint."),
            V("बाक़ी {left} कब तक आएगा, और नहीं आया तो मैं किससे बात {g_karunga}?",
              "Baaki {left} kab tak aayega, aur nahin aaya to main kisse baat {g_karunga}?",
              "By when will the remaining {left} come, and if it does not, whom do I speak to?"),
        ),
        L(
            V("मुझे {phone} पर अपडेट भेज दीजिए, यही नंबर टिकट पर भी है।",
              "Mujhe {phone} par update bhej dijiye, yahi number ticket par bhi hai.",
              "Please send me an update on {phone}; that is the number on the ticket as well."),
            V("{pnr} का पूरा ब्यौरा मेल पर भेज दीजिए, मुझे रिकॉर्ड चाहिए।",
              "{pnr} ka poora byora mail par bhej dijiye, mujhe record chaahiye.",
              "Please send the full details of {pnr} by email; I need it for my records."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A flight moved without being told
# --------------------------------------------------------------------------

def b_flight(rng):
    name, g, _ = S.gendered(rng)
    fare = rng.randrange(4, 25) * 1000
    d1, d2 = S.two_dates(rng, 2, 10)
    return dict(
        name=name, frm=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        fare=num(fare), refund=num(int(fare * 0.6 // 100) * 100),
        pnr=S.alpha_code(rng, 2, 4, [2, 2, 2]), d1=d1, d2=d2,
        old_t=clock(rng.choice([6, 7, 8, 9]), rng.choice([0, 15, 30]), "subah"),
        new_t=clock(rng.choice([4, 5, 7, 9]), rng.choice([0, 30, 45]), "raat"),
        phone=S.phone(rng), people=small(rng.randrange(1, 5)),
        days=small(rng.choice([3, 5, 7])),
        company=S.pick(rng, E.COMPANY), **g)


sc_flight = Scenario(
    "flight_change", "A flight rescheduled without informing the passenger",
    ["travel", "times", "dates", "negation", "condition", "self-correction"],
    b_flight,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरी फ़्लाइट का टाइम बदल दिया गया है।",
              "{greet}, main {name} {g_bol}, meri flight ka time badal diya gaya hai.",
              "{greet}, this is {name}; the timing of my flight has been changed."),
            V("{greet}, {name} {g_bol} {frm} से, फ़्लाइट को लेकर शिकायत करनी थी।",
              "{greet}, {name} {g_bol} {frm} se, flight ko lekar shikaayat karni thi.",
              "{greet}, this is {name} from {frm}; I wanted to complain about a flight."),
        ),
        L(
            V("बुकिंग रेफ़रेंस {pnr} है, {frm} से {to} की टिकट है।",
              "Booking reference {pnr} hai, {frm} se {to} ki ticket hai.",
              "The booking reference is {pnr}; the ticket is from {frm} to {to}."),
            V("पीएनआर {pnr} है और {people} लोगों की बुकिंग है।",
              "PNR {pnr} hai aur {people} logon ki booking hai.",
              "The PNR is {pnr} and the booking is for {people} people."),
        ),
        L(
            V("फ़्लाइट {d1} को {old_t} की थी, अब {new_t} कर दी गई है।",
              "Flight {d1} ko {old_t} ki thi, ab {new_t} kar di gayi hai.",
              "The flight on {d1} was at {old_t}, and it has now been changed to {new_t}."),
            V("टाइम {new_t} नहीं, सॉरी, पहले {old_t} था और अब {new_t} कर दिया।",
              "Time {new_t} nahin, sorry, pehle {old_t} tha aur ab {new_t} kar diya.",
              "The time is not {new_t} — sorry, it was {old_t} earlier and has now been made {new_t}."),
        ),
        L(
            V("मुझे न कोई मैसेज आया, न मेल, {d2} को ऐप खोलने पर पता चला।",
              "Mujhe na koi message aaya, na mail, {d2} ko app kholne par pata chala.",
              "I got no message and no email; I found out on {d2} when I opened the app."),
            V("न फ़ोन आया, न {d2} तक कोई सूचना मिली, ये ठीक नहीं है।",
              "Na phone aaya, na {d2} tak koi soochna mili, ye theek nahin hai.",
              "There was no call and no information up to {d2}; this is not right."),
        ),
        L(
            V("टिकट {fare} की थी, और मुझे {to} में {d1} को ही पहुँचना है।",
              "Ticket {fare} ki thi, aur mujhe {to} mein {d1} ko hi pahunchna hai.",
              "The ticket cost {fare}, and I have to reach {to} on {d1} itself."),
            V("{company} की मीटिंग {d1} को है, {new_t} वाली फ़्लाइट से नहीं पहुँच {g_paunga}।",
              "{company} ki meeting {d1} ko hai, {new_t} waali flight se nahin pahunch {g_paunga}.",
              "The meeting at {company} is on {d1}; I will not be able to reach by the {new_t} flight."),
        ),
        OPT(
            V("या तो मुझे {d1} की दूसरी फ़्लाइट दीजिए, या पूरा {fare} वापस कीजिए।",
              "Ya to mujhe {d1} ki doosri flight dijiye, ya poora {fare} waapas kijiye.",
              "Either give me another flight on {d1}, or refund the full {fare}."),
            V("आपकी साइट पर {refund} का रिफ़ंड दिख रहा है, पूरा {fare} क्यों नहीं?",
              "Aapki site par {refund} ka refund dikh raha hai, poora {fare} kyun nahin?",
              "Your site shows a refund of {refund}; why not the full {fare}?"),
        ),
        OPT(
            V("वेब चेक-इन भी {d2} को खुला ही नहीं, हर बार एरर आता रहा।",
              "Web check-in bhi {d2} ko khula hi nahin, har baar error aata raha.",
              "The web check-in did not even open on {d2}; an error kept coming each time."),
            V("{people} में से दो बुज़ुर्ग हैं, उनके लिए {new_t} की फ़्लाइट मुश्किल है।",
              "{people} mein se do buzurg hain, unke liye {new_t} ki flight mushkil hai.",
              "Two of the {people} are elderly, and a flight at {new_t} is difficult for them."),
        ),
        OPT(
            V("मैंने कोई चेंज रिक्वेस्ट नहीं डाली थी, बुकिंग {pnr} वैसी ही थी।",
              "Maine koi change request nahin daali thi, booking {pnr} waisi hi thi.",
              "I had not put in any change request; booking {pnr} was just as it was."),
            V("{frm} के एयरपोर्ट तक पहुँचने में ही दो घंटे लगते हैं, {new_t} बहुत देर है।",
              "{frm} ke airport tak pahunchne mein hi do ghante lagte hain, {new_t} bahut der hai.",
              "It takes two hours just to reach the airport at {frm}; {new_t} is far too late."),
        ),
        L(
            V("अगर {days} दिन में हल नहीं निकला, तो मैं शिकायत दर्ज {g_karunga}।",
              "Agar {days} din mein hal nahin nikla, to main shikaayat darj {g_karunga}.",
              "If this is not resolved within {days} days, I will register a complaint."),
            V("{days} दिन में जवाब दीजिए, और {phone} पर कॉल करके बता दीजिए।",
              "{days} din mein jawaab dijiye, aur {phone} par call karke bata dijiye.",
              "Please reply within {days} days and call {phone} to let me know."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A bus that left early, or never came
# --------------------------------------------------------------------------

# The scheduled time, and a departure fifteen minutes before it.
def _bus_times(rng):
    h = rng.choice([8, 9, 10, 11])
    m = rng.choice([15, 30, 45])
    return clock(h, m, "raat"), clock(h, {15: 0, 30: 15, 45: 30}[m], "raat")


def b_bus(rng):
    name, g, _ = S.gendered(rng)
    _sched, _actual = _bus_times(rng)
    fare = rng.randrange(4, 18) * 100
    seats = rng.randrange(1, 5)
    d1 = S.a_date(rng)
    return dict(
        name=name, frm=S.pick(rng, E.CITY), to=S.pick(rng, E.CITY),
        fare=num(fare * seats), per=num(fare), seats=small(seats),
        pnr=S.alpha_code(rng, 2, 6, [2, 3, 3]), d1=d1, d2=S.a_date(rng),
        sched=_sched, actual=_actual,
        phone=S.phone(rng), locality=S.pick(rng, E.LOCALITY),
        days=small(rng.choice([2, 3, 5, 7])),
        seatno=S.numeric_code(rng, 2), **g)


sc_bus = Scenario(
    "bus_booking", "A booked bus that left before time",
    ["travel", "times", "amounts", "negation", "condition", "self-correction"],
    b_bus,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, आपकी बस छूट गई और पैसा भी नहीं लौटा।",
              "{greet}, main {name} {g_bol}, aapki bus choot gayi aur paisa bhi nahin lauta.",
              "{greet}, this is {name}; I missed your bus and the money has not been returned either."),
            V("{greet}, {name} {g_bol} {frm} से, बस की बुकिंग को लेकर शिकायत है।",
              "{greet}, {name} {g_bol} {frm} se, bus ki booking ko lekar shikaayat hai.",
              "{greet}, this is {name} from {frm}; I have a complaint about a bus booking."),
        ),
        L(
            V("बुकिंग नंबर {pnr} है, {frm} से {to} की {seats} सीटें थीं।",
              "Booking number {pnr} hai, {frm} se {to} ki {seats} seatein theen.",
              "The booking number is {pnr}; it was for {seats} seats from {frm} to {to}."),
            V("{seats} सीट बुक की थीं, सीट नंबर {seatno} भी मिला था।",
              "{seats} seat book ki theen, seat number {seatno} bhi mila tha.",
              "I had booked {seats} seats, and was given seat number {seatno} as well."),
        ),
        L(
            V("बस {d1} को {sched} चलनी थी, पर {actual} ही निकल गई।",
              "Bus {d1} ko {sched} chalni thi, par {actual} hi nikal gayi.",
              "The bus was to leave at {sched} on {d1}, but it left at {actual} itself."),
            V("टाइम {actual} नहीं, {sched} लिखा था टिकट पर, फिर भी जल्दी चली गई।",
              "Time {actual} nahin, {sched} likha tha ticket par, phir bhi jaldi chali gayi.",
              "The time was not {actual}; the ticket said {sched}, and still it left early."),
        ),
        L(
            V("हम {locality} वाले स्टॉप पर {sched} से पहले पहुँच गए थे।",
              "Hum {locality} waale stop par {sched} se pehle pahunch gaye the.",
              "We reached the stop at {locality} before {sched}."),
            V("आपके ड्राइवर ने फ़ोन तक नहीं किया, न {phone} पर कोई मैसेज आया।",
              "Aapke driver ne phone tak nahin kiya, na {phone} par koi message aaya.",
              "Your driver did not even call, and no message came to {phone} either."),
        ),
        L(
            V("टिकट {per} प्रति सीट थी, कुल {fare} दिए थे।",
              "Ticket {per} prati seat thi, kul {fare} diye the.",
              "The ticket was {per} per seat, and I paid {fare} in all."),
            V("पूरे {fare} ऑनलाइन गए थे, और सफ़र हुआ ही नहीं।",
              "Poore {fare} online gaye the, aur safar hua hi nahin.",
              "The whole {fare} went online, and the journey never happened."),
        ),
        OPT(
            V("हमें उसी रात दूसरी बस लेनी पड़ी, वो {per} से भी महँगी थी।",
              "Humein usi raat doosri bus leni padi, wo {per} se bhi mehngi thi.",
              "We had to take another bus that same night, and it cost even more than {per}."),
            V("{to} में सुबह ज़रूरी काम था, इसलिए {d1} की बुकिंग की थी।",
              "{to} mein subah zaroori kaam tha, isliye {d1} ki booking ki thi.",
              "I had important work in {to} in the morning, which is why I booked for {d1}."),
        ),
        OPT(
            V("मैंने बुकिंग कैंसल नहीं की थी, {pnr} एक्टिव ही थी।",
              "Maine booking cancel nahin ki thi, {pnr} active hi thi.",
              "I had not cancelled the booking; {pnr} was still active."),
            V("न स्टॉप बदला गया था, न {locality} के बारे में कुछ बताया गया।",
              "Na stop badla gaya tha, na {locality} ke baare mein kuch bataaya gaya.",
              "The stop had not been changed, and nothing was said about {locality} either."),
        ),
        OPT(
            V("{d2} को आपके ऑफ़िस में भी बात की थी, कोई सुनने को तैयार नहीं।",
              "{d2} ko aapke office mein bhi baat ki thi, koi sunne ko taiyaar nahin.",
              "I also spoke at your office on {d2}, but nobody was willing to listen."),
            V("सीट {seatno} खाली ही गई होगी, उसका क्या फ़ायदा हुआ?",
              "Seat {seatno} khaali hi gayi hogi, uska kya faayda hua?",
              "Seat {seatno} must have gone empty, so what was the use of that?"),
        ),
        L(
            V("अगर {days} दिन में {fare} वापस नहीं आया, तो मैं कंज़्यूमर फ़ोरम में {g_jaunga}।",
              "Agar {days} din mein {fare} waapas nahin aaya, to main consumer forum mein {g_jaunga}.",
              "If the {fare} is not refunded within {days} days, I will go to the consumer forum."),
            V("{days} दिन में पूरा रिफ़ंड कीजिए और {phone} पर कन्फ़र्म कीजिए।",
              "{days} din mein poora refund kijiye aur {phone} par confirm kijiye.",
              "Please make the full refund within {days} days and confirm on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A hotel room that was nothing like the booking
# --------------------------------------------------------------------------

def b_hotel(rng):
    name, g, _ = S.gendered(rng)
    nights = rng.randrange(2, 7)
    per = rng.randrange(12, 45) * 100
    d1, d2 = S.two_dates(rng, 1, 6)
    return dict(
        name=name, city=S.pick(rng, E.CITY), hotel=S.pick(rng, E.APARTMENT),
        nights=small(nights), per=num(per), total=num(per * nights),
        wrooms=small(rng.randrange(4, 9)),
        bkg=S.alpha_code(rng, 3, 5, [3, 2, 3]), d1=d1, d2=d2,
        people=small(rng.randrange(2, 6)), phone=S.phone(rng),
        rooms=small(rng.choice([1, 2, 3])),
        days=small(rng.choice([3, 5, 7])),
        manager=S.person(rng, "m"), **g)


sc_hotel = Scenario(
    "hotel_booking", "A hotel room that did not match the booking",
    ["travel", "amounts", "dates", "negation", "condition", "self-correction"],
    b_hotel,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {hotel} में मेरी बुकिंग थी।",
              "{greet}, main {name} {g_bol}, {hotel} mein meri booking thi.",
              "{greet}, this is {name}; I had a booking at {hotel}."),
            V("{greet}, {name} {g_bol} {city} से, होटल की बुकिंग में गड़बड़ हो गई।",
              "{greet}, {name} {g_bol} {city} se, hotel ki booking mein gadbad ho gayi.",
              "{greet}, this is {name} from {city}; something went wrong with a hotel booking."),
        ),
        L(
            V("बुकिंग आईडी {bkg} है, {d1} से {d2} तक की थी।",
              "Booking ID {bkg} hai, {d1} se {d2} tak ki thi.",
              "The booking ID is {bkg}, from {d1} to {d2}."),
            V("{nights} रात की बुकिंग थी, आईडी {bkg}, {people} लोगों के लिए।",
              "{nights} raat ki booking thi, ID {bkg}, {people} logon ke liye.",
              "It was a booking for {nights} nights, ID {bkg}, for {people} people."),
        ),
        L(
            V("मैंने {rooms} कमरे बुक किए थे, पर {d1} को एक ही कमरा दिया गया।",
              "Maine {rooms} kamre book kiye the, par {d1} ko ek hi kamra diya gaya.",
              "I had booked {rooms} rooms, but on {d1} only one room was given."),
            V("बुकिंग {wrooms} कमरों की थी, नहीं, {rooms} ही थी, और मिला सिर्फ़ एक।",
              "Booking {wrooms} kamron ki thi, nahin, {rooms} hi thi, aur mila sirf ek.",
              "The booking was for {wrooms} rooms — no, it was {rooms} — and only one was given."),
        ),
        L(
            V("रेट {per} प्रति रात था, और पूरे {total} पहले ही जा चुके हैं।",
              "Rate {per} prati raat tha, aur poore {total} pehle hi ja chuke hain.",
              "The rate was {per} per night, and the whole {total} has already been paid."),
            V("{total} का पेमेंट {d1} से पहले हो चुका था, रसीद मेरे पास है।",
              "{total} ka payment {d1} se pehle ho chuka tha, raseed mere paas hai.",
              "The payment of {total} was made before {d1}, and I have the receipt."),
        ),
        L(
            V("कमरे में न एसी चला, न गर्म पानी आया, {nights} रात ऐसे ही कटीं।",
              "Kamre mein na AC chala, na garam paani aaya, {nights} raat aise hi kateen.",
              "In the room neither the air conditioner worked nor was there hot water; {nights} nights passed like that."),
            V("न सफ़ाई हुई, न {d2} तक कोई शिकायत सुनी गई।",
              "Na safaai hui, na {d2} tak koi shikaayat suni gayi.",
              "There was no cleaning, and no complaint was heard up to {d2} either."),
        ),
        OPT(
            V("मैनेजर {manager} जी से {d2} को बात की थी, उन्होंने कुछ नहीं किया।",
              "Manager {manager} ji se {d2} ko baat ki thi, unhone kuch nahin kiya.",
              "I spoke to the manager, {manager}, on {d2}, and he did nothing."),
            V("{manager} जी ने कहा था कि दूसरा कमरा {d2} को मिल जाएगा, पर नहीं मिला।",
              "{manager} ji ne kaha tha ki doosra kamra {d2} ko mil jaayega, par nahin mila.",
              "{manager} had said another room would be available on {d2}, but it was not."),
        ),
        OPT(
            V("साइट पर फ़ोटो कुछ और थे, और {hotel} में हालत कुछ और है।",
              "Site par photo kuch aur the, aur {hotel} mein haalat kuch aur hai.",
              "The photographs on the site were one thing, and the condition at {hotel} is quite another."),
            V("{people} लोगों में बच्चे भी थे, उनके लिए एक कमरा कम पड़ गया।",
              "{people} logon mein bachche bhi the, unke liye ek kamra kam pad gaya.",
              "There were children among the {people}, and one room was not enough for them."),
        ),
        OPT(
            V("मैंने बुकिंग बदली नहीं थी, {bkg} वैसी ही कन्फ़र्म थी।",
              "Maine booking badli nahin thi, {bkg} waisi hi confirm thi.",
              "I had not changed the booking; {bkg} was confirmed as it was."),
            V("नाश्ता भी पैकेज में था, पर {nights} में एक दिन भी नहीं मिला।",
              "Naashta bhi package mein tha, par {nights} mein ek din bhi nahin mila.",
              "Breakfast was also in the package, but it was not given on even one of the {nights} days."),
        ),
        L(
            V("अगर {days} दिन में आधा {total} वापस नहीं हुआ, तो मैं रिव्यू और शिकायत दोनों {g_karunga}।",
              "Agar {days} din mein aadha {total} waapas nahin hua, to main review aur shikaayat dono {g_karunga}.",
              "If half of the {total} is not refunded within {days} days, I will post a review and file a complaint."),
            V("{days} दिन में जवाब दीजिए, {phone} पर मुझसे बात कर लीजिए।",
              "{days} din mein jawaab dijiye, {phone} par mujhse baat kar lijiye.",
              "Please reply within {days} days and speak to me on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A cab ride charged far above the fare shown
# --------------------------------------------------------------------------

def b_cab(rng):
    name, g, _ = S.gendered(rng)
    shown = rng.randrange(120, 600)
    charged = shown + rng.randrange(80, 400)
    d1 = S.a_date(rng)
    return dict(
        name=name, city=S.pick(rng, E.CITY), frm=S.pick(rng, E.LOCALITY),
        to=S.pick(rng, E.LOCALITY), shown=num(shown), charged=num(charged),
        extra=num(charged - shown), d1=d1,
        time=clock(rng.choice([7, 8, 9, 10]), rng.choice([0, 15, 30, 45]),
                   rng.choice(["subah", "raat", "shaam"])),
        trip=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        driver=S.person(rng, "m"), phone=S.phone(rng),
        km=small(rng.randrange(4, 25)),
        days=small(rng.choice([2, 3, 5])), **g)


sc_cab = Scenario(
    "cab_overcharge", "A cab ride charged above the fare shown",
    ["travel", "amounts", "times", "negation", "condition", "self-correction"],
    b_cab,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {city} से, कैब में ज़्यादा पैसे ले लिए गए।",
              "{greet}, main {name} {g_bol} {city} se, cab mein zyaada paise le liye gaye.",
              "{greet}, this is {name} from {city}; I was charged extra in a cab."),
            V("{greet}, {name} {g_bol}, कल की राइड का किराया ग़लत लगा है।",
              "{greet}, {name} {g_bol}, kal ki ride ka kiraaya galat laga hai.",
              "{greet}, this is {name}; the fare for yesterday's ride has been charged wrongly."),
        ),
        L(
            V("राइड {d1} को {time} की थी, {frm} से {to} तक।",
              "Ride {d1} ko {time} ki thi, {frm} se {to} tak.",
              "The ride was on {d1} at {time}, from {frm} to {to}."),
            V("{frm} से {to} गया था, दूरी मुश्किल से {km} किलोमीटर है।",
              "{frm} se {to} gaya tha, doori mushkil se {km} kilometre hai.",
              "I went from {frm} to {to}; the distance is barely {km} kilometres."),
        ),
        L(
            V("ऐप में किराया {shown} दिख रहा था, पर काटे गए {charged}।",
              "App mein kiraaya {shown} dikh raha tha, par kaate gaye {charged}.",
              "The app was showing a fare of {shown}, but {charged} was deducted."),
            V("किराया {charged} नहीं, {shown} था, यानी {extra} ज़्यादा लिए गए।",
              "Kiraaya {charged} nahin, {shown} tha, yaani {extra} zyaada liye gaye.",
              "The fare was not {charged}, it was {shown}, which means {extra} extra was taken."),
        ),
        L(
            V("ट्रिप आईडी {trip} है, ड्राइवर का नाम {driver} था।",
              "Trip ID {trip} hai, driver ka naam {driver} tha.",
              "The trip ID is {trip}, and the driver's name was {driver}."),
            V("{trip} वाली राइड थी, {driver} जी गाड़ी चला रहे थे।",
              "{trip} waali ride thi, {driver} ji gaadi chala rahe the.",
              "It was the ride under {trip}, with {driver} driving."),
        ),
        L(
            V("न मैंने {to} का रास्ता बदलवाया, न कहीं रुकने को कहा।",
              "Na maine {to} ka raasta badalvaaya, na kahin rukne ko kaha.",
              "I did not have the route to {to} changed, nor did I ask to stop anywhere."),
            V("न कोई वेटिंग हुई, न {km} किलोमीटर से ज़्यादा चले, फिर {extra} किस बात के?",
              "Na koi waiting hui, na {km} kilometre se zyaada chale, phir {extra} kis baat ke?",
              "There was no waiting and we did not go more than {km} kilometres, so what is the {extra} for?"),
        ),
        OPT(
            V("{driver} जी ने ऐप बंद करके कैश माँगा था, मैंने नहीं दिया।",
              "{driver} ji ne app band karke cash maanga tha, maine nahin diya.",
              "{driver} switched off the app and asked for cash, which I did not give."),
            V("रास्ते में एसी भी बंद रखा, और {to} से पहले ही उतार दिया।",
              "Raaste mein AC bhi band rakha, aur {to} se pehle hi utaar diya.",
              "He kept the air conditioning off on the way and dropped me off before {to}."),
        ),
        OPT(
            V("ऐप में शिकायत {d1} को ही डाल दी थी, जवाब अब तक नहीं आया।",
              "App mein shikaayat {d1} ko hi daal di thi, jawaab ab tak nahin aaya.",
              "I put a complaint in the app on {d1} itself, and no reply has come yet."),
            V("मेरे पास {trip} का स्क्रीनशॉट है, उसमें {shown} साफ़ दिख रहा है।",
              "Mere paas {trip} ka screenshot hai, usmein {shown} saaf dikh raha hai.",
              "I have a screenshot of {trip} in which {shown} shows clearly."),
        ),
        OPT(
            V("मैं रोज़ इसी रास्ते से {g_jata} हूँ, किराया हमेशा {shown} के आसपास रहता है।",
              "Main roz isi raaste se {g_jata} hoon, kiraaya hamesha {shown} ke aaspaas rehta hai.",
              "I take this route every day, and the fare is always around {shown}."),
            V("{time} के वक़्त ट्रैफ़िक भी नहीं था, रास्ता बिल्कुल खाली था।",
              "{time} ke waqt traffic bhi nahin tha, raasta bilkul khaali tha.",
              "There was no traffic at {time} either; the road was completely empty."),
        ),
        L(
            V("अगर {days} दिन में {extra} वापस नहीं आए, तो मैं ऐप हटा {g_dunga} और शिकायत {g_karunga}।",
              "Agar {days} din mein {extra} waapas nahin aaye, to main app hata {g_dunga} aur shikaayat {g_karunga}.",
              "If the {extra} is not returned within {days} days, I will remove the app and file a complaint."),
            V("{days} दिन में {extra} रिफ़ंड कीजिए और {phone} पर मैसेज भेज दीजिए।",
              "{days} din mein {extra} refund kijiye aur {phone} par message bhej dijiye.",
              "Please refund the {extra} within {days} days and send a message to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A passport appointment and document mismatch
# --------------------------------------------------------------------------

def b_passport(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        arn=S.alpha_code(rng, 2, 8, [2, 4, 4]), d1=d1, d2=d2,
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 15, 30]), "subah"),
        fee=num(rng.choice([1500, 2000, 3500])),
        father=S.person(rng, "m"), phone=S.phone(rng),
        days=small(rng.choice([7, 10, 15])),
        school=S.pick(rng, E.SCHOOL), **g)


sc_passport = Scenario(
    "passport_appointment", "A passport appointment and a name mismatch",
    ["travel", "documents", "dates", "negation", "condition", "self-correction"],
    b_passport,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, पासपोर्ट की अपॉइंटमेंट को लेकर बात करनी है।",
              "{greet}, main {name} {g_bol}, passport ki appointment ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a passport appointment."),
            V("{greet}, {name} {g_bol} {city} से, पासपोर्ट फ़ॉर्म में नाम ग़लत चढ़ गया है।",
              "{greet}, {name} {g_bol} {city} se, passport form mein naam galat chadh gaya hai.",
              "{greet}, this is {name} from {city}; the name has gone in wrongly on my passport form."),
        ),
        L(
            V("एआरएन नंबर {arn} है, और फ़ीस {fee} जमा हो चुकी है।",
              "ARN number {arn} hai, aur fees {fee} jama ho chuki hai.",
              "The ARN number is {arn}, and the fee of {fee} has been paid."),
            V("फ़ाइल नंबर {arn} है, {fee} मैंने {d1} को ही भर दी थी।",
              "File number {arn} hai, {fee} maine {d1} ko hi bhar di thi.",
              "The file number is {arn}, and I paid the {fee} on {d1} itself."),
        ),
        L(
            V("अपॉइंटमेंट {d2} को {time} की मिली है, {locality} वाले सेंटर में।",
              "Appointment {d2} ko {time} ki mili hai, {locality} waale centre mein.",
              "The appointment has been given for {d2} at {time}, at the centre in {locality}."),
            V("अपॉइंटमेंट {d1} की नहीं, सॉरी, {d2} की है, और टाइम {time}।",
              "Appointment {d1} ki nahin, sorry, {d2} ki hai, aur time {time}.",
              "The appointment is not on {d1} — sorry, it is on {d2}, and the time is {time}."),
        ),
        L(
            V("फ़ॉर्म में पिता का नाम {father} ग़लत स्पेलिंग में चढ़ा है।",
              "Form mein pita ka naam {father} galat spelling mein chadha hai.",
              "On the form my father's name, {father}, has gone in with the wrong spelling."),
            V("{father} जी का नाम आधार से मेल नहीं खा रहा, वहीं दिक़्क़त है।",
              "{father} ji ka naam aadhaar se mel nahin kha raha, wahin dikkat hai.",
              "The name {father} does not match the Aadhaar, and that is where the problem is."),
        ),
        L(
            V("मेरे पास {school} का सर्टिफ़िकेट है, उसमें नाम साफ़ लिखा है।",
              "Mere paas {school} ka certificate hai, usmein naam saaf likha hai.",
              "I have the certificate from {school}, where the name is written clearly."),
            V("जन्म प्रमाण पत्र और {school} की मार्कशीट दोनों {d2} को ले {g_jaunga}।",
              "Janm pramaan patra aur {school} ki marksheet dono {d2} ko le {g_jaunga}.",
              "I will take both the birth certificate and the marksheet from {school} on {d2}."),
        ),
        OPT(
            V("{arn} के फ़ॉर्म में मैंने कुछ ग़लत नहीं भरा था, प्रिंट में ही गड़बड़ है।",
              "{arn} ke form mein maine kuch galat nahin bhara tha, print mein hi gadbad hai.",
              "I filled nothing wrongly on the form for {arn}; the error is in the print itself."),
            V("न मेरा कोई पुराना पासपोर्ट है, न {name} के नाम पर कोई केस दर्ज है।",
              "Na mera koi purana passport hai, na {name} ke naam par koi case darj hai.",
              "I have no old passport, and no case is registered in the name of {name}."),
        ),
        OPT(
            V("{locality} का सेंटर घर से दूर है, इसलिए एक ही चक्कर में काम निपटाना है।",
              "{locality} ka centre ghar se door hai, isliye ek hi chakkar mein kaam niptaana hai.",
              "The centre at {locality} is far from home, so I want to finish the work in one trip."),
            V("तत्काल में आवेदन किया था, {fee} भी उसी हिसाब से दी थी।",
              "Tatkaal mein aavedan kiya tha, {fee} bhi usi hisaab se di thi.",
              "I applied under tatkaal, and paid the {fee} accordingly."),
        ),
        OPT(
            V("वीज़ा का काम अटका है, इसलिए {d2} के बाद और देर नहीं हो सकती।",
              "Visa ka kaam atka hai, isliye {d2} ke baad aur der nahin ho sakti.",
              "My visa work is stuck, so there can be no further delay after {d2}."),
            V("अगर नाम ऑनलाइन ठीक हो सकता है तो बता दीजिए, मैं {arn} से कर {g_dunga}।",
              "Agar naam online theek ho sakta hai to bata dijiye, main {arn} se kar {g_dunga}.",
              "If the name can be corrected online, please tell me and I will do it using {arn}."),
        ),
        L(
            V("अगर {days} दिन में सुधार नहीं हुआ, तो मुझे दोबारा अप्लाई करना पड़ेगा।",
              "Agar {days} din mein sudhaar nahin hua, to mujhe dobaara apply karna padega.",
              "If it is not corrected within {days} days, I will have to apply all over again."),
            V("कृपया {phone} पर बता दीजिए कि {d2} को कौन-कौन से काग़ज़ लाने हैं।",
              "Kripya {phone} par bata dijiye ki {d2} ko kaun-kaun se kaagaz laane hain.",
              "Please tell me on {phone} which papers I need to bring on {d2}."),
        ),
    ],
)


SCENARIOS = [sc_train, sc_flight, sc_bus, sc_hotel, sc_cab, sc_passport]


# Openers that do not begin with a greeting.
sc_train.lines[0].variants += [
    V("पीएनआर {pnr} का रिफ़ंड अधूरा आया है, उसी के बारे में बात करनी थी।",
      "PNR {pnr} ka refund adhoora aaya hai, usi ke baare mein baat karni thi.",
      "The refund on PNR {pnr} has come only in part, and that is what I wanted to discuss."),
    V("{name} {g_bol}, {frm} से {to} की ट्रेन रेलवे ने ख़ुद रद्द की थी।",
      "{name} {g_bol}, {frm} se {to} ki train railway ne khud radd ki thi.",
      "This is {name}; the railway itself cancelled the train from {frm} to {to}."),
]

sc_flight.lines[0].variants += [
    V("बुकिंग {pnr} की फ़्लाइट का टाइम बिना बताए बदल दिया गया है।",
      "Booking {pnr} ki flight ka time bina bataaye badal diya gaya hai.",
      "The timing of the flight on booking {pnr} has been changed without telling me."),
    V("{name} {g_bol}, {d1} को {frm} से {to} जाना था, अब मुश्किल हो गया है।",
      "{name} {g_bol}, {d1} ko {frm} se {to} jaana tha, ab mushkil ho gaya hai.",
      "This is {name}; I was to travel from {frm} to {to} on {d1}, and now it has become difficult."),
]

sc_bus.lines[0].variants += [
    V("बुकिंग {pnr} की बस {d1} को तय समय से पहले ही निकल गई।",
      "Booking {pnr} ki bus {d1} ko tay samay se pehle hi nikal gayi.",
      "The bus on booking {pnr} left before its scheduled time on {d1}."),
    V("{name} {g_bol}, {frm} से {to} की {seats} सीटों का पैसा फँसा है।",
      "{name} {g_bol}, {frm} se {to} ki {seats} seaton ka paisa phansa hai.",
      "This is {name}; the money for {seats} seats from {frm} to {to} is stuck."),
]

sc_hotel.lines[0].variants += [
    V("बुकिंग {bkg} पर {hotel} में जो कमरा मिला, वो बुकिंग जैसा था ही नहीं।",
      "Booking {bkg} par {hotel} mein jo kamra mila, wo booking jaisa tha hi nahin.",
      "The room given at {hotel} on booking {bkg} was nothing like what was booked."),
    V("{name} {g_bol}, {d1} से {d2} तक की बुकिंग में बहुत गड़बड़ रही।",
      "{name} {g_bol}, {d1} se {d2} tak ki booking mein bahut gadbad rahi.",
      "This is {name}; a great deal went wrong with the booking from {d1} to {d2}."),
]

sc_cab.lines[0].variants += [
    V("ट्रिप {trip} में किराया {shown} दिख रहा था, और काटे {charged} गए।",
      "Trip {trip} mein kiraaya {shown} dikh raha tha, aur kaate {charged} gaye.",
      "On trip {trip} the fare showed {shown}, and {charged} was deducted."),
    V("{name} {g_bol} {city} से, {d1} की एक कैब राइड का पैसा ग़लत कटा है।",
      "{name} {g_bol} {city} se, {d1} ki ek cab ride ka paisa galat kata hai.",
      "This is {name} from {city}; I was wrongly charged for a cab ride on {d1}."),
]

sc_passport.lines[0].variants += [
    V("एआरएन {arn} वाले फ़ॉर्म में पिता का नाम ग़लत छप गया है।",
      "ARN {arn} waale form mein pita ka naam galat chhap gaya hai.",
      "On the form with ARN {arn}, my father's name has been printed wrongly."),
    V("{name} {g_bol}, {d2} की पासपोर्ट अपॉइंटमेंट से पहले एक सुधार करवाना है।",
      "{name} {g_bol}, {d2} ki passport appointment se pehle ek sudhaar karvaana hai.",
      "This is {name}; I need a correction made before the passport appointment on {d2}."),
]
