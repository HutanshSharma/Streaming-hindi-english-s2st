# Money, fourth set: ATM disputes, cheque clearing, demat, recurring deposits.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_atm2(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    amt = rng.choice([5000, 10000, 15000, 20000])
    return dict(
        name=name, bank=S.pick(rng, E.BANK), other=S.pick(rng, E.BANK),
        locality=S.pick(rng, E.LOCALITY), city=S.pick(rng, E.CITY),
        amount=rupees(amt), wrong=rupees(amt - rng.choice([1000, 2000, 5000])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        ref=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 15, 30]), "raat"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_atm2 = Scenario(
    "atm_short",
    "An ATM that gave less cash than it debited",
    ["amounts", "organisations", "times", "digits", "negation", "self-correction"],
    b_atm2,
    [
        L(
            V("{greet}, {name} {g_bol}, एटीएम से पूरे पैसे नहीं निकले।",
              "{greet}, {name} {g_bol}, ATM se poore paise nahin nikle.",
              "{greet}, this is {name}; the ATM did not give the full amount."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को {time} पर {amount} निकाले थे।",
              "{d1} ko {time} par {amount} nikaale the.",
              "At {time} on {d1} I withdrew {amount}."),
            V("{name} {g_bol}, मशीन से कम नोट निकले, कटा पूरा।",
              "{name} {g_bol}, machine se kam note nikle, kata poora.",
              "This is {name}; fewer notes came out and the full amount was debited."),
        ),
        L(
            V("खाता संख्या {acct} है और संदर्भ {ref} मिला था।",
              "Khaata sankhya {acct} hai aur sandarbh {ref} mila tha.",
              "The account number is {acct} and the reference was {ref}."),
            V("{other} के एटीएम से निकाले थे, {locality} वाले से।",
              "{other} ke ATM se nikaale the, {locality} waale se.",
              "I withdrew from {other}'s ATM, the one in {locality}."),
        ),
        L(
            V("पर्ची भी निकली थी, उस पर {amount} लिखा है।",
              "Parchi bhi nikli thi, us par {amount} likha hai.",
              "A slip came out too, and it says {amount}."),
            V("{wrong} मिले, नहीं, सॉरी, उससे भी कम मिले थे।",
              "{wrong} mile, nahin, sorry, usse bhi kam mile the.",
              "{wrong} came — no, sorry, even less than that."),
        ),
        OPT(
            V("वहीं खड़े होकर {bank} के नंबर पर फ़ोन किया था।",
              "Wahin khade hokar {bank} ke number par phone kiya tha.",
              "I rang {bank}'s number standing right there."),
            V("उन्होंने शिकायत दर्ज करने को कहा था।",
              "Unhone shikaayat darj karne ko kaha tha.",
              "They told me to register a complaint."),
        ),
        L(
            V("न मैंने दोबारा निकाले, न कार्ड किसी को दिया।",
              "Na maine dobaara nikaale, na card kisi ko diya.",
              "I did not withdraw again, nor give the card to anybody."),
            V("{acct} पर उस दिन कोई और लेन-देन नहीं हुआ।",
              "{acct} par us din koi aur len-den nahin hua.",
              "There was no other transaction on {acct} that day."),
        ),
        OPT(
            V("मशीन में कैमरा लगा है, रिकॉर्डिंग देख लीजिए।",
              "Machine mein camera laga hai, recording dekh lijiye.",
              "There is a camera on the machine; please look at the recording."),
            V("{time} का समय साफ़ दिख जाएगा।",
              "{time} ka samay saaf dikh jaayega.",
              "The time of {time} will show clearly."),
        ),
        OPT(
            V("{days} दिन में अपने आप लौट जाते हैं, ऐसा सुना था।",
              "{days} din mein apne aap laut jaate hain, aisa suna tha.",
              "I had heard it comes back on its own within {days} days."),
            V("पर अब तक कुछ नहीं लौटा।",
              "Par ab tak kuch nahin lauta.",
              "But nothing has come back so far."),
        ),
        OPT(
            V("{amount} महीने के ख़र्च के लिए निकाले थे।",
              "{amount} maheene ke kharch ke liye nikaale the.",
              "I had withdrawn {amount} for the month's expenses."),
            V("अब दोबारा निकालना पड़ा, खाता ख़ाली हो गया।",
              "Ab dobaara nikaalna pada, khaata khaali ho gaya.",
              "Now I had to withdraw again, and the account is empty."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं लौटा, तो मैं लोकपाल जा {g_jaunga}।",
              "Agar {days} din mein paisa nahin lauta, to main lokpaal ja {g_jaunga}.",
              "If the money does not come back within {days} days, I will go to the ombudsman."),
            V("अगर {ref} पर जाँच हो जाए, तो सब साफ़ हो जाएगा।",
              "Agar {ref} par jaanch ho jaaye, to sab saaf ho jaayega.",
              "If {ref} is looked into, everything will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened with {ref}."),
            V("पैसा लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa lautte hi {phone} par khabar kar dijiye.",
              "As soon as the money returns, let me know on {phone}."),
        ),
    ])


def b_cheque_clear(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        amount=rupees(rng.choice([35000, 62000, 95000, 140000])),
        fine=rupees(rng.choice([300, 590, 850])),
        cheque=S.numeric_code(rng, 6, [6], style=st),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([3, 5, 7])),
        weeks=small(rng.randrange(2, 6)), **g)


sc_cheque_clear = Scenario(
    "cheque_clearing", "A deposited cheque still not cleared after weeks",
    ["amounts", "organisations", "digits", "dates", "negation", "condition"],
    b_cheque_clear,
    [
        L(
            V("{greet}, {name} {g_bol}, जमा किया चेक अब तक नहीं लगा।",
              "{greet}, {name} {g_bol}, jama kiya cheque ab tak nahin laga.",
              "{greet}, this is {name}; a deposited cheque has still not cleared."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} mera hai.",
              "{greet}, this is {name} from {city}; account {acct} is mine."),
            V("{d1} को चेक {cheque} जमा किया था।",
              "{d1} ko cheque {cheque} jama kiya tha.",
              "I deposited cheque {cheque} on {d1}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, पैसा नहीं आया।",
              "{name} {g_bol}, {weeks} hafte ho gaye, paisa nahin aaya.",
              "This is {name}; {weeks} weeks have passed and the money has not come."),
        ),
        L(
            V("खाता संख्या {acct} है और चेक {cheque} का है।",
              "Khaata sankhya {acct} hai aur cheque {cheque} ka hai.",
              "The account number is {acct} and the cheque is {cheque}."),
            V("रक़म {amount} की है, {company} ने दिया था।",
              "Rakam {amount} ki hai, {company} ne diya tha.",
              "The amount is {amount}, given by {company}."),
        ),
        L(
            V("जमा करने की रसीद भी मेरे पास है।",
              "Jama karne ki raseed bhi mere paas hai.",
              "I have the deposit receipt as well."),
            V("ऊपर से {fine} का शुल्क भी काट लिया गया।",
              "Oopar se {fine} ka shulk bhi kaat liya gaya.",
              "On top of that a charge of {fine} was deducted."),
        ),
        OPT(
            V("{company} कहता है कि उनके खाते से पैसा कट चुका है।",
              "{company} kehta hai ki unke khaate se paisa kat chuka hai.",
              "{company} says the money has left their account."),
            V("फिर मेरे खाते में क्यों नहीं आया?",
              "Phir mere khaate mein kyon nahin aaya?",
              "Then why has it not come into mine?"),
        ),
        L(
            V("चेक पर न कोई काट-छाँट है, न तारीख़ पुरानी है।",
              "Cheque par na koi kaat-chhaant hai, na taareekh puraani hai.",
              "There is no alteration on the cheque, and the date is not stale."),
            V("न मैंने दोबारा जमा किया, न कहीं और लगाया।",
              "Na maine dobaara jama kiya, na kahin aur lagaaya.",
              "I did not deposit it twice, nor present it anywhere else."),
        ),
        OPT(
            V("{bank} की शाखा में दो बार जा {g_chuka} हूँ।",
              "{bank} ki shaakha mein do baar ja {g_chuka} hoon.",
              "I have been to the {bank} branch twice."),
            V("हर बार कहा जाता है कि समाशोधन में है।",
              "Har baar kaha jaata hai ki samaashodhan mein hai.",
              "Every time I am told it is in clearing."),
        ),
        OPT(
            V("{amount} से ही अगला भुगतान करना था।",
              "{amount} se hi agla bhugtaan karna tha.",
              "The next payment was to be made from {amount}."),
            V("{d2} तक न आया, तो मेरा अपना चेक बाउंस हो जाएगा।",
              "{d2} tak na aaya, to mera apna cheque bounce ho jaayega.",
              "If it does not come by {d2}, my own cheque will bounce."),
        ),
        OPT(
            V("अगर चेक कहीं खो गया है, तो साफ़ बता दीजिए।",
              "Agar cheque kahin kho gaya hai, to saaf bata dijiye.",
              "If the cheque has been lost somewhere, say so plainly."),
            V("मैं {company} से दूसरा ले आ {g_jaunga}।",
              "Main {company} se doosra le aa {g_jaunga}.",
              "I will get another one from {company}."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो मुझे शिकायत करनी पड़ेगी।",
              "Agar {days} din mein paisa nahin aaya, to mujhe shikaayat karni padegi.",
              "If the money does not come within {days} days, I will have to complain."),
            V("अगर {fine} भी वापस हो जाए, तो कोई शिकायत नहीं रहेगी।",
              "Agar {fine} bhi waapas ho jaaye, to koi shikaayat nahin rahegi.",
              "If {fine} is also refunded, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {cheque} कहाँ अटका है।",
              "Kripya {phone} par bata dijiye ki {cheque} kahaan atka hai.",
              "Please tell me on {phone} where {cheque} is held up."),
            V("पैसा आते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa aate hi {phone} par khabar kar dijiye.",
              "As soon as the money comes, let me know on {phone}."),
        ),
    ])


def b_demat(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        charge=rupees(rng.choice([600, 950, 1400])),
        value=S.lakh_amount(rng, 1, 8)[0],
        acct=S.numeric_code(rng, 12, [4, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(4, 30)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_demat = Scenario(
    "demat_charges", "Annual charges on a dormant share account",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_demat,
    [
        L(
            V("{greet}, {name} {g_bol}, डीमैट खाते का शुल्क पूछना है।",
              "{greet}, {name} {g_bol}, demat khaate ka shulk poochhna hai.",
              "{greet}, this is {name}; I want to ask about demat account charges."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} hai.",
              "{greet}, this is {name} from {city}; the account is {acct}."),
            V("{d1} को {charge} का शुल्क कट गया।",
              "{d1} ko {charge} ka shulk kat gaya.",
              "On {d1} a charge of {charge} was deducted."),
            V("{name} {g_bol}, खाते में {months} महीने से कोई लेन-देन नहीं हुआ।",
              "{name} {g_bol}, khaate mein {months} mahine se koi len-den nahin hua.",
              "This is {name}; there has been no transaction for {months} months."),
        ),
        L(
            V("खाता संख्या {acct} है और {bank} के साथ जुड़ा है।",
              "Khaata sankhya {acct} hai aur {bank} ke saath juda hai.",
              "The account number is {acct} and it is linked with {bank}."),
            V("उसमें क़रीब {value} के शेयर पड़े हैं।",
              "Usmein kareeb {value} ke share pade hain.",
              "There are shares worth about {value} lying in it."),
        ),
        L(
            V("हर साल {charge} कटता है, पर कोई सेवा नहीं ली।",
              "Har saal {charge} katta hai, par koi seva nahin li.",
              "{charge} is deducted every year, and I have used no service."),
            V("खाता बंद करवाना हो, तो उसका तरीक़ा भी बता दीजिए।",
              "Khaata band karvaana ho, to uska tareeka bhi bata dijiye.",
              "If the account is to be closed, do tell me how."),
        ),
        OPT(
            V("शेयर बेचने का मन नहीं है, बस रखे रहने देना है।",
              "Share bechne ka man nahin hai, bas rakhe rehne dena hai.",
              "I do not want to sell the shares, only to let them lie."),
            V("क्या कोई ऐसा खाता है जिसमें शुल्क न लगे?",
              "Kya koi aisa khaata hai jismein shulk na lage?",
              "Is there an account on which no charge applies?"),
        ),
        L(
            V("{acct} पर न कोई बकाया है, न कोई रोक लगी है।",
              "{acct} par na koi bakaaya hai, na koi rok lagi hai.",
              "There is nothing outstanding on {acct}, and no hold placed."),
            V("न मैंने कभी शिकायत की, न कोई सेवा माँगी।",
              "Na maine kabhi shikaayat ki, na koi seva maangi.",
              "I have never complained, nor asked for any service."),
        ),
        OPT(
            V("{months} महीने में एक बार भी ऐप नहीं खोला।",
              "{months} mahine mein ek baar bhi app nahin khola.",
              "I have not opened the app once in {months} months."),
            V("फिर भी हर साल शुल्क कटता जा रहा है।",
              "Phir bhi har saal shulk katta ja raha hai.",
              "And still the charge keeps being deducted every year."),
        ),
        OPT(
            V("अगर शेयर दूसरे खाते में ले जाने हों, तो क्या लगेगा?",
              "Agar share doosre khaate mein le jaane hon, to kya lagega?",
              "If the shares have to be moved to another account, what will it cost?"),
            V("वह ख़र्च भी {phone} पर बता दीजिए।",
              "Wah kharch bhi {phone} par bata dijiye.",
              "Do tell me that cost on {phone} as well."),
        ),
        OPT(
            V("{value} के शेयर हैं, उन्हें सुरक्षित रखना ज़रूरी है।",
              "{value} ke share hain, unhen surakshit rakhna zaroori hai.",
              "The shares are worth {value}, and keeping them safe matters."),
            V("जल्दबाज़ी में कुछ नहीं करना चाहता।",
              "Jaldbaazi mein kuch nahin karna chaahta.",
              "I do not want to do anything in haste."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं मिला, तो मैं खाता बंद करवा {g_dunga}।",
              "Agar {days} din mein jawaab nahin mila, to main khaata band karva {g_dunga}.",
              "If no answer comes within {days} days, I will close the account."),
            V("अगर {charge} माफ़ हो जाए, तो मैं {d2} तक सोच {g_lunga}।",
              "Agar {charge} maaf ho jaaye, to main {d2} tak soch {g_lunga}.",
              "If {charge} is waived, I will think it over by {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर क्या विकल्प हैं।",
              "Kripya {phone} par bata dijiye ki {acct} par kya vikalp hain.",
              "Please tell me on {phone} what options there are on {acct}."),
            V("ब्योरा भेज दीजिए तो मैं देख {g_lunga}।",
              "Byora bhej dijiye to main dekh {g_lunga}.",
              "Send me the details and I will look at them."),
        ),
    ])


def b_rd2(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_F),
        instal=rupees(rng.choice([1000, 2000, 3000, 5000])),
        maturity=S.lakh_amount(rng, 1, 5)[0],
        fine=rupees(rng.choice([50, 100, 180])),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(12, 50)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_rd2 = Scenario(
    "recurring_deposit", "A recurring deposit maturing with a penalty on it",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_rd2,
    [
        L(
            V("{greet}, {name} {g_bol}, आवर्ती जमा की परिपक्वता पूछनी है।",
              "{greet}, {name} {g_bol}, aavarti jama ki paripakvata poochhni hai.",
              "{greet}, this is {name}; I want to ask about a recurring deposit maturing."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {acct} है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {acct} hai.",
              "{greet}, this is {name} from {city}; the account is {acct}."),
            V("{d1} को खाता पूरा हो रहा है, {months} महीने हो चुके।",
              "{d1} ko khaata poora ho raha hai, {months} mahine ho chuke.",
              "The account matures on {d1}; {months} months are complete."),
            V("{name} {g_bol}, उस पर {fine} जुर्माना दिख रहा है।",
              "{name} {g_bol}, us par {fine} jurmaana dikh raha hai.",
              "This is {name}; a penalty of {fine} is showing on it."),
        ),
        L(
            V("खाता संख्या {acct} है और हर किस्त {instal} की है।",
              "Khaata sankhya {acct} hai aur har kist {instal} ki hai.",
              "The account number is {acct} and each instalment is {instal}."),
            V("परिपक्वता पर क़रीब {maturity} मिलने चाहिए।",
              "Paripakvata par kareeb {maturity} milne chaahiye.",
              "On maturity about {maturity} should come."),
        ),
        L(
            V("{months} महीने में एक भी किस्त नहीं छोड़ी।",
              "{months} mahine mein ek bhi kist nahin chhodi.",
              "In {months} months not one instalment was missed."),
            V("फिर {fine} किस बात का लगा, यह समझ नहीं आया।",
              "Phir {fine} kis baat ka laga, yah samajh nahin aaya.",
              "So what the {fine} is for, I do not understand."),
        ),
        OPT(
            V("मेरी {relation} की शादी के लिए यही पैसा जोड़ा था।",
              "Meri {relation} ki shaadi ke liye yahi paisa joda tha.",
              "This money was saved for my {relation}'s wedding."),
            V("{d2} को ख़र्च शुरू हो जाएगा।",
              "{d2} ko kharch shuru ho jaayega.",
              "The spending starts on {d2}."),
        ),
        L(
            V("{acct} पर न कोई ऋण है, न कोई रोक लगी है।",
              "{acct} par na koi rin hai, na koi rok lagi hai.",
              "There is no loan on {acct}, and no hold placed."),
            V("हर किस्त बैंक से अपने आप कटती रही है।",
              "Har kist bank se apne aap katti rahi hai.",
              "Every instalment has been auto-debited by the bank."),
        ),
        OPT(
            V("पासबुक में सारी एंट्री दर्ज हैं, दिखा {g_sakta}।",
              "Passbook mein saari entry darj hain, dikha {g_sakta}.",
              "All the entries are in the passbook, and I can show them."),
            V("एक भी महीना छूटा नहीं दिखेगा।",
              "Ek bhi maheena chhoota nahin dikhega.",
              "Not a single month will show as missed."),
        ),
        OPT(
            V("{bank} की शाखा में भी पूछ {g_chuka} हूँ।",
              "{bank} ki shaakha mein bhi poochh {g_chuka} hoon.",
              "I have asked at the {bank} branch as well."),
            V("वहाँ कहा गया कि सिस्टम में यही दिख रहा है।",
              "Wahaan kaha gaya ki system mein yahi dikh raha hai.",
              "There I was told this is what the system shows."),
        ),
        OPT(
            V("अगर {fine} सच में बनता है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar {fine} sach mein banta hai, to kaagaz par dikha dijiye.",
              "If {fine} is genuinely due, show it on paper."),
            V("दिख जाए तो मैं कुछ नहीं कहूँगा।",
              "Dikh jaaye to main kuch nahin kahoonga.",
              "If it is shown, I will say nothing more."),
        ),
        L(
            V("अगर {days} दिन में हिसाब ठीक नहीं हुआ, तो {maturity} पर असर पड़ेगा।",
              "Agar {days} din mein hisaab theek nahin hua, to {maturity} par asar padega.",
              "If the account is not corrected within {days} days, it will affect {maturity}."),
            V("अगर {fine} हट जाए, तो {d1} को पूरा पैसा मिल जाएगा।",
              "Agar {fine} hat jaaye, to {d1} ko poora paisa mil jaayega.",
              "If {fine} is removed, the full amount will come on {d1}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {acct} पर कितना बनेगा।",
              "Kripya {phone} par bata dijiye ki {acct} par kitna banega.",
              "Please tell me on {phone} what {acct} will come to."),
            V("हिसाब तैयार हो तो {phone} पर भिजवा दीजिए।",
              "Hisaab taiyaar ho to {phone} par bhijva dijiye.",
              "If the figures are ready, send them to {phone}."),
        ),
    ])


SCENARIOS = [sc_atm2, sc_cheque_clear, sc_demat, sc_rd2]
