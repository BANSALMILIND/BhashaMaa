import json

data = {
  "language": "Hindi",
  "script": "Devanagari",
  "categories": {
    "Greetings": [
      {"english": "hello", "hindi": "नमस्ते", "transliteration": "namaste"},
      {"english": "goodbye", "hindi": "अलविदा", "transliteration": "alvida"},
      {"english": "thank you", "hindi": "धन्यवाद", "transliteration": "dhanyavaad"},
      {"english": "sorry", "hindi": "माफ़ करना", "transliteration": "maaf karna"},
      {"english": "good morning", "hindi": "सुप्रभात", "transliteration": "suprabhat"},
      {"english": "good night", "hindi": "शुभ रात्रि", "transliteration": "shubh raatri"},
      {"english": "welcome", "hindi": "स्वागत है", "transliteration": "swaagat hai"},
      {"english": "please", "hindi": "कृपया", "transliteration": "kripaya"},
      {"english": "yes", "hindi": "हाँ", "transliteration": "haan"},
      {"english": "no", "hindi": "नहीं", "transliteration": "nahin"}
    ],
    "Numbers": [
      {"english": "one", "hindi": "एक", "transliteration": "ek"},
      {"english": "two", "hindi": "दो", "transliteration": "do"},
      {"english": "three", "hindi": "तीन", "transliteration": "teen"},
      {"english": "four", "hindi": "चार", "transliteration": "chaar"},
      {"english": "five", "hindi": "पाँच", "transliteration": "paanch"},
      {"english": "six", "hindi": "छह", "transliteration": "chhah"},
      {"english": "seven", "hindi": "सात", "transliteration": "saat"},
      {"english": "eight", "hindi": "आठ", "transliteration": "aath"},
      {"english": "nine", "hindi": "नौ", "transliteration": "nau"},
      {"english": "ten", "hindi": "दस", "transliteration": "das"}
    ],
    "Family": [
      {"english": "mother", "hindi": "माँ", "transliteration": "maa"},
      {"english": "father", "hindi": "पिता", "transliteration": "pita"},
      {"english": "sister", "hindi": "बहन", "transliteration": "bahan"},
      {"english": "brother", "hindi": "भाई", "transliteration": "bhai"},
      {"english": "grandmother", "hindi": "दादी", "transliteration": "daadi"},
      {"english": "grandfather", "hindi": "दादा", "transliteration": "daada"},
      {"english": "son", "hindi": "बेटा", "transliteration": "beta"},
      {"english": "daughter", "hindi": "बेटी", "transliteration": "beti"},
      {"english": "friend", "hindi": "दोस्त", "transliteration": "dost"},
      {"english": "teacher", "hindi": "शिक्षक", "transliteration": "shikshak"}
    ],
    "Objects": [
      {"english": "water", "hindi": "पानी", "transliteration": "paani"},
      {"english": "food", "hindi": "खाना", "transliteration": "khaana"},
      {"english": "book", "hindi": "किताब", "transliteration": "kitaab"},
      {"english": "door", "hindi": "दरवाज़ा", "transliteration": "darvaaza"},
      {"english": "sun", "hindi": "सूरज", "transliteration": "sooraj"},
      {"english": "moon", "hindi": "चाँद", "transliteration": "chaand"},
      {"english": "house", "hindi": "घर", "transliteration": "ghar"},
      {"english": "school", "hindi": "विद्यालय", "transliteration": "vidyaalay"},
      {"english": "road", "hindi": "सड़क", "transliteration": "sadak"},
      {"english": "tree", "hindi": "पेड़", "transliteration": "ped"}
    ],
    "Colors": [
      {"english": "red", "hindi": "लाल", "transliteration": "laal"},
      {"english": "blue", "hindi": "नीला", "transliteration": "neela"},
      {"english": "green", "hindi": "हरा", "transliteration": "hara"},
      {"english": "yellow", "hindi": "पीला", "transliteration": "peela"},
      {"english": "white", "hindi": "सफ़ेद", "transliteration": "safed"},
      {"english": "black", "hindi": "काला", "transliteration": "kaala"},
      {"english": "orange", "hindi": "नारंगी", "transliteration": "naarangi"},
      {"english": "purple", "hindi": "बैंगनी", "transliteration": "baingani"},
      {"english": "pink", "hindi": "गुलाबी", "transliteration": "gulaabi"},
      {"english": "brown", "hindi": "भूरा", "transliteration": "bhoora"}
    ],
    "Food": [
      {"english": "rice", "hindi": "चावल", "transliteration": "chaaval"},
      {"english": "bread", "hindi": "रोटी", "transliteration": "roti"},
      {"english": "milk", "hindi": "दूध", "transliteration": "doodh"},
      {"english": "fruit", "hindi": "फल", "transliteration": "phal"},
      {"english": "vegetable", "hindi": "सब्ज़ी", "transliteration": "sabzi"},
      {"english": "sugar", "hindi": "चीनी", "transliteration": "cheeni"},
      {"english": "salt", "hindi": "नमक", "transliteration": "namak"},
      {"english": "oil", "hindi": "तेल", "transliteration": "tel"},
      {"english": "tea", "hindi": "चाय", "transliteration": "chaay"},
      {"english": "coffee", "hindi": "कॉफ़ी", "transliteration": "coffee"}
    ],
    "Body": [
      {"english": "eye", "hindi": "आँख", "transliteration": "aankh"},
      {"english": "ear", "hindi": "कान", "transliteration": "kaan"},
      {"english": "nose", "hindi": "नाक", "transliteration": "naak"},
      {"english": "mouth", "hindi": "मुँह", "transliteration": "munh"},
      {"english": "hand", "hindi": "हाथ", "transliteration": "haath"},
      {"english": "foot", "hindi": "पैर", "transliteration": "pair"},
      {"english": "head", "hindi": "सिर", "transliteration": "sir"},
      {"english": "heart", "hindi": "दिल", "transliteration": "dil"},
      {"english": "face", "hindi": "चेहरा", "transliteration": "chehra"},
      {"english": "hair", "hindi": "बाल", "transliteration": "baal"}
    ],
    "Actions": [
      {"english": "eat", "hindi": "खाना", "transliteration": "khaana"},
      {"english": "drink", "hindi": "पीना", "transliteration": "peena"},
      {"english": "sleep", "hindi": "सोना", "transliteration": "sona"},
      {"english": "walk", "hindi": "चलना", "transliteration": "chalna"},
      {"english": "run", "hindi": "दौड़ना", "transliteration": "daudna"},
      {"english": "read", "hindi": "पढ़ना", "transliteration": "padhna"},
      {"english": "write", "hindi": "लिखना", "transliteration": "likhna"},
      {"english": "speak", "hindi": "बोलना", "transliteration": "bolna"},
      {"english": "listen", "hindi": "सुनना", "transliteration": "sunna"},
      {"english": "learn", "hindi": "सीखना", "transliteration": "seekhna"}
    ]
  }
}

with open("data/vocab/hindi.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("✅ hindi.json written correctly!")