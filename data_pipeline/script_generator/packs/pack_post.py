# Post office counters: speed post, money orders, savings, pension, redirection.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_speedpost(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), other=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), receiver=S.person(rng),
        track=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        fee=rupees(rng.choice([45, 80, 120, 180])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10, 15])),
        weeks=small(rng.randrange(2, 7)),
        school=S.pick(rng, E.SCHOOL), **g)


sc_speedpost = Scenario(
    "speed_post_stuck", "A speed post envelope that has not moved for weeks",
    ["places", "dates", "amounts", "digits", "negation", "condition"],
    b_speedpost,
    [
        L(
            V("{greet}, {name} {g_bol}, एक स्पीड पोस्ट के बारे में पूछना है।",
              "{greet}, {name} {g_bol}, ek speed post ke baare mein poochhna hai.",
              "{greet}, this is {name}; I want to ask about a speed post."),
            V("{greet}, मैं {name} {g_bol} {locality} से, लिफ़ाफ़ा {d1} को भेजा था।",
              "{greet}, main {name} {g_bol} {locality} se, lifaafa {d1} ko bheja tha.",
              "{greet}, this is {name} from {locality}; I sent the envelope on {d1}."),
            V("ट्रैकिंग नंबर {track} है, पर कहीं पहुँचा ही नहीं।",
              "Tracking number {track} hai, par kahin pahuncha hi nahin.",
              "The tracking number is {track}, but it has not reached anywhere."),
            V("{name} {g_bol}, {fee} देकर भेजा था, {weeks} हफ़्ते हो गए।",
              "{name} {g_bol}, {fee} dekar bheja tha, {weeks} hafte ho gaye.",
              "This is {name}; I paid {fee} to send it, and {weeks} weeks have passed."),
        ),
        L(
            V("ट्रैकिंग नंबर {track} है और {fee} की रसीद मेरे पास है।",
              "Tracking number {track} hai aur {fee} ki raseed mere paas hai.",
              "The tracking number is {track} and I have the receipt for {fee}."),
            V("{track} पर {d1} के बाद कोई नई जानकारी नहीं दिख रही।",
              "{track} par {d1} ke baad koi nayi jaankaari nahin dikh rahi.",
              "No new information has shown on {track} since {d1}."),
        ),
        L(
            V("लिफ़ाफ़ा {other} में {receiver} के पते पर जाना था।",
              "Lifaafa {other} mein {receiver} ke pate par jaana tha.",
              "The envelope was to go to {receiver}'s address in {other}."),
            V("{receiver} कहते हैं कि उनके यहाँ कुछ नहीं पहुँचा है।",
              "{receiver} kehte hain ki unke yahaan kuch nahin pahuncha hai.",
              "{receiver} says nothing has reached them."),
        ),
        OPT(
            V("उसमें {school} के दाख़िले के काग़ज़ थे, बहुत ज़रूरी थे।",
              "Usmein {school} ke daakhile ke kaagaz the, bahut zaroori the.",
              "It contained the admission papers for {school}, which were very important."),
            V("{d2} आख़िरी तारीख़ है, उसके बाद काग़ज़ों का कोई मतलब नहीं।",
              "{d2} aakhiri taareekh hai, uske baad kaagazon ka koi matlab nahin.",
              "{d2} is the last date; after that the papers mean nothing."),
        ),
        L(
            V("पता पूरा लिखा था, न पिन कोड ग़लत था, न नाम अधूरा।",
              "Pata poora likha tha, na pin code galat tha, na naam adhoora.",
              "The address was written in full; the PIN code was not wrong and the name not incomplete."),
            V("{track} पर कोई आपत्ति भी दर्ज नहीं है, मैंने देख लिया।",
              "{track} par koi aapatti bhi darj nahin hai, maine dekh liya.",
              "No objection is recorded on {track} either; I have checked."),
        ),
        OPT(
            V("{locality} वाले डाकघर में दो बार पूछ {g_chuka} हूँ।",
              "{locality} waale daakghar mein do baar poochh {g_chuka} hoon.",
              "I have asked twice at the post office in {locality}."),
            V("वहाँ कहते हैं कि {other} से ही पता चलेगा।",
              "Wahaan kehte hain ki {other} se hi pata chalega.",
              "There they say only {other} can tell."),
        ),
        OPT(
            V("{other} के डाकघर का नंबर भी नहीं लग रहा।",
              "{other} ke daakghar ka number bhi nahin lag raha.",
              "The number for the post office in {other} does not connect either."),
            V("{receiver} ने भी वहाँ जाकर पूछा, कोई जवाब नहीं मिला।",
              "{receiver} ne bhi wahaan jaakar poochha, koi jawaab nahin mila.",
              "{receiver} went there and asked too, and got no answer."),
        ),
        OPT(
            V("{fee} वापस नहीं चाहिए, बस लिफ़ाफ़ा मिल जाए।",
              "{fee} waapas nahin chaahiye, bas lifaafa mil jaaye.",
              "I do not want {fee} back; I just want the envelope found."),
            V("अगर खो गया है तो साफ़ बता दीजिए, मैं दोबारा बनवा {g_lunga}।",
              "Agar kho gaya hai to saaf bata dijiye, main dobaara banva {g_lunga}.",
              "If it is lost, say so plainly and I will have the papers made again."),
        ),
        L(
            V("अगर {days} दिन में {track} का पता नहीं चला, तो दावा करना पड़ेगा।",
              "Agar {days} din mein {track} ka pata nahin chala, to daava karna padega.",
              "If {track} is not traced within {days} days, I will have to put in a claim."),
            V("अगर {d2} तक नहीं पहुँचा, तो भेजने का कोई फ़ायदा नहीं रहेगा।",
              "Agar {d2} tak nahin pahuncha, to bhejne ka koi faayda nahin rahega.",
              "If it does not arrive by {d2}, there will have been no point in sending it."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {track} कहाँ अटका है।",
              "Kripya {phone} par bata dijiye ki {track} kahaan atka hai.",
              "Please tell me on {phone} where {track} is held up."),
            V("कुछ पता चले तो {phone} पर तुरंत ख़बर कर दीजिए।",
              "Kuch pata chale to {phone} par turant khabar kar dijiye.",
              "If anything is found out, let me know at once on {phone}."),
        ),
    ])


def b_money_order(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    amt = rng.choice([3000, 5000, 8000, 12000])
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        receiver=S.person(rng, "f"), relation=S.pick(rng, E.RELATION_F),
        amount=rupees(amt), wrong=rupees(amt - rng.choice([500, 1000])),
        fee=rupees(rng.choice([50, 70, 100])),
        ref=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([5, 7, 10])),
        weeks=small(rng.randrange(2, 6)), **g)


sc_money_order = Scenario(
    "money_order", "Money sent home that never reached",
    ["amounts", "places", "names", "digits", "negation", "self-correction"],
    b_money_order,
    [
        L(
            V("{greet}, {name} {g_bol}, भेजा हुआ पैसा अब तक नहीं पहुँचा।",
              "{greet}, {name} {g_bol}, bheja hua paisa ab tak nahin pahuncha.",
              "{greet}, this is {name}; the money I sent has still not arrived."),
            V("{greet}, मैं {name} {g_bol} {city} से, {d1} को {amount} भेजे थे।",
              "{greet}, main {name} {g_bol} {city} se, {d1} ko {amount} bheje the.",
              "{greet}, this is {name} from {city}; I sent {amount} on {d1}."),
            V("रसीद पर नंबर {ref} लिखा है, उसी के बारे में पूछना है।",
              "Raseed par number {ref} likha hai, usi ke baare mein poochhna hai.",
              "The number on the receipt is {ref}, and that is what I want to ask about."),
            V("{name} {g_bol}, {village} में {receiver} को पैसा जाना था।",
              "{name} {g_bol}, {village} mein {receiver} ko paisa jaana tha.",
              "This is {name}; the money was to go to {receiver} in {village}."),
        ),
        L(
            V("रसीद संख्या {ref} है और {amount} जमा किए गए थे।",
              "Raseed sankhya {ref} hai aur {amount} jama kiye gaye the.",
              "The receipt number is {ref} and {amount} was deposited."),
            V("{ref} पर {fee} अलग से लिए गए, कुल {amount} भेजे थे।",
              "{ref} par {fee} alag se liye gaye, kul {amount} bheje the.",
              "{fee} was charged separately on {ref}, and {amount} was sent in all."),
        ),
        L(
            V("{village} में {receiver} तक {weeks} हफ़्ते में भी कुछ नहीं पहुँचा।",
              "{village} mein {receiver} tak {weeks} hafte mein bhi kuch nahin pahuncha.",
              "Nothing has reached {receiver} in {village} even in {weeks} weeks."),
            V("{wrong} भेजे थे, नहीं, सॉरी, पूरे {amount} भेजे थे।",
              "{wrong} bheje the, nahin, sorry, poore {amount} bheje the.",
              "I sent {wrong} — no, sorry, I sent the full {amount}."),
        ),
        OPT(
            V("मेरी {relation} का इलाज चल रहा है, पैसे की सख़्त ज़रूरत है।",
              "Meri {relation} ka ilaaj chal raha hai, paise ki sakht zaroorat hai.",
              "My {relation} is under treatment and the money is badly needed."),
            V("{d2} को दवा लेनी है, उससे पहले पैसा पहुँचना चाहिए।",
              "{d2} ko dawa leni hai, usse pehle paisa pahunchna chaahiye.",
              "Medicine has to be bought on {d2}, and the money should reach before that."),
        ),
        L(
            V("पता ठीक लिखवाया था, न नाम ग़लत था, न गाँव का नाम।",
              "Pata theek likhvaaya tha, na naam galat tha, na gaanv ka naam.",
              "The address was written correctly; neither the name nor the village was wrong."),
            V("{receiver} उसी घर में रहती हैं, कहीं गई नहीं हैं।",
              "{receiver} usi ghar mein rehti hain, kahin gayi nahin hain.",
              "{receiver} lives in that same house and has not gone anywhere."),
        ),
        OPT(
            V("{village} का डाकिया कहता है कि उसे कोई ख़बर नहीं मिली।",
              "{village} ka daakiya kehta hai ki use koi khabar nahin mili.",
              "The postman in {village} says he has received no intimation."),
            V("{city} के डाकघर में {ref} दिखाया तो वे {village} की बात करने लगे।",
              "{city} ke daakghar mein {ref} dikhaaya to we {village} ki baat karne lage.",
              "When I showed {ref} at the {city} post office, they started talking about {village}."),
        ),
        OPT(
            V("घर में फ़ोन नहीं है, इसलिए {receiver} ख़ुद पूछ नहीं सकतीं।",
              "Ghar mein phone nahin hai, isliye {receiver} khud poochh nahin saktin.",
              "There is no phone at home, so {receiver} cannot ask herself."),
            V("हर बार मुझे ही {city} से फ़ोन करना पड़ता है।",
              "Har baar mujhe hi {city} se phone karna padta hai.",
              "Every time it is I who have to ring from {city}."),
        ),
        OPT(
            V("{amount} मेरी पूरे महीने की कमाई है, कहीं और से नहीं आ सकती।",
              "{amount} meri poore maheene ki kamaai hai, kahin aur se nahin aa sakti.",
              "{amount} is my whole month's earnings and cannot come from anywhere else."),
            V("अगर {ref} पर पैसा वापस आ जाए, तो मैं दोबारा भेज {g_dunga}।",
              "Agar {ref} par paisa waapas aa jaaye, to main dobaara bhej {g_dunga}.",
              "If the money comes back on {ref}, I will send it again."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं पहुँचा, तो दावा दर्ज करवाना पड़ेगा।",
              "Agar {days} din mein paisa nahin pahuncha, to daava darj karvaana padega.",
              "If the money does not reach within {days} days, a claim will have to be filed."),
            V("अगर {ref} में कोई गड़बड़ है, तो {amount} मुझे वापस कर दीजिए।",
              "Agar {ref} mein koi gadbad hai, to {amount} mujhe waapas kar dijiye.",
              "If there is anything wrong with {ref}, please return {amount} to me."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} का पैसा कहाँ है।",
              "Kripya {phone} par bata dijiye ki {ref} ka paisa kahaan hai.",
              "Please tell me on {phone} where the money for {ref} is."),
            V("पैसा पहुँचते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa pahunchte hi {phone} par khabar kar dijiye.",
              "As soon as the money reaches, let me know on {phone}."),
        ),
    ])


def b_rd(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        instal=rupees(rng.choice([500, 1000, 1500, 2000])),
        total=rupees(rng.choice([24000, 36000, 48000])),
        fine=rupees(rng.choice([10, 20, 30])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(6, 40)),
        days=small(rng.choice([7, 10, 15])),
        relation=S.pick(rng, E.RELATION_M), **g)


sc_rd = Scenario(
    "post_savings", "A recurring deposit showing a missed instalment",
    ["amounts", "numbers", "digits", "dates", "negation", "condition"],
    b_rd,
    [
        L(
            V("{greet}, {name} {g_bol}, आवर्ती जमा खाते को लेकर बात करनी है।",
              "{greet}, {name} {g_bol}, aavarti jama khaate ko lekar baat karni hai.",
              "{greet}, this is {name}; I need to talk about a recurring deposit account."),
            V("{greet}, मैं {name} {g_bol} {locality} से, खाता {acct} के बारे में।",
              "{greet}, main {name} {g_bol} {locality} se, khaata {acct} ke baare mein.",
              "{greet}, this is {name} from {locality}, about account {acct}."),
            V("खाते में {months} महीने से हर महीने {instal} जमा कर {g_raha} हूँ।",
              "Khaate mein {months} mahine se har mahine {instal} jama kar {g_raha} hoon.",
              "I have been depositing {instal} every month for {months} months."),
            V("{name} {g_bol}, {d1} की किस्त जमा होने के बाद भी बाक़ी दिख रही है।",
              "{name} {g_bol}, {d1} ki kist jama hone ke baad bhi baaki dikh rahi hai.",
              "This is {name}; the instalment for {d1} still shows as due though it was paid."),
        ),
        L(
            V("खाता संख्या {acct} है और हर किस्त {instal} की है।",
              "Khaata sankhya {acct} hai aur har kist {instal} ki hai.",
              "The account number is {acct} and each instalment is {instal}."),
            V("{acct} में अब तक क़रीब {total} जमा हो चुके हैं।",
              "{acct} mein ab tak kareeb {total} jama ho chuke hain.",
              "About {total} has been deposited in {acct} so far."),
        ),
        L(
            V("{d1} को किस्त भरी थी, फिर भी {fine} जुर्माना लग गया।",
              "{d1} ko kist bhari thi, phir bhi {fine} jurmaana lag gaya.",
              "I paid the instalment on {d1}, and still a penalty of {fine} was charged."),
            V("पासबुक में {d1} की एंट्री है, पर खाते में नहीं चढ़ी।",
              "Passbook mein {d1} ki entry hai, par khaate mein nahin chadhi.",
              "The passbook has the entry for {d1}, but it has not gone into the account."),
        ),
        OPT(
            V("{relation} की पढ़ाई के लिए यही पैसा जोड़ {g_raha} हूँ।",
              "{relation} ki padhaai ke liye yahi paisa jod {g_raha} hoon.",
              "I am saving this money for my {relation}'s studies."),
            V("{d2} को खाता पूरा हो रहा है, हिसाब साफ़ होना चाहिए।",
              "{d2} ko khaata poora ho raha hai, hisaab saaf hona chaahiye.",
              "The account matures on {d2}, so the accounting should be clear."),
        ),
        L(
            V("{acct} में न कोई किस्त छूटी है, न कभी देर हुई है।",
              "{acct} mein na koi kist chhooti hai, na kabhi der hui hai.",
              "No instalment has been missed on {acct}, and none has ever been late."),
            V("{fine} का कोई कारण नहीं बनता, रसीद मेरे पास है।",
              "{fine} ka koi kaaran nahin banta, raseed mere paas hai.",
              "There is no reason for {fine}; I have the receipt."),
        ),
        OPT(
            V("{locality} वाले काउंटर पर ही हर महीने जमा {g_karta} हूँ।",
              "{locality} waale counter par hi har mahine jama {g_karta} hoon.",
              "I deposit at the counter in {locality} every month."),
            V("वहाँ कहा गया कि {acct} का रिकॉर्ड {city} से ठीक होगा।",
              "Wahaan kaha gaya ki {acct} ka record {city} se theek hoga.",
              "There I was told the record for {acct} would be fixed from {city}."),
        ),
        OPT(
            V("{months} महीने में एक बार भी ऐसा नहीं हुआ था।",
              "{months} mahine mein ek baar bhi aisa nahin hua tha.",
              "In {months} months this had not happened even once."),
            V("पासबुक में सारी मुहरें लगी हैं, दिखा {g_sakta}।",
              "Passbook mein saari muhren lagi hain, dikha {g_sakta}.",
              "All the stamps are in the passbook, and I can show them."),
        ),
        OPT(
            V("{fine} बड़ी रक़म नहीं है, पर हिसाब ग़लत नहीं होना चाहिए।",
              "{fine} badi rakam nahin hai, par hisaab galat nahin hona chaahiye.",
              "{fine} is not a large sum, but the accounting should not be wrong."),
            V("अगर एंट्री छूटी है तो {d1} की रसीद भिजवा {g_dunga}।",
              "Agar entry chhooti hai to {d1} ki raseed bhijva {g_dunga}.",
              "If the entry has been missed, I will send the receipt for {d1}."),
        ),
        L(
            V("अगर {days} दिन में हिसाब ठीक नहीं हुआ, तो {total} पर असर पड़ेगा।",
              "Agar {days} din mein hisaab theek nahin hua, to {total} par asar padega.",
              "If the accounting is not corrected within {days} days, it will affect {total}."),
            V("अगर {fine} हट जाए, तो {d2} को पूरा पैसा मिल जाएगा।",
              "Agar {fine} hat jaaye, to {d2} ko poora paisa mil jaayega.",
              "If {fine} is removed, the full amount will come on {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} ठीक हुआ या नहीं।",
              "Kripya {phone} par bata dijiye ki {acct} theek hua ya nahin.",
              "Please tell me on {phone} whether {acct} has been corrected."),
            V("सुधार होते ही {phone} पर ख़बर कर दीजिए।",
              "Sudhaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is corrected, let me know on {phone}."),
        ),
    ])


def b_redirect(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 30)
    return dict(
        name=name, old=S.pick(rng, E.LOCALITY), new=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), apartment=S.pick(rng, E.APARTMENT),
        fee=rupees(rng.choice([30, 50, 80])),
        app=S.numeric_code(rng, 8, [4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([7, 10, 15])),
        bank=S.pick(rng, E.BANK), **g)


sc_redirect = Scenario(
    "post_redirect", "Getting letters redirected after moving house",
    ["places", "documents", "amounts", "digits", "negation", "condition"],
    b_redirect,
    [
        L(
            V("{greet}, {name} {g_bol}, डाक नए पते पर भिजवानी है।",
              "{greet}, {name} {g_bol}, daak naye pate par bhijvaani hai.",
              "{greet}, this is {name}; I need my post redirected to a new address."),
            V("{greet}, मैं {name} {g_bol}, {old} से {new} आ {g_chuka} हूँ।",
              "{greet}, main {name} {g_bol}, {old} se {new} aa {g_chuka} hoon.",
              "{greet}, this is {name}; I have moved from {old} to {new}."),
            V("आवेदन {app} {d1} को दिया था, पर डाक अब भी पुराने पते पर जा रही है।",
              "Aavedan {app} {d1} ko diya tha, par daak ab bhi puraane pate par ja rahi hai.",
              "I gave application {app} on {d1}, but the post still goes to the old address."),
            V("{name} {g_bol}, {months} महीने से {apartment} में रह {g_raha} हूँ।",
              "{name} {g_bol}, {months} mahine se {apartment} mein reh {g_raha} hoon.",
              "This is {name}; I have been living in {apartment} for {months} months."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} भी जमा कर दिए थे।",
              "Aavedan sankhya {app} hai aur {fee} bhi jama kar diye the.",
              "The application number is {app} and {fee} was paid as well."),
            V("{app} पर {d1} को मुहर लगी थी, रसीद मेरे पास है।",
              "{app} par {d1} ko muhar lagi thi, raseed mere paas hai.",
              "{app} was stamped on {d1}, and I have the receipt."),
        ),
        L(
            V("नया पता {apartment}, {new} है, यही दर्ज करवाना है।",
              "Naya pata {apartment}, {new} hai, yahi darj karvaana hai.",
              "The new address is {apartment} in {new}, and that is what has to go on record."),
            V("{old} वाला पता अब किसी काम का नहीं, वहाँ ताला लगा है।",
              "{old} waala pata ab kisi kaam ka nahin, wahaan taala laga hai.",
              "The address at {old} is of no use now; the place is locked up."),
        ),
        OPT(
            V("{bank} के काग़ज़ उसी पते पर जा रहे हैं, यही डर है।",
              "{bank} ke kaagaz usi pate par ja rahe hain, yahi dar hai.",
              "Papers from {bank} are going to that address, and that is what worries me."),
            V("{d2} को एक ज़रूरी चिट्ठी आनी है, वह ग़लत जगह न चली जाए।",
              "{d2} ko ek zaroori chitthi aani hai, wah galat jagah na chali jaaye.",
              "An important letter is due on {d2}, and it must not go to the wrong place."),
        ),
        L(
            V("{app} में न पता अधूरा है, न कोई काग़ज़ कम लगा है।",
              "{app} mein na pata adhoora hai, na koi kaagaz kam laga hai.",
              "On {app} the address is not incomplete, and no paper is missing."),
            V("{new} का बिजली बिल भी लगा {g_chuka} हूँ, पता साफ़ लिखा है।",
              "{new} ka bijli bill bhi laga {g_chuka} hoon, pata saaf likha hai.",
              "I have attached the electricity bill for {new} as well; the address is clearly written."),
        ),
        OPT(
            V("{old} का डाकिया कहता है कि उसे कोई सूचना नहीं मिली।",
              "{old} ka daakiya kehta hai ki use koi soochna nahin mili.",
              "The postman at {old} says he has had no intimation."),
            V("{new} वाले डाकिए को भी {app} की कोई ख़बर नहीं है।",
              "{new} waale daakiye ko bhi {app} ki koi khabar nahin hai.",
              "The postman at {new} knows nothing about {app} either."),
        ),
        OPT(
            V("{city} में पता बदलना इतना मुश्किल होगा, सोचा नहीं था।",
              "{city} mein pata badalna itna mushkil hoga, socha nahin tha.",
              "I had not thought changing an address in {city} would be this hard."),
            V("{fee} दोबारा लगे तो भी ठीक है, बस डाक सही जगह पहुँचे।",
              "{fee} dobaara lage to bhi theek hai, bas daak sahi jagah pahunche.",
              "Even if {fee} has to be paid again that is fine; the post just needs to arrive."),
        ),
        OPT(
            V("{apartment} के गेट पर नाम भी लिखवा {g_chuka} हूँ।",
              "{apartment} ke gate par naam bhi likhva {g_chuka} hoon.",
              "I have had my name put up at the gate of {apartment} as well."),
            V("फिर भी चिट्ठियाँ {old} ही जा रही हैं, यह समझ नहीं आता।",
              "Phir bhi chitthiyaan {old} hi ja rahi hain, yah samajh nahin aata.",
              "Even so the letters keep going to {old}, and I cannot understand it."),
        ),
        L(
            V("अगर {days} दिन में पता नहीं बदला, तो ज़रूरी काग़ज़ खो जाएँगे।",
              "Agar {days} din mein pata nahin badla, to zaroori kaagaz kho jaayenge.",
              "If the address is not changed within {days} days, important papers will be lost."),
            V("अगर {app} में कुछ और चाहिए तो {phone} पर बता दीजिए।",
              "Agar {app} mein kuch aur chaahiye to {phone} par bata dijiye.",
              "If anything more is needed on {app}, please tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कब से लागू होगा।",
              "Kripya {phone} par bata dijiye ki {app} kab se laagu hoga.",
              "Please tell me on {phone} from when {app} will take effect."),
            V("पता बदलते ही {phone} पर ख़बर कर दीजिए।",
              "Pata badalte hi {phone} par khabar kar dijiye.",
              "As soon as the address is changed, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_speedpost, sc_money_order, sc_rd, sc_redirect]
