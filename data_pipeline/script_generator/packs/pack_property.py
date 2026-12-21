# Land, flats, rent, society and building work.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, percent, small, weekday


# --------------------------------------------------------------------------
# A plot deal through a dealer
# --------------------------------------------------------------------------

def b_plot(rng):
    name, g, _ = S.gendered(rng)
    asked_cr = rng.randrange(60, 200)          # in lakh
    settled = asked_cr - rng.randrange(4, 15)
    token = rng.randrange(2, 9) * 100000
    yards = rng.choice([120, 150, 200, 240, 300])
    d1 = S.a_date(rng)
    return dict(
        name=name, owner=S.person(rng, "m"), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), asked=num(asked_cr * 100000),
        settled=num(settled * 100000), token=num(token),
        yards=num(yards), d1=d1, bank=S.pick(rng, E.BANK),
        day=weekday(rng.randrange(0, 7)),
        time=clock(rng.choice([10, 11, 4, 5]), rng.choice([0, 30]),
                   rng.choice(["subah", "shaam"])),
        phone=S.phone(rng), pct=percent(rng.choice([2, 3])),
        buyer=S.person(rng, "m"), **g)


sc_plot = Scenario(
    "plot_purchase", "A plot deal settled through a dealer",
    ["property", "amounts", "dates", "negation", "condition", "self-correction"],
    b_plot,
    [
        L(
            V("{greet}, मैं प्रॉपर्टी डीलर {name} {g_bol}, उसी प्लॉट के बारे में।",
              "{greet}, main property dealer {name} {g_bol}, usi plot ke baare mein.",
              "{greet}, this is {name}, the property dealer, calling about that same plot."),
            V("{greet}, {name} {g_bol}, {locality} वाले प्लॉट की बात करनी थी।",
              "{greet}, {name} {g_bol}, {locality} waale plot ki baat karni thi.",
              "{greet}, this is {name}; I wanted to talk about the plot in {locality}."),
        ),
        L(
            V("मालिक पहले {asked} माँग रहे थे, अब {settled} पर मान गए हैं।",
              "Maalik pehle {asked} maang rahe the, ab {settled} par maan gaye hain.",
              "The owner was asking {asked} earlier; he has now agreed to {settled}."),
            V("रेट {asked} नहीं, सॉरी, अब {settled} तय हुआ है।",
              "Rate {asked} nahin, sorry, ab {settled} tay hua hai.",
              "The rate is not {asked} — sorry, {settled} has now been agreed."),
        ),
        L(
            V("प्लॉट {yards} गज का है और ईस्ट फ़ेसिंग है।",
              "Plot {yards} gaj ka hai aur east facing hai.",
              "The plot is {yards} square yards and east facing."),
            V("{yards} गज का कोने वाला प्लॉट है, मालिक का नाम {owner} है।",
              "{yards} gaj ka kone waala plot hai, maalik ka naam {owner} hai.",
              "It is a {yards}-square-yard corner plot, and the owner is {owner}."),
        ),
        L(
            V("उनकी शर्त है कि {token} टोकन मनी आप {d1} तक दे दें।",
              "Unki shart hai ki {token} token money aap {d1} tak de dein.",
              "His condition is that you give {token} as token money by {d1}."),
            V("{token} एडवांस {d1} तक चाहिए, बाक़ी रजिस्ट्री के दिन।",
              "{token} advance {d1} tak chaahiye, baaki registry ke din.",
              "He wants {token} in advance by {d1}, and the rest on the day of registry."),
        ),
        L(
            V("रजिस्ट्री का ख़र्चा आपका होगा, और मेरा {pct} कमीशन {owner} जी देंगे, आप नहीं।",
              "Registry ka kharcha aapka hoga, aur mera {pct} commission {owner} ji denge, aap nahin.",
              "The registry cost will be yours, and my {pct} commission will be paid by {owner}, not by you."),
            V("न मैं आपसे कमीशन {g_lunga}, न कोई छिपा ख़र्चा है, {settled} पर {pct} मालिक से ही मिलेगा।",
              "Na main aapse commission {g_lunga}, na koi chhipa kharcha hai, {settled} par {pct} maalik se hi milega.",
              "I will not take commission from you and there is no hidden cost; on {settled} the {pct} comes from the owner."),
        ),
        OPT(
            V("अगर आपका {bank} वाला लोन {d1} तक अप्रूव नहीं होता, तो टोकन पूरा वापस मिल जाएगा।",
              "Agar aapka {bank} waala loan {d1} tak approve nahin hota, to token poora waapas mil jaayega.",
              "If your loan from {bank} is not approved by {d1}, the token will be returned in full."),
            V("काग़ज़ साफ़ हैं, {owner} जी के नाम {settled} की रजिस्ट्री सीधे हो जाएगी।",
              "Kaagaz saaf hain, {owner} ji ke naam {settled} ki registry seedhe ho jaayegi.",
              "The papers are clear; the registry for {settled} in the name of {owner} will go through directly."),
        ),
        OPT(
            V("{buyer} जी भी इसी प्लॉट को देख चुके हैं, इसलिए देर मत कीजिए।",
              "{buyer} ji bhi isi plot ko dekh chuke hain, isliye der mat kijiye.",
              "{buyer} has also seen this very plot, so please do not delay."),
            V("बिजली और पानी का कनेक्शन {locality} में पहले से है।",
              "Bijli aur paani ka connection {locality} mein pehle se hai.",
              "The electricity and water connections are already there in {locality}."),
        ),
        OPT(
            V("नक़्शा और खसरा नंबर मैं {phone} पर भेज {g_dunga}।",
              "Naksha aur khasra number main {phone} par bhej {g_dunga}.",
              "I will send the map and the khasra number to {phone}."),
            V("{owner} जी {settled} से एक रुपया नीचे नहीं आएँगे, ये मैं पक्का कह {g_sakta}।",
              "{owner} ji {settled} se ek rupaya neeche nahin aayenge, ye main pakka keh {g_sakta}.",
              "{owner} will not come down a single rupee below {settled}; I can say that for certain."),
        ),
        L(
            V("आप बताइए, {day} को {time} साइट पर आ सकते हैं क्या?",
              "Aap bataaiye, {day} ko {time} site par aa sakte hain kya?",
              "Tell me, can you come to the site on {day} at {time}?"),
            V("{day} को चलिए, मैं {owner} जी को भी {time} बुला {g_lunga}।",
              "{day} ko chaliye, main {owner} ji ko bhi {time} bula {g_lunga}.",
              "Let us go on {day}; I will call {owner} there at {time} as well."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A security deposit the landlord will not return
# --------------------------------------------------------------------------

def b_deposit(rng):
    name, g, _ = S.gendered(rng)
    rent = rng.randrange(6, 30) * 1000
    deposit = rent * rng.choice([2, 3])
    cut = int(deposit * rng.choice([0.3, 0.4, 0.5]) // 500) * 500
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, owner=S.person(rng), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), apt=S.pick(rng, E.APARTMENT),
        rent=num(rent), deposit=num(deposit), cut=num(cut),
        wdeposit=num(deposit + rng.choice([-1, 1]) * rent),
        left=num(deposit - cut), d1=d1, d2=d2,
        years=small(rng.choice([2, 3, 4, 5])), phone=S.phone(rng),
        bank=S.pick(rng, E.BANK), days=small(rng.choice([5, 7, 10, 15])),
        flat=S.numeric_code(rng, 3), **g)


sc_deposit = Scenario(
    "deposit_refund", "A rental security deposit held back",
    ["property", "amounts", "negation", "condition", "self-correction"],
    b_deposit,
    [
        L(
            V("{greet} {owner} जी, मैं {name} {g_bol}, सिक्योरिटी के पैसे की बात करनी थी।",
              "{greet} {owner} ji, main {name} {g_bol}, security ke paise ki baat karni thi.",
              "{greet} {owner}, this is {name}; I wanted to talk about the security money."),
            V("{greet} {owner} जी, {name} {g_bol}, मकान ख़ाली किए {years} हफ़्ते हो गए।",
              "{greet} {owner} ji, {name} {g_bol}, makaan khaali kiye {years} hafte ho gaye.",
              "{greet} {owner}, this is {name}; it has been {years} weeks since I vacated the house."),
        ),
        L(
            V("मैं {apt} के फ़्लैट {flat} में {years} साल रहा, किराया {rent} था।",
              "Main {apt} ke flat {flat} mein {years} saal raha, kiraaya {rent} tha.",
              "I lived in flat {flat} of {apt} for {years} years; the rent was {rent}."),
            V("{locality} वाला मकान था, फ़्लैट {flat}, और किराया हर महीने {rent} जाता था।",
              "{locality} waala makaan tha, flat {flat}, aur kiraaya har mahine {rent} jaata tha.",
              "It was the house in {locality}, flat {flat}, and the rent of {rent} went every month."),
        ),
        L(
            V("सिक्योरिटी {deposit} जमा थी, और {d1} को मैंने चाबी लौटा दी थी।",
              "Security {deposit} jama thi, aur {d1} ko maine chaabi lauta di thi.",
              "The security deposit was {deposit}, and I returned the keys on {d1}."),
            V("जमा {wdeposit} थी, नहीं, {deposit} ही थी, एग्रीमेंट में भी यही लिखा है।",
              "Jama {wdeposit} thi, nahin, {deposit} hi thi, agreement mein bhi yahi likha hai.",
              "The deposit was {wdeposit} — no, it was {deposit}, and the agreement says the same."),
        ),
        L(
            V("अब आप {cut} काट रहे हैं, और सिर्फ़ {left} देने को कह रहे हैं।",
              "Ab aap {cut} kaat rahe hain, aur sirf {left} dene ko keh rahe hain.",
              "Now you are deducting {cut} and offering to give only {left}."),
            V("{cut} की कटौती किस बात की है, ये मुझे समझ नहीं आ रहा।",
              "{cut} ki katauti kis baat ki hai, ye mujhe samajh nahin aa raha.",
              "I cannot understand what this deduction of {cut} is for."),
        ),
        L(
            V("मैंने न दीवार में कोई नुक़सान किया, न {rent} का किराया कभी बाक़ी रखा।",
              "Maine na deewaar mein koi nuksaan kiya, na {rent} ka kiraaya kabhi baaki rakha.",
              "I did not damage any wall, nor did I ever leave the rent of {rent} unpaid."),
            V("न पेंट ख़राब हुआ, न कोई फ़िटिंग टूटी, {d1} को आपने ख़ुद देखा था।",
              "Na paint kharaab hua, na koi fitting tooti, {d1} ko aapne khud dekha tha.",
              "The paint was not spoiled and no fitting was broken; you saw it yourself on {d1}."),
        ),
        OPT(
            V("बिजली और पानी का बिल {d1} तक मैंने भर दिया था, रसीदें मेरे पास हैं।",
              "Bijli aur paani ka bill {d1} tak maine bhar diya tha, raseedein mere paas hain.",
              "I paid the electricity and water bills up to {d1}; I have the receipts."),
            V("सोसाइटी का मेंटेनेंस भी {d1} तक क्लियर है, ऑफ़िस से पूछ लीजिए।",
              "Society ka maintenance bhi {d1} tak clear hai, office se pooch lijiye.",
              "The society maintenance is also clear up to {d1}; please check with the office."),
        ),
        OPT(
            V("आपने {d2} को कहा था कि हफ़्ते भर में भेज देंगे, पर नहीं भेजा।",
              "Aapne {d2} ko kaha tha ki hafte bhar mein bhej denge, par nahin bheja.",
              "On {d2} you said you would send it within a week, but you did not."),
            V("नया मकान लेना है, इसलिए {deposit} का इंतज़ाम ज़रूरी है।",
              "Naya makaan lena hai, isliye {deposit} ka intezaam zaroori hai.",
              "I have to take a new house, so arranging the {deposit} is necessary."),
        ),
        OPT(
            V("पैसा {bank} वाले खाते में डाल दीजिए, डिटेल मैं {phone} पर भेज {g_dunga}।",
              "Paisa {bank} waale khaate mein daal dijiye, detail main {phone} par bhej {g_dunga}.",
              "Please put the money into the {bank} account; I will send the details to {phone}."),
            V("अगर कुछ कटौती बनती भी है तो {cut} तो बहुत ज़्यादा है।",
              "Agar kuch katauti banti bhi hai to {cut} to bahut zyaada hai.",
              "Even if some deduction is justified, {cut} is far too much."),
        ),
        L(
            V("अगर {days} दिन में {deposit} नहीं मिली, तो मुझे क़ानूनी नोटिस भेजना पड़ेगा।",
              "Agar {days} din mein {deposit} nahin mili, to mujhe kaanooni notice bhejna padega.",
              "If I do not get the {deposit} within {days} days, I will have to send a legal notice."),
            V("{days} दिन में पूरा पैसा भेज दीजिए, मामला यहीं ख़त्म कर देते हैं।",
              "{days} din mein poora paisa bhej dijiye, maamla yahin khatam kar dete hain.",
              "Please send the full amount within {days} days and let us end the matter here."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A society maintenance bill nobody can explain
# --------------------------------------------------------------------------

def b_society(rng):
    name, g, _ = S.gendered(rng)
    old = rng.randrange(15, 40) * 100
    new = old + rng.randrange(8, 30) * 100
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, apt=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), old=num(old), new=num(new),
        diff=num(new - old), flat=S.numeric_code(rng, 3),
        d1=d1, d2=d2, secretary=S.person(rng, "m"),
        months=small(rng.randrange(2, 13)), phone=S.phone(rng),
        days=small(rng.choice([5, 7, 10])),
        flats=small(rng.choice([24, 36, 48, 60])), **g)


sc_society = Scenario(
    "society_maintenance", "A maintenance charge raised without explanation",
    ["property", "amounts", "negation", "condition", "self-correction"],
    b_society,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {apt} के फ़्लैट {flat} से।",
              "{greet}, main {name} {g_bol}, {apt} ke flat {flat} se.",
              "{greet}, this is {name}, from flat {flat} in {apt}."),
            V("{greet} {secretary} जी, {name} {g_bol}, मेंटेनेंस बिल को लेकर बात करनी थी।",
              "{greet} {secretary} ji, {name} {g_bol}, maintenance bill ko lekar baat karni thi.",
              "{greet} {secretary}, this is {name}; I wanted to talk about the maintenance bill."),
        ),
        L(
            V("पहले मेंटेनेंस {old} था, और अब {new} कर दिया गया है।",
              "Pehle maintenance {old} tha, aur ab {new} kar diya gaya hai.",
              "Earlier the maintenance was {old}, and now it has been made {new}."),
            V("बिल {new} नहीं, सॉरी, पहले {old} था और अब {new} आ रहा है।",
              "Bill {new} nahin, sorry, pehle {old} tha aur ab {new} aa raha hai.",
              "The bill is not {new} — sorry, it was {old} before and now {new} is coming."),
        ),
        L(
            V("{diff} की बढ़ोतरी किस मद में है, ये किसी ने नहीं बताया।",
              "{diff} ki badhotari kis mad mein hai, ye kisi ne nahin bataaya.",
              "Nobody has said under what head this increase of {diff} falls."),
            V("{d1} की मीटिंग में भी {diff} के बारे में कुछ नहीं बोला गया।",
              "{d1} ki meeting mein bhi {diff} ke baare mein kuch nahin bola gaya.",
              "Even in the meeting on {d1} nothing was said about the {diff}."),
        ),
        L(
            V("लिफ़्ट {months} महीने से बंद है, और फ़्लैट {flat} तक पानी की मोटर भी नहीं चलती।",
              "Lift {months} mahine se band hai, aur flat {flat} tak paani ki motor bhi nahin chalti.",
              "The lift has been out of order for {months} months, and the water motor does not reach flat {flat} either."),
            V("न गार्ड रात को रहता है, न {months} महीने से {apt} में सफ़ाई ठीक से हुई है।",
              "Na guard raat ko rehta hai, na {months} mahine se {apt} mein safaai theek se hui hai.",
              "There is no guard at night, and for {months} months {apt} has not been cleaned properly."),
        ),
        L(
            V("{apt} में {flats} फ़्लैट हैं, सबसे {new} लेंगे तो हिसाब भी दिखाइए।",
              "{apt} mein {flats} flat hain, sabse {new} lenge to hisaab bhi dikhaaiye.",
              "There are {flats} flats in {apt}; if {new} is taken from each, the accounts should be shown too."),
            V("{flats} फ़्लैट का पैसा जाता कहाँ है, ये सबको जानने का हक़ है।",
              "{flats} flat ka paisa jaata kahaan hai, ye sabko jaanne ka haq hai.",
              "Where the money from {flats} flats goes is something everybody has a right to know."),
        ),
        OPT(
            V("मैंने कभी मेंटेनेंस बाक़ी नहीं रखा, {d2} तक सब भरा हुआ है।",
              "Maine kabhi maintenance baaki nahin rakha, {d2} tak sab bhara hua hai.",
              "I have never left the maintenance unpaid; everything is paid up to {d2}."),
            V("न मैंने कोई अतिरिक्त पार्किंग ली, न कोई बदलाव करवाया फ़्लैट {flat} में।",
              "Na maine koi atirikt parking li, na koi badlaav karvaaya flat {flat} mein.",
              "I have not taken any extra parking, nor made any alteration in flat {flat}."),
        ),
        OPT(
            V("{secretary} जी से {d2} को भी पूछा था, उन्होंने बाद में बताने को कहा।",
              "{secretary} ji se {d2} ko bhi poocha tha, unhone baad mein bataane ko kaha.",
              "I asked {secretary} on {d2} as well, and he said he would tell me later."),
            V("{apt} के बाक़ी फ़्लैट वाले भी यही पूछ रहे हैं, ये सवाल सिर्फ़ मेरा नहीं है।",
              "{apt} ke baaki flat waale bhi yahi pooch rahe hain, ye sawaal sirf mera nahin hai.",
              "The other flat owners in {apt} are asking the same thing; this question is not mine alone."),
        ),
        OPT(
            V("मुझे {months} महीने का ब्यौरा चाहिए, आमदनी और ख़र्च दोनों का।",
              "Mujhe {months} mahine ka byora chaahiye, aamdani aur kharch dono ka.",
              "I want a statement for {months} months, of both income and expenditure."),
            V("मैं {old} तो आज भी देने को तैयार हूँ, पर {new} बिना हिसाब के नहीं।",
              "Main {old} to aaj bhi dene ko taiyaar hoon, par {new} bina hisaab ke nahin.",
              "I am ready to pay {old} even today, but not {new} without accounts."),
        ),
        L(
            V("अगर {days} दिन में हिसाब नहीं मिला, तो मैं रजिस्ट्रार को लिखित {g_dunga}।",
              "Agar {days} din mein hisaab nahin mila, to main registrar ko likhit {g_dunga}.",
              "If I do not get the accounts within {days} days, I will put it in writing to the registrar."),
            V("{days} दिन में मीटिंग बुलाइए और {phone} पर सूचना भेज दीजिए।",
              "{days} din mein meeting bulaaiye aur {phone} par soochna bhej dijiye.",
              "Please call a meeting within {days} days and send the notice to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A contractor whose estimate keeps growing
# --------------------------------------------------------------------------

def b_repair(rng):
    name, g, _ = S.gendered(rng)
    quoted = rng.randrange(30, 250) * 1000
    asking = quoted + rng.randrange(10, 80) * 1000
    paid = int(quoted * rng.choice([0.4, 0.5, 0.6]) // 1000) * 1000
    d1, d2 = S.two_dates(rng, 10, 40)
    return dict(
        name=name, contractor=S.person(rng, "m"), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY), quoted=num(quoted), asking=num(asking),
        wquoted=num(quoted + rng.choice([-10, -5, 5, 10]) * 1000),
        paid=num(paid), extra=num(asking - quoted), d1=d1, d2=d2,
        weeks=small(rng.randrange(2, 14)), phone=S.phone(rng),
        rooms=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])),
        shop=S.pick(rng, E.SHOP), **g)


sc_repair = Scenario(
    "home_repair", "A home repair estimate that keeps growing",
    ["property", "amounts", "dates", "negation", "condition", "self-correction"],
    b_repair,
    [
        L(
            V("{greet} {contractor} जी, मैं {name} {g_bol}, घर के काम के बारे में।",
              "{greet} {contractor} ji, main {name} {g_bol}, ghar ke kaam ke baare mein.",
              "{greet} {contractor}, this is {name}, calling about the work at the house."),
            V("{greet}, {name} {g_bol} {locality} से, मरम्मत का काम अटका हुआ है।",
              "{greet}, {name} {g_bol} {locality} se, marammat ka kaam atka hua hai.",
              "{greet}, this is {name} from {locality}; the repair work is stuck."),
        ),
        L(
            V("आपने {rooms} कमरों का काम {quoted} में तय किया था।",
              "Aapne {rooms} kamron ka kaam {quoted} mein tay kiya tha.",
              "You had agreed to do the work on {rooms} rooms for {quoted}."),
            V("बात {wquoted} की हुई थी, नहीं, {quoted} ही तय हुआ था, {d1} को।",
              "Baat {wquoted} ki hui thi, nahin, {quoted} hi tay hua tha, {d1} ko.",
              "We had spoken of {wquoted} — no, {quoted} was what was agreed, on {d1}."),
        ),
        L(
            V("अब आप {asking} माँग रहे हैं, यानी {extra} ज़्यादा।",
              "Ab aap {asking} maang rahe hain, yaani {extra} zyaada.",
              "Now you are asking for {asking}, which is {extra} more."),
            V("{extra} की बढ़ोतरी के बारे में आपने पहले कुछ नहीं बताया था।",
              "{extra} ki badhotari ke baare mein aapne pehle kuch nahin bataaya tha.",
              "You had said nothing earlier about this increase of {extra}."),
        ),
        L(
            V("मैं {paid} एडवांस दे {g_chuka} हूँ, और काम आधा भी नहीं हुआ।",
              "Main {paid} advance de {g_chuka} hoon, aur kaam aadha bhi nahin hua.",
              "I have already paid {paid} in advance, and not even half the work is done."),
            V("{paid} लेने के बाद {weeks} हफ़्ते से मिस्त्री आया ही नहीं।",
              "{paid} lene ke baad {weeks} hafte se mistri aaya hi nahin.",
              "After taking {paid}, no mason has come for {weeks} weeks."),
        ),
        L(
            V("मैंने न {rooms} कमरों का डिज़ाइन बदला, न {quoted} के बाद कोई नई चीज़ जुड़वाई।",
              "Maine na {rooms} kamron ka design badla, na {quoted} ke baad koi nayi cheez judvaayi.",
              "I did not change the design of the {rooms} rooms, nor add anything new after the {quoted} was fixed."),
            V("न मैंने महँगी टाइल माँगी, न {shop} से {quoted} से ऊपर कुछ मँगवाया।",
              "Na maine mehngi tile maangi, na {shop} se {quoted} se oopar kuch mangvaaya.",
              "I did not ask for expensive tiles, nor order anything from {shop} beyond the {quoted}."),
        ),
        OPT(
            V("सीमेंट और रेत का हिसाब भी {d2} से नहीं दिया आपने।",
              "Cement aur ret ka hisaab bhi {d2} se nahin diya aapne.",
              "You have not given the account of cement and sand since {d2} either."),
            V("{d2} को आपने कहा था कि {weeks} हफ़्ते में काम पूरा हो जाएगा।",
              "{d2} ko aapne kaha tha ki {weeks} hafte mein kaam poora ho jaayega.",
              "On {d2} you said the work would be finished in {weeks} weeks."),
        ),
        OPT(
            V("{weeks} हफ़्ते से घर में सामान खुला पड़ा है, और बारिश भी शुरू होने वाली है।",
              "{weeks} hafte se ghar mein saamaan khula pada hai, aur baarish bhi shuru hone waali hai.",
              "The material has been lying open in the house for {weeks} weeks, and the rains are about to start."),
            V("{rooms} कमरों में से एक भी पूरा नहीं हुआ, ये कैसा काम है?",
              "{rooms} kamron mein se ek bhi poora nahin hua, ye kaisa kaam hai?",
              "Not one of the {rooms} rooms is finished; what kind of work is this?"),
        ),
        OPT(
            V("मैं {quoted} पूरा देने को तैयार हूँ, पर {extra} नहीं {g_dunga}।",
              "Main {quoted} poora dene ko taiyaar hoon, par {extra} nahin {g_dunga}.",
              "I am ready to pay the whole {quoted}, but I will not pay the {extra}."),
            V("बाक़ी पैसा काम ख़त्म होने पर ही मिलेगा, {d1} को यही तय हुआ था।",
              "Baaki paisa kaam khatam hone par hi milega, {d1} ko yahi tay hua tha.",
              "The rest will be paid only when the work is finished; that is what was settled on {d1}."),
        ),
        L(
            V("अगर {days} दिन में काम शुरू नहीं हुआ, तो मैं दूसरा ठेकेदार लगा {g_dunga}।",
              "Agar {days} din mein kaam shuru nahin hua, to main doosra thekedaar laga {g_dunga}.",
              "If the work does not start within {days} days, I will engage another contractor."),
            V("{days} दिन में आकर बात कीजिए, {phone} पर पहले बता दीजिएगा।",
              "{days} din mein aakar baat kijiye, {phone} par pehle bata dijiyega.",
              "Please come and talk within {days} days, and let me know on {phone} beforehand."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A registry appointment and papers
# --------------------------------------------------------------------------

def b_registry(rng):
    name, g, _ = S.gendered(rng)
    value_lakh = rng.randrange(20, 120)
    stamp = int(value_lakh * 100000 * 0.06 // 1000) * 1000
    d1, d2 = S.two_dates(rng, 3, 15)
    return dict(
        name=name, seller=S.person(rng), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), value=num(value_lakh * 100000),
        stamp=num(stamp), fee=num(rng.randrange(5, 25) * 1000),
        d1=d1, d2=d2, time=clock(rng.choice([10, 11, 12]),
                                 rng.choice([0, 15, 30]), "subah"),
        phone=S.phone(rng), yards=num(rng.choice([100, 150, 200, 250])),
        witness=S.person(rng), days=small(rng.choice([2, 3, 5])),
        khasra=S.numeric_code(rng, 5, [2, 3]), **g)


sc_registry = Scenario(
    "registry_appointment", "A registry appointment and the papers for it",
    ["property", "amounts", "times", "negation", "condition", "self-correction"],
    b_registry,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, रजिस्ट्री की तारीख़ के बारे में पूछना था।",
              "{greet}, main {name} {g_bol}, registry ki taareekh ke baare mein poochna tha.",
              "{greet}, this is {name}; I wanted to ask about the date for the registry."),
            V("{greet}, {name} {g_bol} {city} से, {locality} वाले प्लॉट की रजिस्ट्री करवानी है।",
              "{greet}, {name} {g_bol} {city} se, {locality} waale plot ki registry karvaani hai.",
              "{greet}, this is {name} from {city}; I need to get the registry done for the plot in {locality}."),
        ),
        L(
            V("प्लॉट {yards} गज का है और सौदा {value} में हुआ है।",
              "Plot {yards} gaj ka hai aur sauda {value} mein hua hai.",
              "The plot is {yards} square yards and the deal has been done at {value}."),
            V("ख़सरा नंबर {khasra} है, विक्रेता {seller} जी हैं।",
              "Khasra number {khasra} hai, vikreta {seller} ji hain.",
              "The khasra number is {khasra}, and the seller is {seller}."),
        ),
        L(
            V("स्टांप ड्यूटी {stamp} बनती है, और रजिस्ट्रेशन फ़ीस {fee} अलग है।",
              "Stamp duty {stamp} banti hai, aur registration fees {fee} alag hai.",
              "The stamp duty works out to {stamp}, and the registration fee of {fee} is separate."),
            V("स्टांप {fee} का नहीं, सॉरी, स्टांप {stamp} का है और फ़ीस {fee}।",
              "Stamp {fee} ka nahin, sorry, stamp {stamp} ka hai aur fees {fee}.",
              "The stamp is not {fee} — sorry, the stamp is {stamp} and the fee is {fee}."),
        ),
        L(
            V("हमें {d1} को {time} का स्लॉट चाहिए, दोनों पक्ष आ जाएँगे।",
              "Humein {d1} ko {time} ka slot chaahiye, dono paksh aa jaayenge.",
              "We need the {time} slot on {d1}; both parties will come."),
            V("{d1} को {seller} जी भी आ रहे हैं, और गवाह {witness} जी भी।",
              "{d1} ko {seller} ji bhi aa rahe hain, aur gawaah {witness} ji bhi.",
              "{seller} is also coming on {d1}, and so is the witness, {witness}."),
        ),
        L(
            V("{khasra} वाली ज़मीन पर न कोई लोन है, न कोई मुक़दमा चल रहा है।",
              "{khasra} waali zameen par na koi loan hai, na koi muqadma chal raha hai.",
              "There is no loan on the land under {khasra} and no case running on it."),
            V("न कोई बकाया टैक्स है, न {khasra} पर कोई रोक लगी है।",
              "Na koi bakaaya tax hai, na {khasra} par koi rok lagi hai.",
              "There is no outstanding tax and no stay order on {khasra}."),
        ),
        OPT(
            V("सारे काग़ज़ {d2} तक तैयार हो जाएँगे, नक़्शा भी बन चुका है।",
              "Saare kaagaz {d2} tak taiyaar ho jaayenge, naksha bhi ban chuka hai.",
              "All the papers will be ready by {d2}; the map has also been made."),
            V("आधार, पैन और फ़ोटो सब {d2} को ले {g_jaunga}।",
              "Aadhaar, PAN aur photo sab {d2} ko le {g_jaunga}.",
              "I will take the Aadhaar, PAN and photographs on {d2}."),
        ),
        OPT(
            V("{witness} जी को भी बता दिया है, वो {time} तक पहुँच जाएँगे।",
              "{witness} ji ko bhi bata diya hai, wo {time} tak pahunch jaayenge.",
              "I have informed {witness} too; he will reach by {time}."),
            V("पेमेंट चेक से होगी, {value} की पूरी रक़म उसी दिन दे {g_dunga}।",
              "Payment cheque se hogi, {value} ki poori raqam usi din de {g_dunga}.",
              "The payment will be by cheque; I will pay the whole {value} that same day."),
        ),
        OPT(
            V("अगर {time} का स्लॉट न मिले, तो दोपहर का भी चलेगा।",
              "Agar {time} ka slot na mile, to dopahar ka bhi chalega.",
              "If the {time} slot is not available, an afternoon one will do as well."),
            V("{seller} जी बाहर रहते हैं, इसलिए {d1} से आगे तारीख़ मुश्किल है।",
              "{seller} ji baahar rehte hain, isliye {d1} se aage taareekh mushkil hai.",
              "{seller} lives out of town, so a date later than {d1} will be difficult."),
        ),
        L(
            V("अगर {days} दिन में स्लॉट कन्फ़र्म नहीं हुआ, तो सौदा अटक जाएगा।",
              "Agar {days} din mein slot confirm nahin hua, to sauda atak jaayega.",
              "If the slot is not confirmed within {days} days, the deal will get stuck."),
            V("कृपया {phone} पर बता दीजिए कि {d1} को और क्या-क्या लाना है।",
              "Kripya {phone} par bata dijiye ki {d1} ko aur kya-kya laana hai.",
              "Please tell me on {phone} what else needs to be brought on {d1}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A flat whose possession keeps slipping
# --------------------------------------------------------------------------

def b_possession(rng):
    name, g, _ = S.gendered(rng)
    total_lakh = rng.randrange(28, 90)
    paid_pct = rng.choice([70, 80, 90])
    d1, d2 = S.two_dates(rng, 20, 60)
    return dict(
        name=name, builder=S.pick(rng, E.COMPANY), apt=S.pick(rng, E.APARTMENT),
        city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        total=num(total_lakh * 100000),
        paid=num(total_lakh * 100000 * paid_pct // 100),
        emi=num(rng.randrange(18, 60) * 1000),
        rent=num(rng.randrange(8, 25) * 1000),
        flat=S.numeric_code(rng, 3), d1=d1, d2=d2,
        months=small(rng.randrange(5, 25)), phone=S.phone(rng),
        bank=S.pick(rng, E.BANK), days=small(rng.choice([7, 10, 15])), **g)


sc_possession = Scenario(
    "flat_possession", "A flat whose possession keeps slipping",
    ["property", "amounts", "dates", "negation", "condition", "self-correction"],
    b_possession,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {apt} में मेरा फ़्लैट {flat} है।",
              "{greet}, main {name} {g_bol}, {apt} mein mera flat {flat} hai.",
              "{greet}, this is {name}; my flat {flat} is in {apt}."),
            V("{greet}, {name} {g_bol} {city} से, {builder} से पज़ेशन के बारे में बात करनी है।",
              "{greet}, {name} {g_bol} {city} se, {builder} se possession ke baare mein baat karni hai.",
              "{greet}, this is {name} from {city}; I need to talk to {builder} about possession."),
        ),
        L(
            V("फ़्लैट की क़ीमत {total} है, और मैं {paid} दे {g_chuka} हूँ।",
              "Flat ki keemat {total} hai, aur main {paid} de {g_chuka} hoon.",
              "The flat costs {total}, and I have already paid {paid}."),
            V("{paid} जा चुके हैं, सॉरी, {paid} ही दिए हैं अब तक, कुल {total} में से।",
              "{paid} ja chuke hain, sorry, {paid} hi diye hain ab tak, kul {total} mein se.",
              "{paid} has gone — sorry, I have paid {paid} so far, out of a total of {total}."),
        ),
        L(
            V("एग्रीमेंट में पज़ेशन {d1} को देना लिखा था।",
              "Agreement mein possession {d1} ko dena likha tha.",
              "The agreement said possession was to be given on {d1}."),
            V("{d1} की तारीख़ थी, और अब {d2} बताई जा रही है।",
              "{d1} ki taareekh thi, aur ab {d2} bataayi ja rahi hai.",
              "The date was {d1}, and now {d2} is being given."),
        ),
        L(
            V("{months} महीने से यही सुन रहे हैं कि बस दो महीने और लगेंगे।",
              "{months} mahine se yahi sun rahe hain ki bas do mahine aur lagenge.",
              "For {months} months we have been hearing that just two more months are needed."),
            V("न लिफ़्ट लगी, न पानी का कनेक्शन हुआ, और {d2} की पज़ेशन की बात हो रही है।",
              "Na lift lagi, na paani ka connection hua, aur {d2} ki possession ki baat ho rahi hai.",
              "The lift is not installed and the water connection is not done, and yet possession on {d2} is being talked about."),
        ),
        L(
            V("मैं {bank} की ईएमआई {emi} भी भर {g_raha} हूँ और {rent} किराया भी दे {g_raha} हूँ।",
              "Main {bank} ki EMI {emi} bhi bhar {g_raha} hoon aur {rent} kiraaya bhi de {g_raha} hoon.",
              "I am paying an EMI of {emi} to {bank} and {rent} in rent as well."),
            V("हर महीने {emi} और {rent} दोनों देना अब मुश्किल हो गया है।",
              "Har mahine {emi} aur {rent} dono dena ab mushkil ho gaya hai.",
              "Paying both {emi} and {rent} every month has now become difficult."),
        ),
        OPT(
            V("मैंने कोई किश्त देर से नहीं दी, {paid} डिमांड लेटर पर तुरंत चला गया।",
              "Maine koi kisht der se nahin di, {paid} demand letter par turant chala gaya.",
              "I have not paid any instalment late; the {paid} went the moment each demand letter came."),
            V("न मैंने फ़्लैट {flat} में कोई बदलाव माँगा, न कोई एक्स्ट्रा काम।",
              "Na maine flat {flat} mein koi badlaav maanga, na koi extra kaam.",
              "I did not ask for any change in flat {flat}, nor for any extra work."),
        ),
        OPT(
            V("एग्रीमेंट में {d1} के बाद की देरी पर मुआवज़े की बात भी लिखी है, वो भी देखिए।",
              "Agreement mein {d1} ke baad ki deri par muaavze ki baat bhi likhi hai, wo bhi dekhiye.",
              "The agreement also mentions compensation for delay beyond {d1}; please look at that too."),
            V("{apt} के बाक़ी ख़रीदार भी यही पूछ रहे हैं, हम सब परेशान हैं।",
              "{apt} ke baaki khareedaar bhi yahi pooch rahe hain, hum sab pareshaan hain.",
              "The other buyers in {apt} are asking the same thing; we are all troubled."),
        ),
        OPT(
            V("मुझे {d2} की लिखित तारीख़ चाहिए, मौखिक आश्वासन नहीं।",
              "Mujhe {d2} ki likhit taareekh chaahiye, maukhik aashwaasan nahin.",
              "I want the date of {d2} in writing, not a verbal assurance."),
            V("फ़्लैट {flat} का बाक़ी पैसा पज़ेशन के दिन ही {g_dunga}, पहले नहीं।",
              "Flat {flat} ka baaki paisa possession ke din hi {g_dunga}, pehle nahin.",
              "I will pay the rest for flat {flat} only on the day of possession, not before."),
        ),
        L(
            V("अगर {days} दिन में लिखित जवाब नहीं आया, तो मैं रेरा में शिकायत {g_karunga}।",
              "Agar {days} din mein likhit jawaab nahin aaya, to main RERA mein shikaayat {g_karunga}.",
              "If no written reply comes within {days} days, I will complain to RERA."),
            V("{days} दिन में तारीख़ साफ़ कीजिए और {phone} पर बता दीजिए।",
              "{days} din mein taareekh saaf kijiye aur {phone} par bata dijiye.",
              "Please make the date clear within {days} days and tell me on {phone}."),
        ),
    ],
)


SCENARIOS = [sc_plot, sc_deposit, sc_society, sc_repair, sc_registry,
             sc_possession]


# Openers that do not begin with a greeting.
sc_plot.lines[0].variants += [
    V("{locality} वाले प्लॉट पर मालिक {settled} में मान गए हैं, यही बताना था।",
      "{locality} waale plot par maalik {settled} mein maan gaye hain, yahi bataana tha.",
      "The owner has agreed to {settled} for the plot in {locality}; that is what I wanted to tell you."),
    V("प्रॉपर्टी डीलर {name} {g_bol}, {yards} गज के उस प्लॉट के बारे में।",
      "Property dealer {name} {g_bol}, {yards} gaj ke us plot ke baare mein.",
      "This is {name}, the property dealer, about that plot of {yards} square yards."),
]

sc_deposit.lines[0].variants += [
    V("फ़्लैट {flat} ख़ाली किए {years} हफ़्ते हो गए, और सिक्योरिटी नहीं लौटी।",
      "Flat {flat} khaali kiye {years} hafte ho gaye, aur security nahin lauti.",
      "It is {years} weeks since I vacated flat {flat}, and the security deposit has not come back."),
    V("{name} {g_bol}, {deposit} की सिक्योरिटी को लेकर बात करनी थी।",
      "{name} {g_bol}, {deposit} ki security ko lekar baat karni thi.",
      "This is {name}; I wanted to talk about the security deposit of {deposit}."),
]

sc_society.lines[0].variants += [
    V("फ़्लैट {flat} का मेंटेनेंस {old} से {new} कर दिया गया है, बिना कुछ बताए।",
      "Flat {flat} ka maintenance {old} se {new} kar diya gaya hai, bina kuch bataaye.",
      "The maintenance for flat {flat} has been raised from {old} to {new}, with no explanation."),
    V("{name} {g_bol}, {apt} के हिसाब-किताब पर कुछ पूछना था।",
      "{name} {g_bol}, {apt} ke hisaab-kitaab par kuch poochna tha.",
      "This is {name}; I wanted to ask something about the accounts of {apt}."),
]

sc_repair.lines[0].variants += [
    V("{d1} को {quoted} में तय हुआ काम {weeks} हफ़्ते से रुका पड़ा है।",
      "{d1} ko {quoted} mein tay hua kaam {weeks} hafte se ruka pada hai.",
      "The work agreed at {quoted} on {d1} has been standing still for {weeks} weeks."),
    V("{name} {g_bol} {locality} से, {contractor} जी से काम को लेकर बात करनी है।",
      "{name} {g_bol} {locality} se, {contractor} ji se kaam ko lekar baat karni hai.",
      "This is {name} from {locality}; I need to talk to {contractor} about the work."),
]

sc_registry.lines[0].variants += [
    V("ख़सरा {khasra} की रजिस्ट्री {d1} को करवानी है, स्लॉट का पूछना था।",
      "Khasra {khasra} ki registry {d1} ko karvaani hai, slot ka poochna tha.",
      "The registry for khasra {khasra} is to be done on {d1}; I wanted to ask about a slot."),
    V("{name} {g_bol}, {value} में एक प्लॉट का सौदा हुआ है।",
      "{name} {g_bol}, {value} mein ek plot ka sauda hua hai.",
      "This is {name}; a plot has been agreed at {value}."),
]

sc_possession.lines[0].variants += [
    V("फ़्लैट {flat} का पज़ेशन {d1} को मिलना था, और {months} महीने निकल गए।",
      "Flat {flat} ka possession {d1} ko milna tha, aur {months} mahine nikal gaye.",
      "Possession of flat {flat} was due on {d1}, and {months} months have gone by."),
    V("{name} {g_bol}, {builder} को {paid} दे {g_chuka} हूँ, चाबी अब तक नहीं मिली।",
      "{name} {g_bol}, {builder} ko {paid} de {g_chuka} hoon, chaabi ab tak nahin mili.",
      "This is {name}; I have paid {builder} {paid} and still have no keys."),
]
