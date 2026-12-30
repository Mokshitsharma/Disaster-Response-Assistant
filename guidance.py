"""Built-in safety steps in English and Hindi. They work without the internet and without an API key."""

from __future__ import annotations

import re

CONTACTS = [
    ("🇮🇳 India", "112 (NDMA 1078, ambulance 108, fire 101)"), ("🇺🇸 USA", "911"), ("🇪🇺 Europe", "112"),
    ("🇬🇧 UK", "999"), ("🇦🇺 Australia", "000"), ("🇨🇦 Canada", "911"),
]
LANGUAGES = {"English": "en", "हिन्दी": "hi"}

# name: (words that ask for it, English title and steps, Hindi title and steps)
PROTOCOLS: dict[str, tuple[str, list[str], list[str]]] = {
    "earthquake": (
        r"earthquakes?|quakes?|tremors?|seismic|bhukamp|भूकंप|भूकम्प",
        ["Earthquake", "Drop to your hands and knees, cover your head and neck under a strong table, and hold on until the shaking stops.",
         "Stay inside and away from windows. If you are outside, move to open ground away from buildings and wires.",
         "Do not use the lift. Expect aftershocks.", "After it stops, check for injuries, gas leaks and fire. Leave a damaged building and do not go back in.",
         "On the coast, move to high ground after a long or strong earthquake. Do not wait for a tsunami warning."],
        ["भूकंप", "झुकें, मज़बूत मेज़ के नीचे सिर और गर्दन ढकें, और झटके रुकने तक पकड़े रहें।",
         "अंदर हैं तो अंदर रहें और खिड़कियों से दूर रहें। बाहर हैं तो इमारतों और बिजली के तारों से दूर खुली जगह में जाएँ।",
         "लिफ़्ट का उपयोग न करें। और झटके आ सकते हैं।", "झटके रुकने पर चोट, गैस रिसाव और आग देखें। क्षतिग्रस्त इमारत से निकलें और वापस न जाएँ।",
         "समुद्र तट पर हों तो तेज़ या लंबे भूकंप के बाद तुरंत ऊँची जगह जाएँ। सुनामी की चेतावनी का इंतज़ार न करें।"]),
    "tsunami": (
        r"tsunamis?|सुनामी",
        ["Tsunami", "Move to high ground or far inland at once, on foot if you can.", "Signs: a strong or long earthquake, the sea pulling back, a loud roar.",
         "Stay there. More waves come for hours, and the first is often not the biggest.", "Return only when officials say it is safe."],
        ["सुनामी", "तुरंत ऊँची जगह या तट से दूर जाएँ, हो सके तो पैदल।", "संकेत: तेज़ या लंबा भूकंप, समुद्र का पीछे हटना, तेज़ गर्जना।",
         "वहीं रहें। लहरें कई घंटों तक आती हैं और पहली लहर अक्सर सबसे बड़ी नहीं होती।", "अधिकारियों के कहने पर ही लौटें।"]),
    "cyclone": (
        r"cyclones?|hurricanes?|typhoons?|storms?|toofan|चक्रवात|तूफ़ान|तूफान",
        ["Cyclone or hurricane", "Leave early if you are told to, and always if you live close to the coast or in a weak house.",
         "Before it comes: tie down or bring in loose things, charge phones, store water.", "During it: stay in a strong inner room, away from windows.",
         "If the wind stops suddenly, stay inside. The calm centre passes and the wind returns.", "Afterwards, keep away from fallen wires and flood water."],
        ["चक्रवात", "कहा जाए तो जल्दी निकलें। तट के पास या कमज़ोर घर में रहते हैं तो ज़रूर निकलें।",
         "आने से पहले: खुली चीज़ें बाँधें या अंदर रखें, फ़ोन चार्ज करें, पानी जमा करें।", "तूफ़ान के समय: मज़बूत अंदरूनी कमरे में, खिड़कियों से दूर रहें।",
         "हवा अचानक रुक जाए तो अंदर ही रहें। शांत केंद्र गुज़रता है और हवा फिर लौटती है।", "बाद में गिरे हुए तारों और बाढ़ के पानी से दूर रहें।"]),
    "tornado": (
        r"tornado(?:es|s)?|twisters?|बवंडर",
        ["Tornado", "Go to a basement, or a small inner room on the lowest floor.", "Stay away from windows. Cover your head and neck.",
         "Leave cars and mobile homes for a strong building.", "If you are caught outside, lie flat in a low place and cover your head."],
        ["बवंडर", "तहख़ाने में या सबसे निचली मंज़िल के छोटे अंदरूनी कमरे में जाएँ।", "खिड़कियों से दूर रहें। सिर और गर्दन ढकें।",
         "गाड़ी या अस्थायी घर छोड़कर मज़बूत इमारत में जाएँ।", "बाहर फँस जाएँ तो नीची जगह पर सीधे लेट जाएँ और सिर ढकें।"]),
    "flood": (
        r"floods?|flooding|flooded|baadh|बाढ़",
        ["Flood", "Move to higher ground now. Do not wait for the water to reach you.", "Never walk or drive through flood water: 15 cm can knock you down and 30 cm can carry a car away.",
         "Switch off electricity and gas if it is safe to do so. Do not touch electrical things when you are wet.", "Drink only boiled or bottled water.",
         "Go home only when officials say it is safe."],
        ["बाढ़", "तुरंत ऊँची जगह जाएँ। पानी के पास आने का इंतज़ार न करें।", "बाढ़ के पानी में न चलें, न गाड़ी चलाएँ: 15 सेमी पानी आपको गिरा सकता है और 30 सेमी गाड़ी बहा सकता है।",
         "सुरक्षित हो तो बिजली और गैस बंद करें। गीले हों तो बिजली की चीज़ें न छुएँ।", "केवल उबला हुआ या बोतल का पानी पिएँ।", "अधिकारियों के कहने पर ही घर लौटें।"]),
    "wildfire": (
        r"wildfires?|bushfires?|fires?|smoke|aag|आग",
        ["Fire", "Leave at once if you are told to, or if you feel in danger. Call the fire service.", "In a building: use the stairs, not the lift. Stay low under the smoke.",
         "Feel a door before you open it. If it is hot, use another way.", "If you cannot leave, close the doors, seal the gaps with wet cloth and signal from a window.",
         "Clothes on fire: stop, drop and roll."],
        ["आग", "कहा जाए या ख़तरा लगे तो तुरंत निकलें। फ़ायर ब्रिगेड को फ़ोन करें।", "इमारत में: सीढ़ियाँ लें, लिफ़्ट नहीं। धुएँ के नीचे झुककर चलें।",
         "दरवाज़ा खोलने से पहले छूकर देखें। गरम हो तो दूसरा रास्ता लें।", "निकल न सकें तो दरवाज़े बंद करें, दरारें गीले कपड़े से भरें और खिड़की से इशारा करें।",
         "कपड़ों में आग लगे तो रुकें, ज़मीन पर लेटें और लुढ़कें।"]),
    "heatwave": (
        r"heat ?waves?|heat ?stroke|extreme heat|loo|लू|गर्मी",
        ["Heatwave", "Drink water often, even when you are not thirsty. Stay in the shade from 12 to 4.", "Wear loose, light cotton. Never leave children or animals in a parked car.",
         "Heatstroke signs: very hot skin, confusion, fainting. Call for an ambulance.", "Until help comes, move the person to a cool place and cool them with water. Give no drink to someone who is not fully awake."],
        ["लू", "बार-बार पानी पिएँ, प्यास न लगे तब भी। दोपहर 12 से 4 बजे तक छाया में रहें।", "ढीले, हल्के सूती कपड़े पहनें। बच्चों या जानवरों को खड़ी गाड़ी में न छोड़ें।",
         "लू लगने के लक्षण: बहुत गरम त्वचा, भ्रम, बेहोशी। एम्बुलेंस बुलाएँ।", "मदद आने तक व्यक्ति को ठंडी जगह ले जाएँ और पानी से ठंडा करें। जो पूरी तरह होश में न हो उसे कुछ न पिलाएँ।"]),
    "kit": (
        r"kits?|supplies|preparedness|prepared|emergency bag|किट|सामान",
        ["Emergency kit", "Water: 4 litres for each person for each day, for 3 days.", "Food that does not need cooking, and medicines for 7 days.",
         "Torch, batteries, radio, power bank, whistle, first-aid kit.", "Copies of IDs and insurance in a waterproof bag, and some cash.", "Things for babies, older people and pets."],
        ["आपातकालीन किट", "पानी: हर व्यक्ति के लिए रोज़ 4 लीटर, 3 दिन के लिए।", "बिना पकाए खाने वाला भोजन और 7 दिन की दवाएँ।",
         "टॉर्च, बैटरी, रेडियो, पावर बैंक, सीटी, प्राथमिक उपचार किट।", "पहचान पत्र और बीमे की प्रतियाँ वॉटरप्रूफ़ थैली में, और कुछ नक़द।", "शिशु, बुज़ुर्ग और पालतू जानवरों की ज़रूरत की चीज़ें।"]),
    "evacuation": (
        r"evacuat\w*|escape plan|leave home|निकासी",
        ["Evacuation plan", "Know two ways out of your area, and pick a meeting point outside it.", "Choose one contact in another city whom everybody calls.",
         "When told to leave, leave early. Take your kit, medicines, IDs, phone and charger.", "Use official routes only. Never drive through water.", "Help neighbours who are old, ill or alone."],
        ["निकासी योजना", "अपने इलाक़े से निकलने के दो रास्ते जानें और बाहर मिलने की जगह तय करें।", "दूसरे शहर में एक व्यक्ति चुनें जिसे सब फ़ोन करें।",
         "कहा जाए तो जल्दी निकलें। किट, दवाएँ, पहचान पत्र, फ़ोन और चार्जर लें।", "केवल सरकारी रास्तों से जाएँ। पानी में गाड़ी न चलाएँ।", "बुज़ुर्ग, बीमार या अकेले पड़ोसियों की मदद करें।"]),
}


def find(message: str) -> list[str]:
    """The protocols that a message asks about."""
    # \b does not work after Hindi vowel signs, so those words are matched without it
    return [name for name, (words, *_) in PROTOCOLS.items() if re.search(rf"(?<![a-z])(?:{words})(?![a-z])", message.lower())]


def steps(name: str, language: str = "en") -> str:
    title, *lines = PROTOCOLS[name][2 if language == "hi" else 1]
    help_line = "तुरंत ख़तरा हो तो 112 पर फ़ोन करें।" if language == "hi" else "In immediate danger, call your emergency number (India and Europe 112, USA 911, UK 999)."
    return f"**{title}**\n\n" + "\n".join(f"{i}. {line}" for i, line in enumerate(lines, 1)) + f"\n\n{help_line}"
